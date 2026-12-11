#!/usr/bin/env python3
"""
check_proposal.py — check a proposed architecture or set of surfaces before the person sees it.

The skill writes the whole next version as proposal.yaml, every item marked status: proposed.
This check makes sure the person is never shown a proposal that breaks the play's rules:

  - architecture: parts exist; each part has one job, and no two parts share a job; each part's
    technology names a product and a version with a number in it; every seam joins two parts
    that exist and says what crosses it; nothing speaks of one slice.
  - surfaces: each surface has a kind from the surface rule's list, says who opens it and what
    they do there, and has at least one property and one guideline (or a gap for that surface
    names the missing one); every guideline serves a property of its own surface or profile:<quality level>.
  - both: the proposal holds no to_raise list (the agent raises each memory update and writes
    its id on the gap first); every item is either status: proposed or kept unchanged from the
    version in force (it then carries confirmed_by and confirmed_at, and no status); every item
    gives its reasons and a source in one of the three forms; a project: file exists and holds
    the lines; a memory: source is one of the learnings gathered for this run; an update: id is
    one this run raised and a person approved; every gap names a memory update this run raised
    (approved or waiting) and holds no answer; a surface with no property or no guideline passes
    only when a gap whose need starts with "<surface id>: " names it; when a version is in
    force, replaces names it, a kept item is the version in force's item unchanged, and every
    item added, changed or removed is named in changes, with why.

Whether a project: source contradicts the code cannot be checked by a script; there is no rule
for it here.

    python3 check_proposal.py --kind architecture|surfaces --proposal <W>/proposal.yaml
                              --gathered <W>/gathered.json --current-dir <folder>
                              --repo . --out <W>/proposal-check.json

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import sys

import design_common as c

SCRIPT = "check_proposal.py"


def check(args):
    proposal = c.read_yaml(args.proposal, "proposal")
    gathered = c.read_json(args.gathered, "gathered file")
    if not isinstance(gathered, dict):
        raise c.BadInput(f"the gathered file {args.gathered} does not hold an object")
    number, current = c.load_current(args.kind, args.current_dir)
    problems = c.structure_problems(proposal, args.kind, "proposal", repo=args.repo, gathered=gathered)
    problems += c.kept_problems(current, proposal, args.kind)
    problems += c.change_problems(current, proposal, args.kind, number)
    proposed = c.proposed_keys(proposal, args.kind)
    return {"kind": args.kind, "current_version": number, "proposed": proposed,
            "kept": [k for k in c.item_keys(proposal, args.kind) if k not in proposed],
            "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a proposed architecture or set of surfaces.")
    c.add_kind_arg(ap)
    ap.add_argument("--proposal", required=True)
    ap.add_argument("--gathered", required=True)
    ap.add_argument("--current-dir", required=True)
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
