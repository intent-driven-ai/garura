#!/usr/bin/env python3
"""The checks review-work runs before anything is pushed (S1).

Usage:
    python3 precheck.py [--todo <specs>/todo.md] [--only 1,2,checkpoint-1] [--base main] [--repo .]

It answers three questions, the same way every time:
  1 Is the tree clean? `git status --porcelain` lists nothing, apart from the run's own status
    files under each issue's <checkpoint>, which are local and never committed.
  2 Is every task ticked? Each line of the branch's task list (<specs>/todo.md) that names a task ("- [x] Task 3: ...")
    or a checkpoint ("- [x] Checkpoint: ...") must be ticked; the list is read by the shared
    reader, _shared/tasks.py. A line with no task number ("- [ ] owed: ...") is a note and does
    not count; a line that starts like a task but is written another way is a problem. With --only, the person named the
    part to review: only those items must be ticked, and the open ones left out are listed.
  3 Is the branch ahead of its base? The base is --base, else the remote's default branch
    (refs/remotes/origin/HEAD), else main, or the usual name that exists here (master, trunk,
    develop). The branch must not be the base, and
    `git rev-list --count <base>..HEAD` must be above 0 (origin/<base> when it exists).

The answer is one line of JSON:
    {"ok": true, "branch": "feature/42-x", "base": "main", "base_ref": "origin/main",
     "merge_base": "<sha>", "head": "<sha>", "ahead": 3, "dirty": [], "open_tasks": [],
     "left_out": [], "partial": false, "tasks": 4, "problems": [], "no_notes": null}
`no_notes` is the line to tell the person when the issue has no notes (keep_note.py). It stops nothing.
Exit 0 every check passes, 1 a check fails (stop before pushing), 2 the repository or the task
list cannot be read.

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
import git_plain  # noqa: E402
import keep_note  # noqa: E402
import places  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

LOCAL_ONLY = re.compile(r"^%s/[^/]+/%s/" % (re.escape(places.path("issues")), re.escape(places.in_issue("checkpoint"))))


class Unreadable(Exception):
    pass


def default_git(args, repo):
    done = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def parse_todo(text):
    """Every task and checkpoint line of the task list as {"id", "kind", "title", "done", ...},
    and the lines written in another form, from the shared reader."""
    todo = tasklist.parse_todo(text)
    return todo["items"], todo["mismatches"]


def dirty_paths(porcelain):
    out = []
    for line in git_plain.names(porcelain):
        path = line[3:]
        if not LOCAL_ONLY.match(path):
            out.append(path)
    return out


def resolve_base(git, repo, base, remote="origin"):
    """(base name, the ref to compare with)."""
    if not base:
        base = tracker.default_branch(repo, run=lambda argv: git(argv[3:], repo))
    for ref in ("%s/%s" % (remote, base), base):
        code, _, _ = git(["rev-parse", "--verify", "--quiet", ref], repo)
        if code == 0:
            return base, ref
    return base, None


def check(todo_text, git, repo=".", base=None, only=None, remote="origin"):
    problems = []
    code, branch, err = git(["rev-parse", "--abbrev-ref", "HEAD"], repo)
    if code != 0:
        raise Unreadable("not a git repository: %s" % err.strip())
    branch = branch.strip()
    code, head, _ = git(["rev-parse", "HEAD"], repo)
    head = head.strip()

    code, porcelain, err = git(["status", "--porcelain", "-z", "--no-renames", "--untracked-files=all"], repo)
    if code != 0:
        raise Unreadable("git status failed: %s" % err.strip())
    dirty = dirty_paths(porcelain)
    if dirty:
        problems.append("the tree has %d uncommitted change(s); commit or set them aside first" % len(dirty))

    fix = todo_text is None and branch.startswith("fix/")  # /fix-work leaves no plan and no task list (#1155)
    items, malformed = parse_todo(todo_text or "")
    problems.extend(malformed)
    if not items and not fix:
        problems.append("the task list (todo.md) lists no task; run /shape-work first")
    wanted = None
    if only:
        wanted = [w.strip() for w in only.split(",") if w.strip()]
        unknown = [w for w in wanted if w not in {i["id"] for i in items}]
        if unknown:
            problems.append("the part to review names item(s) the task list (todo.md) does not list: %s" % ", ".join(unknown))
    in_scope = [i for i in items if wanted is None or i["id"] in wanted]
    open_tasks = [i["id"] for i in in_scope if not i["done"]]
    left_out = [i["id"] for i in items if not i["done"] and i not in in_scope]
    if open_tasks:
        problems.append("open item(s) in the task list (todo.md): %s; finish them with /build-work, or name "
                        "the part to review" % ", ".join(open_tasks))

    base, base_ref = resolve_base(git, repo, base, remote)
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
            "merge_base": merge_base, "head": head, "fix": fix, "ahead": ahead, "dirty": dirty,
            "open_tasks": open_tasks, "left_out": left_out, "partial": bool(wanted),
            "tasks": len(items), "problems": problems, "no_notes": None}


def main(argv=None, git=default_git):
    ap = argparse.ArgumentParser(description="review-work's checks before anything is pushed (S1).")
    ap.add_argument("--todo")
    ap.add_argument("--only", help="the items the person named for review, comma-separated")
    ap.add_argument("--base")
    where.arguments(ap)
    ns = ap.parse_args(argv)
    try:
        where.folders(ns)
    except (where.Stop, places.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    if ns.place.apart:
        ns.base = ns.base or where.record(ns.place)["base"]
    issue_dir = ns.place.issue_dir if ns.place.apart else None
    todo_file = ns.todo or os.path.join(ns.home, tasklist.todo_of(ns.home, issue_dir=issue_dir))
    try:
        with open(todo_file, encoding="utf-8") as fh:
            todo = fh.read()
    except FileNotFoundError:
        todo = None
    except OSError as exc:
        print(json.dumps({"ok": False, "error": "cannot read %s: %s" % (ns.todo, exc)}))
        return 2
    if ns.place.apart and todo is not None:  # a review is of one repository, so its tasks are the ones that count
        todo = tasklist.of_place(ns.place)[1]
    try:
        result = check(todo, git, ns.repo, ns.base, ns.only, where.remote_of(ns.place))
        if todo is None and not result["fix"]:
            raise Unreadable("cannot read %s: it is not there" % todo_file)
    except Unreadable as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    specs = os.path.dirname(ns.todo or tasklist.todo_of(ns.home, issue_dir=issue_dir))  # <I>/<specs>/todo.md
    result["no_notes"] = keep_note.missing_in(ns.home, os.path.dirname(specs))  # said to the person, never a reason to stop
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
