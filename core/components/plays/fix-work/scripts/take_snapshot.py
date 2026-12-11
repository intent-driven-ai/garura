#!/usr/bin/env python3
"""
take_snapshot.py — keep the defect's issue as it is when the understanding starts, and hand the
test writer its report.

The fix's own steps may never change a work item, so the scope check later reads the issue again
and compares it with this snapshot. This script reads one issue from the work tracker (config
`trackers.work`, through platform_adapter.py) and writes:
  - tracker-snapshot.json — {"issue", "taken_at", "items": [{"id", "title", "state",
    "body_sha256"}]}, the shape /build-work's guard reads;
  - report.md, beside it — the issue's title as a heading and its body, word for word: the report
    the understanding's cause is compared with.
A closed issue stops the run: the script writes nothing and exits 1 with a plain message.

    python3 take_snapshot.py --issue <n> --config .garura/core/config.yaml
                             --out <W>/tracker-snapshot.json [--issues-json <file>]

--issues-json reads the issue from a file ({"issues": [{number, title, state, body}]}) instead of
the tracker, for tests and dry runs.
Exit: 0 written; 1 the issue is closed; 2 bad input or the tracker cannot be read.
"""

import argparse
import json
import os
import sys
import time

import fix_work_common as c

SCRIPT = "take_snapshot.py"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Keep the defect's issue as it is now.")
    ap.add_argument("--issue", required=True)
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--out", required=True)
    ap.add_argument("--issues-json", default=None)
    args = ap.parse_args(argv)
    number = str(args.issue).lstrip("#")
    try:
        issue = c.Tracker(args.config, args.issues_json).get(number)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    if issue["state"] != "open":
        msg = f"Issue #{number} is closed, so there is no open defect to fix."
        print(json.dumps({"script": SCRIPT, "ok": False, "issue": number, "error": msg}))
        sys.stderr.write(msg + "\n")
        return 1
    snap = {"issue": number, "taken_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "items": [{"id": number, "title": issue["title"], "state": issue["state"],
                       "body_sha256": c.sha256_text(issue["body"])}]}
    c.write_json(args.out, snap)
    report = os.path.join(os.path.dirname(os.path.abspath(args.out)), "report.md")
    with open(report, "w", encoding="utf-8") as fh:
        fh.write(f"# {issue['title']}\n\n{issue['body'].rstrip()}\n")
    print(json.dumps({"script": SCRIPT, "ok": True, "issue": number, "out": args.out,
                      "report": report}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
