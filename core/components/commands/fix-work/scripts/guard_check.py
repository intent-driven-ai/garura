#!/usr/bin/env python3
"""Prove that a new test guards code that is already right (S18).

Usage:
    python3 guard_check.py --analysis <W>/analysis.json --cmd "<the focused test command>"
                           --log-dir <W>/checks --out <W>/checks/guard.json [--repo .] [--timeout 900]

There is nothing broken to show first, so the proof goes the other way round. The analysis names one
line that gives the promised behaviour, and what it reads when it is broken:
    "guarded": {"file": "src/refunds.py", "line": 6, "from": "return x * 2", "to": "return x * 3"}
This script runs the test three times:
  green   on the code as it is: it must pass
  copy    in a throwaway copy of the project, unchanged: it must pass there too, or a failure in the
          copy would say nothing
  broken  in the same copy, with that one line broken: it must fail there, at a check
The break is made only in the copy, which is deleted at the end. The copy leaves out .git, caches and
the runs of Garura; folders of installed dependencies that git ignores (node_modules, .venv, venv) are
linked, not copied.

A test that stays green on the broken copy guards nothing, and the check fails. Each run's output is
in <log-dir>/guard-<run>.log. It prints one line of JSON, also kept in --out:
    {"ok": true, "green": "passed", "copy": "passed", "broken": "failed", "break": {...}, "plain": "..."}
Exit 0 the test guards the line, 1 it does not, 2 the check cannot run.

Python 3, standard library only.
"""
import argparse
import os
import shutil
import sys
import tempfile

import run_tests
from fix_common import analysis_of, BadInput, bad, emit, folders, git, git_plain, is_protected, is_test, norm, read_json, where

LINKED = ("node_modules", ".venv", "venv")
LEFT_OUT = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
OURS = (".garura/project", ".claude/worktrees")


def read_lines(repo, path):
    try:
        with open(os.path.join(repo, path), encoding="utf-8", newline="") as fh:
            return fh.read().splitlines(keepends=True)
    except (OSError, UnicodeDecodeError) as exc:
        raise BadInput("the guarded file %s cannot be read: %s" % (path, exc)) from exc


def problems_of(guarded, repo):
    """What is wrong with the break the analysis names. check_analysis.py asks this too."""
    g = guarded if isinstance(guarded, dict) else {}
    path, line, old, new = norm(g.get("file") or ""), g.get("line"), str(g.get("from") or "").strip(), g.get("to")
    if not g.get("file") or not isinstance(line, int) or not old or new is None:
        return ["\"guarded\" needs the file, the line number, what the line reads (\"from\") and what it reads broken (\"to\")."]
    if is_test(path) or is_protected(path) or path.startswith("..") or os.path.isabs(path):
        return ["The guarded line is in %s; name a line of the product's code." % path]
    if not os.path.isfile(os.path.join(repo, path)):
        return ["The guarded file %s does not exist." % path]
    lines = read_lines(repo, path)
    now = lines[line - 1].strip() if 0 < line <= len(lines) else None
    out = []
    if now != old:
        out.append("Line %s of %s reads \"%s\", not \"%s\"." % (line, path, now, old))
    if "\n" in str(new).strip() or "".join(str(new).split()) == "".join(old.split()):
        out.append("The break must change that one line into another one line.")
    return out


def copy_project(repo, to):
    """A copy of the project a test can run in. It never writes to the project."""
    ignored = {norm(p) for p in git_plain.names(git(repo, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"))}
    links = []

    def leave(folder, names):
        rel = os.path.relpath(folder, repo)
        out = set()
        for name in names:
            path = norm(os.path.join(rel, name))
            if name in LEFT_OUT or path in OURS:
                out.add(name)
            elif name in LINKED and path in ignored:
                links.append(path)
                out.add(name)
        return out
    shutil.copytree(repo, to, symlinks=True, ignore=leave)
    for path in links:
        os.symlink(os.path.join(repo, path), os.path.join(to, path))


def break_line(root, g):
    path = os.path.join(root, g["file"])
    lines = read_lines(root, g["file"])
    old = lines[g["line"] - 1]
    body = old.rstrip("\r\n")
    lines[g["line"] - 1] = body[:len(body) - len(body.lstrip())] + str(g["to"]).strip() + old[len(body):]
    later = os.stat(path).st_mtime + 5  # a compiled file of the run before must not be taken for this one
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(lines))
    os.utime(path, (later, later))


def run(args):
    repo = os.path.realpath(args.repo)
    guarded = analysis_of(args.analysis).get("guarded")
    wrong = problems_of(guarded, repo)
    if wrong:
        raise BadInput(" ".join(wrong))
    if repo in args.cmd:
        raise BadInput("the test command names this project's own folder, so it would not run in the copy; write it from the project's root")

    def test(name, root, expect):
        log = os.path.join(args.log_dir, "guard-%s.log" % name)
        return run_tests.run(argparse.Namespace(cmd=args.cmd, repo=root, timeout=args.timeout, log=log, expect=expect,
                                                says=None))["result"]
    out = {"ok": False, "green": test("green", repo, "pass"), "copy": None, "broken": None, "break": guarded}
    if out["green"] == "failed":
        return dict(out, plain="The test fails on the code as it is, so the behaviour itself is wrong, or the test is. When "
                               "the behaviour is wrong, take the finding as wrong behaviour: findings.py take --kind behaviour.")
    if out["green"] != "passed":
        return dict(out, plain="No test ran on the code as it is.")
    folder = tempfile.mkdtemp(prefix="garura-guard-")
    try:
        root = os.path.join(os.path.realpath(folder), os.path.basename(repo))
        copy_project(repo, root)
        out["copy"] = test("copy", root, "pass")
        if out["copy"] != "passed":
            return dict(out, plain="The test passes here and not in an unchanged copy of the project, so a failure in the copy "
                                   "would prove nothing. It leans on something outside the project's files.")
        break_line(root, guarded)
        out["broken"] = test("broken", root, "fail")
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    line = "%s:%s" % (guarded["file"], guarded["line"])
    if out["broken"] == "failed":
        return dict(out, ok=True, plain="The test passes on the code as it is, and fails when the line at %s is broken." % line)
    if out["broken"] == "passed":
        return dict(out, plain="The test stays green with the line at %s broken, so it does not guard the behaviour. Write the "
                               "test again, or name the line that gives the behaviour." % line)
    return dict(out, plain="With the line at %s broken, the code did not run at all, so the test never reached its check. Name "
                           "a break that still runs." % line)


def main(argv=None):
    p = argparse.ArgumentParser(description="Prove that a new test guards code that is already right.")
    for name in ("analysis", "cmd", "log-dir", "out"):
        p.add_argument("--" + name, required=True)
    where.arguments(p)
    p.add_argument("--timeout", type=int, default=900)
    args = p.parse_args(argv)
    try:
        folders(args)
        return emit(run(args), args.out)
    except (BadInput, OSError, shutil.Error) as exc:
        return bad("guard_check.py", exc)


if __name__ == "__main__":
    sys.exit(main())
