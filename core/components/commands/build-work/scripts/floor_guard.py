#!/usr/bin/env python3
"""The floor guard: look for the five weakening moves of the quality floor in a diff (S6).

Usage:
    python3 floor_guard.py --base <commit> [--repo .]       the diff from <commit> to the working
                                                           tree, plus every untracked file
    python3 floor_guard.py --diff-file change.diff         a unified diff read from a file

An agent that meets a red check takes the cheapest road to green. The quality floor rule
(standards/rules/quality-floor.md, "The five weakening moves") names the roads; this script
looks for each in the lines the change adds or removes:

  1 threshold   a number for coverage, a budget, a minimum or a fail-under value lowered; a
                strict setting turned off; a lint rule moved from "error" to "warn" or "off";
                a line taken out of CONSTRAINTS.md outside its Exceptions table
  2 test        a skip, an "only" or a disabled mark added to a test; a test file deleted; a
                test file that loses more assertions than it gains
  3 silence     a new suppression comment (noqa, type: ignore, ts-ignore, eslint-disable,
                pragma: no cover, istanbul or c8 ignore, nolint, nosec, pylint: disable, ...)
  4 unfinished  a stub that throws "not implemented", an empty catch, an except that only
                passes, a TODO, FIXME or XXX added outside the tests
  5 exception   a row added to the Exceptions table of CONSTRAINTS.md

Lines under tasks/ and .garura/ are never read: they are the plan and the run's own records.

Tightening is silent; only a loosening is a finding. The answer is one line of JSON:
    {"ok": false, "findings": [{"move": 3, "name": "silence", "file": "src/a.py", "line": 12,
                                "text": "x = y  # type: ignore"}]}
Exit 0 clean, 1 a weakening move found (stop the task), 2 the diff cannot be read (never read
a 2 as a 0).

Python 3, standard library only.
"""

import argparse
import json
import os
import re
import subprocess
import sys

NAMES = {1: "threshold", 2: "test", 3: "silence", 4: "unfinished", 5: "exception"}
SKIP_PATHS = ("tasks/", ".garura/")
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|specs)/|(^|/)test_[^/]+\.py$|_test\.(py|go)$|"
                       r"\.(test|spec)\.[jt]sx?$|Test\.java$|Tests?\.cs$")

SKIP_MARK = re.compile(
    r"@pytest\.mark\.(skip|xfail)\b|@unittest\.(skip|expectedFailure)\b|\bpytest\.skip\(|"
    r"\b(it|test|describe|context)\.(skip|only|todo)\(|\b(xit|xtest|xdescribe|fit|fdescribe)\(|"
    r"\bt\.Skip(Now|f)?\(|@Disabled\b|@Ignore\b|\[Ignore\]|\[Fact\(Skip\s*=|#\[ignore\]")
ASSERTION = re.compile(r"\bassert\w*\b|\bexpect\(|\bshould\b|\bt\.(Error|Fatal|Fail)\w*\(|\bAssert\.")
SUPPRESS = re.compile(
    r"#\s*noqa\b|#\s*type:\s*ignore|@ts-(ignore|nocheck|expect-error)|eslint-disable|"
    r"pragma:\s*no\s*cover|istanbul\s+ignore|c8\s+ignore|v8\s+ignore|//\s*nolint|#\s*nosec\b|"
    r"pylint:\s*disable|NOSONAR|stryker\s+disable|@SuppressWarnings|#\[allow\(|#\s*pragma\s+warning\s+disable|"
    r"rubocop:disable|phpcs:ignore|swiftlint:disable")
STUB = re.compile(
    r"raise\s+NotImplementedError|throw\s+new\s+\w*Error\(\s*['\"`][^'\"`]*not\s+(yet\s+)?implemented|"
    r"\b(todo|unimplemented)!\(|panic\(\s*\"(todo|not implemented)|"
    r"catch\s*(\([^)]*\))?\s*\{\s*\}|\bexcept\b[^:\n]*:\s*pass\b|(#|//|/\*)\s*(TODO|FIXME|XXX)\b", re.I)
EXCEPT_ONLY = re.compile(r"^\s*except\b[^:]*:\s*$")
THRESHOLD_KEY = re.compile(
    r"(fail[_-]?under|threshold|coverage|min(imum)?[_-]?\w*|budget|max[_-]?\w*warnings?|"
    r"lines|branches|functions|statements|score|limit)\W", re.I)
NUMBER = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)")
STRICT_OFF = re.compile(r"[\"']?(strict\w*|noImplicitAny|warnings[_-]?as[_-]?errors)[\"']?\s*[:=]\s*(false|0|off)\b", re.I)
LINT_LEVEL = re.compile(r"[\"']?([\w@/-]+)[\"']?\s*:\s*\[?\s*[\"']?(error|warn|off|2|1|0)\b", re.I)
LEVEL = {"error": 2, "2": 2, "warn": 1, "1": 1, "off": 0, "0": 0}


class CannotRead(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRead("git %s: %s" % (" ".join(args), p.stderr.strip() or "failed"))
    return p.stdout


def diff_from_git(repo, base):
    text = git(repo, "diff", "--no-color", "--unified=0", base)
    for path in git(repo, "ls-files", "--others", "--exclude-standard").splitlines():
        full = os.path.join(repo, path)
        try:
            with open(full, encoding="utf-8", errors="strict") as fh:
                body = fh.read().splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        text += "\ndiff --git a/%s b/%s\nnew file mode 100644\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1,%d @@\n" % (
            path, path, path, len(body))
        text += "".join("+%s\n" % ln for ln in body)
    return text


def parse_diff(text):
    """{path: {"added": [(line no, text)], "removed": [(line no, text)], "deleted": bool}}."""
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
    out = []
    removed = {}
    for _, text in f["removed"]:
        k = key_of(text)
        if k:
            removed.setdefault(k, text)
    for no, text in f["added"]:
        k = key_of(text)
        if STRICT_OFF.search(text):
            out.append((1, path, no, text))
            continue
        if not k or k not in removed:
            continue
        old = removed[k]
        lv_new, lv_old = LINT_LEVEL.search(text), LINT_LEVEL.search(old)
        if lv_new and lv_old and LEVEL.get(lv_new.group(2).lower(), 2) < LEVEL.get(lv_old.group(2).lower(), 0):
            out.append((1, path, no, text))
            continue
        if THRESHOLD_KEY.search(k + " "):
            n_new, n_old = NUMBER.findall(text), NUMBER.findall(old)
            if n_new and n_old and float(n_new[0]) < float(n_old[0]):
                out.append((1, path, no, text))
    for no, text in f["removed"]:
        if re.search(r"--cov-fail-under|--fail-under|fail_under|coverageThreshold", text) and \
                not any(re.search(r"--cov-fail-under|--fail-under|fail_under|coverageThreshold", a) for _, a in f["added"]):
            out.append((1, path, no, "removed: " + text.strip()))
    return out


def constraints_findings(path, f, new_text):
    """Move 1 for a line taken out of CONSTRAINTS.md, move 5 for a row added under Exceptions."""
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
        if sections.get(no) == "exceptions" and text.strip().startswith("|") and \
                not re.match(r"^\|[\s|:-]*\|?\s*$", text.strip()) and not re.match(r"(?i)^\|\s*id\s*\|", text.strip()):
            out.append((5, path, no, text))
    added_texts = {t.strip() for _, t in f["added"]}
    for no, text in f["removed"]:
        if text.strip() and text.strip() not in added_texts and not re.match(r"(?i)^last reviewed", text.strip()):
            out.append((1, path, no, "removed: " + text.strip()))
    return out


def section_map(text):
    """{line number: section name in lower case} for a markdown file."""
    out, section = {}, ""
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^#{1,6}\s+(.*)$", line)
        if m:
            section = m.group(1).strip().lower()
        out[i] = section
    return out


def scan(files, read_new=lambda p: None):
    findings = []
    for path, f in sorted(files.items()):
        if path.startswith(SKIP_PATHS):
            continue
        is_test = bool(TEST_PATH.search(path))
        if os.path.basename(path) == "CONSTRAINTS.md":
            findings += constraints_findings(path, f, read_new(path))
            continue
        if f["deleted"] and is_test:
            findings.append((2, path, 0, "the test file was deleted"))
            continue
        findings += threshold_findings(path, f)
        added_asserts = sum(1 for _, t in f["added"] if ASSERTION.search(t))
        removed_asserts = sum(1 for _, t in f["removed"] if ASSERTION.search(t))
        if is_test and removed_asserts > added_asserts:
            findings.append((2, path, 0, "%d assertions removed, %d added" % (removed_asserts, added_asserts)))
        added = f["added"]
        for i, (no, text) in enumerate(added):
            if SKIP_MARK.search(text):
                findings.append((2, path, no, text))
            if SUPPRESS.search(text):
                findings.append((3, path, no, text))
            if not is_test and STUB.search(text):
                findings.append((4, path, no, text))
            elif not is_test and EXCEPT_ONLY.match(text) and i + 1 < len(added) and \
                    re.match(r"^\s*pass\s*$", added[i + 1][1]):
                findings.append((4, path, no, text + " / pass"))
    return [{"move": m, "name": NAMES[m], "file": p, "line": n, "text": t.strip()[:200]}
            for m, p, n, t in findings]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Look for the five weakening moves in a diff.")
    ap.add_argument("--base")
    ap.add_argument("--diff-file")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    try:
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
        findings = scan(parse_diff(text), read_new)
    except (CannotRead, OSError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc), "findings": []}))
        return 2
    print(json.dumps({"ok": not findings, "findings": findings}))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
