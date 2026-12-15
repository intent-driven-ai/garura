#!/usr/bin/env python3
"""
context_system.py — lay Garura's context system into a project, and check it (ADR 035 §8,
ADR 038, ADR 039, ADR 076).

Both install paths call this: the install-garura play (install.py) and the public installer
(installer/install.sh). It lays:

  .garura/core/tools/context/ the context tool, copied from core/tools/context without its
                              tests and samples, with settings.json beside it
  .garura/core/context/       the project's own context folder (the tool's project tier)
  .garura/project/issues/   short-term context: one folder per issue
  the context guide, where the host tool loads it for every agent:
    claude  .claude/rules/garura-context.md — a rules file with no paths field loads at
            launch, for every session and every custom sub-agent
    codex   one marked block in AGENTS.md — Codex reads AGENTS.md at the start of every
            session; a project's own AGENTS.md keeps its text, and gains only the block

The install brings no context. Phoenix context has one place per machine, ~/.phoenix/core/context;
the tool downloads it there from its source the first time a command needs it. The folder and the
source's repository said memory until #1103: a machine that has only the old folder keeps it where it
is, and settings that hold exactly the old folder or the old address get the new one. A re-install replaces the
tool and the guide, and keeps settings a person edited. The pages that came with the install, laid on the
machine by the installer, are named in the settings (shipped): the tool reads them when Phoenix context cannot
be reached or lacks a page. Older settings get that one line. What an older install laid, before ADR 076, is removed
when its manifest recorded it: the memory tool (.garura/core/tools/memory/, or the older
.garura/tools/memory/) and the guide .claude/rules/garura-memory.md. The new settings are
written new: the old ones name tiers and places that no longer exist.

The check runs the tool's health command the way an agent runs it: with no CONTEXT_* settings,
so the tool reads the settings beside it. It fails when the tool cannot run, or when short-term
or project context cannot be reached. Phoenix context not downloaded yet is reported, not failed;
the check then asks Phoenix context's source whether it answers, and notes it when it does not.

It also looks for every practice page a command must have (the `must` pages in its
reference/run.yaml) and names each one no tier holds: the command that needs it would stop. That is
a warning, not a failure, because a person adds the page where it belongs.

    python3 context_system.py --target <project> --tool claude|codex [--source <garura checkout>]
                             [--phoenix-place PATH] [--phoenix-source URL] [--shipped PATH]
                             [--shipped-version V] [--check-only]

Exit: 0 = laid and checked, 1 = the check failed, 2 = bad input. Standard library only.
"""

import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "commands", "_shared"))
import places  # noqa: E402

TOOL_DEST = os.path.join(".garura", "core", "tools", "context")
OLD_TOOL_DEST = os.path.join(".garura", "tools", "memory")  # where installs before ADR 039 laid it
PREVIOUS_TOOL_DEST = os.path.join(".garura", "core", "tools", "memory")  # laid before ADR 076
TOOL_CALL = ".garura/core/tools/context/context.py"  # how the guide tells an agent to run the tool
SHORT_TERM = places.settings.PLACES["issues"]
# what an install before #1119 wrote, and what the layout says now
OLD_DECISIONS = "../../../../docs/adr"
OLD_PROJECT_FOLDERS = ["core/context", "product"]
PROJECT_CONTEXT = os.path.join(".garura", "core", "context")
GUIDE_CLAUDE = os.path.join(".claude", "rules", "garura-context.md")
PREVIOUS_GUIDE_CLAUDE = os.path.join(".claude", "rules", "garura-memory.md")  # laid before ADR 076
AGENTS_MD = "AGENTS.md"
BLOCK_START = ("<!-- garura-context:start — written by the Garura install; "
               "a re-install replaces this block, uninstall removes it -->")
BLOCK_END = "<!-- garura-context:end -->"
OLD_BLOCK_START = ("<!-- garura-memory:start — written by the Garura install; "
                   "a re-install replaces this block, uninstall removes it -->")
OLD_BLOCK_END = "<!-- garura-memory:end -->"
PHOENIX_PLACE = "~/.phoenix/core/context"
OLD_PHOENIX_PLACE = "~/.phoenix/core/memory"  # what an install before #1103 wrote
SHIPPED = "~/.garura/core/context"  # where an install lays the pages that come with it
SHIPPED_LIST = ".garura-shipped.json"  # beside them; the context tool reads it too
NOT_REACHED = "Phoenix context cannot be reached; the pages that came with this install are used"
PHOENIX_SOURCE = "https://github.com/intent-driven-ai/phoenix-context.git"
OLD_PHOENIX_SOURCE = "https://github.com/intent-driven-ai/phoenix-memory.git"  # what an install before #1103 wrote
NEEDS_PYTHON = (3, 10)
REACH_SECONDS = 30  # how long the check waits to learn whether Phoenix context's source answers


def _phoenix_code():
    """The context tool's own Phoenix code, from the checkout this script is in, so that the check looks for Phoenix
    context in the same places as the tool does."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "tools", "context", "pull.py")
    spec = importlib.util.spec_from_file_location("garura_context_pull", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


phoenix_code = _phoenix_code()


def _bad(msg):
    """Bad input: say so and stop with exit 2, never the check's exit 1."""
    print(f"context_system.py: {msg}", file=sys.stderr)
    raise SystemExit(2)


def _skip(folder, names):
    """What the installed tool leaves out: its tests, the contract's samples, caches, and any
    settings file in the source (an install writes its own)."""
    skip = {n for n in names if n.startswith("test_") or n == "__pycache__" or n == "settings.json"}
    if os.path.basename(folder) == "contract":
        skip |= {n for n in names if n in ("samples", "broken")}
    return skip


def version_of(source):
    """What names this Garura: its tag or commit, or the version file an archive was given."""
    try:
        run = subprocess.run(["git", "-C", source, "describe", "--tags", "--always"], capture_output=True, text=True)
        return run.stdout.strip() or "no-version"
    except OSError:
        return "no-version"


def list_shipped(pages, dest, version):
    """Keep beside the pages an install laid on this machine which version they are of, and their names: the context
    tool says the version, and uninstall --purge takes away these files and no others."""
    path = os.path.join(dest, SHIPPED_LIST)
    try:
        with open(path, encoding="utf-8") as fh:
            before = set(json.load(fh)["files"])
    except (OSError, ValueError, KeyError, TypeError):
        before = set()
    laid = {os.path.relpath(os.path.join(at, n), pages).replace(os.sep, "/") for at, _, names in os.walk(pages) for n in names}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"version": version, "files": sorted(laid | before)}, fh, indent=1)
        fh.write("\n")


def up_to_date(kept, shipped, target="."):
    """A person's own settings with the place of the shipped pages added, when they name none, and with the folder and
    the address an install before #1103 wrote replaced by today's, and the folder of the decision records and of the
    product model an install before #1119 wrote replaced by the layout's. Any other value stays as the person set it."""
    try:
        data = json.loads(kept)
    except ValueError:
        return kept
    if not isinstance(data, dict):
        return kept
    now = dict(data)
    now.setdefault("shipped", shipped)
    layout = places_for(target)
    for key, old, new in (("phoenix", OLD_PHOENIX_PLACE, PHOENIX_PLACE), ("phoenix_source", OLD_PHOENIX_SOURCE, PHOENIX_SOURCE),
                          ("decisions", OLD_DECISIONS, layout["decisions"]), ("project_folders", OLD_PROJECT_FOLDERS, layout["project_folders"])):
        if now.get(key) == old:
            now[key] = new
    return kept if now == data else json.dumps(now, indent=2) + "\n"


def places_for(target="."):
    """The settings that name Garura's places, from the layout (places.py), relative to the settings file in
    .garura/core/tools/context/: short-term context is the issues' folder; project context is .garura/, where
    it reads .garura/core/context/ and then the product model (#1119); `decisions` is the folder of the decision
    records, which `ask` reads the accepted ones of (#1108)."""
    rel = lambda word: os.path.relpath(places.path(word, target), TOOL_DEST)  # noqa: E731
    return {"short-term": rel("issues"), "project": os.path.relpath(".garura", TOOL_DEST),
            "project_folders": ["core/context", os.path.relpath(places.path("product", target), ".garura")],
            "decisions": rel("adr")}


def settings_for(phoenix_place, phoenix_source, shipped=SHIPPED, target="."):
    """The tool's settings, relative to the settings file in .garura/core/tools/context/ (ADR 039, ADR 076)."""
    return dict(places_for(target), phoenix=phoenix_place, phoenix_source=phoenix_source, shipped=shipped)


def put_block(path, text):
    """Write the guide as one marked block in a file, replacing an earlier block and keeping
    everything else."""
    old = ""
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            old = fh.read()
    rest = strip_block(old).rstrip("\n")
    block = f"{BLOCK_START}\n{text.rstrip()}\n{BLOCK_END}\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write((rest + "\n\n" if rest else "") + block)


def strip_block(text, block_start=BLOCK_START, block_end=BLOCK_END):
    """The text without the guide's block."""
    start = text.find(block_start)
    end = text.find(block_end, start) if start >= 0 else -1
    if end < 0:
        return text
    before, after = text[:start].rstrip("\n"), text[end + len(block_end):].lstrip("\n")
    kept = "\n\n".join(p for p in (before, after.rstrip("\n")) if p)
    return kept + "\n" if kept else ""


def retire_previous_guide(target, info=print):
    """Remove the guide an earlier install laid as .claude/rules/garura-memory.md, and its
    marked block in AGENTS.md. Only a guide the previous install manifest recorded is removed:
    a rules file a person wrote under that name is never touched."""
    path = os.path.join(target, ".garura", "install-manifest.json")
    try:
        with open(path, encoding="utf-8") as fh:
            prior = (json.load(fh).get("record") or {}).get("memory_system") or {}
    except (OSError, ValueError):
        return
    if prior.get("guide") == PREVIOUS_GUIDE_CLAUDE:
        old = os.path.join(target, PREVIOUS_GUIDE_CLAUDE)
        if os.path.isfile(old):
            os.remove(old)
            info(f"  removed the memory guide an older install laid at {PREVIOUS_GUIDE_CLAUDE}")
    if prior.get("agents_md_block"):
        agents = os.path.join(target, prior["agents_md_block"])
        if os.path.isfile(agents):
            with open(agents, encoding="utf-8") as fh:
                text = fh.read()
            old_start = OLD_BLOCK_START
            if old_start in text:
                with open(agents, "w", encoding="utf-8") as fh:
                    fh.write(strip_block(text, old_start, OLD_BLOCK_END))


def lay(source, target, tool, phoenix_place=PHOENIX_PLACE, phoenix_source=PHOENIX_SOURCE, info=print, shipped=SHIPPED):
    """Lay the tool, its settings, the short-term folder and the guide. Returns the record the
    install manifest keeps, so uninstall can reverse it."""
    src = os.path.join(source, "core", "tools", "context")
    if not os.path.isfile(os.path.join(src, "context.py")):
        _bad(f"{source} has no context tool (core/tools/context/context.py)")
    dest = os.path.join(target, TOOL_DEST)
    settings_path = os.path.join(dest, "settings.json")
    kept = None
    if os.path.isfile(settings_path):
        with open(settings_path, encoding="utf-8") as fh:
            kept = fh.read()
    # the new copy is made whole beside the old one, then swapped in: a copy that stops part
    # way leaves the old tool and its settings where they were
    new = dest + ".new"
    shutil.rmtree(new, ignore_errors=True)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        shutil.copytree(src, new, ignore=_skip)
        with open(os.path.join(new, "settings.json"), "w", encoding="utf-8") as fh:
            fh.write(up_to_date(kept, shipped, target) if kept is not None else
                     json.dumps(settings_for(phoenix_place, phoenix_source, shipped, target), indent=2) + "\n")
    except BaseException:
        shutil.rmtree(new, ignore_errors=True)  # never leave a half copy behind
        raise
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    os.rename(new, dest)
    # only once the new tool is in place: what an older install laid where it used to go
    old = os.path.join(target, OLD_TOOL_DEST)
    previous = os.path.join(target, PREVIOUS_TOOL_DEST)
    for leftover in (old, old + ".new", previous, previous + ".new"):
        if os.path.isdir(leftover):
            shutil.rmtree(leftover)
            info(f"  removed the memory tool an older install laid at {os.path.relpath(leftover, target)}")
    retire_previous_guide(target, info)
    old_parent = os.path.dirname(old)
    if os.path.isdir(old_parent) and not os.listdir(old_parent):
        os.rmdir(old_parent)
    info(f"  context tool: {TOOL_DEST} (settings {'kept' if kept is not None else 'written'})")
    os.makedirs(os.path.join(target, SHORT_TERM), exist_ok=True)
    os.makedirs(os.path.join(target, PROJECT_CONTEXT), exist_ok=True)

    with open(os.path.join(src, "GUIDE.md"), encoding="utf-8") as fh:
        guide = fh.read().replace("{tool}", TOOL_CALL)
    record = {"tool": TOOL_DEST, "short_term": SHORT_TERM, "project_context": PROJECT_CONTEXT, "guide": None, "agents_md_block": None}
    if tool == "claude":
        path = os.path.join(target, GUIDE_CLAUDE)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(guide)
        record["guide"] = GUIDE_CLAUDE
        info(f"  context guide: {GUIDE_CLAUDE}")
    elif tool == "codex":
        put_block(os.path.join(target, AGENTS_MD), guide)
        record["agents_md_block"] = AGENTS_MD
        info(f"  context guide: a marked block in {AGENTS_MD}")
    else:
        _bad(f"unknown tool {tool!r}")
    return record


def check(target, info=print):
    """Run the installed tool the way an agent does and say what it reaches."""
    report = {"ok": True, "python": None, "tiers": {}, "messages": []}
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MEMORY_", "CONTEXT_"))}
    if not _python_ok(report, env):
        return _say(report, info)
    _refresh_phoenix(target, env)
    run = subprocess.run(["python3", TOOL_CALL, "health"], capture_output=True, text=True, env=env, cwd=target)
    try:
        answer = json.loads(run.stdout.splitlines()[0])
    except (IndexError, ValueError):
        _fail(report, f"the context tool did not run: {(run.stderr.strip().splitlines() or ['no answer'])[-1]}")
        return _say(report, info)
    try:
        if not answer.get("ok"):
            err = answer.get("error") or {}
            _fail(report, f"the context tool answered {err.get('code', 'not ok')}: "
                          f"{err.get('message', run.stdout.strip())}")
            return _say(report, info)
        tiers = answer.get("tiers", [])
        report["tiers"] = {t["tier"]: t["reachable"] for t in tiers}
    except (AttributeError, KeyError, TypeError):
        _fail(report, f"the context tool gave an answer the check cannot read: {run.stdout.strip()[:200]}")
        return _say(report, info)
    for tier, name in (("short-term", "Short-term context"), ("project", "Project context")):
        if report["tiers"].get(tier):
            report["messages"].append(f"{name}: reached.")
        else:
            _fail(report, f"{name} cannot be reached at the place the tool's settings name.")
    phoenix = next((t for t in tiers if t["tier"] == "phoenix"), {})
    lines, stands_in = _phoenix_lines(target, phoenix, env)
    report["messages"] += lines
    if phoenix.get("reachable") or stands_in:  # never a download here: the first command that needs a page makes it
        report["missing_pages"], lines = _page_lines(target, env)
        report["messages"] += lines
    return _say(report, info)


def prepare_later(target, report, info=print):
    """Once for each version of Phoenix context, the tool works out some facts a role's request needs, with a small model and in a few
    minutes. An install is a moment when nobody works yet, so it starts that and does not wait. Nothing needs it: a run works without.
    It is left out when Phoenix context is not on this machine yet, and when a person turned it off (finder_prepare, or the
    environment variable CONTEXT_FINDER_PREPARE)."""
    if os.environ.get("CONTEXT_FINDER_PREPARE") == "off" or not report["ok"] or not report["tiers"].get("phoenix"):
        return
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MEMORY_", "CONTEXT_"))}
    try:
        subprocess.Popen(["python3", TOOL_CALL, "prepare", "--if-new"], cwd=target, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        return
    info("  Phoenix context is being prepared in the background, once for each version of it: a few minutes of a small model, about five cents. "
         "To turn it off, put \"finder_prepare\": \"off\" into the context tool's settings.json.")


def must_pages(target):
    """{page: [the commands that must have it]}, read from the installed commands' lists."""
    import yaml  # the commands' own scripts need it too
    out = {}
    for path in sorted(glob.glob(os.path.join(target, ".claude", "skills", "*", "reference", "run.yaml"))):
        with open(path, encoding="utf-8") as fh:
            try:
                data = yaml.safe_load(fh) or {}
            except yaml.YAMLError as exc:
                raise ValueError(f"{os.path.relpath(path, target)}: {exc}") from exc
        for entry in (data.get("context") or {}).get("must") or []:
            out.setdefault(entry["page"], []).append("/" + str(data.get("command")))
    return out


def _refresh_phoenix(target, env):
    """Bring a copy of Phoenix context that is already on this machine up to its source, through the
    installed tool's own code. An older copy would lack the pages this version's commands need."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import context, pull; s = context.load_settings(); "
            "import os; p = s.get('phoenix'); p and os.path.isdir(p) and pull.refresh(p, s['phoenix_ref'])")
    subprocess.run(["python3", "-c", code, os.path.join(target, TOOL_DEST)], capture_output=True, env=env, cwd=target)


def _page_lines(target, env):
    """(the must pages no tier holds, what the check says about them)."""
    try:
        wanted = must_pages(target)
    except ImportError:
        return [], ["NOTE: PyYAML is not installed for python3 here, and Garura's commands need it: "
                    "python3 -m pip install pyyaml. The practice pages were not checked."]
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return [], [f"NOTE: the commands' lists of practice pages cannot be read ({exc}), so they were not checked."]
    if not wanted:
        return [], []
    held = set()
    for tier in ("project", "phoenix"):
        run = subprocess.run(["python3", TOOL_CALL, "find", "--glob", "**", "--tier", tier], capture_output=True, text=True,
                             env=env, cwd=target)
        try:
            answer = json.loads(run.stdout.splitlines()[0])
            held |= {m["path"] for m in answer["matches"]}
        except (IndexError, ValueError, KeyError):
            return [], ["NOTE: the context could not be listed, so the practice pages were not checked."]
    inside = os.path.relpath(PROJECT_CONTEXT, ".garura").replace(os.sep, "/")
    missing = [p for p in sorted(wanted) if p not in held and f"{inside}/{p}" not in held]
    if not missing:
        return [], [f"Practice pages: all {len(wanted)} that the commands must have are there."]
    return missing, [f"WARNING: {len(missing)} of the {len(wanted)} practice pages the commands must have are in no tier of the "
                     "context. A command that needs one stops until it is there. Promote the page to Phoenix context, or put "
                     f"it under {PROJECT_CONTEXT}/ with the same path:"] + [
                         f"  {p} (needed by {', '.join(dict.fromkeys(wanted[p]))})" for p in missing]


def _fail(report, msg):
    report["ok"] = False
    report["messages"].append("FAIL: " + msg)


def _python_ok(report, env):
    """The tool needs python3 at NEEDS_PYTHON or newer."""
    try:
        ver = subprocess.run(["python3", "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                             capture_output=True, text=True, env=env)
    except OSError as exc:
        _fail(report, f"the context tool needs python3, and it cannot be run here: {exc}.")
        return False
    report["python"] = ver.stdout.strip()
    try:
        found = tuple(int(p) for p in report["python"].split("."))
    except ValueError:
        found = (0, 0)
    if found < NEEDS_PYTHON:
        _fail(report, f"the context tool needs Python {'.'.join(map(str, NEEDS_PYTHON))} or newer; "
                      f"python3 here is {report['python']}.")
        return False
    return True


def _phoenix_lines(target, phoenix, env):
    """(what the check says about Phoenix context, do the shipped pages stand in for it). Never a failure: the
    tool downloads it the first time it is needed. When it is not here yet, the check asks its source whether it
    answers, so a machine that cannot reach it hears so now, not at an agent's first lookup."""
    shipped = bool(phoenix.get("note"))  # the tool found the pages that came with the install
    with open(os.path.join(target, TOOL_DEST, "settings.json"), encoding="utf-8") as fh:
        settings = json.load(fh)
    place = settings.get("phoenix") or "(no setting)"
    full = os.path.join(target, TOOL_DEST, os.path.expanduser(place))
    if phoenix_code.here(full) != full:  # the copy an earlier install downloaded, under the folder's earlier name
        full = place = phoenix_code.here(full)
        earlier = f" It is in {place}, the folder's earlier name, and is used there."
    else:
        earlier = ""
    if phoenix.get("reachable"):
        return [f"Phoenix context: on this machine, at version {phoenix['version']}.{earlier}"], False
    if os.path.exists(full):
        return [f"NOTE: Phoenix context's place, {place}, holds something the tool cannot read. "
                "Move it away, and the tool downloads Phoenix context again."] + ([NOT_REACHED + "."] if shipped else []), shipped
    lines = [f"Phoenix context: not on this machine yet. The tool downloads it to {place} the first "
             "time it is needed."]
    source = settings.get("phoenix_source")
    if not source:
        return lines + ["NOTE: the tool's settings name no source for Phoenix context (phoenix_source), "
                        "so it cannot download it."] + ([NOT_REACHED + "."] if shipped else []), shipped
    try:
        address, reasons = phoenix_code.ask(source, REACH_SECONDS, lambda a: ["git", "ls-remote", "--exit-code", "--", a, "HEAD"], env)
    except OSError as exc:
        address, reasons = None, [str(exc)]
    why = "; ".join(reasons).removeprefix(f"{source}: ")  # the message names the source itself
    if address and why:
        return lines + [f"NOTE: Phoenix context's source, {source}, does not answer from here now ({why}). Its other name, "
                        f"{address}, does, and the tool downloads it from there."], False
    if why and shipped:
        asked = os.path.join(target, TOOL_DEST, os.path.dirname(os.path.expanduser(place)), ".phoenix-no-answer")
        try:
            os.makedirs(os.path.dirname(asked), exist_ok=True)
            with open(asked, "w", encoding="utf-8"):
                pass  # the tool sees that the source was asked just now, and does not wait for it again
        except OSError:
            pass  # it asks once more itself
        return [f"NOTE: {NOT_REACHED}. Its source, {source}, does not answer from here now ({why}). The tool asks it "
                "again later, and Phoenix context comes first as soon as it is there."], True
    if why:
        lines.append(f"NOTE: Phoenix context's source, {source}, does not answer from here now ({why}). "
                     "The first context command that needs Phoenix context fails until it does.")
    return lines, False


def _say(report, info):
    for m in report["messages"]:
        info(f"  {m}")
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lay Garura's context system into a project, and check it.")
    ap.add_argument("--target", required=True)
    ap.add_argument("--tool", default="claude", choices=["claude", "codex"])
    ap.add_argument("--source", default=os.path.abspath(os.path.join(os.path.dirname(__file__),
                                                                     "..", "..", "..", "..", "..")))
    ap.add_argument("--phoenix-place", default=PHOENIX_PLACE)
    ap.add_argument("--phoenix-source", default=PHOENIX_SOURCE)
    ap.add_argument("--shipped", default=SHIPPED, help="where the install laid the pages that come with it")
    ap.add_argument("--shipped-version", help="the version of those pages; with it, their list is written beside them")
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args(argv)
    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        print(f"context_system.py: target is not a folder: {target}", file=sys.stderr)
        return 2
    if not args.check_only:
        if args.shipped_version and os.path.isdir(os.path.expanduser(args.shipped)):
            list_shipped(os.path.join(os.path.abspath(args.source), "core", "components", "context"), os.path.expanduser(args.shipped), args.shipped_version)
        lay(os.path.abspath(args.source), target, args.tool, args.phoenix_place, args.phoenix_source, shipped=args.shipped)
    report = check(target)
    if not args.check_only:
        prepare_later(target, report)
    if not report["ok"]:
        print("context_system.py: the context check failed (see above).", file=sys.stderr)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
