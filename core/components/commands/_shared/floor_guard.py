#!/usr/bin/env python3
"""The floor guard: look for the five weakening moves of the quality floor in a change.

Usage:
    python3 floor_guard.py --base <commit> [--repo .] [--bar fixed] [--out <file>]
    python3 floor_guard.py --diff-file change.diff [--bar fixed]

`--base` reads the diff from <commit> to the working tree, plus every untracked file
(`--start-head` is the same flag). `--diff-file` reads a unified diff from a file.

An agent that meets a red check takes the cheapest road to green. The quality floor rule
(standards/rules/quality-floor.md, "The five weakening moves") names the roads; this script
looks for each in the lines the change adds or removes. Each finding names its move and its kind:

  move 1 threshold   kind threshold: a number for coverage, a budget, a minimum or a fail-under
                     value lowered; a strict setting turned off; a lint rule moved from "error" to
                     "warn" or "off"; a line taken out of CONSTRAINTS.md outside its Exceptions
                     table. kind bar: with `--bar fixed` (fix-work), any change to CONSTRAINTS.md
  move 2 test        kind skip: a skip, an "only" or a disabled mark added; kind deleted-test: a
                     test file deleted; kind assertions: a test file that loses more assertion
                     lines than it gains. An assertion moved to another test file or to a test
                     helper in the same change is not lost: a removed line is matched with the same
                     line (spaces aside) added in any test file, each added line once
  move 3 silence     kind suppression: a new suppression comment (noqa, type: ignore, ts-ignore,
                     eslint-disable, pragma: no cover, istanbul or c8 ignore, nolint, nosec, ...)
  move 4 unfinished  kind stub: a stub that throws "not implemented", an empty catch, an except
                     that only passes, a TODO, FIXME or XXX comment added outside the tests
  move 5 exception   kind exception: a row added to the Exceptions table of CONSTRAINTS.md

Never read: the files Garura's own install laid (garura_install.py); the answer then holds one line,
"not_reviewed": "3 files of the Garura install are not reviewed". Nor lines under .garura/ (the product model, the design, the
plan and the run's own records), except the quality bar itself, <arch>/CONSTRAINTS.md, and the added lines of Markdown files
other than CONSTRAINTS.md (documents, not code).

Tightening is silent; only a loosening is a finding. The answer is one line of JSON:
    {"ok": false, "findings": [{"move": 3, "name": "silence", "kind": "suppression",
                                "file": "src/a.py", "line": 12, "text": "x = y  # type: ignore"}]}
Exit 0 clean, 1 a weakening move found (stop), 2 the change cannot be read: no git, no such
commit (never read a 2 as a 0).

Used by build-work (each task), fix-work (`--bar fixed`) and review-work. Python 3, standard
library only.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import garura_install  # noqa: E402
import places  # noqa: E402
import where  # noqa: E402
from git_plain import PLAIN, names  # noqa: E402

NAMES = {1: "threshold", 2: "test", 3: "silence", 4: "unfinished", 5: "exception"}
SKIP_PATHS = (".garura/",)
BAR = places.anywhere("constraints")  # every product's quality bar, which is read although it sits under .garura/
TEST_PATH = re.compile(
    r"(?:^|/)(?:tests?|__tests__|spec|specs)/"            # a tests/, test/, __tests__/ or spec/ folder
    r"|(?:^|/)test_[^/]+$"                                # test_booking.py
    r"|_test\.[A-Za-z]{1,5}$"                             # booking_test.go
    r"|\.(?:test|spec)\.[A-Za-z]{1,5}$"                   # booking.test.ts, booking.spec.js
    r"|(?:^|/)[A-Z][A-Za-z0-9]*Tests?\.[A-Za-z]{1,6}$")   # BookingTest.java, BookingTests.cs

# A skip that is a skip wherever it stands.
SKIP_MARK = re.compile(
    r"@pytest\.mark\.(skip|xfail)\b|@unittest\.(skip|expectedFailure)\b|\bpytest\.skip\(|"
    r"\b(it|test|describe|context)\.(skip|only|todo)\(|\b(xit|xtest|xdescribe|fit|fdescribe)\(|"
    r"\bt\.Skip(Now|f)?\(|@Disabled\b|@Ignore\b|\[Ignore\]|\[Fact\(Skip\s*=|#\[ignore\]")
# A skip only inside a test file (in code these words mean other things).
SKIP_IN_TEST = re.compile(r"\.skip\(|\bskipTest\(|\bpending\(", re.I)
ASSERTION = re.compile(r"\bassert\w*\b|\bexpect\(|\.?\bshould\b|\bt\.(Error|Fatal|Fail)\w*\(|\bAssert\.")
SUPPRESS = re.compile(
    r"#\s*noqa\b|#\s*type:\s*ignore|@ts-(ignore|nocheck|expect-error)|eslint-disable|"
    r"pragma:\s*no\s*cover|istanbul\s+ignore|c8\s+ignore|v8\s+ignore|//\s*nolint|#\s*nosec\b|"
    r"pylint:\s*disable|NOSONAR|stryker\s+disable|@SuppressWarnings|#\[allow\(|#\s*pragma\s+warning\s+disable|"
    r"rubocop:disable|phpcs:ignore|swiftlint:disable", re.I)
STUB = re.compile(
    r"raise\s+NotImplementedError|throw\s+new\s+\w*Error\(\s*['\"`][^'\"`]*not\s+(yet\s+)?implemented|"
    r"\b(todo|unimplemented)!\(|panic\(\s*\"(todo|not implemented)|"
    r"catch\s*(\([^)]*\))?\s*\{\s*\}|\bexcept\b[^:\n]*:\s*pass\s*$", re.I)
TODO_COMMENT = re.compile(r"(?:#|//|/\*|<!--|--)\s*(?:TODO|FIXME|XXX)\b")
EXCEPT_ONLY = re.compile(r"^\s*except\b[^:]*:\s*$")
PASS_ONLY = re.compile(r"^\s*pass\s*$")
THRESHOLD_KEY = re.compile(
    r"(fail[_-]?under|threshold|coverage|min(imum)?[_-]?\w*|budget|max[_-]?\w*warnings?|"
    r"lines|branches|functions|statements|score|limit)\W", re.I)
NUMBER = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)")
STRICT_OFF = re.compile(r"[\"']?(strict\w*|noImplicitAny|warnings[_-]?as[_-]?errors)[\"']?\s*[:=]\s*(false|0|off)\b", re.I)
LINT_LEVEL = re.compile(r"[\"']?([\w@/-]+)[\"']?\s*:\s*\[?\s*[\"']?(error|warn|off|2|1|0)\b", re.I)
LEVEL = {"error": 2, "2": 2, "warn": 1, "1": 1, "off": 0, "0": 0}
FAIL_UNDER = re.compile(r"--cov-fail-under|--fail-under|fail_under|coverageThreshold")


class CannotRead(Exception):
    pass


def is_test(path):
    return bool(TEST_PATH.search(path))


def git(repo, *args):
    try:
        p = subprocess.run(["git", "-C", repo, *PLAIN] + list(args), capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise CannotRead("git is not installed") from exc
    if p.returncode != 0:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def diff_from_git(repo, base):
    git(repo, "rev-parse", "--verify", base + "^{commit}")
    text = git(repo, "diff", "--no-color", "--unified=0", base)
    for path in names(git(repo, "ls-files", "-z", "--others", "--exclude-standard")):
        try:
            with open(os.path.join(repo, path), encoding="utf-8", errors="strict") as fh:
                body = fh.read().splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        text += "\ndiff --git a/%s b/%s\nnew file mode 100644\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1,%d @@\n" % (
            path, path, path, len(body))
        text += "".join("+%s\n" % ln for ln in body)
    return text


def parse_diff(text):
    """{path: {"added": [(no, text)], "removed": [(no, text)], "deleted": bool, "new_lines": {no: text}}}."""
    files, current, old_no, new_no = {}, None, 0, 0
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*?) b/(.*)$", line)
            current = m.group(2) if m else None
            if current is not None:
                files[current] = {"added": [], "removed": [], "deleted": False, "new_lines": {}}
            continue
        if current is None:
            continue
        if line.startswith("deleted file mode"):
            files[current]["deleted"] = True
        elif line.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)", line)
            old_no, new_no = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        elif line.startswith("+++") or line.startswith("---"):
            continue
        elif line.startswith("+"):
            files[current]["added"].append((new_no, line[1:]))
            files[current]["new_lines"][new_no] = line[1:]
            new_no += 1
        elif line.startswith("-"):
            files[current]["removed"].append((old_no, line[1:]))
            old_no += 1
        else:
            files[current]["new_lines"][new_no] = line[1:]
            old_no += 1
            new_no += 1
    return files


def key_of(line):
    m = re.match(r"\s*[\"']?([\w.@/-]+)[\"']?\s*[:=]", line)
    return m.group(1) if m else None


def threshold_findings(path, f):
    out, removed = [], {}
    for _, text in f["removed"]:
        k = key_of(text)
        if k:
            removed.setdefault(k, text)
    for no, text in f["added"]:
        k = key_of(text)
        if STRICT_OFF.search(text):
            out.append((1, "threshold", path, no, text))
            continue
        if not k or k not in removed:
            continue
        old = removed[k]
        lv_new, lv_old = LINT_LEVEL.search(text), LINT_LEVEL.search(old)
        if lv_new and lv_old and LEVEL.get(lv_new.group(2).lower(), 2) < LEVEL.get(lv_old.group(2).lower(), 0):
            out.append((1, "threshold", path, no, text))
            continue
        if THRESHOLD_KEY.search(k + " "):
            n_new, n_old = NUMBER.findall(text), NUMBER.findall(old)
            if n_new and n_old and float(n_new[0]) < float(n_old[0]):
                out.append((1, "threshold", path, no, text))
    if not any(FAIL_UNDER.search(a) for _, a in f["added"]):
        for no, text in f["removed"]:
            if FAIL_UNDER.search(text):
                out.append((1, "threshold", path, no, "removed: " + text.strip()))
    return out


def section_map(text):
    """{line number: section name in lower case} for a Markdown file."""
    out, section = {}, ""
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            section = m.group(1).strip().lower()
        out[i] = section
    return out


def constraints_findings(path, f, new_text, bar):
    """With bar "fixed", any change is a finding. Else move 1 for a line taken out, move 5 for a
    row added under Exceptions."""
    if bar == "fixed":
        if f["added"] or f["removed"] or f["deleted"]:
            return [(1, "bar", path, 0, "CONSTRAINTS.md changed; this change never moves the quality bar")]
        return []
    out = []
    if new_text is not None:
        sections = section_map(new_text)
    else:  # only the diff: the headings its own lines show
        sections, section = {}, ""
        for no in sorted(f["new_lines"]):
            m = re.match(r"^#{1,6}\s+(.*)$", f["new_lines"][no])
            if m:
                section = m.group(1).strip().lower()
            sections[no] = section
    for no, text in f["added"]:
        row = text.strip()
        if sections.get(no) == "exceptions" and row.startswith("|") and \
                not re.match(r"^\|[\s|:-]*\|?\s*$", row) and not re.match(r"(?i)^\|\s*id\s*\|", row):
            out.append((5, "exception", path, no, text))
    added_texts = {t.strip() for _, t in f["added"]}
    for no, text in f["removed"]:
        if text.strip() and text.strip() not in added_texts and not re.match(r"(?i)^last reviewed", text.strip()):
            out.append((1, "threshold", path, no, "removed: " + text.strip()))
    return out


def lost_assertions(files):
    """{test file: (lost, gained)} once every assertion that only moved is taken out. A removed line
    is matched first in its own file, then in the other test files; an added line answers for one
    removed line only."""
    def left(f, side):
        return Counter(" ".join(t.split()) for _, t in f[side] if ASSERTION.search(t))
    tests = {p: f for p, f in files.items() if is_test(p) and not p.startswith(SKIP_PATHS)}
    removed = {p: left(f, "removed") for p, f in tests.items() if not f["deleted"]}
    added = {p: left(f, "added") for p, f in tests.items()}
    for home_first in (True, False):
        for path, lines in removed.items():
            for other, gained in added.items():
                if (other == path) == home_first:
                    moved = lines & gained
                    lines -= moved
                    gained -= moved
    return {p: (sum(removed[p].values()), sum(added[p].values())) for p in removed}


def scan(files, read_new=lambda p: None, bar="guarded"):
    findings = []
    moved = lost_assertions(files)
    for path, f in sorted(files.items()):
        if BAR.match(path) or os.path.basename(path) == "CONSTRAINTS.md" and not path.startswith(SKIP_PATHS):
            findings += constraints_findings(path, f, read_new(path), bar)
            continue
        if path.startswith(SKIP_PATHS):
            continue
        test = is_test(path)
        if f["deleted"] and test:
            findings.append((2, "deleted-test", path, 0, "the test file was deleted"))
            continue
        if path.endswith(".md"):
            continue
        findings += threshold_findings(path, f)
        lost, gained = moved.get(path, (0, 0))
        if lost > gained:
            findings.append((2, "assertions", path, 0, "%d assertion lines removed, %d added" % (lost, gained)))
        added = f["added"]
        for i, (no, text) in enumerate(added):
            if SKIP_MARK.search(text) or (test and SKIP_IN_TEST.search(text)):
                findings.append((2, "skip", path, no, text))
            if SUPPRESS.search(text):
                findings.append((3, "suppression", path, no, text))
            if test:
                continue
            if STUB.search(text) or TODO_COMMENT.search(text):
                findings.append((4, "stub", path, no, text))
            elif EXCEPT_ONLY.match(text) and i + 1 < len(added) and PASS_ONLY.match(added[i + 1][1]):
                findings.append((4, "stub", path, no, text + " / pass"))
    return [{"move": m, "name": NAMES[m], "kind": k, "file": p, "line": n, "text": t.strip()[:200]}
            for m, k, p, n, t in findings]


def own(files, repo, base=None):
    """(the files of the change that are the project's work, how many the Garura install laid)."""
    laid = garura_install.read(repo, base)
    kept = {p: f for p, f in files.items() if not garura_install.ours(p, laid)}
    return kept, len(files) - len(kept)


def emit(result, out):
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Look for the five weakening moves in a change.")
    ap.add_argument("--base", "--start-head", dest="base")
    ap.add_argument("--diff-file")
    where.arguments(ap)
    ap.add_argument("--bar", choices=("guarded", "fixed"), default="guarded",
                    help="fixed: any change to CONSTRAINTS.md is a finding (fix-work)")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        where.folders(a)
        if a.diff_file:
            with open(a.diff_file, encoding="utf-8") as fh:
                text = fh.read()

            def read_new(p):
                return None
        elif a.base:
            text = diff_from_git(a.repo, a.base)

            def read_new(p):
                try:
                    with open(os.path.join(a.repo, p), encoding="utf-8") as fh:
                        return fh.read()
                except OSError:
                    return None
        else:
            raise CannotRead("give --base <commit> or --diff-file <file>")
        files, laid = own(parse_diff(text), a.repo, a.base)
        findings = scan(files, read_new, a.bar)
    except (CannotRead, where.Stop, places.settings.BadSetting, OSError) as exc:
        emit({"ok": False, "cannot_run": str(exc), "findings": []}, a.out)
        return 2
    result = {"ok": not findings, "findings": findings, "files": len(files)}
    emit(dict(result, not_reviewed=garura_install.line(laid)) if laid else result, a.out)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
