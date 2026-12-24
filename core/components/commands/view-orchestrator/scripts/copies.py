#!/usr/bin/env python3
"""A worker's session, and the copy of the code it works in: how each is started, found and cleared. Every other script of this command
asks here, so what changes about where copies are, who makes them and who clears them changes in this file.

    python3 copies.py clear --session <id>      close a worker's session and remove its copy, when nothing unsaved is in it

    sessions(root, run)            the open sessions of the project, as Claude Code lists them, or None when it cannot say
    start(name, brief, root, run)  open a session the person can see, and give its id
    told(branch, base)             what a worker's brief says about its copy: today a worktree, which the worker makes itself
    base_branch(root)              the branch work is cut from and lands on
    all_of(root)                   every copy of the project's code, the main folder first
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


def is_landed(root, commit):
    """Is everything of the commit in the base, and nothing uncommitted beside it? Also after a squash merge, when the base holds the
    change and not the commit: putting the commit on the base then changes nothing."""
    def git(at, *args):
        ran = subprocess.run(["git", "-C", at] + list(args), capture_output=True, text=True)
        return ran.stdout.strip() if ran.returncode == 0 else None
    base = base_branch(root)
    both, now = git(root, "merge-tree", "--write-tree", base, commit), git(root, "rev-parse", base + "^{tree}")
    left = [l for tree in all_of(root) if git(tree, "rev-parse", "HEAD") == commit
            for l in (git(tree, "status", "--porcelain", "--untracked-files=all") or "").splitlines() if "__pycache__/" not in l]
    return both is not None and both == now and not left


def clear(session, root, run=default_run):
    """Its conversation is kept. A copy with something unsaved in it is never removed. Claude Code calls commits unpushed that no remote
    holds, which is so for every squash merge: when all of them are in the base, the copy goes."""
    code, out, err = run(["claude", "rm", session], root)
    said = " ".join((out + " " + err).split())
    discard = re.search(r"--discard-unpushed (([0-9a-f]{40})@\S+)", said)
    if discard and is_landed(root, discard.group(2)):
        code, out, err = run(["claude", "rm", session, "--discard-unpushed", discard.group(1)], root)
        said = " ".join((out + " " + err).split())
    if code != 0 or said.startswith("kept"):
        raise Kept("The session and its copy are still there: %s" % (said[:400] or "Claude Code gave no reason."))
    return "The session is closed and its copy is gone. Its conversation is kept."


# --- the copies ----------------------------------------------------------------------------------

def told(branch, base):
    return "Work in a worktree of your own, on a branch cut from the newest `%s`: `%s`. Never in the main folder." % (base, branch)


def base_branch(root):
    """The remote's own, else main or master."""
    def git(*args):
        return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True).stdout.strip()
    return git("symbolic-ref", "--short", "refs/remotes/origin/HEAD") or next((b for b in ("main", "master") if git("rev-parse", "--verify", "-q", b)), "main")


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
            if os.path.isdir(os.path.join(root, part)) and not os.path.exists(os.path.join(tree, part)):
                shutil.copytree(os.path.join(root, part), os.path.join(tree, part), symlinks=True)
        yield tree
    finally:
        subprocess.run(["git", "-C", root, "worktree", "remove", "--force", tree], capture_output=True)
        shutil.rmtree(folder, ignore_errors=True)


def main(argv=None, run=default_run):
    p = argparse.ArgumentParser(description="A worker's session and its copy of the code.")
    p.add_argument("do", choices=("clear",))
    p.add_argument("--session", required=True)
    p.add_argument("--project", default=".")
    a = p.parse_args(argv)
    try:
        out = {"ok": True, "plain": clear(a.session, a.project, run)}
    except Kept as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
