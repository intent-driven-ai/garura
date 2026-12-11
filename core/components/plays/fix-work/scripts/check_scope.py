#!/usr/bin/env python3
"""
check_scope.py — check that the fix changed only what the understanding names, and nothing the
fix's own steps may not touch.

The builder changes only the files the understanding names, or writes why in its report; the
fix's steps change no work item, plan file, status or model page, and commit nothing (the end
sequence commits after this check). This script is ok only when all of these hold:
  - every file changed since the start head (git diff against it, and untracked files), leaving
    out the issue folders under .garura/project/issues/ and the harness's test report, is in the
    understanding's files_to_change, or in harness.test_files, or named with a reason in a build
    report (build/report-<n>.json: "reasons" as {path: reason} or [{file, reason}]);
  - nothing under .garura/product/ or .garura/project/plans/ changed;
  - the issue's title, state and body sha256 equal tracker-snapshot.json, read again from the
    work tracker (config `trackers.work`) through platform_adapter.py;
  - HEAD equals the start head.

A new need: when the understanding's outcome is new_need, nothing was fixed; the check writes the
note "new need: nothing fixed" and is ok only when no test or code file changed since the start
head, and the issue, the model and the plan files are as they were and HEAD has not moved.

    python3 check_scope.py --understanding <W>/understanding.json --reports <W>/build/
                           --start-head <sha> --snapshot <W>/tracker-snapshot.json
                           --config .garura/core/config.yaml --harness <W>/harness.json
                           --repo . --out <W>/scope-check.json [--issues-json <file>]

--issues-json reads the issue from a file ({"issues": [{number, title, state, body}]}) instead of
the tracker, for tests and dry runs. --harness and --reports may name files or folders that do
not exist yet (a new need has neither).
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import glob
import os
import sys

import fix_work_common as c

SCRIPT = "check_scope.py"
WATCHED = (".garura/product/", ".garura/project/plans/")


def reasons_of(reports_dir):
    """{repo path: reason} from every build report that gives one."""
    out = {}
    for path in sorted(glob.glob(os.path.join(reports_dir, "report-*.json"))):
        rep = c.read_json(path, "build report")
        given = rep.get("reasons") or {}
        if isinstance(given, dict):
            items = given.items()
        else:
            items = [((x or {}).get("file") or (x or {}).get("path"), (x or {}).get("reason"))
                     for x in given if isinstance(x, dict)]
        for f, why in items:
            if f and str(why or "").strip():
                out[os.path.normpath(f).replace(os.sep, "/")] = str(why).strip()
    return out


def check_tracker(args, problems):
    snap = c.read_json(args.snapshot, "tracker snapshot")
    tracker = c.Tracker(args.config, args.issues_json)
    for it in snap.get("items") or []:
        nid = str(it.get("id"))
        try:
            now = tracker.get(nid)
        except c.BadInput as exc:
            problems.append(f"#{nid} could not be read again: {exc}")
            continue
        if now["title"] != it.get("title"):
            problems.append(f"The title of #{nid} changed during the fix.")
        if now["state"] != it.get("state"):
            problems.append(f"The state of #{nid} changed during the fix "
                            f"({it.get('state')} to {now['state']}).")
        if c.sha256_text(now["body"]) != it.get("body_sha256"):
            problems.append(f"The text of #{nid} changed during the fix.")
    return len(snap.get("items") or [])


def check(args):
    outcome = c.outcome_of(args.understanding)
    u = c.read_json(args.understanding, "understanding")
    head = c.head_of(args.repo)
    if head is None:
        raise c.BadInput(f"git HEAD cannot be read in {args.repo}")
    h = c.read_json(args.harness, "harness") if os.path.isfile(args.harness) else {}
    report_path = ((h.get("report") or {}).get("path") or "").strip()
    changed = c.changed_since(args.repo, args.start_head)
    if report_path:
        changed.pop(os.path.normpath(report_path).replace(os.sep, "/"), None)
    problems = []

    if outcome == "new_need":
        report = c.new_need_report(args.repo, args.start_head)
        problems += report["problems"]
        result = {"outcome": "new_need", "note": c.NEW_NEED_NOTE}
    else:
        allowed = {os.path.normpath(f).replace(os.sep, "/") for f in u.get("files_to_change") or []}
        tests = {os.path.normpath(f).replace(os.sep, "/") for f in h.get("test_files") or []}
        reasons = reasons_of(args.reports) if os.path.isdir(args.reports) else {}
        outside = []
        for path in sorted(changed):
            if path in allowed or path in tests:
                continue
            if path in reasons:
                outside.append({"path": path, "reason": reasons[path]})
                continue
            problems.append(f"{path} changed, but the understanding does not name it and no build "
                            f"report gives a reason.")
        result = {"outcome": "fix", "outside_with_reason": outside}

    for path, status in sorted(changed.items()):
        if any(path.startswith(w) for w in WATCHED):
            done = {"A": "added", "M": "changed", "D": "removed"}[status]
            problems.append(f"The fix {done} {path}; the fix's steps change no model page or "
                            f"plan file.")
    items = check_tracker(args, problems)
    if head != args.start_head:
        problems.append(f"HEAD moved from {args.start_head[:12]} to {head[:12]}: the fix's steps "
                        f"made a commit.")
    result.update({"start_head": args.start_head, "head": head,
                   "changed": [{"path": p, "status": s} for p, s in sorted(changed.items())],
                   "items_checked": items, "problems": problems})
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the fix stayed inside the understanding.")
    ap.add_argument("--understanding", required=True)
    ap.add_argument("--reports", required=True)
    ap.add_argument("--start-head", required=True)
    ap.add_argument("--snapshot", required=True)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--harness", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--out", required=True)
    ap.add_argument("--issues-json", default=None)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
