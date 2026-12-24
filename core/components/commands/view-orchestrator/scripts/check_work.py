#!/usr/bin/env python3
"""Run a project's checks on finished work as it would land, and say later whether that still holds.

    python3 check_work.py agree                                        the person said yes to the commands the notes name
    python3 check_work.py run    --issue 17 [--branch feature/17-x]
    python3 check_work.py stands --issue 17 [--branch feature/17-x]

run     takes the issue's branch, puts it on the newest base in a throwaway folder (a merge that is never committed to any
        branch), and runs there every command the notes name, one after the other. It stops at nothing, so every failure is known at
        once. When all pass it keeps the branch's commit and the base's. The worker's folder is never touched.
stands  is what must be true before the work lands: its check passed, on the commit the branch is at now, put on the base as it is now.
        Main moved since: check it again, because nobody ran the two together.
agree   keeps which commands the person has seen and said yes to. Others are never run: a changed command is shown again first.

The commands stand in the notes under "## Checks", each in a line of its own and in this form only:

    - run: `pnpm test`

Any other line there is refused, so a sentence such as "never run `make deploy`" never runs anything.

NOTHING HOLDS A CHECK IN. It runs with the person's own rights on this machine, and it runs the branch's code: its tests, its build and
whatever they call. The session reads the change first, and what builds and tests it above all.

Refused too: a branch with changes nobody committed, since what would land is not what stands there; and a base that could not be brought
up to date, since the work then was not put on the newest one. The checks get the project's installed parts that git does not hold
(.claude/skills, .garura/core/tools), when it has them.

It prints one line of JSON: {"ok", "plain", "failed": [{"check", "tail"}], "commit", "base"}. Exit 0 when ok, 1 when not. Python 3.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import copies  # noqa: E402
import hand_out  # noqa: E402
import work_list as wl  # noqa: E402

TAIL = 30  # lines of a failed check that are shown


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


def no_uncommitted(root, branch):
    """What would land is what the branch holds, so nothing may stand beside it."""
    for copy in copies.all_of(root):
        if copies.git(copy, "branch", "--show-current") != branch:
            continue
        left = copies.left_in(copy)
        if left is None:
            raise wl.Wrong("What stands in %s could not be read, so nobody can say whether all of %s is committed." % (copy, branch))
        if left:
            raise wl.Wrong("%s holds %d %s nobody committed, so what would land is not what stands there. It goes back to its session." % (
                branch, len(left), "change" if len(left) == 1 else "changes"))


def checks_of(root, base_path):
    """The commands of the notes. One line that names none in the form that counts, and nothing is run."""
    if not wl.list_of(base_path, root):
        raise wl.Wrong("There is no list for this project yet, so its notes say nothing: run `work_list.py start` first.")
    commands, unread = hand_out.commands_in(wl.notes_of(base_path, root))
    if unread:
        raise wl.Wrong("This line under \"## Checks\" names no command in the form that counts, - run: `command`: \"%s\". Nothing was run." % unread[0])
    if not commands:
        raise wl.Wrong("The notes name no checks, so nothing can be said about this work. Add them under \"## Checks\" in %s, each as - run: `command`." % (base_path + ".md"))
    return commands


def agree(root, base_path):
    commands = checks_of(root, base_path)
    memory = checked(root, base_path)
    memory["agreed"] = commands
    wl.write_json(base_path + ".checked.json", memory)
    return {"ok": True, "failed": [], "plain": "Kept: the person said yes to %s." % ", ".join("`%s`" % c for c in commands)}


def run(root, base_path, issue, branch):
    checks = checks_of(root, base_path)
    if checked(root, base_path).get("agreed") != checks:
        raise wl.Wrong("Nobody said yes to these commands yet, and nothing holds them in: they run the branch's code on this machine. Show them to the "
                       "person, and after their yes run `agree`: %s" % ", ".join("`%s`" % c for c in checks))
    no_uncommitted(root, branch)
    is_new = copies.is_base_new(root)
    base = copies.base_branch(root)
    commit, onto = git(root, "rev-parse", branch), git(root, "rev-parse", base)
    keep(root, base_path, issue, None)  # an older pass says nothing about this state
    failed = []
    try:
        with copies.landed_in(root, onto, commit) as tree:
            for check in checks:
                ran = subprocess.run(check, shell=True, cwd=tree, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
                if ran.returncode != 0:
                    failed.append({"check": check, "tail": "\n".join(ran.stdout.splitlines()[-TAIL:])})
    except copies.Conflict as exc:
        raise wl.Wrong("%s does not go on the newest %s without a conflict: %s" % (wl.shown(issue), base, exc)) from exc
    out = {"ok": not failed and is_new, "failed": failed, "commit": commit, "base": onto}
    many = "%d %s" % (len(checks), "check" if len(checks) == 1 else "checks")
    if failed:
        return dict(out, plain="%s is not ready to land: %s failed." % (wl.shown(issue), ", ".join("`%s`" % f["check"] for f in failed)))
    if not is_new:
        return dict(out, plain="%s passed %s, but on a base that may be old: origin could not be reached. It does not count for landing. Check it again when it can." % (wl.shown(issue), many))
    keep(root, base_path, issue, {"branch": branch, "commit": commit, "base": onto})
    return dict(out, plain="%s passed %s on the newest %s." % (wl.shown(issue), many, base))


def checked(root, base_path):
    memory = wl.read_json(base_path + ".checked.json", {})
    return memory if memory.get("project") == root else {"project": root}


def keep(root, base_path, issue, result):
    memory = checked(root, base_path)
    memory.pop(str(issue), None)
    if result:
        memory[str(issue)] = result
    wl.write_json(base_path + ".checked.json", memory)


def stands(root, base_path, issue, branch):
    wl.list_of(base_path, root)  # refuses another project's
    known = checked(root, base_path).get(str(issue))
    if not known:
        raise wl.Wrong("%s has not passed its check: run it first." % wl.shown(issue))
    branch = branch or known["branch"]
    no_uncommitted(root, branch)
    if git(root, "rev-parse", branch) != known["commit"]:
        raise wl.Wrong("%s has not passed its check: it changed after it was checked. Check it again." % wl.shown(issue))
    if not copies.is_base_new(root):
        raise wl.Wrong("%s cannot land now: origin could not be reached, so nobody can say whether its base moved." % wl.shown(issue))
    base = copies.base_branch(root)
    if git(root, "rev-parse", base) != known["base"]:
        raise wl.Wrong("%s has not passed its check on %s as it is now: something landed since. Check it again." % (wl.shown(issue), base))
    return {"ok": True, "failed": [], "commit": known["commit"], "base": known["base"], "plain": "%s is checked and waits for your word to land." % wl.shown(issue)}


def main(argv=None):
    p = argparse.ArgumentParser(description="Check finished work as it would land.")
    p.add_argument("do", choices=("agree", "run", "stands"))
    p.add_argument("--project", default=".")
    p.add_argument("--issue", type=wl.an_issue)
    p.add_argument("--branch")
    a = p.parse_args(argv)
    root = wl.project_of(a.project)
    base_path = wl.base_of(root)
    try:
        if a.do == "agree":
            out = agree(root, base_path)
        elif not a.issue:
            raise wl.Wrong("Say with --issue which work it is about.")
        else:
            out = run(root, base_path, a.issue, a.branch or branch_of(root, a.issue)) if a.do == "run" else stands(root, base_path, a.issue, a.branch)
    except (wl.Wrong, copies.Kept, OSError) as exc:
        out = {"ok": False, "failed": [], "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
