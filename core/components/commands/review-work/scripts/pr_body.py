#!/usr/bin/env python3
"""Build the pull request's title and body from the task list (S2).

Usage:
    python3 pr_body.py --plan tasks/plan.md --todo tasks/todo.md --issue 42 \
        [--only 1,2] [--self-review <file>] --out <body.md>

It reads, and never guesses:
  - the title from the plan's first heading, "# Plan: <what the work delivers>";
  - "Issue: #<n>" from the plan, which must be the issue given (a plan for another issue stops);
  - what the work delivers from the plan's "## Overview" paragraph;
  - the tasks from tasks/todo.md, each checklist line that names a task or a checkpoint;
  - the criteria covered from each task's "Covers:" line, in tasks/todo.md or tasks/plan.md
    (ids like fn-book-visit/criterion-2 or fn-book-visit/never-1; "setup" is not a criterion).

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
sys.path.insert(0, HERE)
from precheck import parse_todo  # noqa: E402

TITLE = re.compile(r"^#\s+Plan:\s*(.+?)\s*$", re.M)
ISSUE = re.compile(r"^\s*Issue:\s*#?(\d+)\s*$", re.M)
TASK_HEADING = re.compile(r"^#{2,3}\s+Task\s+(\d+[a-z]?)\b", re.I)
COVERS = re.compile(r"^\s*(?:[-*]\s+)?\*\*Covers:?\*\*\s*:?\s*(.*)$|^\s*(?:[-*]\s+)?Covers:\s*(.*)$", re.I)
CRITERION = re.compile(r"[A-Za-z0-9][\w.-]*/(?:criterion|never)-\d+|fn-[\w-]+\s+(?:AC|MN)\d+")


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


def covers_by_task(*texts):
    """{task id: [criterion ids]} from every '## Task <n>' section's Covers line."""
    out = {}
    for text in texts:
        current = None
        for line in text.splitlines():
            hm = TASK_HEADING.match(line)
            if hm:
                current = hm.group(1)
                continue
            if re.match(r"^#{1,2}\s", line):
                current = None
                continue
            cm = COVERS.match(line)
            if current and cm:
                found = CRITERION.findall(cm.group(1) or cm.group(2) or "")
                ids = out.setdefault(current, [])
                ids.extend(i for i in found if i not in ids)
    return out


def build(plan, todo, issue, only=None, self_review=None):
    tm = TITLE.search(plan)
    if not tm:
        raise Refused("tasks/plan.md has no '# Plan: <what it delivers>' title")
    im = ISSUE.search(plan)
    if im and int(im.group(1)) != int(issue):
        raise Refused("tasks/plan.md is the plan of #%s, not of #%s" % (im.group(1), issue))
    items = parse_todo(todo)
    if not items:
        raise Refused("tasks/todo.md lists no task")
    wanted = [w.strip() for w in only.split(",") if w.strip()] if only else None
    reviewed = [i for i in items if wanted is None or i["id"] in wanted]
    by_task = covers_by_task(todo, plan)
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
        lines.append("- [%s] %s%s" % (mark, it["title"], note))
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
    lines += ["", "Closes #%s" % issue, ""]
    return {"title": "%s (#%s)" % (tm.group(1), issue), "body_text": "\n".join(lines),
            "tasks": [i["id"] for i in reviewed], "criteria": criteria,
            "criteria_by_task": {t: by_task.get(t, []) for t in (i["id"] for i in reviewed)}}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description="The pull request's title and body from tasks/ (S2).")
    ap.add_argument("--plan", default="tasks/plan.md")
    ap.add_argument("--todo", default="tasks/todo.md")
    ap.add_argument("--issue", required=True)
    ap.add_argument("--only")
    ap.add_argument("--self-review")
    ap.add_argument("--out", required=True)
    ns = ap.parse_args(argv)
    try:
        plan, todo = read(ns.plan), read(ns.todo)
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
