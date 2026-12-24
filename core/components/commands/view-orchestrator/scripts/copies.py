#!/usr/bin/env python3
"""A worker's session, and the copy of the code it works in: how each is started, found and cleared. Every other script of this command
asks here, so what changes about where copies are, who makes them and who clears them changes in this file.

    python3 copies.py clear --session <id> --issues 17 19     close a worker's session and remove its copy, when all of it has landed

    sessions(root, run)            the open sessions of the project, as Claude Code lists them, or None when it cannot say
    start(name, brief, root, run)  open a session the person can see, and give its id
    told(branch, base)             what a worker's brief says about its copy: today a worktree, which the worker makes itself
    base_branch(root)              the branch work is cut from and lands on
    all_of(root)                   every copy of the project's code, the main folder first
    is_landed(root, commit, copy)  is all of it in the base, and nothing uncommitted beside it
    is_base_new(root)              was the base brought up to date just now
    landed_in(root, onto, commit)  a throwaway copy that holds the commit put on `onto`, as it would land; it goes away by itself

`clear` prints one line of JSON: {"ok", "plain"}. Exit 0 cleared, 1 kept. Python 3, standard library only.
"""
import argparse
import contextlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile


# what git does not hold of an installed Garura, and a project's checks may need
INSTALLED = (".claude/skills", ".claude/agents", ".claude/rules", ".garura/core/tools")
NOTES = re.compile(r"(?:^|/)project/issues/[^/]+/(?:context|evidence)/[^/]+\.md$")  # what is kept of an issue; never its hidden eval
BACK = 50  # how many landings the base is looked back over


class Kept(Exception):
    """Something could not be started, made or cleared, in plain words."""


class Conflict(Kept):
    """The work does not go on its base."""


def default_run(argv, cwd):
    try:
        ran = subprocess.run(argv, capture_output=True, text=True, cwd=cwd)
    except FileNotFoundError:
        return 127, "", "%s is not installed" % argv[0]
    return ran.returncode, ran.stdout, ran.stderr


# --- the sessions --------------------------------------------------------------------------------

def sessions(root, run=default_run):
    code, out, _ = run(["claude", "agents", "--json"], root)
    try:
        rows = json.loads(out) if code == 0 else None
    except ValueError:
        rows = None
    return None if rows is None else [s for s in rows if (s.get("cwd") or "") == root or (s.get("cwd") or "").startswith(root + "/")]


def start(name, brief, root, run=default_run):
    """Claude Code opens no session in a repository the person has not trusted, also when a folder above it is trusted. It then starts
    nothing, and only the person can accept: this never writes the trust into Claude Code's own files."""
    code, out, err = run(["claude", "--bg", "-n", name, brief], root)
    if code != 0 and "not trusted" in (out + err).lower():
        raise Kept("Claude Code has not been trusted in %s, so no session was opened. Run `cd %s && claude` once, accept the question, type /exit, "
                   "and say start again." % (root, shlex.quote(root)))
    if code != 0:
        raise Kept("The session could not be opened: %s" % (err or out).strip()[:300])
    session = re.search(r"claude attach (\S+)", out)
    return session.group(1) if session else None


def git(at, *args):
    """What git says, or None when it could not say it."""
    ran = subprocess.run(["git", "-C", at] + list(args), capture_output=True, text=True)
    return ran.stdout.strip() if ran.returncode == 0 else None


def left_in(copy):
    """The changes of a copy nobody committed, without what a test run leaves behind; None when git cannot say."""
    said = git(copy, "status", "--porcelain", "--untracked-files=all")
    return None if said is None else [l for l in said.splitlines() if "__pycache__/" not in l]


def holds(root, state, commit):
    """Does this state of the base hold all of the commit? Then putting the commit on it changes nothing. The notes of an issue only grow,
    and grow while the work lands: there it is enough that every line of them is in the base."""
    ran = subprocess.run(["git", "-C", root, "merge-tree", "--write-tree", "--name-only", "--no-messages", state, commit], capture_output=True, text=True)
    if ran.returncode not in (0, 1) or not ran.stdout.strip():
        return False
    both, *clash = ran.stdout.split("\n\n")[0].splitlines()
    differs = git(root, "diff", "--name-only", both, state)
    if differs is None or not all(f in clash and NOTES.search(f) for f in differs.splitlines()):
        return False
    texts = [(git(root, "show", "%s:%s" % (commit, f)), git(root, "show", "%s:%s" % (state, f))) for f in differs.splitlines()]
    return all(theirs is not None and ours is not None and set(theirs.splitlines()) <= set(ours.splitlines()) for theirs, ours in texts)


def is_landed(root, commit, copy=None):
    """Did the base hold everything of the commit at some time since its branch was cut, and is nothing uncommitted in its copy? The
    base may hold the change and not the commit, as after a squash merge, and may have moved on since. When git cannot say, it has not
    landed: a copy that is kept costs nothing, and one that is lost costs somebody their work."""
    base = base_branch(root)
    cut = git(root, "merge-base", base, commit)
    states = [base] + (git(root, "rev-list", "--first-parent", "-n", str(BACK), "%s..%s" % (cut, base)) or "").splitlines() if cut else []
    if not any(holds(root, state, commit) for state in states):
        return False
    places = [copy] if copy else [c for c in all_of(root) if git(c, "rev-parse", "HEAD") == commit]
    return all(left_in(c) == [] for c in places)


def of_issues(root, issues):
    """[(copy, branch)] of the copies whose branch carries one of these issues."""
    out = []
    for copy in all_of(root)[1:]:
        branch = git(copy, "branch", "--show-current") or ""
        if any(re.match(r"[\w.-]+/%s-" % re.escape(str(n)), branch) for n in issues):
            out.append((copy, branch))
    return out


def clear(session, root, issues=(), run=default_run):
    """Close a worker's session and remove its copy. The conversation is kept, and a copy with something unsaved in it is never removed.
    Claude Code removes a copy it made itself. One the worker made with git stays, so it is removed here. It calls commits unpushed that
    no remote holds, which is so for every squash merge: when all of them are in the base, the copy goes."""
    code, out, err = run(["claude", "rm", session], root)
    said = " ".join((out + " " + err).split())
    discard = re.search(r"--discard-unpushed (([0-9a-f]{40})@\S+)", said)
    if discard and is_landed(root, discard.group(2)):
        code, out, err = run(["claude", "rm", session, "--discard-unpushed", discard.group(1)], root)
        said = " ".join((out + " " + err).split())
    if code != 0 or said.startswith("kept"):
        raise Kept("The session and its copy are still there: %s" % (said[:400] or "Claude Code gave no reason."))
    for copy, branch in of_issues(root, issues):
        if not is_landed(root, git(copy, "rev-parse", "HEAD") or "", copy):
            raise Kept("The session is closed. Its copy stays, because not all of it has landed: %s (%s)." % (copy, branch))
        # --force only for what a test run left: everything else was just looked for
        if git(root, "worktree", "remove", "--force", copy) is None:
            raise Kept("The session is closed. Its copy could not be removed: %s (%s)." % (copy, branch))
    return "The session is closed, and its conversation is kept. No copy of its work is left."


# --- the copies ----------------------------------------------------------------------------------

def told(branch, base):
    return "Work in a worktree of your own, on a branch cut from the newest `%s`: `%s`. Never in the main folder." % (base, branch)


def base_branch(root):
    """The remote's own, else main or master."""
    return git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD") or \
        next((b for b in ("main", "master") if git(root, "rev-parse", "--verify", "-q", b)), "main")


def is_base_new(root):
    """Was the base brought up to date just now? A project with no remote has nothing newer than what stands here."""
    remotes = git(root, "remote")
    return remotes == "" or remotes is not None and git(root, "fetch", "-q", "origin") is not None


def all_of(root):
    ran = subprocess.run(["git", "-C", root, "worktree", "list", "--porcelain"], capture_output=True, text=True)
    return [l[len("worktree "):] for l in ran.stdout.splitlines() if l.startswith("worktree ")] or [root]


@contextlib.contextmanager
def landed_in(root, onto, commit):
    folder = tempfile.mkdtemp(prefix="garura-check-")
    tree = os.path.join(folder, "tree")
    try:
        made = subprocess.run(["git", "-C", root, "worktree", "add", "-q", "--detach", tree, onto], capture_output=True, text=True)
        if made.returncode != 0:
            raise Kept("A copy to check the work in could not be made: %s" % made.stderr.strip()[:300])
        merged = subprocess.run(["git", "-C", tree, "merge", "--no-commit", "--no-ff", "-q", commit], capture_output=True, text=True)
        if merged.returncode != 0:
            raise Conflict(merged.stdout.strip()[:300])
        for part in INSTALLED:
            to = os.path.join(tree, part)
            # a branch can hold a link in place of a folder: what it leads to is outside this copy, and is never written
            if os.path.isdir(os.path.join(root, part)) and not os.path.lexists(to) and \
                    os.path.realpath(os.path.dirname(to)) == os.path.join(os.path.realpath(tree), os.path.dirname(part)):
                shutil.copytree(os.path.join(root, part), to, symlinks=True)
        yield tree
    finally:
        subprocess.run(["git", "-C", root, "worktree", "remove", "--force", tree], capture_output=True)
        shutil.rmtree(folder, ignore_errors=True)


def main(argv=None, run=default_run):
    p = argparse.ArgumentParser(description="A worker's session and its copy of the code.")
    p.add_argument("do", choices=("clear",))
    p.add_argument("--session", required=True)
    p.add_argument("--issues", nargs="+", required=True)
    p.add_argument("--project", default=".")
    a = p.parse_args(argv)
    try:
        out = {"ok": True, "plain": clear(a.session, os.path.realpath(a.project), [n.lstrip("#") for n in a.issues], run)}
    except Kept as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
