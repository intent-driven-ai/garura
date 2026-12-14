#!/usr/bin/env python3
"""earlier_parts.py — take an earlier Garura's parts out of the way of an update (#938, #1100).

The public installer kept no list of what it laid until the 11 commands. So an update over v3.0.0 could not
tell its old plays from the person's own skills, and both sets stayed side by side. earlier_parts.json holds
the names each earlier version laid. When a project has no list, each of those parts that this version does
not have is moved to `.garura/before-11-commands/`, where no coding tool looks. Nothing is deleted: the person
may have edited one. A part with a name this version also uses is left for persons_files.py.

    python3 earlier_parts.py --target <project> --source <garura checkout> [--version <the version before>]

Prints one line when it moved something. Exit 0, or 2 when a part cannot be moved. Standard library only.
"""
import argparse
import json
import os
import shutil
import sys

import persons_files

HERE = os.path.dirname(os.path.abspath(__file__))
AWAY = os.path.join(".garura", "before-11-commands")


def names_of(version):
    with open(os.path.join(HERE, "earlier_parts.json"), encoding="utf-8") as fh:
        lists = json.load(fh)
    return lists.get((version or "").strip(), lists["other"])


def current(source):
    """The names this version lays."""
    base, skills = os.path.join(source, "core", "components"), {"_shared"}
    for kind in ("commands", "skills"):
        folder = os.path.join(base, kind)
        skills |= set(os.listdir(folder)) if os.path.isdir(folder) else set()
    agents = os.path.join(base, "agents")
    return {"skills": skills, "agents": set(os.listdir(agents)) if os.path.isdir(agents) else set()}


def move(target, source, version, info=print):
    """Move the earlier version's parts away. Returns their paths, or [] when the project has a list."""
    if persons_files.read_record(target):
        return []
    old, now, moved = names_of(version), current(source), []
    for kind in ("skills", "agents"):
        for name in old[kind]:
            rel = os.path.join(".claude", kind, name)
            at, to = os.path.join(target, rel), os.path.join(target, AWAY, rel)
            if name in now[kind] or not os.path.lexists(at):
                continue
            n, free = 1, to
            while os.path.lexists(free):
                n += 1
                free = "%s.%d" % (to, n)
            os.makedirs(os.path.dirname(free), exist_ok=True)
            shutil.move(at, free)
            moved.append(rel)
    if moved:
        info("  MOVED AWAY: %d skills and agents of the Garura that was here before. They are in %s/, unchanged; "
             "delete that folder when you miss nothing." % (len(moved), AWAY))
    return moved


def main(argv=None):
    p = argparse.ArgumentParser(description="Move an earlier Garura's parts out of the way.")
    p.add_argument("--target", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--version", default="")
    a = p.parse_args(argv)
    try:
        move(a.target, a.source, a.version)
    except OSError as exc:
        print("earlier_parts.py: a part of the earlier Garura cannot be moved: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
