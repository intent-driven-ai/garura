#!/usr/bin/env python3
"""
uninstall.py — remove Garura from a target project.

The mechanical hand of the `uninstall-garura` admin tool, and the exact reverse of
`install-garura`. It reads the target's `.garura/install-manifest.json` — which
records every command/skill/agent/config/CLAUDE.md/context path install placed — and
removes precisely that set. A manifest an older install wrote (it says "memory" where a
new one says "context") is read too. It never guesses and never deletes a file it cannot
prove the installer created.

    python3 uninstall.py --target <path> [--purge] [--dry-run] [--quiet]

  --target    the project directory to uninstall from (a path)
  --purge     also remove the SHARED context recorded in the manifest
  --dry-run   report what would be removed; change nothing
  --quiet     less output

Three safety rules shape the default, and nothing outside the target is ever touched:

1. **Shared context is left alone.** install writes context to a machine-global
   path (default ~/.garura/core/context), shared across every project on the
   machine. Deleting it on one project's uninstall would yank it from the others.
   The default keeps it; `--purge` is the explicit opt-in to remove exactly the
   path the manifest recorded.

   Only the files the install's own list names are removed there; anything else in the folder is a
   person's and stays.

2. **What the person had is put back.** When the install found a person's own agent, skill or file in a
   place it needed, it kept it beside as `<name>.before-garura`; uninstall gives it its place again.

3. **The target's own short-term context is left alone.** Anything under `.garura/project/` the
   user produced is their work, not an install artifact. Uninstall removes the
   config and manifest it wrote and prunes empty shells, but never deletes work.

Exit: 0 = done (including nothing-to-do), 2 = bad input.
Idempotent: with no manifest it reports nothing to do and exits 0.
"""

import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "install-garura", "scripts"))
import persons_files  # noqa: E402
from context_system import SHIPPED_LIST  # noqa: E402


def fail(msg):
    sys.stderr.write(f"uninstall.py: {msg}\n")
    sys.exit(2)


def info(quiet, msg):
    if not quiet:
        print(msg)


def rm_dir(path, removed, dry):
    if path and os.path.islink(path):  # a link is taken away, never what it leads to
        return rm_file(path, removed, dry)
    if path and os.path.isdir(path):
        if not dry:
            shutil.rmtree(path)
        removed.append(path)
        return True
    return False


def rm_file(path, removed, dry):
    if path and (os.path.isfile(path) or os.path.islink(path)):
        if not dry:
            os.remove(path)
        removed.append(path)
        return True
    return False


def prune_empty(path, dry):
    if os.path.isdir(path) and not os.listdir(path):
        if not dry:
            os.rmdir(path)
        return True
    return False


# The context guide's block in AGENTS.md; the same markers as install-garura's context_system.py,
# and the markers an install before ADR 076 wrote.
BLOCKS = (
    ("<!-- garura-context:start — written by the Garura install; "
     "a re-install replaces this block, uninstall removes it -->", "<!-- garura-context:end -->"),
    ("<!-- garura-memory:start — written by the Garura install; "
     "a re-install replaces this block, uninstall removes it -->", "<!-- garura-memory:end -->"),
)


def rm_block(path, removed, dry):
    """Take the context guide's block out of a file the person owns, keeping the rest. A file
    left with nothing in it is removed."""
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    found = False
    for block_start, block_end in BLOCKS:
        start = text.find(block_start)
        end = text.find(block_end, start) if start >= 0 else -1
        if end < 0:
            continue
        before, after = text[:start].rstrip("\n"), text[end + len(block_end):].strip("\n")
        text = "\n\n".join(p for p in (before, after) if p)
        found = True
    if not found:
        return False
    if not dry:
        if text:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
        else:
            os.remove(path)
    removed.append(f"{path} (context guide block)")
    return True


def rm_shared(shared, target, removed, dry):
    """Take away the shared context an install laid: the files its list names, and then the folders left empty.
    An older install left no list; the whole folder goes then, unless it is plainly more than Garura's.
    Returns a line when it is left alone."""
    place = os.path.realpath(os.path.expanduser(shared))
    try:
        with open(os.path.join(place, SHIPPED_LIST), encoding="utf-8") as fh:
            files = list(json.load(fh)["files"]) + [SHIPPED_LIST]
    except (OSError, ValueError, KeyError, TypeError):
        files = None
    if files is None:
        home = os.path.realpath(os.path.expanduser("~"))
        holds = [p for p in (home, os.path.realpath(target)) if p == place or p.startswith(place.rstrip(os.sep) + os.sep)]
        if holds or os.path.exists(os.path.join(place, ".git")):
            return f"left {shared} alone: it holds more than Garura's pages"
        rm_dir(place, removed, dry)
        return None
    for rel in files:
        rm_file(persons_files.inside(place, rel), removed, dry)
    for at, _, _ in os.walk(place, topdown=False):
        prune_empty(at, dry)
    return f"kept what else is in {shared}" if os.path.isdir(place) and not dry else None


def rm_context_system(target, cs, removed, dry):
    """The context system (ADR 035 §8, ADR 076): the tool with its settings, and the guide.
    Short-term context's folder and the project's context folder are the person's work: they
    are only pruned when empty."""
    if cs.get("tool"):
        rm_dir(persons_files.inside(target, cs["tool"]), removed, dry)
        rm_dir(persons_files.inside(target, cs["tool"] + ".new"), removed, dry)  # a re-install that stopped part way
    if cs.get("guide"):
        rm_file(persons_files.inside(target, cs["guide"]), removed, dry)
    if cs.get("agents_md_block") and persons_files.inside(target, cs["agents_md_block"]):
        rm_block(os.path.join(target, cs["agents_md_block"]), removed, dry)


def uninstall(target, *, purge, quiet, dry):
    man_path = os.path.join(target, ".garura", "install-manifest.json")
    if not os.path.isfile(man_path):
        info(quiet, f"nothing to do — no install manifest at {man_path}")
        return {"removed": [], "had_manifest": False}
    try:
        with open(man_path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception as e:
        fail(f"manifest unreadable: {e}")

    rec = manifest.get("record", {})
    removed = []
    claude = os.path.join(target, ".claude")
    agents_dir = os.path.join(target, ".agents")

    if "components" in rec:
        # v2 manifest — the adapter-based installer records the exact
        # target-relative path of every component it wrote (claude: .claude/*,
        # codex: .agents/skills/*). Remove precisely those.
        for rel in rec.get("components", []):
            p = persons_files.inside(target, rel)  # a manifest never reaches outside the project
            if p and os.path.isdir(p):
                rm_dir(p, removed, dry)
            else:
                rm_file(p, removed, dry)
        # instruction surface: only the .new variant we wrote (never the user's
        # own CLAUDE.md / AGENTS.md)
        surface = rec.get("instruction_surface")
        if surface and surface.endswith(".new"):
            rm_file(persons_files.inside(target, surface), removed, dry)
        # machine-global host config (Codex model/sandbox profiles): purge-only,
        # exact paths, same rule as shared context
        for g in rec.get("global_files", []):
            if purge:
                rm_file(g, removed, dry)
                info(quiet, f"  purged host config {g}")
            else:
                info(quiet, f"  kept host config {g} (use --purge to remove)")
    else:
        # v1 manifest — legacy flat copier (skills/plays/agents under .claude)
        for name in rec.get("skills", []) + rec.get("plays", []) + rec.get("commands", []):
            rm_dir(os.path.join(claude, "skills", name), removed, dry)
        for name in rec.get("agents", []):
            rm_file(os.path.join(claude, "agents", name), removed, dry)
        if rec.get("claude_md") == "CLAUDE.md.new":
            rm_file(os.path.join(target, "CLAUDE.md.new"), removed, dry)

    # target-local config the installer wrote (both manifest formats)
    if rec.get("config"):
        rm_file(persons_files.inside(target, rec["config"]), removed, dry)
    # status-marker ignore rule the installer wrote (ADR 021)
    if rec.get("status_gitignore"):
        rm_file(persons_files.inside(target, rec["status_gitignore"]), removed, dry)
    for rel in rec.get("files", []):  # the public installer's version file
        rm_file(persons_files.inside(target, rel), removed, dry)
    rm_context_system(target, rec.get("context_system") or rec.get("memory_system") or {}, removed, dry)
    # the other tools the installer laid in .garura/core/tools/ (#860)
    for rel in rec.get("tools", []):
        rm_dir(persons_files.inside(target, rel), removed, dry)
    # the tools' ignore file (node_modules/, __pycache__/) the installer wrote (#860)
    if rec.get("tools_gitignore"):
        rm_file(persons_files.inside(target, rec["tools_gitignore"]), removed, dry)
    # shared context: only on explicit purge, and only the exact recorded path (an install before
    # ADR 076 recorded it as "memory")
    shared = rec.get("context") or rec.get("memory")
    if shared:
        if purge:  # the record keeps `~/…` (install's portable path); expand it here
            said = rm_shared(shared, target, removed, dry)
            info(quiet, f"  purged shared context {shared}" if not said else f"  purge: {said}")
        else:
            info(quiet, f"  kept shared context {shared} (use --purge to remove)")

    # what the person had where a part was laid goes back to its place
    persons_files.put_back(target, rec.get("kept") or [], lambda m: info(quiet, m), dry)

    # remove the manifest itself
    rm_file(man_path, removed, dry)

    # prune empty shells (never touch a dir that still holds the user's work)
    for d in (
        os.path.join(claude, "skills"),
        os.path.join(claude, "agents"),
        os.path.join(claude, "rules"),
        claude,
        os.path.join(agents_dir, "skills"),
        agents_dir,
        os.path.join(target, ".garura", "core", "tools"),
        os.path.join(target, ".garura", "core", "context"),
        os.path.join(target, ".garura", "core"),
        os.path.join(target, ".garura", "tools"),  # where installs before ADR 039 laid the tool
        os.path.join(target, ".garura", "project", "issues"),
        os.path.join(target, ".garura", "project", "specs"),
        os.path.join(target, ".garura", "project"),
        os.path.join(target, ".garura"),
    ):
        prune_empty(d, dry)

    return {"removed": removed, "had_manifest": True}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Remove Garura from a target project.")
    ap.add_argument("--target", required=True, help="project directory to uninstall from")
    ap.add_argument("--purge", action="store_true",
                    help="also remove the shared context recorded in the manifest")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        fail(f"target is not a directory: {target}")

    result = uninstall(target, purge=args.purge, quiet=args.quiet, dry=args.dry_run)
    if result["had_manifest"]:
        verb = "would remove" if args.dry_run else "removed"
        info(args.quiet, f"\ndone — {verb} {len(result['removed'])} item(s)"
                         + (" (dry run)" if args.dry_run else ""))


if __name__ == "__main__":
    main()
