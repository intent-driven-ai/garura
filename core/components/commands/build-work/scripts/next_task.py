#!/usr/bin/env python3
"""Read the task plan and the task list that shape-work wrote, pick the next open task, show it,
and tick it. The two files are read through the shared reader, _shared/tasks.py.

Usage:
    python3 next_task.py list --todo <specs>/todo.md [--plan <specs>/plan.md]
    python3 next_task.py next --todo <specs>/todo.md [--plan <specs>/plan.md]
    python3 next_task.py show --plan <specs>/plan.md --task 3
    python3 next_task.py tick --todo <specs>/todo.md --task 3

<specs>/plan.md holds one block per task, "## Task 3: Book a visit", with its Delivers, Covers,
Files likely touched, Check, Depends on ("1, 2" or "none"), Size and Risk, and one block per
checkpoint, "## Checkpoint: <name>". <specs>/todo.md is the checklist only, in the same order:
    - [x] Task 2: Store the clinic's opening hours
    - [ ] Task 3: Book a visit
    - [ ] Checkpoint: after tasks 2-3
A task's dependencies come from its plan block. A checkpoint depends on every task listed above
it; the k-th checkpoint's id is checkpoint-<k>. A checklist line with no task number
("- [ ] owed: ...") is a note: list names it under notes_not_built, and nothing builds it.

list  every item with its id, title, kind (task or checkpoint), done, depends_on, and the open
      ones in dependency order; "mismatches" names each place the two files disagree.
next  the first open item, in dependency order, whose dependencies are all done; when every
      item is done, "next" is null and "all_done" is true. "risk_words" lists the words of the
      task and its plan block that mark work git revert may not undo (sign-in, permissions,
      secrets, migrations, deletions, payments, deploys): the command asks before it (S9). The default command (/build-work)
      does this one task and stops (S1); /build-work auto walks the whole order (S2), and a
      rerun after a stop starts again here, at the next open task (S8). When the two files
      disagree, next refuses and names each mismatch: shape-work fixes the plan first.
      "setup" is true for a task whose Covers is `setup` (it installs tools and covers no
      criterion): it is built with no red test step and is done when its own Check lines
      pass, listed in "setup_checks", and the floor guard is clean; the command does not ask
      about it for covering no criterion.
show  the plan block of one task, word for word, for the agents.
tick  marks one open item done in <specs>/todo.md and changes nothing else in the file (S5).

Each answer is one line of JSON. Exit 0 ok, 1 a problem with the list (an unknown task, a task
already ticked, a dependency on a task that does not exist, a cycle, the files disagree), 2 a
file cannot be read.

The risk words are depth.py's, the ones that also raise the depth of a task.

Python 3 with PyYAML.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import tasks as tasklist  # noqa: E402

Problem = tasklist.Problem


def read(path):
    try:
        return tasklist.read(path)
    except OSError as exc:
        raise OSError("cannot read %s: %s" % (path, exc))


def load(args):
    todo = tasklist.parse_todo(read(args["todo"]))
    plan = tasklist.parse_plan(read(args["plan"])) if args.get("plan") else None
    return tasklist.join(plan, todo)


def public(item):
    return {k: item[k] for k in ("id", "kind", "title", "done", "depends_on", "line")}


def cmd_list(args):
    joined = load(args)
    order = tasklist.dependency_order(joined["items"])
    return {"ok": True, "items": [public(i) for i in joined["items"]],
            "open_in_order": [i["id"] for i in order if not i["done"]],
            "notes_not_built": joined["notes"], "mismatches": joined["mismatches"]}


def cmd_next(args):
    joined = load(args)
    if joined["mismatches"]:
        raise Problem("%s and %s disagree: %s" % (args.get("plan") or tasklist.PLAN, args["todo"], "; ".join(joined["mismatches"])))
    items = joined["items"]
    found, mine = tasklist.next_open(items, args.get("repository")), args.get("repository")
    if found["all_done"]:
        return {"ok": True, "next": None, "all_done": True}
    if found["next"] is None:
        others = {i["id"]: i["repository"] for i in items if not tasklist.is_of(i, mine)}
        return {"ok": True, "next": None, "all_done": False, "blocked": found["blocked"],
                "waits_on": found["waits_on"], **({"waits_on_repository": {i: others[i] for i in found["waits_on"] if i in others}} if mine else {})}
    it = found["next"]
    section = (it["block"] or {}).get("section", "")
    risk = depths.ask_words(it["title"] + "\n" + section)
    block = it["block"] or {}
    setup = bool(block.get("setup"))
    checks = [re.sub(r"^\s*[-*]\s+\[[ xX]\]\s*", "", i).strip()
              for i in (block.get("fields", {}).get("check") or {}).get("items", [])]
    return {"ok": True, "next": public(it), "all_done": False, "risk_words": risk,
            "setup": setup, "setup_checks": checks if setup else [],
            "open_left": len([i for i in tasklist.open_items(items) if tasklist.is_of(i, mine)])}


def cmd_show(args):
    plan = tasklist.parse_plan(read(args["plan"]))
    block = next((b for b in plan["blocks"] if b["id"] == args["task"]), None)
    if block is None:
        raise Problem("%s has no block '## Task %s'" % (args["plan"], args["task"]))
    return {"ok": True, "task": args["task"], "section": block["section"]}


def cmd_tick(args):
    read(args["todo"])
    line = tasklist.tick(args["todo"], args["task"])
    return {"ok": True, "ticked": args["task"], "line": line}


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
