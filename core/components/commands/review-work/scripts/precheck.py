#!/usr/bin/env python3
"""The checks review-work runs before anything is pushed (S1).

Usage:
    python3 precheck.py --todo tasks/todo.md [--only 1,2,checkpoint-1] [--base main] [--repo .]

It answers three questions, the same way every time:
  1 Is the tree clean? `git status --porcelain` lists nothing, apart from the run's own status
    files under .garura/project/issues/<n>/status/, which are local and never committed.
  2 Is every task ticked? Each checklist line in tasks/todo.md that names a task
    ("- [x] Task 3: ...", "- [x] 3 ...") or a checkpoint must be ticked. A line with no task
    number ("- [ ] owed: ...") is a note and does not count. With --only, the person named the
    part to review: only those items must be ticked, and the open ones left out are listed.
  3 Is the branch ahead of its base? The base is --base, else the remote's default branch
    (refs/remotes/origin/HEAD), else main. The branch must not be the base, and
    `git rev-list --count <base>..HEAD` must be above 0 (origin/<base> when it exists).

The answer is one line of JSON:
    {"ok": true, "branch": "feature/42-x", "base": "main", "base_ref": "origin/main",
     "merge_base": "<sha>", "head": "<sha>", "ahead": 3, "dirty": [], "open_tasks": [],
     "left_out": [], "partial": false, "tasks": 4, "problems": []}
Exit 0 every check passes, 1 a check fails (stop before pushing), 2 the repository or the task
list cannot be read.

Python 3, standard library only.
"""

import argparse
import json
import re
import subprocess
import sys

ITEM = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(.*)$")
TASK_ID = re.compile(r"^(?:\*\*)?(?:Task\s+)?(\d+[a-z]?)(?:\*\*)?\s*[.:)\-—–]?\s+\S", re.I)
CHECKPOINT = re.compile(r"^(?:\*\*)?Checkpoint\s*(\d+)?\b", re.I)
LOCAL_ONLY = re.compile(r"^\.garura/project/issues/[^/]+/status/")


class Unreadable(Exception):
    pass


def default_git(args, repo):
    done = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def parse_todo(text):
    """Every task and checkpoint line of tasks/todo.md as {"id", "kind", "title", "done"}."""
    items, checkpoints = [], 0
    for line in text.splitlines():
        m = ITEM.match(line)
        if not m:
            continue
        done, body = m.group(1) in "xX", m.group(2).strip()
        cp = CHECKPOINT.match(body)
        if cp:
            checkpoints += 1
            items.append({"id": "checkpoint-%s" % (cp.group(1) or checkpoints), "kind": "checkpoint",
                          "title": body, "done": done})
            continue
        tm = TASK_ID.match(body)
        if tm:
            items.append({"id": tm.group(1), "kind": "task", "title": body, "done": done})
    return items


def dirty_paths(porcelain):
    out = []
    for line in porcelain.splitlines():
        if not line.strip():
            continue
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        if not LOCAL_ONLY.match(path):
            out.append(path)
    return out


def resolve_base(git, repo, base):
    """(base name, the ref to compare with)."""
    if not base:
        code, out, _ = git(["symbolic-ref", "--short", "refs/remotes/origin/HEAD"], repo)
        base = out.strip().split("/", 1)[1] if code == 0 and "/" in out.strip() else "main"
    for ref in ("origin/%s" % base, base):
        code, _, _ = git(["rev-parse", "--verify", "--quiet", ref], repo)
        if code == 0:
            return base, ref
    return base, None


def check(todo_text, git, repo=".", base=None, only=None):
    problems = []
    code, branch, err = git(["rev-parse", "--abbrev-ref", "HEAD"], repo)
    if code != 0:
        raise Unreadable("not a git repository: %s" % err.strip())
    branch = branch.strip()
    code, head, _ = git(["rev-parse", "HEAD"], repo)
    head = head.strip()

    code, porcelain, err = git(["status", "--porcelain", "--untracked-files=all"], repo)
    if code != 0:
        raise Unreadable("git status failed: %s" % err.strip())
    dirty = dirty_paths(porcelain)
    if dirty:
        problems.append("the tree has %d uncommitted change(s); commit or set them aside first" % len(dirty))

    items = parse_todo(todo_text)
    if not items:
        problems.append("tasks/todo.md lists no task; run /shape-work first")
    wanted = None
    if only:
        wanted = [w.strip() for w in only.split(",") if w.strip()]
        unknown = [w for w in wanted if w not in {i["id"] for i in items}]
        if unknown:
            problems.append("the part to review names item(s) tasks/todo.md does not list: %s" % ", ".join(unknown))
    in_scope = [i for i in items if wanted is None or i["id"] in wanted]
    open_tasks = [i["id"] for i in in_scope if not i["done"]]
    left_out = [i["id"] for i in items if not i["done"] and i not in in_scope]
    if open_tasks:
        problems.append("open item(s) in tasks/todo.md: %s; finish them with /build-work, or name "
                        "the part to review" % ", ".join(open_tasks))

    base, base_ref = resolve_base(git, repo, base)
    ahead, merge_base = 0, None
    if branch in (base, "HEAD"):
        problems.append("you are on %s, not on the issue's branch" % branch)
    elif base_ref is None:
        problems.append("the base branch %s cannot be found here or on the remote" % base)
    else:
        code, count, _ = git(["rev-list", "--count", "%s..HEAD" % base_ref], repo)
        ahead = int(count.strip() or 0) if code == 0 else 0
        code, mb, _ = git(["merge-base", base_ref, "HEAD"], repo)
        merge_base = mb.strip() if code == 0 else None
        if ahead == 0:
            problems.append("the branch has no commit ahead of %s; there is nothing to review" % base_ref)

    return {"ok": not problems, "branch": branch, "base": base, "base_ref": base_ref,
            "merge_base": merge_base, "head": head, "ahead": ahead, "dirty": dirty,
            "open_tasks": open_tasks, "left_out": left_out, "partial": bool(wanted),
            "tasks": len(items), "problems": problems}


def main(argv=None, git=default_git):
    ap = argparse.ArgumentParser(description="review-work's checks before anything is pushed (S1).")
    ap.add_argument("--todo", default="tasks/todo.md")
    ap.add_argument("--only", help="the items the person named for review, comma-separated")
    ap.add_argument("--base")
    ap.add_argument("--repo", default=".")
    ns = ap.parse_args(argv)
    try:
        with open(ns.todo, encoding="utf-8") as fh:
            todo = fh.read()
    except OSError as exc:
        print(json.dumps({"ok": False, "error": "cannot read %s: %s" % (ns.todo, exc)}))
        return 2
    try:
        result = check(todo, git, ns.repo, ns.base, ns.only)
    except Unreadable as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
