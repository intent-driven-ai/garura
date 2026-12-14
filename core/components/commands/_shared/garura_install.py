#!/usr/bin/env python3
"""Which files of a project Garura's own install laid. They are not the project's work, so no review,
scan or guard reads them: a project that updates Garura on a branch must not get findings about
Garura's code.

The one reader of the list, used by floor_guard.py, review-work's reviewer_inputs.py and
check-pr-quality's scan_taxonomy.py. The install writes the list to .garura/install-manifest.json: the
components, the tools, the context tool and its guide, the ignore files, and what an update took away
(`retired`). The manifest of the commit the change starts from counts too, for what is gone since.
The project's own files are never in it: CLAUDE.md and .garura/core/config.yaml are the project's, and
CLAUDE.md.new is the install's. An entry outside the folders an install writes to is not believed, so
the list cannot hide the product's code.

    laid = read(root, base)        the paths, a folder for all that is in it
    ours(path, laid)               is the path one of them?
    line(n)                        "3 files of the Garura install are not reviewed", or None for 0

Python 3, standard library only. Not run on its own.
"""
import json
import os
import subprocess

MANIFEST = ".garura/install-manifest.json"
NEW = ("CLAUDE.md.new", "AGENTS.md.new")  # laid beside a CLAUDE.md the project already had
HOMES = (".claude/skills/", ".claude/agents/", ".claude/rules/", ".agents/skills/", ".garura/")


def paths_of(text):
    """The paths one manifest records."""
    try:
        record = json.loads(text or "").get("record") or {}
    except (ValueError, AttributeError):
        return set()
    found = []
    for key in ("components", "tools", "retired"):
        found += record.get(key) or []
    for key in ("status_gitignore", "tools_gitignore"):
        found.append(record.get(key))
    for key in ("context_system", "memory_system"):  # the second name is an older install's (before ADR 076)
        found += [(record.get(key) or {}).get(k) for k in ("tool", "guide")]
    if "components" not in record:  # the first form of the manifest kept names only
        found += [".claude/skills/%s" % n for k in ("skills", "plays", "commands") for n in record.get(k) or []]
        found += [".claude/agents/%s" % n for n in record.get("agents") or []]
    out = set()
    for path in found:
        path = os.path.normpath(str(path or "")).replace(os.sep, "/")
        if any(path.startswith(home) for home in HOMES):
            out.add(path)
    return out


def read(root=".", base=None):
    """The paths Garura's install laid in the project, from its manifest now and at the commit `base`."""
    laid = set(NEW) | {MANIFEST}
    try:
        with open(os.path.join(root or ".", MANIFEST), encoding="utf-8") as fh:
            laid |= paths_of(fh.read())
    except OSError:
        pass
    if base:
        then = subprocess.run(["git", "-C", root or ".", "show", "%s:%s" % (base, MANIFEST)], capture_output=True, text=True)
        laid |= paths_of(then.stdout) if then.returncode == 0 else set()
    return laid


def ours(path, laid):
    parts = path.split("/")
    return any("/".join(parts[:i]) in laid for i in range(1, len(parts) + 1))


def line(n):
    if not n:
        return None
    return "%d file%s of the Garura install %s not reviewed" % (n, "" if n == 1 else "s", "is" if n == 1 else "are")
