#!/usr/bin/env python3
"""
check_understanding.py — check the test writer's understanding of the defect before anything is
fixed.

The understanding (understanding.json and its two parts) is what the whole fix rests on: the
feature the defect breaks, the root cause, the tests that already exist and why they pass, and the
files to change. This script is ok only when:
  - outcome is "fix" with a feature id that the spine's features hold, or "new_need" with a
    non-empty new_need text;
  - for a fix: the cause names a file that exists, a non-empty logic and a non-empty why, and the
    logic and the why do not copy the report (neither shares a run of 12 words with it);
  - for a fix: every existing test has an id or a file, and a why_it_passes;
  - for a fix: files_to_change is not empty and each file exists;
  - for a fix: parts/builder.md exists and names no id or file of existing_tests, no test file
    (test_..., ....test.x, ..._test.x, ....spec.x), no Expectation heading and no numbered steps
    list; parts/tests.md exists and holds at least one "## Wrong result <n>" heading;
  - sources is not empty and every entry has a part and a source;
  - every open point has a memory_update.

    python3 check_understanding.py --understanding <W>/understanding.json --parts <W>/parts/
                                   --spine .garura/product/product-os/_spine.yaml --repo .
                                   --report <W>/report.md --out <W>/understanding-check.json

The spine is read without PyYAML: the ids of the "- id:" entries under its top-level features key.
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import os
import re
import sys

import fix_work_common as c

SCRIPT = "check_understanding.py"
RUN = 12
WORD = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")
TEST_FILE = re.compile(
    r"(?:^|[\s/`'\"(\[])(test_[\w.-]+)"            # test_discount.py, test_total
    r"|([\w./-]+\.test\.[A-Za-z]{1,5})\b"           # cart.test.ts
    r"|([\w./-]+_test\.[A-Za-z]{1,5})\b"            # cart_test.go
    r"|([\w./-]*spec\.[A-Za-z]{1,5})\b")            # cart.spec.js
EXPECTATION_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+.*\bexpectations?\b", re.I | re.M)
EXPECTATION_LABEL = re.compile(r"^\s*(?:\*\*)?expectations?(?:\*\*)?\s*:\s*(?:\*\*)?\s*$",
                               re.I | re.M)
NUMBERED = re.compile(r"^\s*\d+[.)]\s+\S", re.M)


def spine_features(path):
    """{feature id: doc} of the spine's top-level features list."""
    text = c.read_text(path, "spine")
    out, inside, current = {}, False, None
    for line in text.splitlines():
        if re.match(r"^[A-Za-z_]", line):
            inside = line.rstrip() == "features:"
            current = None
            continue
        if not inside:
            continue
        m = re.match(r"^- id:\s*['\"]?([^'\"\s#]+)", line)
        if m:
            current = m.group(1)
            out[current] = None
            continue
        d = re.match(r"^\s+doc:\s*['\"]?([^'\"#]+?)['\"]?\s*$", line)
        if d and current:
            out[current] = d.group(1)
    return out


def words(text):
    return WORD.findall((text or "").lower())


def runs(tokens, n=RUN):
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def copies(text, report_runs):
    """The first 12-word run the text shares with the report, or None."""
    for r in runs(words(text)):
        if r in report_runs:
            return " ".join(r)
    return None


def blank(v):
    return not str(v or "").strip()


def exists(repo, path):
    return not blank(path) and os.path.exists(os.path.join(repo, path))


def check_builder_part(text, existing):
    problems = []
    for t in existing:
        for key in ("id", "file"):
            v = str(t.get(key) or "").strip()
            if v and v in text:
                problems.append(f"The builder's part names the existing test's {key} {v}.")
        f = str(t.get("file") or "").strip()
        base = os.path.basename(f)
        if base and base != f and base in text:
            problems.append(f"The builder's part names the existing test file {base}.")
    named = sorted({next(g for g in m.groups() if g) for m in TEST_FILE.finditer(text)})
    for n in named:
        problems.append(f"The builder's part names a test file ({n}).")
    if EXPECTATION_HEADING.search(text) or EXPECTATION_LABEL.search(text):
        problems.append("The builder's part holds an Expectation heading.")
    if NUMBERED.search(text):
        problems.append("The builder's part holds a numbered steps list; it says what the fix "
                        "changes, not the steps to take.")
    return problems


def check(args):
    u = c.read_json(args.understanding, "understanding")
    repo = args.repo
    problems = []
    outcome = u.get("outcome")
    feature = u.get("feature") or {}
    report = {"outcome": outcome, "feature": feature.get("id") if isinstance(feature, dict) else None}

    if outcome == "new_need":
        if blank(u.get("new_need")):
            problems.append("The outcome is a new need, but new_need says nothing.")
    elif outcome == "fix":
        features = spine_features(args.spine)
        fid = feature.get("id") if isinstance(feature, dict) else None
        if blank(fid):
            problems.append("The outcome is a fix, but no feature of the product model is named.")
        elif fid not in features:
            problems.append(f"The feature {fid} is not in the spine's features.")

        cause = u.get("cause") or {}
        if blank(cause.get("file")):
            problems.append("The cause names no file.")
        elif not exists(repo, cause.get("file")):
            problems.append(f"The cause names the file {cause.get('file')}, which does not exist.")
        for key in ("logic", "why"):
            if blank(cause.get(key)):
                problems.append(f"The cause has no {key}.")
        if args.report is None:
            problems.append("No report was given, so the cause cannot be compared with it.")
        else:
            report_runs = runs(words(c.read_text(args.report, "report")))
            for key in ("logic", "why"):
                hit = copies(cause.get(key), report_runs)
                if hit:
                    problems.append(f"The cause's {key} copies the report (\"{hit}\").")

        existing = [t for t in u.get("existing_tests") or [] if isinstance(t, dict)]
        for i, t in enumerate(existing, 1):
            name = t.get("id") or t.get("file") or f"number {i}"
            if blank(t.get("id")) and blank(t.get("file")):
                problems.append(f"Existing test {i} has no id and no file.")
            if blank(t.get("why_it_passes")):
                problems.append(f"The existing test {name} has no why_it_passes.")

        files = u.get("files_to_change") or []
        if not files:
            problems.append("files_to_change is empty.")
        for f in files:
            if not exists(repo, f):
                problems.append(f"The file to change {f} does not exist.")

        builder = os.path.join(args.parts, "builder.md")
        if not os.path.isfile(builder):
            problems.append("There is no builder's part (parts/builder.md).")
        else:
            problems += check_builder_part(c.read_text(builder), existing)
        tests = os.path.join(args.parts, "tests.md")
        if not os.path.isfile(tests):
            problems.append("There is no test writer's part (parts/tests.md).")
        elif not c.wrong_results(c.read_text(tests)):
            problems.append("The test writer's part holds no \"## Wrong result <n>\" heading.")
    else:
        problems.append(f"The outcome is {outcome!r}; it must be fix or new_need.")

    sources = u.get("sources") or []
    if not sources:
        problems.append("The understanding names no source.")
    for i, s in enumerate(sources, 1):
        if not isinstance(s, dict) or blank(s.get("part")) or blank(s.get("source")):
            problems.append(f"Source entry {i} is empty or lacks a part or a source.")
    for i, o in enumerate(u.get("open") or [], 1):
        point = (o or {}).get("point") if isinstance(o, dict) else None
        if not isinstance(o, dict) or blank(o.get("memory_update")):
            problems.append(f"The open point {point or i} has no memory_update.")

    report["found_on_the_way"] = list(u.get("found_on_the_way") or [])
    report["problems"] = problems
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the understanding of a defect.")
    ap.add_argument("--understanding", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--spine", default=".garura/product/product-os/_spine.yaml")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--report", default=None)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
