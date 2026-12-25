#!/usr/bin/env python3
"""Keep each task's commit to the task's own files (S5), and check the tree before auto mode (S2).

Usage:
    python3 stage_task.py tree  [--repo .] [--allow <specs>]
    python3 stage_task.py start [--repo .] --out <checkpoint>/build-work-task.json
    python3 stage_task.py related [--repo .] --start <checkpoint>/build-work-task.json
    python3 stage_task.py files [--repo .] --start <checkpoint>/build-work-task.json
                                [--plan <specs>/plan.md --task 3]

<specs> and <checkpoint> are the issue's places (_shared/places.py); `files` takes the issue from --start.

tree   the uncommitted changes outside the allowed folders (the <specs> of each issue by default, where shape-work
       leaves the plan). /build-work auto starts only on a clean tree, so its one commit per task
       never takes in someone else's work. Exit 0 clean, 1 changes found.
start  records, before a task begins, the commit it starts from and every file already changed
       with its fingerprint. The floor guard reads the same commit as its --base.
files  the files to stage for the task: every file changed since the start that was not already
       changed then, plus <specs>/todo.md for the task's tick. It leaves out, each with why:
       .garura/ (the run's own records; the run record is committed on its own), other files
       under <specs>, and a file that was already changed before the task and changed again (it
       mixes the task's work with work that was there; the command asks the person). With --plan
       and --task it also names the staged files the task's "Files likely touched" line does not
       name, and in `unplanned` the new ones among them that are no test of a file it names: nothing
       says who made such a file, so task_step.py wants to be told before it commits one.

related the tests to run after a task's builder round (S10): the test files the task changed or
       added, plus the existing test files named after each other file it changed
       (test_<name>.py, <name>_test.go, <name>.test.ts, <name>.spec.js, and the like). Hand them
       to run_checks.py --focus. Exit 0 always; "focus" is empty when there is nothing to name.

Each answer is one line of JSON. Exit 0 ok (tree: clean), 1 found something to stop on (tree:
changes; files: nothing to stage), 2 git cannot be read.

Python 3, standard library only.
"""

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import places  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402


class CannotRead(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def states(repo):
    """{path: git's two letters} of every uncommitted change, untracked files included. A moved file is there twice:
    gone from its old place, new in the other."""
    entries = git(repo, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all").split("\0")
    return {e[3:]: e[:2] for e in entries if len(e) > 3}


def changed(repo):
    """Every path with an uncommitted change, as the repo names it."""
    return sorted(states(repo))


def names_of(repo, *args):
    """The paths a git command lists, read with -z, so any character can be in one."""
    return [p for p in git(repo, *args).split("\0") if p]


def fingerprint(repo, path):
    full = os.path.join(repo, path)
    if not os.path.isfile(full):
        return None
    with open(full, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def cmd_tree(a):
    # by default the plan and the task list of any issue, <issues>/*/<specs>/
    allow = tuple(x if x.endswith("/") else x + "/" for x in (a.allow or [places.pattern("<issues>/*/<specs>/", a.repo)]))
    outside = [p for p in changed(a.repo) if not any(fnmatch.fnmatch(p, x + "*") for x in allow)]
    return (0 if not outside else 1), {"ok": not outside, "outside_allowed": outside,
                                        "allowed": list(allow)}


def cmd_start(a):
    head = git(a.repo, "rev-parse", "HEAD").strip()
    dirty = {p: fingerprint(a.repo, p) for p in changed(a.repo)}
    record = {"head": head, "dirty_at_start": dirty}
    if getattr(a, "task", None):
        record["task"] = a.task
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2)
    return 0, {"ok": True, "head": head, "dirty_at_start": sorted(dirty)}


def files_named_in_plan(plan_path, task):
    """The paths the task's "Files likely touched" line names, read by the shared reader."""
    try:
        plan = tasklist.parse_plan(tasklist.read(plan_path))
    except OSError:
        return None
    block = next((b for b in plan["blocks"] if b["id"] == str(task)), None)
    if block is None or "files likely touched" not in block["fields"]:
        return None
    return block["files"]


def cmd_files(a):
    with open(a.start, encoding="utf-8") as fh:
        start = json.load(fh)
    head = start["head"]
    before = start.get("dirty_at_start", {})
    committed = names_of(a.repo, "diff", "--name-only", "--no-renames", "-z", head, "HEAD")
    state = states(a.repo)
    now = sorted(set(state) | set(committed))
    stage, left_out = [], []
    home = where.home_of(a.repo)
    issue = os.path.relpath(os.path.dirname(os.path.dirname(os.path.abspath(a.start))), os.path.abspath(home))
    todo, specs = tasklist.todo_of(home, issue_dir=issue), places.path("specs", home, issue_dir=issue) + "/"
    for p in now:
        if p == todo:
            stage.append(p)
        elif p.startswith(specs):
            left_out.append({"path": p, "why": "build-work changes only its tick in %s" % todo})
        elif p.startswith(".garura/"):
            left_out.append({"path": p, "why": "the run's own records; never part of a task's commit"})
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
        outside = [p for p in stage if p != todo and not any(
            p == n or p.startswith(n.rstrip("/") + "/") or n.endswith("*") and p.startswith(n.rstrip("*"))
            for n in named or [])]
        if named is not None:
            result["outside_plan"] = outside
        new = {p for p in outside if state.get(p, "  ") == "??" or state.get(p, "  ")[0] == "A"}
        known = {stem_of(p).lower() for p in list(named or []) + [p for p in stage if p not in new] if not is_test_file(p)}
        result["unplanned"] = [p for p in outside if p in new and not (is_test_file(p) and test_subject(p) in known)]
    return (0 if stage else 1), result


def is_test_file(path):
    name = os.path.basename(path)
    return bool(re.match(r"^(test_.*|.*_test\.[a-z]+|.*\.(test|spec)\.[a-z]+|.*_spec\.[a-z]+|.*Tests?\.[a-z]+)$", name))


def stem_of(path):
    name = os.path.basename(path)
    return name.split(".")[0]


def test_subject(path):
    """The name a test file is named after: test_booking.py, booking_test.go and booking.spec.ts -> booking."""
    return re.sub(r"(?i)(^test_?|_?tests?$|_?spec$)", "", stem_of(path)).lower()


def cmd_related(a):
    with open(a.start, encoding="utf-8") as fh:
        start = json.load(fh)
    before = start.get("dirty_at_start", {})
    committed = names_of(a.repo, "diff", "--name-only", "--no-renames", "-z", start["head"], "HEAD")
    touched = [p for p in sorted(set(changed(a.repo)) | set(committed))
               if not p.startswith(".garura/") and not (p in before and before[p] == fingerprint(a.repo, p))]
    tracked = names_of(a.repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    all_tests = [p for p in tracked if p and is_test_file(p)]
    focus = {p for p in touched if is_test_file(p) and os.path.isfile(os.path.join(a.repo, p))}
    for p in touched:
        if is_test_file(p):
            continue
        stem = stem_of(p)
        focus |= {t for t in all_tests if stem and test_subject(t) == stem.lower()}
    return 0, {"ok": True, "touched": touched, "focus": sorted(focus)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Stage one task's files; check the tree for auto mode.")
    ap.add_argument("cmd", choices=("tree", "start", "files", "related"))
    where.arguments(ap)
    ap.add_argument("--allow", action="append")
    ap.add_argument("--out")
    ap.add_argument("--start")
    ap.add_argument("--plan")
    ap.add_argument("--task")
    a = ap.parse_args(argv)
    try:
        where.folders(a)
        if a.cmd == "start" and not a.out:
            raise CannotRead("start needs --out")
        if a.cmd in ("files", "related") and not a.start:
            raise CannotRead("%s needs --start" % a.cmd)
        code, result = {"tree": cmd_tree, "start": cmd_start, "files": cmd_files,
                        "related": cmd_related}[a.cmd](a)
    except (CannotRead, OSError, ValueError, KeyError, where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
