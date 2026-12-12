#!/usr/bin/env python3
"""Read the task list that shape-work wrote, pick the next open task, show it, and tick it.

Usage:
    python3 next_task.py list --todo tasks/todo.md [--plan tasks/plan.md]
    python3 next_task.py next --todo tasks/todo.md [--plan tasks/plan.md]
    python3 next_task.py show --plan tasks/plan.md --task 3
    python3 next_task.py tick --todo tasks/todo.md --task 3

tasks/todo.md holds the tasks as a checklist, one line each:
    - [ ] 3 Book a visit                       (or "Task 3: Book a visit", or "3. Book a visit")
    - [x] 2 Store the clinic's opening hours (depends on 1)    ("Depends on: 1" also works)
    - [ ] Checkpoint 1: tests, build and the main flow
tasks/plan.md holds one section per task, "## Task 3: Book a visit", with a line
"**Depends on:** 1, 2" (or "none"). A task's dependencies are the ones its todo line names plus
the ones its plan section names. A checkpoint depends on every task listed above it. A checklist line with no task number
("- [ ] owed: ...") is a note: list names it under notes_not_built, and nothing builds it.

list  every item with its id, title, kind (task or checkpoint), done, depends_on, and the open
      ones in dependency order.
next  the first open item, in dependency order, whose dependencies are all done; when every
      item is done, "next" is null and "all_done" is true. "risk_words" lists the words of the
      task and its plan section that mark work git revert may not undo (sign-in, permissions,
      secrets, migrations, deletions, payments, deploys): the command asks before it (S9). The default command (/build-work)
      does this one task and stops (S1); /build-work auto walks the whole order (S2), and a
      rerun after a stop starts again here, at the next open task (S8).
show  the plan section of one task, word for word, for the agents.
tick  marks one open item done in tasks/todo.md and changes nothing else in the file (S5).

Each answer is one line of JSON. Exit 0 ok, 1 a problem with the list (an unknown task, a task
already ticked, a dependency on a task that does not exist, a cycle), 2 a file cannot be read.

Python 3, standard library only.
"""

import json
import re
import sys

ITEM = re.compile(r"^(\s*[-*]\s+\[)([ xX])(\]\s+)(.*)$")
TASK_ID = re.compile(r"^(?:\*\*)?(?:Task\s+)?(\d+[a-z]?)(?:\*\*)?\s*[.:)\-—–]?\s+(.*)$", re.I)
CHECKPOINT = re.compile(r"^(?:\*\*)?Checkpoint\s*(\d+)?\b\s*[.:)\-—–]?\s*(.*)$", re.I)
INLINE_DEPS = re.compile(r"\(?\s*depends on\s*:?\s*((?:\d+[a-z]?|none|and|,|\s)+?)\s*\)?\s*$", re.I)
PLAN_HEADING = re.compile(r"^##\s+Task\s+(\d+[a-z]?)\s*[:.\-—–]?\s*(.*)$", re.I)
RISK = re.compile(
    r"\b(auth\w*|log ?in|sign[- ]?in|permissions?|roles?|passwords?|secrets?|tokens?|credentials?|"
    r"api keys?|migrat\w*|schema change|drop|delet\w*|purge|erase|payments?|billing|charg\w*|refund\w*|"
    r"deploy\w*|releas\w*|production|irreversible|encrypt\w*)\b", re.I)
PLAN_DEPS = re.compile(r"^\s*(?:[-*]\s+)?\*\*Depends on:?\*\*\s*:?\s*(.*)$", re.I)


class Problem(Exception):
    pass


def ids_in(text):
    """The task ids a 'depends on' phrase names: '1, 2 and 3a' -> ['1', '2', '3a']; 'none' -> []."""
    if re.match(r"^\s*(none|nothing|-|—)?\s*\.?\s*$", text, re.I):
        return []
    return re.findall(r"(?<![A-Za-z0-9])(\d+[a-z]?)(?![A-Za-z0-9])", text)


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise OSError("cannot read %s: %s" % (path, exc))


def parse_todo(text, notes=None):
    items, checkpoints = [], 0
    notes = [] if notes is None else notes
    for n, line in enumerate(text.splitlines(), 1):
        m = ITEM.match(line)
        if not m:
            continue
        body = m.group(4).strip()
        done = m.group(2) in "xX"
        cp = CHECKPOINT.match(body)
        if cp:
            checkpoints += 1
            items.append({"id": "checkpoint-%s" % (cp.group(1) or checkpoints), "kind": "checkpoint",
                          "title": body, "done": done, "depends_on": [], "line": n})
            continue
        tm = TASK_ID.match(body)
        if not tm:  # a line with no task number is a note, never built ("owed: ...")
            notes.append({"line": n, "text": body})
            continue
        title, deps = tm.group(2).strip(), []
        dm = INLINE_DEPS.search(title)
        if dm:
            deps = ids_in(dm.group(1))
            title = title[:dm.start()].rstrip(" (—–-;,")
        items.append({"id": tm.group(1), "kind": "task", "title": title, "done": done,
                      "depends_on": deps, "line": n})
    return items


def parse_plan(text):
    """{task id: {"depends_on": [...], "section": text}} from the plan's '## Task <n>' sections."""
    out, current, lines = {}, None, []

    def close():
        if current is not None:
            section = "\n".join(lines).rstrip() + "\n"
            deps = []
            for ln in lines:
                dm = PLAN_DEPS.match(ln)
                if dm:
                    deps = ids_in(dm.group(1))
            out[current] = {"depends_on": deps, "section": section}

    for line in text.splitlines():
        hm = PLAN_HEADING.match(line)
        if hm or (current is not None and re.match(r"^#{1,2}\s", line)):
            close()
            current, lines = (hm.group(1), [line]) if hm else (None, [])
            continue
        if current is not None:
            lines.append(line)
    close()
    return out


def load(todo_path, plan_path=None, notes=None):
    items = parse_todo(read(todo_path), notes)
    plan = parse_plan(read(plan_path)) if plan_path else {}
    known = {i["id"] for i in items}
    seen_tasks = []
    for it in items:
        if it["kind"] == "checkpoint":
            it["depends_on"] = list(seen_tasks)
            continue
        extra = plan.get(it["id"], {}).get("depends_on", [])
        it["depends_on"] = sorted(set(it["depends_on"]) | set(extra), key=order_key)
        for d in it["depends_on"]:
            if d not in known:
                raise Problem("task %s depends on task %s, which tasks/todo.md does not list" % (it["id"], d))
            if d == it["id"]:
                raise Problem("task %s depends on itself" % it["id"])
        seen_tasks.append(it["id"])
    return items


def order_key(task_id):
    m = re.match(r"(\d+)(.*)", task_id)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 9, task_id)


def dependency_order(items):
    """Every item in dependency order; among items that are free at the same time, list order."""
    by_id = {i["id"]: i for i in items}
    placed, order = set(), []
    while len(order) < len(items):
        free = [i for i in items if i["id"] not in placed and all(d in placed for d in i["depends_on"])]
        if not free:
            stuck = [i["id"] for i in items if i["id"] not in placed]
            raise Problem("the dependencies of tasks %s form a cycle" % ", ".join(stuck))
        pick = min(free, key=lambda i: i["line"])
        placed.add(pick["id"])
        order.append(by_id[pick["id"]])
    return order


def cmd_list(args):
    notes = []
    items = load(args["todo"], args.get("plan"), notes)
    order = dependency_order(items)
    return {"ok": True, "items": items, "open_in_order": [i["id"] for i in order if not i["done"]],
            "notes_not_built": notes}


def cmd_next(args):
    items = load(args["todo"], args.get("plan"))
    plan = parse_plan(read(args["plan"])) if args.get("plan") else {}
    done = {i["id"] for i in items if i["done"]}
    for it in dependency_order(items):
        if it["done"]:
            continue
        waiting = [d for d in it["depends_on"] if d not in done]
        if waiting:
            return {"ok": True, "next": None, "all_done": False, "blocked": it["id"], "waits_on": waiting}
        section = plan.get(it["id"], {}).get("section", "")
        risk = sorted({w.lower() for w in RISK.findall(it["title"] + "\n" + section)})
        return {"ok": True, "next": it, "all_done": False, "risk_words": risk,
                "open_left": sum(1 for i in items if not i["done"])}
    return {"ok": True, "next": None, "all_done": True}


def cmd_show(args):
    plan = parse_plan(read(args["plan"]))
    if args["task"] not in plan:
        raise Problem("tasks/plan.md has no section '## Task %s'" % args["task"])
    return {"ok": True, "task": args["task"], "section": plan[args["task"]]["section"]}


def cmd_tick(args):
    text = read(args["todo"])
    items = parse_todo(text)
    match = [i for i in items if i["id"] == args["task"]]
    if not match:
        raise Problem("tasks/todo.md lists no task %s" % args["task"])
    it = match[0]
    if it["done"]:
        raise Problem("task %s is already ticked" % args["task"])
    lines = text.split("\n")
    m = ITEM.match(lines[it["line"] - 1])
    lines[it["line"] - 1] = m.group(1) + "x" + m.group(3) + m.group(4)
    with open(args["todo"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return {"ok": True, "ticked": it["id"], "line": it["line"]}


COMMANDS = {"list": (cmd_list, ["todo"]), "next": (cmd_next, ["todo"]),
            "show": (cmd_show, ["plan", "task"]), "tick": (cmd_tick, ["todo", "task"])}


def parse_args(argv):
    if not argv or argv[0] not in COMMANDS:
        raise Problem("usage: next_task.py list|next|show|tick --todo <file> [--plan <file>] [--task <id>]")
    args, rest = {"cmd": argv[0]}, argv[1:]
    while rest:
        if not rest[0].startswith("--") or len(rest) < 2:
            raise Problem("cannot read the argument %r" % rest[0])
        args[rest[0][2:]] = rest[1]
        rest = rest[2:]
    for need in COMMANDS[args["cmd"]][1]:
        if need not in args:
            raise Problem("%s needs --%s" % (args["cmd"], need))
    return args


def main(argv):
    try:
        args = parse_args(argv)
        result = COMMANDS[args["cmd"]][0](args)
    except Problem as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 1
    except OSError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
