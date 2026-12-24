#!/usr/bin/env python3
"""Build the pull request's title and body from the task list (S2).

Usage:
    python3 pr_body.py [--plan <specs>/plan.md --todo <specs>/todo.md] --issue 42 \
        [--only 1,2] [--self-review <file>] --out <body.md>

It reads, and never guesses:
  - the title from the plan's first heading, "# Plan: <what the work delivers>";
  - "Issue: #<n>" from the plan, which must be the issue given (a plan for another issue stops);
  - what the work delivers from the plan's "## Overview" paragraph;
  - the tasks from the issue's <specs>/todo.md (the issue's own when --plan and --todo are left out), each line that names a task or a checkpoint;
  - the criteria covered from each task block's "Covers:" line in <specs>/plan.md (ids like
    fn-book-visit/criterion-2 or fn-book-visit/never-1; "setup" is not a criterion).
Both files are read by the shared reader, _shared/tasks.py.

The body has, in this order: What this delivers, Tasks, Criteria covered, the self-review when
one is given (it informs; it is not the verdict), and the line "Closes #<n>".

The answer is one line of JSON:
    {"ok": true, "title": "Book a visit (#42)", "body": "<path>", "tasks": [...],
     "criteria": ["fn-book-visit/criterion-1", ...], "criteria_by_task": {"1": [...]}}
Exit 0 written, 1 the plan cannot give a body (no title, another issue, no task), 2 a file
cannot be read.

Python 3, standard library only.
"""

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import tasks as tasklist  # noqa: E402

TITLE = re.compile(r"^#\s+Plan:\s*(.+?)\s*$", re.M)


class Refused(Exception):
    pass


def section(text, name):
    """The text under "## <name>" up to the next heading of level 1 or 2."""
    m = re.search(r"^##\s+%s\s*$" % re.escape(name), text, re.M | re.I)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"^#{1,2}\s", rest, re.M)
    return (rest[:nxt.start()] if nxt else rest).strip()


def covers_by_task(plan):
    """{task id: [criterion ids]} from every task block's Covers line in the plan."""
    return {b["id"]: b["covers"] for b in tasklist.parse_plan(plan)["blocks"] if b["kind"] == "task"}


def build(plan, todo, issue, only=None, self_review=None):
    tm = TITLE.search(plan)
    if not tm:
        raise Refused("the plan (plan.md) has no '# Plan: <what it delivers>' title")
    im = re.search(r"(?m)^\s*Issue:\s*#?(\d+|%s)\s*$" % issue_id.of().core, plan)
    if im and im.group(1) != str(issue).lstrip("#"):
        raise Refused("the plan (plan.md) is the plan of %s, not of %s" % (issue_id.shown(im.group(1)), issue_id.shown(issue)))
    items = tasklist.parse_todo(todo)["items"]
    if not items:
        raise Refused("the task list (todo.md) lists no task")
    wanted = [w.strip() for w in only.split(",") if w.strip()] if only else None
    reviewed = [i for i in items if wanted is None or i["id"] in wanted]
    by_task = covers_by_task(plan)
    criteria = []
    for it in reviewed:
        for c in by_task.get(it["id"], []):
            if c not in criteria:
                criteria.append(c)

    overview = section(plan, "Overview") or tm.group(1)
    lines = ["## What this delivers", "", overview, "", "## Tasks", ""]
    for it in items:
        mark = "x" if it["done"] else " "
        note = "" if it in reviewed else "  (not in this review)"
        lines.append("- [%s] %s%s" % (mark, tasklist.label(it), note))
    lines += ["", "## Criteria covered", ""]
    if criteria:
        for c in criteria:
            tasks = [t for t, ids in by_task.items() if c in ids and any(r["id"] == t for r in reviewed)]
            lines.append("- `%s` (task %s)" % (c, ", ".join(tasks)))
    else:
        lines.append("No task in this review names a criterion it covers.")
    if self_review and self_review.strip():
        lines += ["", "## Self-review", "", "This checklist informs the reviewers' readers; the verdict "
                  "comes from the review comment.", "", self_review.strip()]
    closing = issue_name.closing(issue)
    lines += ["", closing, ""] if closing else [""]
    return {"title": tm.group(1) + issue_name.tail(issue), "body_text": "\n".join(lines),
            "tasks": [i["id"] for i in reviewed], "criteria": criteria,
            "criteria_by_task": {t: by_task.get(t, []) for t in (i["id"] for i in reviewed)}}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description="The pull request's title and body from the plan and the task list (S2).")
    ap.add_argument("--plan")
    ap.add_argument("--todo")
    ap.add_argument("--issue", type=issue_id.typed_text, required=True)
    ap.add_argument("--only")
    ap.add_argument("--self-review")
    ap.add_argument("--out", required=True)
    ns = ap.parse_args(argv)
    try:
        plan = read(ns.plan or tasklist.plan_of(issue=ns.issue))
        todo = read(ns.todo or tasklist.todo_of(issue=ns.issue))
        review = read(ns.self_review) if ns.self_review else None
    except OSError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    try:
        result = build(plan, todo, ns.issue, ns.only, review)
    except Refused as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    with open(ns.out, "w", encoding="utf-8") as fh:
        fh.write(result.pop("body_text"))
    result.update({"ok": True, "body": ns.out})
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
