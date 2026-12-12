#!/usr/bin/env python3
"""Keep each task's commit to the task's own files (S5), and check the tree before auto mode (S2).

Usage:
    python3 stage_task.py tree  [--repo .] [--allow tasks/]
    python3 stage_task.py start [--repo .] --out <issue>/status/build-work-task.json
    python3 stage_task.py files [--repo .] --start <issue>/status/build-work-task.json
                                [--plan tasks/plan.md --task 3]

tree   the uncommitted changes outside the allowed folders (tasks/ by default, where shape-work
       leaves the plan). /build-work auto starts only on a clean tree, so its one commit per task
       never takes in someone else's work. Exit 0 clean, 1 changes found.
start  records, before a task begins, the commit it starts from and every file already changed
       with its fingerprint. The floor guard reads the same commit as its --base.
files  the files to stage for the task: every file changed since the start that was not already
       changed then, plus tasks/todo.md for the task's tick. It leaves out, each with why:
       .garura/ (the run's own records; the run record is committed on its own), other files
       under tasks/, and a file that was already changed before the task and changed again (it
       mixes the task's work with work that was there; the command asks the person). With --plan
       and --task it also names the staged files the task's "Files likely touched" line does not
       name, so the command can say so; that alone stops nothing.

Each answer is one line of JSON. Exit 0 ok (tree: clean), 1 found something to stop on (tree:
changes; files: nothing to stage), 2 git cannot be read.

Python 3, standard library only.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

TODO = "tasks/todo.md"


class CannotRead(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def changed(repo):
    """Every path with an uncommitted change, untracked files included, as the repo names it."""
    out = []
    for line in git(repo, "status", "--porcelain", "--untracked-files=all").splitlines():
        if len(line) < 4:
            continue
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        out.append(path)
    return sorted(set(out))


def fingerprint(repo, path):
    full = os.path.join(repo, path)
    if not os.path.isfile(full):
        return None
    with open(full, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def cmd_tree(a):
    allow = tuple(x if x.endswith("/") else x + "/" for x in (a.allow or ["tasks/"]))
    outside = [p for p in changed(a.repo) if not p.startswith(allow)]
    return (0 if not outside else 1), {"ok": not outside, "outside_allowed": outside,
                                        "allowed": list(allow)}


def cmd_start(a):
    head = git(a.repo, "rev-parse", "HEAD").strip()
    dirty = {p: fingerprint(a.repo, p) for p in changed(a.repo)}
    record = {"head": head, "dirty_at_start": dirty}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2)
    return 0, {"ok": True, "head": head, "dirty_at_start": sorted(dirty)}


def files_named_in_plan(plan_path, task):
    try:
        with open(plan_path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None
    m = re.search(r"^##\s+Task\s+%s\b.*?(?=^##\s|\Z)" % re.escape(task), text, re.M | re.S | re.I)
    if not m:
        return None
    line = re.search(r"\*\*Files likely touched:?\*\*\s*:?\s*(.*)", m.group(0), re.I)
    if not line:
        return None
    return [x.strip(" `") for x in re.split(r",|\s+and\s+", line.group(1)) if x.strip(" `")]


def cmd_files(a):
    with open(a.start, encoding="utf-8") as fh:
        start = json.load(fh)
    head = start["head"]
    before = start.get("dirty_at_start", {})
    committed = git(a.repo, "diff", "--name-only", head, "HEAD").split()
    now = sorted(set(changed(a.repo)) | set(committed))
    stage, left_out = [], []
    for p in now:
        if p == TODO:
            stage.append(p)
        elif p.startswith(".garura/"):
            left_out.append({"path": p, "why": "the run's own records; never part of a task's commit"})
        elif p.startswith("tasks/"):
            left_out.append({"path": p, "why": "build-work changes only its tick in tasks/todo.md"})
        elif p in before and before[p] == fingerprint(a.repo, p):
            left_out.append({"path": p, "why": "already changed before the task began, and untouched by it"})
        elif p in before:
            left_out.append({"path": p, "why": "already changed before the task began, and changed again: "
                                               "it mixes this task's work with other work; ask the person"})
        else:
            stage.append(p)
    result = {"ok": bool(stage), "stage": stage, "left_out": left_out}
    if a.plan and a.task:
        named = files_named_in_plan(a.plan, a.task)
        if named is not None:
            result["outside_plan"] = [p for p in stage if p != TODO and not any(
                p == n or p.startswith(n.rstrip("/") + "/") or n.endswith("*") and p.startswith(n.rstrip("*"))
                for n in named)]
    return (0 if stage else 1), result


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage one task's files; check the tree for auto mode.")
    ap.add_argument("cmd", choices=("tree", "start", "files"))
    ap.add_argument("--repo", default=".")
    ap.add_argument("--allow", action="append")
    ap.add_argument("--out")
    ap.add_argument("--start")
    ap.add_argument("--plan")
    ap.add_argument("--task")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "start" and not a.out:
            raise CannotRead("start needs --out")
        if a.cmd == "files" and not a.start:
            raise CannotRead("files needs --start")
        code, result = {"tree": cmd_tree, "start": cmd_start, "files": cmd_files}[a.cmd](a)
    except (CannotRead, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
