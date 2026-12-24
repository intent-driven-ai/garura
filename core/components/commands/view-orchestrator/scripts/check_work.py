#!/usr/bin/env python3
"""Run a project's checks on finished work as it would land, and say later whether that still holds.

    python3 check_work.py run    --issue 17 [--branch feature/17-x]
    python3 check_work.py stands --issue 17 [--branch feature/17-x]

run     takes the issue's branch, puts it on the newest base in a throwaway folder (a merge that is never committed to any
        branch), and runs there every command the notes name under "## Checks", one after the other. It stops at nothing, so every
        failure is known at once. When all pass it keeps the branch's commit and the base's. The worker's folder is never touched.
stands  is what must be true before the work lands: its check passed, on the commit the branch is at now.

A branch with changes nobody committed is refused: what would land is not what stands there. A command is one line of the notes in
backticks. The checks get the project's installed parts that git does not hold (.claude/skills, .garura/core/tools), when it has them.

It prints one line of JSON: {"ok", "plain", "failed": [{"check", "tail"}], "commit", "base"}. Exit 0 when ok, 1 when not. Python 3.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_out  # noqa: E402
import work_list as wl  # noqa: E402

TAIL = 30  # lines of a failed check that are shown
INSTALLED = (".claude/skills", ".claude/agents", ".claude/rules", ".garura/core/tools")


def git(at, *args):
    ran = subprocess.run(["git", "-C", at] + list(args), capture_output=True, text=True)
    if ran.returncode != 0:
        raise wl.Wrong("git %s: %s" % (args[0], (ran.stderr or ran.stdout).strip()[:300]))
    return ran.stdout.strip()


def branch_of(root, issue):
    names = [b.strip() for b in git(root, "branch", "--format=%(refname:short)").splitlines()]
    mine = [b for b in names if re.match(r"^[\w.-]+/%s-" % re.escape(issue), b)]
    if len(mine) != 1:
        raise wl.Wrong("%s has %s branch here%s. Name it with --branch." % (wl.shown(issue), "no" if not mine else "more than one", ": " + ", ".join(mine) if mine else ""))
    return mine[0]


def uncommitted(root, branch):
    for tree in wl.worktrees(root):
        if hand_out.git(tree, "branch", "--show-current").strip() == branch:
            lines = hand_out.git(tree, "status", "--porcelain", "--untracked-files=all").splitlines()
            return [l for l in lines if "__pycache__/" not in l]  # what a test run leaves behind is nobody's work
    return []


def checks_in(notes):
    """The commands of the notes, one a line, in backticks."""
    return [m.group(1) for l in hand_out.part_of(notes, "Checks").splitlines() for m in [re.search(r"`([^`]+)`", l)] if m]


def run(root, base_path, issue, branch):
    checks = checks_in(wl.read_text(base_path + ".md"))
    if not checks:
        raise wl.Wrong("The notes name no checks, so nothing can be said about this work. Add them under \"## Checks\" in %s, each command in backticks." % (base_path + ".md"))
    left = uncommitted(root, branch)
    if left:
        raise wl.Wrong("%s holds %d %s nobody committed, so what would land is not what stands there. It goes back to its session." % (
            branch, len(left), "change" if len(left) == 1 else "changes"))
    subprocess.run(["git", "-C", root, "fetch", "-q", "origin"], capture_output=True)
    base = hand_out.base_branch(root)
    commit, onto = git(root, "rev-parse", branch), git(root, "rev-parse", base)
    keep(base_path, issue, None)  # an older pass says nothing about this state
    folder = tempfile.mkdtemp(prefix="garura-check-")
    tree, failed = os.path.join(folder, "tree"), []
    try:
        git(root, "worktree", "add", "-q", "--detach", tree, onto)
        merged = subprocess.run(["git", "-C", tree, "merge", "--no-commit", "--no-ff", "-q", commit], capture_output=True, text=True)
        if merged.returncode != 0:
            raise wl.Wrong("%s does not go on the newest %s without a conflict: %s" % (wl.shown(issue), base, merged.stdout.strip()[:300]))
        for part in INSTALLED:
            if os.path.isdir(os.path.join(root, part)) and not os.path.exists(os.path.join(tree, part)):
                shutil.copytree(os.path.join(root, part), os.path.join(tree, part), symlinks=True)
        for check in checks:
            ran = subprocess.run(check, shell=True, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            if ran.returncode != 0:
                failed.append({"check": check, "tail": "\n".join(ran.stdout.splitlines()[-TAIL:])})
    finally:
        subprocess.run(["git", "-C", root, "worktree", "remove", "--force", tree], capture_output=True)
        shutil.rmtree(folder, ignore_errors=True)
    out = {"ok": not failed, "failed": failed, "commit": commit, "base": onto}
    if failed:
        return dict(out, plain="%s is not ready to land: %s failed." % (wl.shown(issue), ", ".join("`%s`" % f["check"] for f in failed)))
    keep(base_path, issue, {"branch": branch, "commit": commit, "base": onto})
    return dict(out, plain="%s passed %d %s on the newest %s." % (wl.shown(issue), len(checks), "check" if len(checks) == 1 else "checks", base))


def keep(base_path, issue, result):
    memory = wl.read_json(base_path + ".checked.json", {})
    memory.pop(str(issue), None)
    if result:
        memory[str(issue)] = result
    wl.write_json(base_path + ".checked.json", memory)


def stands(root, base_path, issue, branch):
    known = wl.read_json(base_path + ".checked.json", {}).get(str(issue))
    if not known:
        raise wl.Wrong("%s has not passed its check: run it first." % wl.shown(issue))
    now = git(root, "rev-parse", branch or known["branch"])
    if now != known["commit"]:
        raise wl.Wrong("%s has not passed its check: it changed after it was checked. Check it again." % wl.shown(issue))
    return {"ok": True, "failed": [], "commit": now, "base": known["base"], "plain": "%s is checked and waits for your word to land." % wl.shown(issue)}


def main(argv=None):
    p = argparse.ArgumentParser(description="Check finished work as it would land.")
    p.add_argument("do", choices=("run", "stands"))
    p.add_argument("--project", default=".")
    p.add_argument("--issue", type=wl.an_issue, required=True)
    p.add_argument("--branch")
    a = p.parse_args(argv)
    root = wl.project_of(a.project)
    base_path = wl.base_of(root)
    try:
        out = run(root, base_path, a.issue, a.branch or branch_of(root, a.issue)) if a.do == "run" else stands(root, base_path, a.issue, a.branch)
    except (wl.Wrong, OSError) as exc:
        out = {"ok": False, "failed": [], "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
