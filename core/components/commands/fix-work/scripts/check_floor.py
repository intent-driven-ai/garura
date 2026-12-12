#!/usr/bin/env python3
"""The floor guard: find the moves that weaken the quality bar in what changed since the start.

Usage:
    python3 check_floor.py --start-head <sha> [--repo .] [--out <file>]

It reads the diff against the start commit plus the untracked files, and looks for the five
weakening moves of the quality floor (context: standards/rules/quality-floor.md):
  suppression   a new suppression comment (# noqa, # type: ignore, @ts-ignore, eslint-disable,
                pragma: no cover, istanbul ignore, nosec, @SuppressWarnings, //nolint)
  stub          new unfinished work: raise NotImplementedError, throw "Not implemented", an
                empty catch or "except: pass", a new TODO or FIXME
  skip          a test skipped or disabled (skip, xit, xdescribe, it.todo, t.Skip, @Disabled,
                @Ignore, skipTest)
  deleted-test  a test file removed
  assertions    a test file that stayed lost more assertion lines than it gained
  bar           CONSTRAINTS.md changed (a fix never changes the quality bar)

It prints one line of JSON and exits 0 when clean, 1 on a violation, 2 when it cannot run (no
git, no start commit). A 2 is never a pass.

Python 3, standard library only.
"""
import argparse
import os
import re
import sys

from fix_common import BadInput, bad, changes, emit, git, is_test, norm

SUPPRESSION = re.compile(
    r"#\s*noqa\b|#\s*type:\s*ignore|@ts-(?:ignore|nocheck|expect-error)|eslint-disable"
    r"|pragma:\s*no\s*cover|istanbul\s+ignore|c8\s+ignore|#\s*nosec\b|@SuppressWarnings"
    r"|//\s*nolint|#\s*pylint:\s*disable|rubocop:disable", re.I)
STUB = re.compile(
    r"raise\s+NotImplementedError|throw\s+new\s+Error\(\s*['\"`]not\s+implemented"
    r"|catch\s*(?:\([^)]*\))?\s*\{\s*\}|except[^:\n]*:\s*pass\s*$"
    r"|todo!\(\)|unimplemented!\(\)", re.I)
TODO_COMMENT = re.compile(r"(?:#|//|/\*|<!--|--)\s*(?:TODO|FIXME|XXX)\b")
EXCEPT_ALONE = re.compile(r"^\s*except\b[^:]*:\s*$")
PASS_ALONE = re.compile(r"^\s*pass\s*$")
SKIP = re.compile(
    r"@pytest\.mark\.(?:skip|xfail)|@unittest\.skip|\.skip\(|\bx(?:it|describe|test)\(|\bit\.todo\("
    r"|\bt\.Skip(?:Now|f)?\(|@Disabled\b|@Ignore\b|skipTest\(|\bpending\(", re.I)
ASSERTION = re.compile(r"\bassert\w*\b|\bexpect\(|\.should\b|\bt\.(?:Error|Fatal|Fail)|\bassertThat\(")


def diff_lines(repo, start, changed):
    """{path: (added lines, removed lines)} for every changed path."""
    out = {path: ([], []) for path in changed}
    current = None
    for line in git(repo, "diff", "--unified=0", "--no-renames", "--no-color", start).splitlines():
        if line.startswith("+++ "):
            name = line[4:]
            current = norm(name[2:]) if name.startswith("b/") else None
        elif line.startswith("--- "):
            name = line[4:]
            if name.startswith("a/"):
                current = norm(name[2:])
        elif current in out and line.startswith("+") and not line.startswith("+++"):
            out[current][0].append(line[1:])
        elif current in out and line.startswith("-") and not line.startswith("---"):
            out[current][1].append(line[1:])
    for path, status in changed.items():
        full = os.path.join(repo, path)
        if status == "A" and not out[path][0] and os.path.isfile(full):
            try:
                with open(full, encoding="utf-8") as fh:
                    out[path] = (fh.read().splitlines(), [])
            except (OSError, UnicodeDecodeError):
                pass
    return out


def check(args):
    changed = changes(args.repo, args.start_head)
    lines = diff_lines(args.repo, args.start_head, changed)
    found = []

    def hit(kind, path, text):
        found.append({"kind": kind, "path": path, "line": text.strip()[:160]})

    for path, status in sorted(changed.items()):
        if path.startswith(".garura/project/issues/"):
            continue
        added, removed = lines.get(path, ([], []))
        if path == "CONSTRAINTS.md":
            hit("bar", path, "CONSTRAINTS.md changed")
        if status == "D" and is_test(path):
            hit("deleted-test", path, "the test file was removed")
            continue
        if path.endswith(".md"):
            continue
        for i, text in enumerate(added):
            if SUPPRESSION.search(text):
                hit("suppression", path, text)
            if STUB.search(text) or TODO_COMMENT.search(text):
                hit("stub", path, text)
            if EXCEPT_ALONE.match(text) and i + 1 < len(added) and PASS_ALONE.match(added[i + 1]):
                hit("stub", path, text + " pass")
            if is_test(path) and SKIP.search(text):
                hit("skip", path, text)
        if is_test(path) and status == "M":
            lost = sum(1 for t in removed if ASSERTION.search(t))
            gained = sum(1 for t in added if ASSERTION.search(t))
            if lost > gained:
                hit("assertions", path, "%d assertion lines removed, %d added" % (lost, gained))
    return {"ok": not found, "violations": found, "files": len(changed)}


def main(argv=None):
    p = argparse.ArgumentParser(description="The floor guard for a fix.")
    p.add_argument("--start-head", required=True)
    p.add_argument("--repo", default=".")
    p.add_argument("--out")
    args = p.parse_args(argv)
    try:
        return emit(check(args), args.out)
    except BadInput as exc:
        return bad("check_floor.py", exc)


if __name__ == "__main__":
    sys.exit(main())
