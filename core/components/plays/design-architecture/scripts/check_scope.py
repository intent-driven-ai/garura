#!/usr/bin/env python3
"""
check_scope.py — check that the run changed only the position's folder and its own records.

A run of /design-architecture writes only the architecture's folder (.garura/product/arch/), and a
run of /design-surface only the surfaces' folder (.garura/product/ux/); both may write their run
records under .garura/project/issues/. Any other changed file breaks the play's promise to change
no product-model page, profile, plan, issue or other standard. This check lists every path changed
since the run's start commit (tracked changes, staged or not, and untracked files) and fails on any
outside those two places. It also fails when HEAD has moved from the start commit, because a commit
made during the run would hide its changes from this check.

    python3 check_scope.py --kind architecture|surfaces --start-head <sha> --repo .
                           --out <W>/scope-check.json [--folder <folder>]

Exit: 0 ok; 1 a check failed; 2 bad input (for example git cannot read the start commit).
"""

import argparse
import os
import subprocess
import sys

import design_common as c

SCRIPT = "check_scope.py"


def git(repo, *args):
    proc = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise c.BadInput(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def check(args):
    repo = os.path.abspath(args.repo)
    folder = args.folder or c.KINDS[args.kind]["folder"]
    if os.path.isabs(folder):
        folder = os.path.relpath(folder, repo)
    allowed = [folder.replace(os.sep, "/").rstrip("/") + "/", c.ISSUES_DIR]
    start = git(repo, "rev-parse", "--verify", f"{args.start_head}^{{commit}}").strip()
    head = git(repo, "rev-parse", "HEAD").strip()
    problems = []
    if head != start:
        problems.append(f"HEAD is {head[:12]}, not the start commit {start[:12]}; the run must not commit "
                        "before this check.")
    changed = set(git(repo, "diff", "--name-only", start).splitlines())
    changed |= set(git(repo, "ls-files", "--others", "--exclude-standard").splitlines())
    changed = sorted(p for p in changed if p)
    outside = [p for p in changed if not any(p.startswith(a) for a in allowed)]
    for path in outside:
        problems.append(f"{path} changed, and it is outside {allowed[0]} and {c.ISSUES_DIR}.")
    return {"kind": args.kind, "start_head": start, "head": head, "allowed": allowed,
            "changed": changed, "outside": outside, "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check that the run changed only its folder and its records.")
    c.add_kind_arg(ap)
    ap.add_argument("--start-head", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--folder", default=None, help="the position's folder (default by --kind)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
