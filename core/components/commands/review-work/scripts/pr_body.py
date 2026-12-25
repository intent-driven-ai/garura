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
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import reviewer_inputs  # noqa: E402
import where  # noqa: E402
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


def ending(issue, home=".", place=None):
    """The last line closes the issue, unless its work in another repository has not landed: then it only names it."""
    others = place and place.apart and [n for n in where.waits(place.home, place.issue_dir) if n != place.repository]
    closing = (issue_name.line if others else issue_name.closing)(issue, home, place)
    return ["", closing, ""] if closing else [""]


def of_review(self_review):
    if not self_review or not self_review.strip():
        return []
    return ["", "## Self-review", "", "This checklist informs the reviewers' readers; the verdict "
            "comes from the review comment.", "", self_review.strip()]


def claimed(product, broken):
    """The id of the criterion the defect broke, as the plan of a feature names one: fn-reset/criterion-2. [] when the pages hold no such line."""
    flat = lambda t: " ".join(re.findall(r"\w+", re.sub(r"\[\d+\]|\(proven by.*?\)", " ", str(t or "")).lower()))  # noqa: E731
    pages, _ = reviewer_inputs.feature_pages(product, [str(broken.get("id") or "")]) if broken.get("id") else ([], [])
    said = flat(broken.get("criterion"))
    if not pages or not said:
        return []
    lines, count, under = read(pages[0]).splitlines(), {"criterion": 0, "never": 0}, False
    for line in lines:
        if re.match(r"^- ", line):
            under = bool(re.match(r"^- \**Acceptance criteria", line))
        elif under and re.match(r"^\s+[-*] ", line):
            kind = "never" if re.match(r"^\s+[-*] \**Must never", line) else "criterion"
            count[kind] += 1
            here = flat(line)
            if said in here or here and here in said:
                return ["%s/%s-%d" % (broken["id"], kind, count[kind])]
    return []


def of_a_fix(home, repo, base, issue, issue_dir, self_review=None, place=None):
    """The title and the body for a fix, which has no plan (#1155): its commits say what now works and why it was wrong, and the
    analysis of /fix-work, where it is on this machine, names the line of the product model that the defect broke."""
    done = subprocess.run(["git", "-C", repo, "log", "--reverse", "--no-merges", "--format=%s%x1f%b%x1e", "%s..HEAD" % base], capture_output=True, text=True)
    made = [rec.strip("\n").split("\x1f", 1) for rec in done.stdout.split("\x1e") if rec.strip("\n")]
    fixes = [(re.sub(r"\s*\((?:F\d+(?:,\s*F\d+)*(?:,\s*%s)?|%s)\)$" % (issue_id.ANY, issue_id.ANY), "", s), b) for s, b in made if re.match(r"fix(?:\([^)]*\))?!?: \S", s)]
    if not fixes:
        raise Refused("the branch holds no commit of a fix")
    says = [re.sub(r"^fix(?:\([^)]*\))?!?:\s*", "", s) for s, _ in fixes]
    says = [s[:1].upper() + s[1:] for s in says]
    lines = ["## What this fixes", ""]
    for said, body in zip(says, (b for _, b in fixes)):
        why = " ".join(l for l in body.splitlines() if l.strip() and not re.match(r"\s*(?:Issue|Closes)\b", l))
        lines += [("- %s. " % said.rstrip(".") + why).rstrip()]
    broken = {}
    for name in ("defect-analysis.json", "analysis.json"):
        try:
            with open(os.path.join(home, where.mine(os.path.join(places.path("context", home, issue_dir=issue_dir), "fix-work", name), home)), encoding="utf-8") as fh:
                broken = json.load(fh).get("feature") or {}
            break
        except (OSError, ValueError, AttributeError):
            continue
    claims = claimed(os.path.join(home, places.path("product", home, issue_dir=issue_dir)), broken)
    if broken.get("id") and broken.get("criterion"):
        lines += ["", "## What the product promises", "", "- `%s`: %s" % (broken["id"], broken["criterion"])]
    lines += of_review(self_review) + ending(issue, home, place)
    return {"title": says[0] + issue_name.tail(issue, home, place), "body_text": "\n".join(lines), "tasks": [], "criteria": claims, "criteria_by_task": {},
            "fix": True, "features": [broken["id"]] if broken.get("id") else []}


def build(plan, todo, issue, only=None, self_review=None, home=".", place=None):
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
    lines += of_review(self_review) + ending(issue, home, place)
    return {"title": tm.group(1) + issue_name.tail(issue, home, place), "body_text": "\n".join(lines),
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
    ap.add_argument("--merge-base", help="where the branch began; needed for a fix, which has no plan")
    where.arguments(ap)
    ns = ap.parse_args(argv)
    try:
        where.folders(ns)
        folder = ns.issue_dir or places.issue_dir(ns.issue, ns.home)
        plan_file, todo_file = ns.plan or os.path.join(ns.home, tasklist.plan_of(ns.home, issue_dir=folder)), ns.todo or os.path.join(ns.home, tasklist.todo_of(ns.home, issue_dir=folder))
        fix = ns.merge_base and not os.path.exists(plan_file) and not os.path.exists(todo_file)
        plan, todo = (None, None) if fix else tasklist.of_place(ns.place) if ns.place.apart and not (ns.plan or ns.todo) else (read(plan_file), read(todo_file))
        fix = fix or ns.merge_base and ns.place.apart and todo is None
        review = read(ns.self_review) if ns.self_review else None
    except (OSError, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    try:
        result = of_a_fix(ns.home, ns.repo, ns.merge_base, ns.issue, folder, review, ns.place) if fix else \
            build(plan, todo, ns.issue, ns.only, review, ns.home, ns.place)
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
