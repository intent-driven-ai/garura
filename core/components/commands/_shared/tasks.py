#!/usr/bin/env python3
"""The task plan and the task list, read the same way by every command.

shape-work writes two files on the issue's branch, in the issue's <specs> folder, and every other
command reads them through this file, so there is one format and one parser. plan_of() and todo_of()
give their paths, from places.py.

<specs>/plan.md is the plan document. Its first lines after the title are `Source spec: <product>`
and `Issue: #<n>`. It holds one block per task and one per checkpoint, in build order:

    ## Task 3: Book a visit

    **Delivers:** a patient books a free slot (<product>/care/booking/book-visit.md).
    **Covers:** fn-book-visit/criterion-1, fn-book-visit/never-1      (or "setup")
    **Files likely touched:** src/booking.py, tests/test_booking.py
    **Check:**
    - [ ] Tests pass: `pytest -q tests/test_booking.py`
    **Depends on:** 1, 2                                             (or "none")
    **Repository:** web-app                    (only where the code is in several repositories; a checkpoint names its own too)
    **Size:** S
    **Risk:** medium: the slot store is new

    ## Checkpoint: after tasks 1-3
    - [ ] The tests pass and the build is clean

A block ends at the next heading of level 1 or 2. The boxes inside a block say what to check;
they are never ticked.

<specs>/todo.md is the checklist only: one line per task and per checkpoint, in the same order,
ticked `- [x]` when the work is finished:

    - [x] Task 1: Store the clinic's opening hours
    - [ ] Task 2: Book a visit
    - [ ] Checkpoint: after tasks 1-2

Any other checklist line is a note (`- [ ] owed: ...`): it is listed and nothing builds it. A
line that starts like a task or a checkpoint but is not written in this form is named as a
mismatch, so it is never dropped without a word.

Ids: a task's id is its number as text ("3"); the k-th checkpoint's id is "checkpoint-<k>".
The two files are joined by task number, and checkpoints by their place; every place they
disagree is reported as a mismatch.

A command script imports it from the installed `_shared` folder, the way it imports tracker.py:

    HERE = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
    import tasks as tasklist  # noqa: E402

Python 3, standard library only.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issue_id  # noqa: E402
import places  # noqa: E402


PLAN = "plan.md"  # their names, in a message to a person; their paths come from plan_of() and todo_of()
TODO = "todo.md"


def plan_of(root=".", issue=None, issue_dir=None):
    """The path of the issue's plan, relative to the root (the branch's issue when none is given)."""
    return places.path("plan", root, issue, issue_dir)


def todo_of(root=".", issue=None, issue_dir=None):
    """The path of the issue's task list, relative to the root."""
    return places.path("todo", root, issue, issue_dir)


ITEM = re.compile(r"^(\s*[-*]\s+\[)([ xX])(\]\s+)(.*?)\s*$")
TODO_TASK = re.compile(r"^Task\s+(\d+)\s*:\s*(.+)$")
TODO_CHECKPOINT = re.compile(r"^Checkpoint\s*:\s*(.+)$")
LOOKS_LIKE = re.compile(r"^(?:\*\*)?(?:Task|Checkpoint)\b|^\d+[a-z]?[.:)]?\s", re.I)
PLAN_TASK = re.compile(r"^##\s+Task\s+(\d+)\s*:\s*(.*?)\s*$")
PLAN_CHECKPOINT = re.compile(r"^##\s+Checkpoint\s*:\s*(.*?)\s*$")
HEADING = re.compile(r"^#{1,2}\s")
FIELD = re.compile(r"^\s*(?:[-*]\s+)?\*\*([^*:]+):\*\*\s*(.*)$")
BULLET = re.compile(r"^\s*[-*]\s+(.*)$")
COVER_ID = re.compile(r"[A-Za-z0-9][\w.-]*/(?:criterion|never)-\d+")
SOURCE_SPEC = re.compile(r"^Source spec:\s*`?([^`]*?)`?\s*$", re.M)


class Problem(Exception):
    """The task list cannot be used as it is: an unknown task, a cycle, a task ticked twice."""


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def same(a, b):
    return " ".join((a or "").split()).lower() == " ".join((b or "").split()).lower()


def ids_in(text):
    """The task numbers a 'Depends on' value names: '1, 2 and 3' -> ['1', '2', '3']; 'none' -> []."""
    if re.match(r"^\s*(none|nothing|-|—)?\s*\.?\s*$", text or "", re.I):
        return []
    return re.findall(r"(?<![A-Za-z0-9/-])(\d+)(?![A-Za-z0-9])", text)


def order_key(item_id):
    m = re.match(r"(\d+)$", item_id)
    return (int(m.group(1)), "") if m else (10 ** 9, item_id)


# --- todo.md -------------------------------------------------------------------------------------

def parse_todo(text):
    """{"items": [{id, kind, n, title, done, line}], "notes": [{line, text}], "mismatches": [...]}."""
    items, notes, mismatches, checkpoints = [], [], [], 0
    for n, line in enumerate((text or "").splitlines(), 1):
        m = ITEM.match(line)
        if not m:
            continue
        body, done = m.group(4).strip(), m.group(2) in "xX"
        task, cp = TODO_TASK.match(body), TODO_CHECKPOINT.match(body)
        if task:
            items.append({"id": task.group(1), "kind": "task", "n": int(task.group(1)),
                          "title": task.group(2).strip(), "done": done, "line": n})
        elif cp:
            checkpoints += 1
            items.append({"id": "checkpoint-%d" % checkpoints, "kind": "checkpoint", "n": None,
                          "title": cp.group(1).strip(), "done": done, "line": n})
        elif LOOKS_LIKE.match(body):
            mismatches.append("%s:%d is not written '- [ ] Task <n>: <title>' or '- [ ] Checkpoint: <name>': %s"
                              % (TODO, n, body))
        else:
            notes.append({"line": n, "text": body})
    seen = set()
    for it in items:
        if it["id"] in seen:
            mismatches.append("%s lists task %s twice" % (TODO, it["id"]))
        seen.add(it["id"])
    return {"items": items, "notes": notes, "mismatches": mismatches}


# --- plan.md -------------------------------------------------------------------------------------

def _field_list(field):
    if not field:
        return []
    out = [BULLET.match(i).group(1).strip() for i in field["items"]]
    if out:
        return out
    return [field["value"]] if field["value"] else []


def parse_plan(text):
    """{"title", "source_spec", "issue", "blocks": [block]} with blocks in file order. A block is
    {id, kind, n, title, line, section, fields: {name: {value, items, line}}, depends_on,
    covers, setup, files}; field names are lower case."""
    text = text or ""
    title = re.search(r"^#\s+(.*?)\s*$", text, re.M)
    spec = SOURCE_SPEC.search(text)
    blocks, current, field, checkpoints = [], None, None, 0
    for n, line in enumerate(text.splitlines(), 1):
        task, cp = PLAN_TASK.match(line), PLAN_CHECKPOINT.match(line)
        if task or cp or HEADING.match(line):
            current, field = None, None
            if task:
                current = {"id": task.group(1), "kind": "task", "n": int(task.group(1)),
                           "title": task.group(2), "line": n}
            elif cp:
                checkpoints += 1
                current = {"id": "checkpoint-%d" % checkpoints, "kind": "checkpoint", "n": None,
                           "title": cp.group(1), "line": n}
            if current:
                current.update(lines=[line], fields={})
                blocks.append(current)
            continue
        if current is None:
            continue
        current["lines"].append(line)
        fm = FIELD.match(line)
        if fm:
            field = fm.group(1).strip().lower()
            current["fields"][field] = {"value": fm.group(2).strip(), "items": [], "line": n}
        elif field and BULLET.match(line):
            current["fields"][field]["items"].append(line)
    for b in blocks:
        b["section"] = "\n".join(b.pop("lines")).rstrip() + "\n"
        covers = field_text(b, "covers")
        b["depends_on"] = sorted(set(ids_in(field_text(b, "depends on") or "")), key=order_key)
        b["covers"] = list(dict.fromkeys(COVER_ID.findall(covers or "")))
        b["setup"] = bool(re.match(r"^\s*`?setup\b", covers or "", re.I))
        files = _field_list(b["fields"].get("files likely touched"))
        if len(files) == 1:
            files = re.split(r",|\s+and\s+", files[0])
        b["files"] = [f.strip(" `") for f in files if f.strip(" `")]
        b["repository"] = (field_text(b, "repository") or "").strip(" `.") or None
    return {"title": title.group(1) if title else None, "source_spec": spec.group(1).strip() if spec else None,
            "issue": issue_id.of().on_line(text), "blocks": blocks}


def field_text(block, name):
    """A field's value and its bullets as one line of text, or None when the block lacks it."""
    f = block["fields"].get(name)
    if not f:
        return None
    return (f["value"] + " " + " ".join(BULLET.match(i).group(1) for i in f["items"])).strip()


# --- the two joined ----------------------------------------------------------------------------

def join(plan, todo):
    """The todo items, each with its plan block ("block") and its dependencies, plus every place
    the two files disagree. `plan` and `todo` are what parse_plan and parse_todo return; with no
    plan (None), only the todo is read and the plan is not compared."""
    items = [dict(i) for i in todo["items"]]
    mismatches = list(todo["mismatches"])
    blocks = {b["id"]: b for b in (plan or {}).get("blocks", [])}
    if plan is not None:
        plan_ids = [b["id"] for b in plan["blocks"]]
        if len(set(plan_ids)) != len(plan_ids):
            twice = sorted({i for i in plan_ids if plan_ids.count(i) > 1}, key=order_key)
            mismatches.append("%s has two blocks for %s" % (PLAN, ", ".join(twice)))
        for it in items:
            b = blocks.get(it["id"])
            what = "task %s" % it["id"] if it["kind"] == "task" else "checkpoint %s" % it["id"].split("-")[1]
            if b is None:
                mismatches.append("%s is in %s but has no block in %s" % (what.capitalize(), TODO, PLAN))
            elif not same(b["title"], it["title"]):
                mismatches.append("%s is '%s' in %s and '%s' in %s" % (what.capitalize(), it["title"], TODO,
                                                                      b["title"], PLAN))
        listed = {i["id"] for i in items}
        for b in plan["blocks"]:
            if b["id"] not in listed:
                what = "Task %s" % b["id"] if b["kind"] == "task" else "Checkpoint %s" % b["id"].split("-")[1]
                mismatches.append("%s has a block in %s but no line in %s" % (what, PLAN, TODO))
        common = [i for i in plan_ids if i in listed]
        if common != [i["id"] for i in items if i["id"] in blocks]:
            mismatches.append("%s and %s list the tasks and checkpoints in a different order" % (TODO, PLAN))
    above = []
    for it in items:
        b = blocks.get(it["id"])
        it["block"], it["repository"] = b, b["repository"] if b else None
        if it["kind"] == "checkpoint":  # of its own repository, when it names one
            it["depends_on"] = [i for i, r in above if None in (it["repository"], r) or r == it["repository"]]
        else:
            it["depends_on"] = list(b["depends_on"]) if b else []
            above.append((it["id"], it["repository"]))
    return {"items": items, "notes": todo["notes"], "mismatches": mismatches,
            "issue": (plan or {}).get("issue"), "title": (plan or {}).get("title")}


def load(todo_path, plan_path=None):
    """Read and join the two files. A missing todo raises OSError; a missing plan is an error too
    when a path is given."""
    todo = parse_todo(read(todo_path))
    plan = parse_plan(read(plan_path)) if plan_path else None
    return join(plan, todo)


def check_dependencies(items):
    """Raise Problem when a task depends on itself or on a task the list does not hold."""
    known = {i["id"] for i in items}
    for it in items:
        for d in it["depends_on"]:
            if d == it["id"]:
                raise Problem("task %s depends on itself" % it["id"])
            if d not in known:
                raise Problem("task %s depends on task %s, which %s does not list" % (it["id"], d, TODO))


def dependency_order(items):
    """Every item in dependency order; among items free at the same time, the list's order."""
    check_dependencies(items)
    placed, order = set(), []
    while len(order) < len(items):
        free = [i for i in items if i["id"] not in placed and all(d in placed for d in i["depends_on"])]
        if not free:
            stuck = [i["id"] for i in items if i["id"] not in placed]
            raise Problem("the dependencies of tasks %s form a cycle" % ", ".join(stuck))
        pick = min(free, key=lambda i: i["line"])
        placed.add(pick["id"])
        order.append(pick)
    return order


def open_items(items):
    return [i for i in items if not i["done"]]


def done_items(items):
    return [i for i in items if i["done"]]


def is_of(item, repository):
    """Is a task, a checkpoint or its block work in this repository? One that names none is in the only one there is."""
    return repository is None or item.get("repository") in (None, repository)


def next_open(items, repository=None):
    """The first open item, in dependency order, whose dependencies are all done:
    {"next": item|None, "all_done": bool, "blocked": id|None, "waits_on": [ids]}. With `repository`, among its own items; one that
    rests on a task of another repository waits until that is done, and what does not wait goes first."""
    done, blocked = {i["id"] for i in items if i["done"]}, None
    for it in dependency_order(items):
        if it["done"] or not is_of(it, repository):
            continue
        waiting = [d for d in it["depends_on"] if d not in done]
        if not waiting:
            return {"next": it, "all_done": False, "blocked": None, "waits_on": []}
        blocked = blocked or {"next": None, "all_done": False, "blocked": it["id"], "waits_on": waiting}
        if repository is None:
            break
    return blocked or {"next": None, "all_done": True, "blocked": None, "waits_on": []}


def repositories(plan_text):
    """The repositories the tasks of a plan name, in their order."""
    return list(dict.fromkeys(b["repository"] for b in parse_plan(plan_text)["blocks"] if b["repository"]))


def part_of(plan_text, todo_text, repository):
    """(the plan, the task list) with nothing in them but the work of one repository, for a script that only reads them: a review or a
    landing is of one repository. Both as they are where no block names another one."""
    if not plan_text or repository is None or not set(repositories(plan_text)) - {repository}:
        return plan_text, todo_text
    blocks = parse_plan(plan_text)["blocks"]
    lines, gone = plan_text.splitlines(), set()
    for b in blocks:
        if not is_of(b, repository):
            gone.update(range(b["line"], b["line"] + len(b["section"].splitlines())))
    others = {b["id"] for b in blocks if not is_of(b, repository)}
    ticks = {i["line"] for i in parse_todo(todo_text)["items"] if i["id"] in others}
    keep = lambda text, out: "\n".join(l for n, l in enumerate(text.splitlines(), 1) if n not in out) + "\n"  # noqa: E731
    return keep(plan_text, gone), keep(todo_text, ticks) if todo_text is not None else None


def of_place(place):
    """(the plan, the task list) of the issue as this repository's work reads them; (None, None) where nothing is planned in it."""
    def at(path):
        try:
            return read(os.path.join(place.home, path))
        except OSError:
            return None
    plan, todo = part_of(at(plan_of(place.home, issue_dir=place.issue_dir)), at(todo_of(place.home, issue_dir=place.issue_dir)), place.repository)
    return (plan, todo) if todo is None or parse_todo(todo)["items"] or not place.apart else (None, None)


def label(item):
    """How an item is written in todo.md: 'Task 3: Book a visit' or 'Checkpoint: <name>'."""
    if item["kind"] == "task":
        return "Task %s: %s" % (item["id"], item["title"])
    return "Checkpoint: %s" % item["title"]


def tick_text(text, item_id):
    """(new text, line number): the item's line ticked and nothing else changed."""
    items = parse_todo(text)["items"]
    match = [i for i in items if i["id"] == item_id]
    if not match:
        raise Problem("%s lists no item %s" % (TODO, item_id))
    it = match[0]
    if it["done"]:
        raise Problem("%s %s is already ticked" % (it["kind"], item_id))
    lines = text.split("\n")
    m = ITEM.match(lines[it["line"] - 1])
    lines[it["line"] - 1] = m.group(1) + "x" + lines[it["line"] - 1][m.end(2):]
    return "\n".join(lines), it["line"]


def tick(todo_path, item_id):
    """Tick one open item in the file and change nothing else; return its line number."""
    text, line = tick_text(read(todo_path), item_id)
    with open(todo_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return line
