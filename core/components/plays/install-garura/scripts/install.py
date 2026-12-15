#!/usr/bin/env python3
"""
install.py — install Garura into a target project, for a chosen host tool.

The mechanical hand of the `install-garura` admin tool. The tool decides and
reports; this script does the deterministic file work.

Model
-----
This installs THIS garura checkout into a **target** project — a directory the
user names. It reads garura's `core/components/` (commands, skills, agents, context)
and the source `core/config.yaml` + the project instructions, and lays them down so a
host coding tool can discover them in the target.

    python3 install.py --target <path> [--tool claude]

  --target        the project directory to install into (a path, created if absent)
  --tool          which host tool to target: claude (default). codex is deprecated (#863):
                  it stops at once with a plain message and changes nothing
  --source        the garura checkout to install FROM (auto-derived if omitted)
  --context-dest  where shared context goes (default ~/.garura/core/context);
                  --memory-dest is the same option under its old name
  --force-config  overwrite an existing target .garura/core/config.yaml
  --quiet         less output

What it lays: the commands (`core/components/commands/<name>/`: SKILL.md, reference/,
scripts/) and the skills into `.claude/skills/`, the agents into `.claude/agents/`.
`core/components/plays/` holds only install-garura and uninstall-garura, which are admin
tools: they are never installed into a target.

Adapters
--------
The per-tool transform is NOT here. It lives in `adapters/<tool>.py`, and this
orchestrator selects one by `--tool` and delegates the host surface to it:

  - claude: resolves model tiers to Claude models, lays `.claude/skills` +
    `.claude/agents`, writes CLAUDE.md.
  - codex: stopped for now (#863).

The orchestrator owns the tool-agnostic work: shared context, garura's own
`.garura/core/config.yaml`, the short-term folders, and the install manifest.

The orchestrator also lays the context system (`context_system.py`, shared with the public
installer): the context tool in `.garura/core/tools/context/` with its settings, the project's
context folder `.garura/core/context/`, short-term context's folder, and the context guide
where the host tool loads it for every agent. It then checks the tool runs and reaches the
project's tiers. The install brings no context.

It also lays every other tool (`tools_system.py`, shared with the public installer) in
`.garura/core/tools/<name>/`, because commands and skills run them after the install. Today
that is lint-components. It gets each tool's packages, runs each tool's smoke check, and
writes `.garura/core/tools/.gitignore`.

The install never changes a product model the project already has (#813). Everything Garura writes sits under
.garura/ (#1119): a project whose earlier commands wrote product/, design/, CONSTRAINTS.md, docs/adr/, tasks/ or
an issue's runs/, status/, briefs/ or eval/ has them moved into the layout (layout_move.py), with git mv in a git
repository, and the install prints what it moved and what it left.

Exit: 0 = installed, 1 = installed but the context check failed or a tool does not load
(the message names the tool), 2 = bad input / prerequisite missing.
Idempotent: re-running re-lays garura in place; it never duplicates.
"""

import argparse
import json
import os
import re
import subprocess
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config_system  # noqa: E402
import context_system  # noqa: E402
import layout_move  # noqa: E402
import places  # noqa: E402  (commands/_shared, put on the path by layout_move)
import persons_files  # noqa: E402
import tools_system  # noqa: E402
from adapters import common, get_adapter, known  # noqa: E402


def fail(msg):
    sys.stderr.write(f"install.py: {msg}\n")
    sys.exit(2)


# The Codex installer is deprecated (#863): it is to be redesigned completely. Until then an
# install for Codex stops at once and changes nothing in the target.
DEPRECATED_TOOLS = {
    "codex": ("the Codex installer is deprecated and installs nothing (#863: it is being "
              "redesigned). Install for Claude Code with --tool claude, or wait for #863."),
}


def stop_if_deprecated(tool):
    """Stop with a plain message, before anything is written, when the tool is deprecated."""
    if tool in DEPRECATED_TOOLS:
        fail(DEPRECATED_TOOLS[tool])


def info(quiet, msg):
    if not quiet:
        print(msg)


# --- locate the garura checkout (source root) ---------------------------------

def config_source(root):
    """The config's source: core/config.yaml (ADR 040); a checkout made before it keeps it at
    .garura/core/config.yaml."""
    path = os.path.join(root, "core", "config.yaml")
    return path if os.path.isfile(path) else os.path.join(root, ".garura", "core", "config.yaml")


def derive_source_root(explicit):
    """Find the garura checkout — holds core/components/ and core/config.yaml.

    With --source, trust it. Otherwise walk up from this script until a parent
    looks like a garura checkout.
    """
    def looks_like_garura(root):
        return (os.path.isdir(os.path.join(root, "core", "components"))
                and os.path.isfile(config_source(root)))

    if explicit:
        root = os.path.abspath(explicit)
        if not looks_like_garura(root):
            fail(f"{root} is not a garura checkout (need core/components/ and "
                 f"core/config.yaml)")
        return root
    here = os.path.dirname(os.path.abspath(__file__))
    cur = here
    while True:
        if looks_like_garura(cur):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            fail(f"could not find a garura checkout above {here} — "
                 f"pass --source <garura-checkout>")
        cur = parent


# --- config transform ---------------------------------------------------------

def detect_remote(target):
    """The target's code host from its git remote: (platform, host, owner, name), or None.

    Reads `git remote get-url origin`. GitHub: github.com/<owner>/<name>. GitLab: any other host,
    where the owner is the group path (it may be nested)."""
    try:
        url = subprocess.run(["git", "-C", target, "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return None
    m = re.match(r"^(?:https?://|ssh://)?(?:[^@/]+@)?([^/:]+)[:/](.+?)(?:\.git)?/?$", url)
    if not m:
        return None
    host, path = m.group(1), m.group(2)
    parts = path.split("/")
    if len(parts) < 2:
        return None
    platform = "github" if host == "github.com" else "gitlab"
    return platform, host, "/".join(parts[:-1]), parts[-1]


# What the config says beside `platform: local`, written when the target has no git remote.
LOCAL_COMMENT = ("   # no git remote: issues and pull requests are files here. To switch later, set github "
                 "or gitlab here and under trackers.work, and fill in that block")


def transform_config(content, project_name, tool, remote=None):
    """Transform garura's own config for a target project + host tool.

    Only the project block takes the project's name; the code host (platform, its github:/gitlab: block, trackers.work) comes
    from the target's git remote when it has one. With none, the platform is `local`: issues and
    pull requests are files in the project, and the github: block is left empty to fill later.
    """
    platform, host, owner, name = remote if remote else ("local", "", "", "")
    out_lines = []
    block = None          # the top-level key whose block we are in
    sub = None            # the second-level key inside trackers:
    for line in content.splitlines():
        top = re.match(r"^([A-Za-z_-]+):", line)
        if top:
            block, sub = top.group(1), None
        elif block == "trackers":
            m2 = re.match(r"^  ([A-Za-z_-]+):", line)
            if m2:
                sub = m2.group(1)
        if block == "platform" and top:
            line = "platform: " + platform + ("" if remote else LOCAL_COMMENT)
        elif block in ("github", "gitlab") and not top:
            line = re.sub(r"^(\s*repo:\s*).+$", r"\1" + (("https://%s/%s/%s.git" % (host, owner, name)) if owner else '""   # set this to your repository URL'), line)
            line = re.sub(r"^(\s*owner:\s*).+$", r"\1" + (owner or '""   # set this to your account or group'), line)
            line = re.sub(r"^(\s*name:\s*).+$", r"\1" + (name or '""   # set this to your repository name'), line)
        elif block == "github" and top and platform == "gitlab":
            line = "gitlab:"
        elif block == "trackers" and sub == "work" and not re.match(r"^  [A-Za-z]", line):
            line = re.sub(r"^(\s*platform:\s*).+$", r"\1" + platform, line)
            line = re.sub(r"^(\s*owner:\s*).+$", r"\1" + (owner or '""   # set this to where issues live'), line)
            line = re.sub(r"^(\s*name:\s*).+$", r"\1" + (name or '""'), line)
        elif block == "project":
            line = re.sub(r"^(\s*name:\s*).+$", r"\1" + project_name, line)
            line = re.sub(r"^(\s*type:\s*).+$", r"\1Project", line)
        if block == "github" and platform == "gitlab" and re.match(r"^\s+host:", line):
            pass
        out_lines.append(line)
    if platform == "gitlab" and host and host != "gitlab.com":
        out_lines = [l if l != "gitlab:" else "gitlab:\n  host: " + host for l in out_lines]
    text = "\n".join(out_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


# Each command's working folder under an issue's context/ holds only what the run itself needs:
# its inputs, the reviewers' raw answers, drafts, check results. The record that outlives a run is
# kept elsewhere (the issue's specs/, evidence/ and review/ folders, the product model, the posted comment)
# or is a kept file of the issue's context/ itself: grounding-questions.md (the questions and the
# answers) and lessons/ (the lessons learn-work files). Those are never ignored. An untracked
# working folder would stop the next command that wants a clean tree, so the install ignores
# every one of them (#1084). A command that gains a working folder is added here. What each agent
# was given to start from sits apart, in the issue's context/briefs/<command>/, and is ignored as a whole.
WORKING_FOLDERS = (
    "design-ux",        # the run check's run.json, the reviewer's findings, the check's answer
    "design-tech",      # the same, and the list of ADRs the run wrote
    "build-work",       # run.json, each task's checks, the full bar's answer
    "shape-work",       # criteria.json, the step library copy the validator reads
    "specify-product",  # input/, a copy of what the person gave (the kept copy is the product model's sources/)
    "fix-work",         # report.md, analysis.json, parts/, repro/, checks/, the tests snapshot
    "review-work",      # inputs/, the reviewers' raw findings, scan/, the merge input, the comment
    "validate-work",    # lens plan, eval result, each lens's audit, the verdict and its comment
    "learn-work",       # lessons-input.json, lessons.json, proposed.json, changelog.json, uat.json
    "merge-work",       # left.json and what was set aside, ready.json, the plan and the rollback plan before the merge
)

# Status / resume markers are machine-local and never committed (ADR 021). This
# ignore file ships inside the .garura tree so the rule travels with every install,
# covering every status location under it (issue, realize, shaping, product _status).
ISSUES = places.settings.PLACES["issues"][len(".garura/"):]  # the ignore file sits in .garura/
IN_ISSUE = places.settings.PLACES
STATUS_GITIGNORE = (
    "# The status of each command and each stop: machine-local, never committed (ADR 021).\n"
    "# Commands write these to resume; the run records in each issue's evidence/ are what is kept.\n"
    "%s/*/%s/\n" % (ISSUES, IN_ISSUE["checkpoint"])
    + "# Python's caches beside the installed tools' scripts, never part of a change (#613).\n"
    "**/__pycache__/\n"
    "# Each command's working folder under an issue's context/: what one run needs while it runs,\n"
    "# never part of a change. context/grounding-questions.md and context/lessons/ are kept.\n"
    + "".join("%s/*/%s/%s/\n" % (ISSUES, IN_ISSUE["context"], name) for name in WORKING_FOLDERS)
    + "# What each agent of a run was given to start from (_shared/agent_brief.py).\n"
    "%s/*/%s/%s/\n" % (ISSUES, IN_ISSUE["context"], places.INSIDE["briefs"][1])
    + "# The decisions of a run and the lines they rest on; the run record, which is committed, lists them.\n"
    "%s/*/%s/citations.jsonl\n" % (ISSUES, IN_ISSUE["context"])
)


def portable(path):
    """A path fit to commit: under the home folder it is written `~/…`, so a project's install
    record never carries a person's home folder (#613 finding K-0). Uninstall expands it."""
    home = os.path.expanduser("~")
    if path == home or path.startswith(home + os.sep):
        return "~" + path[len(home):]
    return path


# --- the install --------------------------------------------------------------

def component_kinds(components, paths):
    """The kind of each component laid (command, skill or agent), by where it sits in the
    source. Commands and skills share one installed folder, so the folder alone cannot tell
    them apart; the linter's installed layout reads this record (#860)."""
    kinds = {}
    for rel in paths:
        head, name = os.path.split(rel.rstrip("/"))
        if name.startswith((".", "_")):
            continue
        if os.path.basename(head) == "agents" and name.endswith(".md"):
            kinds[rel] = "agent"
            continue
        for kind, folder in (("command", "commands"), ("skill", "skills"), ("agent", "agents")):
            if os.path.isdir(os.path.join(components, folder, name)) or \
                    os.path.isfile(os.path.join(components, folder, name + ".md")):
                kinds[rel] = kind
                break
    return kinds


def install(source, target, tool, force, quiet, context_dest,
            phoenix_place=context_system.PHOENIX_PLACE, phoenix_source=context_system.PHOENIX_SOURCE):
    stop_if_deprecated(tool)
    adapter = get_adapter(tool)
    components = os.path.join(source, "core", "components")
    if not os.path.isdir(components):
        fail(f"garura checkout at {source} has no core/components/")

    def _info(msg):
        info(quiet, msg)

    record = {
        "tool": tool,
        "components": [],
        "counts": {},
        "instruction_surface": None,
        "config": None,
        "context": None,
        "global_files": [],
        "tools": [],
    }

    # 1. components — the host surface, owned by the adapter
    #    what a person already had in one of these places is kept beside it (persons_files.py)
    paths, counts, record["kept"] = adapter.lay_components(components, target, _info)
    record["components"] = paths
    record["counts"] = counts
    record["kinds"] = component_kinds(components, paths)

    # 2. machine-global host config (Codex profiles; Claude: none)
    record["global_files"] = adapter.write_global_config(_info)

    # 3. shared context — machine-global, tool-agnostic
    src = os.path.join(components, "context")
    if os.path.isdir(src):
        ctx_dest = os.path.abspath(os.path.expanduser(context_dest))
        common.copy_tree_merge(src, ctx_dest)
        record["context"] = portable(ctx_dest)
        context_system.list_shipped(src, ctx_dest, context_system.version_of(source))
        _info(f"  context: {ctx_dest}")

    # 4. target-local garura config.yaml (transformed from the source core/config.yaml, ADR 040);
    #    an existing one is kept unless forced, and gets the settings it lacks (config_system.py)
    proj_core = os.path.join(target, ".garura", "core")
    os.makedirs(proj_core, exist_ok=True)
    cfg_dest = os.path.join(proj_core, "config.yaml")
    project_name = os.path.basename(os.path.abspath(target))
    src_cfg = config_source(source)
    if os.path.isfile(src_cfg):
        if os.path.isfile(cfg_dest) and not force:
            record["config_added"] = config_system.update(cfg_dest, common.read_text(src_cfg), _info)
        else:
            transformed = transform_config(common.read_text(src_cfg), project_name, tool,
                                           remote=detect_remote(target))
            common.write_text(cfg_dest, transformed)
            _info("  config: wrote .garura/core/config.yaml")
        record["config"] = ".garura/core/config.yaml"
        if tool == "claude":
            config_system.set_writer_model(target, common.read_text(cfg_dest), _info)

    # 5. the target's short-term folders: the context system lays short-term context, .garura/project/issues/
    #    (context_system.py). Earlier work at the root or in an issue's old folders moves into the layout (#1119),
    #    after the config, which names the places, and before anything reads them
    moved = layout_move.move(target)
    record["layout"] = {"moved": moved["moved"], "left": moved["left"]}
    for line in moved["lines"]:
        _info(line)

    # 5b. status-marker ignore rule — keeps machine-local resume files out of git
    #     (ADR 021). Idempotent; overwritten on re-run to stay current with source.
    common.write_text(os.path.join(target, ".garura", ".gitignore"), STATUS_GITIGNORE)
    record["status_gitignore"] = ".garura/.gitignore"
    _info("  scaffold: wrote .garura/.gitignore (status markers)")

    # 6. instruction surface (CLAUDE.md / AGENTS.md) — owned by the adapter
    # The project's own instructions — not Garura's development guide (the repository's
    # CLAUDE.md), which would put how Garura is built into every agent of the project (#689).
    src_md = os.path.join(source, "core", "components", "plays", "install-garura", "project-instructions.md")
    if os.path.isfile(src_md):
        record["instruction_surface"] = adapter.write_instruction_surface(
            common.read_text(src_md), project_name, target, _info)

    # 7. the context system (ADR 035 §8, ADR 076): the tool, its settings, the project's
    #    context folder, short-term context's folder and the guide every agent reads — then a
    #    check that the tool runs and reaches the project's tiers. The install brings no
    #    context: the tool downloads Phoenix context the first time it needs it.
    record["context_system"] = context_system.lay(source, target, tool, phoenix_place, phoenix_source, _info,
                                                  shipped=portable(os.path.abspath(os.path.expanduser(context_dest))))
    record["context_system"]["check"] = context_system.check(target, _info)
    context_system.prepare_later(target, record["context_system"]["check"], _info)

    # 8. the tools (decision 6 of #860): every tool but the context tool (laid above), in
    #    .garura/core/tools/<name>/, each with its packages and a smoke check, and the tools'
    #    ignore file (decisions 20, 23, 24)
    try:
        record["tools"] = tools_system.lay(source, target, _info)
    except tools_system.ToolFailed as exc:
        record["tools"] = exc.laid
        record["tools_failed"] = exc.failures
    record["tools_gitignore"] = tools_system.GITIGNORE

    return record


def retire_stale(target, new_paths, quiet):
    """Manifest-driven retirement: a component the PREVIOUS install placed that
    this install did not re-place was renamed or retired in source — remove it,
    so renames/retirements never leave stale copies in the target (the
    grill-me / sud-install-garura lesson, #434). Only paths the prior manifest
    recorded are ever candidates — user-owned files are invisible to this —
    and only paths inside the target are ever touched. Must run BEFORE the new
    manifest overwrites the prior one."""
    path = os.path.join(target, ".garura", "install-manifest.json")
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as fh:
            prior_record = json.load(fh).get("record") or {}
        prior = (prior_record.get("components") or []) + (prior_record.get("tools") or [])
    except (OSError, ValueError):
        return []
    base = os.path.abspath(target)
    removed = []
    for rel in sorted(set(prior) - set(new_paths)):
        full = os.path.normpath(os.path.join(base, rel))
        if not full.startswith(base + os.sep):
            continue  # never step outside the target
        if os.path.isdir(full):
            shutil.rmtree(full)
            removed.append(rel)
        elif os.path.isfile(full):
            os.remove(full)
            removed.append(rel)
    for rel in removed:
        info(quiet, f"  retired: {rel} (placed by a previous install, no longer in source)")
    return removed


def retire_renamed(source, target, new_paths, quiet, kept=None):
    """Rename-map retirement (#748): a component a Garura install placed under its OLD name
    (standards/rules/rename-map.yaml) is removed once its new name is laid. It covers projects
    installed before the install manifest existed, which retire_stale cannot see. A path is
    taken away only when its file still says `name: <old name>`; a folder the project wrote itself
    rarely carries Garura's old name line. When no manifest says whose it is, it is kept beside, as
    everything else the install finds, and added to `kept`. Returns the paths taken away."""
    keeper = persons_files.Keeper(target, lambda m: info(quiet, m))
    map_path = os.path.join(source, "core", "components", "context", "standards", "rules", "rename-map.yaml")
    if not os.path.isfile(map_path):
        return []
    import yaml
    with open(map_path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    new_to_old = {}  # one new name can have several old ones (two old play names lead to design-slice)
    for kind in ("commands", "plays", "loops", "skills", "agents"):
        for old, new in (data.get(kind) or {}).items():
            new_to_old.setdefault(new, []).append(old)
    base = os.path.abspath(target)
    removed = []
    for rel in new_paths:
        head, last = os.path.split(rel.rstrip("/"))
        stem, ext = os.path.splitext(last) if last.endswith(".md") else (last, "")
        for old in new_to_old.get(stem, []):
            old_rel = os.path.join(head, old + ext)
            full = os.path.normpath(os.path.join(base, old_rel))
            if not full.startswith(base + os.sep) or not os.path.exists(full):
                continue
            marker = full if ext else os.path.join(full, "SKILL.md")
            try:
                with open(marker, encoding="utf-8") as fh:
                    text = fh.read()
            except OSError:
                continue
            if not re.search(rf"^name:\s*(?:garura:)?{re.escape(old)}\s*$", text, re.M):
                continue
            removed.append(old_rel)
            info(quiet, f"  retired: {old_rel} (old name; now {rel})")
            if keeper.aside(old_rel) is None:  # an earlier manifest lists it: Garura's
                shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
    before = len(keeper.kept)
    if kept is not None:
        kept += keeper.settle()[before:]
    return removed


def write_manifest(target, record, quiet):
    os.makedirs(os.path.join(target, ".garura"), exist_ok=True)
    path = os.path.join(target, ".garura", "install-manifest.json")
    manifest = {"installer": "install-garura", "version": 2, "record": record}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    info(quiet, f"manifest: {path}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Install Garura into a target project.")
    ap.add_argument("--target", required=True, help="project directory to install into (a path)")
    ap.add_argument("--tool", default="claude", choices=known(),
                    help="host tool to target (default: claude; codex is deprecated, #863)")
    ap.add_argument("--source", help="garura checkout to install from (auto-derived if omitted)")
    ap.add_argument("--context-dest", "--memory-dest", dest="context_dest", default="~/.garura/core/context",
                    help="where shared context goes (default ~/.garura/core/context); "
                         "--memory-dest is the old name of this option")
    ap.add_argument("--force-config", action="store_true",
                    help="overwrite an existing target .garura/core/config.yaml")
    ap.add_argument("--phoenix-place", default=context_system.PHOENIX_PLACE,
                    help="where Phoenix context lives on this machine (default ~/.phoenix/core/context); "
                         "the context tool downloads it there the first time it is needed, and uses a copy "
                         "in the folder's earlier name, ~/.phoenix/core/memory, where it is")
    ap.add_argument("--phoenix-source", default=context_system.PHOENIX_SOURCE,
                    help="where the context tool downloads Phoenix context from (default "
                         f"{context_system.PHOENIX_SOURCE})")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    stop_if_deprecated(args.tool)

    source = derive_source_root(args.source)
    target = os.path.abspath(args.target)
    os.makedirs(target, exist_ok=True)

    info(args.quiet, f"installing garura ({source}) into {target} for {args.tool}")
    record = install(source, target, args.tool, args.force_config, args.quiet,
                     args.context_dest,
                     phoenix_place=args.phoenix_place, phoenix_source=args.phoenix_source)
    record["retired"] = retire_stale(target, record["components"] + record["tools"], args.quiet)
    renamed = []
    record["retired"] += [r for r in retire_renamed(source, target, record["components"], args.quiet, renamed)
                          if r not in record["retired"]]
    record.setdefault("kept", []).extend(renamed)
    # a place Garura no longer needs goes back to the person who had it
    free = [k for k in record["kept"] if k["path"] in record["retired"] and k not in renamed]
    stays = persons_files.put_back(target, free, lambda m: info(args.quiet, m))
    record["kept"] = [k for k in record["kept"] if k not in free or k in stays]
    write_manifest(target, record, args.quiet)

    c = record["counts"]
    n = c.get("skills", 0) + c.get("commands", 0)
    retired = f", retired {len(record['retired'])} stale" if record["retired"] else ""
    for why in record.get("tools_failed") or []:
        sys.stderr.write(f"install.py: stopped: {why}. Commands that run it cannot use it until it is fixed\n")
    if record.get("tools_failed"):
        sys.exit(1)
    if not record["context_system"]["check"]["ok"]:
        sys.stderr.write("install.py: installed, but the context check failed (see above) — "
                         "the project's agents cannot use context until it is fixed\n")
        sys.exit(1)
    info(args.quiet, f"\ndone — installed {c.get('agents', 0)} agent(s) and "
                     f"{n} command/skill(s){retired} into {target} for {args.tool}")


if __name__ == "__main__":
    main()
