#!/usr/bin/env python3
"""Run the checks of the quality bar, <arch>/CONSTRAINTS.md, that do not rest on the project's own tests, as many of them as
the setting checks.quality-bar asks for.

Usage (from the project's root; <W> is the command's working folder):
    python3 outside_checks.py --depth-file <W>/depth.json --base <base branch> [--at task|checkpoint|end]
                              [--task <id>] [--constraints <arch>/CONSTRAINTS.md] [--design <arch>/DESIGN.md]
                              [--set name=value ...] --out <file.json> --log <file.txt>

Each row of the "## Enforced" table is one check: the command in its "Checked by" cell. The test and
build commands of <arch>/DESIGN.md are left out, because run_checks.py runs them at the same checkpoint.

--at is the moment: `task` (after a task, with --task, the default then), `checkpoint` (a checkpoint in the middle of
the run, the default otherwise) or `end` (the plan's last checkpoint, or the run closing). Which moments run anything
(S14), by what depth.py decided for checks.quality-bar:
  end          the end only
  checkpoint   each checkpoint and the end
  every-task   after every task, each checkpoint and the end
  basic        each checkpoint and the end, the rows about types and secrets only
A checkpoint follows the tasks finished since the last one: the most one of them asks for wins, so a task depth.py
raised gets its own value. With --task, the checks follow that task alone.

In a moment that runs, a row whose "Runs at" cell names one cadence for the depth (`every task`, `checkpoint`, `run end`,
`review` or `CI`; per depth as "light: run end; standard: checkpoint; deep: every task", or one word for every depth)
runs only when it is due: at `task` its `every task` rows, at `checkpoint` those and the `checkpoint` rows, at `end`
all three. A `review` or `CI` row is left out, with why. An older cell (two cadences, or words it does not know) runs
whenever the bar calls, as before. `due_at` names the cadence of each row that has one.

`<base>` in a command becomes --base, and --set fills any other `<name>` in it (an address). A row
with a name left unfilled, or whose tool is not installed, did not run, and that is never a pass.

It writes every result to --out and the full output to --log, and prints one line of JSON:
    {"ok": false, "at": "checkpoint", "covers": "full" | "types and secrets" | "none", "rows": [{"dimension", "command",
     "result": "pass|fail|not run", "why", "due_at"}], "due_at": {"Secrets": "run end"},
     "left_out": [{"dimension": "Accessibility", "why": "it runs in CI"}], "plain": "..."}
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
import where  # noqa: E402
from constraints import command_of, enforced_rows  # noqa: E402

BASIC = re.compile(r"\btypes?\b|type[- ]?check|\btsc\b|\bmypy\b|\bpyright\b|secret|gitleaks|trufflehog|credential", re.I)
BLANK = re.compile(r"<([\w -]+)>")
CADENCES = {"every task": "every task", "checkpoint": "checkpoint", "run end": "run end", "review": "review", "ci": "CI"}
MOMENTS = {"basic": ("checkpoint", "end"), "end": ("end",), "checkpoint": ("checkpoint", "end"),
           "every-task": ("task", "checkpoint", "end")}
DUE = {"task": ("every task",), "checkpoint": ("every task", "checkpoint"), "end": ("every task", "checkpoint", "run end")}
SAID = {"task": "after this task", "checkpoint": "at this checkpoint", "end": "before the run ends"}


def since_checkpoint(todo_path=None, place=None):
    """The tasks finished after the last ticked checkpoint of the branch's issue; every finished one when there is none."""
    at = {"issue_dir": place.issue_dir} if place and place.apart else {}
    todo_path = todo_path or tasklist.todo_of(**at)
    try:
        text = tasklist.read(todo_path)
        if at:  # the tasks of this repository; the ids of the checkpoints are not used here
            text = tasklist.part_of(tasklist.read(tasklist.plan_of(**at)), text, place.repository)[1]
        items = tasklist.parse_todo(text)["items"]
    except OSError:
        return []
    found = []
    for item in items:
        if item["kind"] == "checkpoint" and item["done"]:
            found = []
        elif item["kind"] == "task" and item["done"]:
            found.append(item["id"])
    return found or [i["id"] for i in items if i["kind"] == "task" and i["done"]]


def bar_of(decided, task=None, place=None):
    """How much of the quality bar is checked now: the most that one of the tasks asks for."""
    name = "checks.quality-bar"
    if task:
        return depths.value(decided, name, task)
    found = [depths.value(decided, name, t) for t in since_checkpoint(place=place)]
    return depths.settings.more(name, found) if found else depths.now(decided, name)


def level_now(decided, task=None, place=None):
    """The depth whose cadence a row follows now: the task's, else the deepest of the tasks since the last checkpoint."""
    parts = decided.get("parts") or {}
    found = [parts.get(str(t), decided["depth"]) for t in ([task] if task else since_checkpoint(place=place))]
    return max(found or [decided["depth"]], key=depths.LEVELS.index)


def cadence_of(row, level):
    """The one cadence a row's "Runs at" cell names for the depth, or None for an older cell, which runs whenever called."""
    cell = re.sub(r"\s+", " ", row.get("runs at", "").strip().lower())
    labelled = dict(re.findall(r"\b(light|standard|deep)\s*:\s*([^;]+)", cell))
    if labelled:
        cell = labelled.get(level, "").strip()
    return CADENCES.get(cell.strip(" ."))


def run_row(row, base, names, timeout, cwd="."):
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
        p = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd)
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
    at = a.at or ("task" if a.task else "checkpoint")
    bar = bar_of(decided, a.task, a.place)
    basic = bar == "basic"
    os.makedirs(os.path.dirname(os.path.abspath(a.log)), exist_ok=True)
    if at not in MOMENTS[bar]:
        with open(a.log, "w", encoding="utf-8") as fh:
            fh.write("")
        when = {"end": "once before the run ends", "checkpoint": "at each checkpoint and before the run ends"}.get(bar, "")
        plain = "No check outside the tests is due %s: checks.quality-bar is %s, so they run %s." % (SAID[at], bar, when)
        return {"ok": True, "at": at, "covers": "none", "rows": [], "due_at": {}, "left_out": [], "plain": plain}
    level = level_now(decided, a.task, a.place)
    done = {c for c in run_checks.commands_from_design(a.design, a.place.repository) if c}
    names = dict(pair.split("=", 1) for pair in a.set or [])
    results, left_out, later, due_at, log = [], [], [], {}, []
    for row in rows:
        name = row.get("dimension") or row.get("rule") or "a row"
        if command_of(row) in done:
            continue
        if basic and not BASIC.search("%s %s" % (name, row.get("checked by", ""))):
            left_out.append({"dimension": name, "why": "checks.quality-bar is basic"})
            continue
        cadence = cadence_of(row, level)
        if cadence:
            due_at[name] = cadence
        if cadence in ("review", "CI"):
            left_out.append({"dimension": name, "why": "it runs %s" % ("in CI" if cadence == "CI" else "at review")})
            continue
        if cadence and cadence not in DUE[at]:
            later.append(name)
            continue
        result, text = run_row(row, a.base, names, a.timeout, a.repo)
        results.append(dict(result, due_at=cadence) if cadence else result)
        log.append("## %s: %s %s\n$ %s\n%s" % (name, result["result"], result["why"], result["command"], text))
    bad = [r for r in results if r["result"] != "pass"]
    plain = "%d checks outside the tests ran%s; %s." % (
        len(results), " (types and secrets, because checks.quality-bar is basic)" if basic else "",
        "; ".join("%s: %s%s" % (r["dimension"], r["result"], " (%s)" % r["why"] if r["why"] else "") for r in bad)
        if bad else "all passed")
    if later:
        plain += " Not due yet: %s." % ", ".join("%s (%s)" % (n, due_at[n]) for n in later)
    by_bar = [o["dimension"] for o in left_out if o["why"] == "checks.quality-bar is basic"]
    if by_bar:
        plain += " Left out, because checks.quality-bar is basic: %s." % ", ".join(by_bar)
    for out in left_out:
        if out["dimension"] not in by_bar:
            plain += " Left out: %s, which %s." % (out["dimension"], out["why"].replace("it runs", "runs"))
    with open(a.log, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    return {"ok": not bad, "at": at, "covers": "types and secrets" if basic else "full", "rows": results,
            "due_at": due_at, "left_out": left_out, "plain": plain}


def main(argv=None):
    p = argparse.ArgumentParser(description="Run the checks of the quality bar, by checks.quality-bar.")
    p.add_argument("--depth-file", required=True)
    p.add_argument("--base", required=True)
    where.arguments(p)
    p.add_argument("--task")
    p.add_argument("--at", choices=tuple(DUE), help="the moment: after a task, a checkpoint, or the run's end")
    p.add_argument("--constraints")
    p.add_argument("--design")
    p.add_argument("--set", action="append")
    p.add_argument("--timeout", type=int, default=1800)
    p.add_argument("--out", required=True)
    p.add_argument("--log", required=True)
    a = p.parse_args(argv)
    a.constraints, a.design = a.constraints or places.path("constraints"), a.design or places.path("design")
    try:
        where.folders(a)
        result, code = check(a), None
    except (depths.BadDepth, OSError, ValueError, where.Stop, places.settings.BadSetting) as exc:
        result, code = {"ok": False, "cannot_run": str(exc)}, 2
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    print(json.dumps(result))
    return code if code is not None else (0 if result["ok"] else 1)


if __name__ == "__main__":
    sys.exit(main())
