#!/usr/bin/env python3
"""Run the checks of the quality bar, <arch>/CONSTRAINTS.md, that do not rest on the project's own tests, as many of them as
the setting checks.quality-bar asks for.

Usage (from the project's root; <W> is the command's working folder):
    python3 outside_checks.py --depth-file <W>/depth.json --base <base branch>
                              [--task <id>] [--constraints <arch>/CONSTRAINTS.md] [--design <arch>/DESIGN.md]
                              [--set name=value ...] --out <file.json> --log <file.txt>

Each row of the "## Enforced" table is one check: the command in its "Checked by" cell. The test and
build commands of <arch>/DESIGN.md are left out, because run_checks.py runs them at the same checkpoint.

Which rows run (S14), by what depth.py decided for checks.quality-bar:
  basic                    the rows about types and secrets, at a checkpoint
  checkpoint, every-task   every row
A checkpoint follows the tasks finished since the last one: when depth.py raised one of them, every
row runs. With --task, the checks run for that task alone; only `every-task` asks for it.

`<base>` in a command becomes --base, and --set fills any other `<name>` in it (an address). A row
with a name left unfilled, or whose tool is not installed, did not run, and that is never a pass.

It writes every result to --out and the full output to --log, and prints one line of JSON:
    {"ok": false, "covers": "full", "rows": [{"dimension", "command", "result": "pass|fail|not run",
     "why"}], "left_out": ["Build"], "plain": "..."}
Exit 0 when every row that ran passed and none was left without an answer, 1 when not, 2 when there
is no CONSTRAINTS.md or no depth to work by.

Python 3 with PyYAML.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import places  # noqa: E402
import run_checks  # noqa: E402
import tasks as tasklist  # noqa: E402
from constraints import command_of, enforced_rows  # noqa: E402

BASIC = re.compile(r"\btypes?\b|type[- ]?check|\btsc\b|\bmypy\b|\bpyright\b|secret|gitleaks|trufflehog|credential", re.I)
BLANK = re.compile(r"<([\w -]+)>")


def since_checkpoint(todo_path=None):
    """The tasks finished after the last ticked checkpoint of the branch's issue; every finished one when there is none."""
    todo_path = todo_path or tasklist.todo_of()
    try:
        items = tasklist.parse_todo(tasklist.read(todo_path))["items"]
    except OSError:
        return []
    found = []
    for item in items:
        if item["kind"] == "checkpoint" and item["done"]:
            found = []
        elif item["kind"] == "task" and item["done"]:
            found.append(item["id"])
    return found or [i["id"] for i in items if i["kind"] == "task" and i["done"]]


def bar_of(decided, task=None):
    """How much of the quality bar is checked now: the most that one of the tasks asks for."""
    name = "checks.quality-bar"
    if task:
        return depths.value(decided, name, task)
    found = [depths.value(decided, name, t) for t in since_checkpoint()]
    return depths.settings.more(name, found) if found else depths.now(decided, name)


def run_row(row, base, names, timeout):
    command = command_of(row)
    out = {"dimension": row.get("dimension", ""), "command": command}
    if not command:
        return dict(out, result="not run", why="the row names no command"), ""
    command = command.replace("<base>", base)
    for name, value in names.items():
        command = command.replace("<%s>" % name, value)
    left = BLANK.search(command)
    if left:
        return dict(out, result="not run", why="the command needs a value for <%s>" % left.group(1)), ""
    out["command"] = command
    try:
        p = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return dict(out, result="not run", why="it ran past %d seconds" % timeout), ""
    text = (p.stdout or "") + (p.stderr or "")
    if p.returncode == 127:
        return dict(out, result="not run", why="its tool is not installed"), text
    last = next((ln.strip() for ln in reversed(text.splitlines()) if ln.strip()), "")
    return dict(out, result="pass" if p.returncode == 0 else "fail", why="" if p.returncode == 0 else last[:200]), text


def check(a):
    rows = enforced_rows(a.constraints)
    if rows is None:
        raise depths.BadDepth("there is no %s, so there is no quality bar to check" % a.constraints)
    decided = depths.load(a.depth_file)
    basic = bar_of(decided, a.task) == "basic"
    done = {c for c in run_checks.commands_from_design(a.design) if c}
    names = dict(pair.split("=", 1) for pair in a.set or [])
    results, left_out, log = [], [], []
    for row in rows:
        name = row.get("dimension") or row.get("rule") or "a row"
        if command_of(row) in done:
            continue
        if basic and not BASIC.search("%s %s" % (name, row.get("checked by", ""))):
            left_out.append(name)
            continue
        result, text = run_row(row, a.base, names, a.timeout)
        results.append(result)
        log.append("## %s: %s %s\n$ %s\n%s" % (name, result["result"], result["why"], result["command"], text))
    bad = [r for r in results if r["result"] != "pass"]
    plain = "%d checks outside the tests ran%s; %s." % (
        len(results), " (types and secrets, because checks.quality-bar is basic)" if basic else "",
        "; ".join("%s: %s%s" % (r["dimension"], r["result"], " (%s)" % r["why"] if r["why"] else "") for r in bad)
        if bad else "all passed")
    if left_out:
        plain += " Left out, because checks.quality-bar is basic: %s." % ", ".join(left_out)
    os.makedirs(os.path.dirname(os.path.abspath(a.log)), exist_ok=True)
    with open(a.log, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    return {"ok": not bad, "covers": "types and secrets" if basic else "full", "rows": results,
            "left_out": left_out, "plain": plain}


def main(argv=None):
    p = argparse.ArgumentParser(description="Run the checks of the quality bar, by checks.quality-bar.")
    p.add_argument("--depth-file", required=True)
    p.add_argument("--base", required=True)
    p.add_argument("--task")
    p.add_argument("--constraints")
    p.add_argument("--design")
    p.add_argument("--set", action="append")
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("--out", required=True)
    p.add_argument("--log", required=True)
    a = p.parse_args(argv)
    a.constraints, a.design = a.constraints or places.path("constraints"), a.design or places.path("design")
    try:
        result, code = check(a), None
    except (depths.BadDepth, OSError, ValueError) as exc:
        result, code = {"ok": False, "cannot_run": str(exc)}, 2
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps(result))
    return code if code is not None else (0 if result["ok"] else 1)


if __name__ == "__main__":
    sys.exit(main())
