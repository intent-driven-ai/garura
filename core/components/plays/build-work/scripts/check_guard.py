#!/usr/bin/env python3
"""
check_guard.py — check that the run changed no work item, plan file, status or model page, and
made no commit.

/build-work writes code, tests and the usage guide only; the end sequence commits, raises and
merges. This script is ok only when all three hold:
  - no path under .garura/product/ or .garura/project/plans/ changed since the run's start head,
    except a usage guide added or changed under .garura/project/plans/*/guides/ (it lists every
    changed path it saw there; renames are seen as a removal and an addition);
  - every tracker item in tracker-snapshot.json still has the same title, state and body sha256,
    read again from the work tracker (config `trackers.work`) through platform_adapter.py;
  - git HEAD equals the head the run started at: no commit was made.

    python3 check_guard.py --snapshot <W>/tracker-snapshot.json --config .garura/core/config.yaml
                           --start-head <sha> --out <W>/guard-report.json [--repo .]
                           [--issues-json <file>]

--issues-json reads the issues from a file ({"issues": [{number, title, state, body}]}) instead of
the tracker, for tests and dry runs.
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import fnmatch
import sys

import build_work_common as c

SCRIPT = "check_guard.py"
WATCHED = (".garura/product", ".garura/project/plans")
ALLOWED = ".garura/project/plans/*/guides/*"


def changed_paths(repo, start_head):
    """{repo path: A|M|D} under the watched folders since start_head, untracked files included."""
    diff = c.git(repo, "diff", "--name-status", "--no-renames", start_head, "--", *WATCHED)
    others = c.git(repo, "ls-files", "--others", "--exclude-standard", "--", *WATCHED)
    if diff is None or others is None:
        raise c.BadInput(f"git cannot compare {repo} with {start_head}")
    out = {}
    for line in diff.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            code = parts[0].strip()[:1]
            out[parts[-1].strip()] = code if code in ("A", "D") else "M"
    for line in others.splitlines():
        if line.strip():
            out[line.strip()] = "A"
    return out


def check(args):
    snap = c.read_json(args.snapshot, "tracker snapshot")
    problems = []
    head = c.head_of(args.repo)
    if head is None:
        raise c.BadInput(f"git HEAD cannot be read in {args.repo}")
    changed = changed_paths(args.repo, args.start_head)
    for path, status in sorted(changed.items()):
        if status in ("A", "M") and fnmatch.fnmatch(path, ALLOWED):
            continue
        done = {"A": "added", "M": "changed", "D": "removed"}[status]
        problems.append(f"The run {done} {path}; only a usage guide under "
                        f".garura/project/plans/<id>/guides/ may change.")
    tracker = c.Tracker(args.config, args.issues_json)
    for it in snap.get("items") or []:
        nid = str(it.get("id"))
        try:
            now = tracker.get(nid)
        except c.BadInput as exc:
            problems.append(f"#{nid} could not be read again: {exc}")
            continue
        if now["title"] != it.get("title"):
            problems.append(f"The title of #{nid} changed during the run.")
        if now["state"] != it.get("state"):
            problems.append(f"The state of #{nid} changed during the run "
                            f"({it.get('state')} to {now['state']}).")
        if c.sha256_text(now["body"]) != it.get("body_sha256"):
            problems.append(f"The text of #{nid} changed during the run.")
    if head != args.start_head:
        problems.append(f"HEAD moved from {args.start_head[:12]} to {head[:12]}: the run made a commit.")
    return {"start_head": args.start_head, "head": head,
            "changed": [{"path": p, "status": s} for p, s in sorted(changed.items())],
            "items_checked": len(snap.get("items") or []), "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the run changed no work item and made no commit.")
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--start-head", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--issues-json", default=None)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
