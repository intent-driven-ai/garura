#!/usr/bin/env python3
"""
check_version_file.py — check the version in force of the architecture or the surfaces.

After write_version.py has written, this check reads the version _current.yaml names and makes sure
what is now in force keeps the play's promises: it passes the same structure rules as the
proposal (one job per part, a real product and version, seams that say what crosses them; a kind
from the list, who opens a surface, properties and guidelines, every guideline serving a property
or a quality level, a surface with no property or no guideline only when a gap
"<surface id>: ..." names it; a source in an allowed form for every item; nothing about one slice), every
item in force says who confirmed it and when, and no gap holds an answer. When the version
replaces an earlier one, every item added, changed or removed since that version is named in
changes with why.

Which memory learnings and memory updates the run gathered is not known here, so a memory: or
update: source is checked for its form only; a project: source is checked against --repo.

    python3 check_version_file.py --kind architecture|surfaces --folder <folder>
                                  --out <W>/architecture-check.json   (or surfaces-check.json)
                                  [--repo .]

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import os
import sys

import design_common as c

SCRIPT = "check_version_file.py"


def check(args):
    number, doc = c.load_current(args.kind, args.folder)
    if number is None:
        return {"kind": args.kind, "version": None,
                "problems": [f"{args.folder} has no {c.CURRENT_FILE}; no version is in force."]}
    problems = []
    if doc.get("version") != number:
        problems.append(f"{c.version_name(args.kind, number)} says version {doc.get('version')!r}.")
    problems += c.structure_problems(doc, args.kind, "version", repo=args.repo)
    replaces = doc.get("replaces")
    if replaces is not None:
        old_path = os.path.join(args.folder, c.version_name(args.kind, replaces))
        if not os.path.isfile(old_path):
            problems.append(f"Version {number} replaces version {replaces}, whose file is gone.")
        else:
            old = c.read_yaml(old_path, "earlier version file")
            problems += c.change_problems(old, doc, args.kind, replaces)
    elif number != 1:
        problems.append(f"Version {number} names no version it replaces.")
    return {"kind": args.kind, "version": number, "items": c.item_keys(doc, args.kind),
            "gaps": len(c.as_list(doc.get("gaps"))), "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the version in force.")
    c.add_kind_arg(ap)
    ap.add_argument("--folder", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
