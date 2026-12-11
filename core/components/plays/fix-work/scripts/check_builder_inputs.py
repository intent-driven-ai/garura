#!/usr/bin/env python3
"""
check_builder_inputs.py — check that nothing handed to the builder lets it see a test or an eval.

The builder changes the code from its own part (parts/builder.md: the feature, the cause, the
files to change and what the fix changes) and learns from the check only which results still
fail. This script reads every builder contract (contracts/builder-<n>.json) and fails when any
value in it is, or is under, the test writer's part (parts/tests.md), an understanding
(understanding.json, understanding-2.json, ...: it lists the existing tests), harness.json, the
check's records (check/), a test file of harness.test_files or of the understanding's
existing_tests, or a plan's evals folder, or names failure-and-recovery, ice.md or an eval file
(eval.). It then reads the files the contract's inputs name (the builder's part, the
still-failing list) and fails when they hold a test id of harness.tests or of existing_tests, a
test file of existing_tests, or an Expectations section.

The contract's "avoid_paths" may list glob patterns of the project's test folders and test file
names (for example "tests/**" or "**/*.test.ts"), so the builder knows where not to look. They are
patterns, not files, and are allowed; an exact test file path is not.

A new need: when the understanding's outcome is new_need, there is no builder; the check is ok
with the note "new need: nothing fixed" once git shows no test or code file changed since the
start head.

This is /build-work's check_builder_inputs.py with the test writer's part, the understanding and
its existing tests added to what a builder contract may not name.

    python3 check_builder_inputs.py --contracts <W>/contracts/ --harness <W>/harness.json
                                    --out <W>/builder-inputs-check.json
                                    [--understanding <W>/understanding.json] [--repo .]
                                    [--start-head <sha>]

--understanding defaults to understanding.json beside harness.json.
Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import glob
import os
import re
import sys

import fix_work_common as c

SCRIPT = "check_builder_inputs.py"
EVALS = re.compile(r"(^|/)plans/[^/]+/evals(/|$)|(^|/)evals(/|$)")
NAMED = [(re.compile(r"failure-and-recovery", re.I), "the hidden file (failure-and-recovery)"),
         (re.compile(r"(^|[^A-Za-z0-9_-])ice\.md\b", re.I), "an ICE page (ice.md)"),
         (re.compile(r"(^|[/\s])eval\.[^/\s]*"), "an eval file (eval.)")]
UNDERSTANDING = re.compile(r"(^|/)understanding(-\d+)?\.json$")
GLOB_CHARS = set("*?[")


def norm(path):
    return os.path.normpath(path).replace(os.sep, "/")


def under(value, base):
    v, b = norm(os.path.abspath(value)), norm(os.path.abspath(base))
    return v == b or v.startswith(b.rstrip("/") + "/")


def strings(obj, key=None):
    """Every (key, string) in the contract."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, k)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v, key)
    elif isinstance(obj, str):
        yield key, obj


def files_named(value):
    if os.path.isfile(value):
        return [value]
    if os.path.isdir(value):
        return sorted(p for p in glob.glob(os.path.join(value, "**", "*"), recursive=True)
                      if os.path.isfile(p))
    return []


def check(args, understanding):
    h = c.read_json(args.harness, "harness")
    w = os.path.dirname(os.path.abspath(args.harness))
    banned = [(os.path.join(w, "parts", "tests.md"), "the test writer's part"),
              (os.path.join(w, "parts", "tests"), "the test writer's part"),
              (args.harness, "harness.json"),
              (os.path.join(w, "check"), "the check's records")]
    existing = [t for t in (understanding or {}).get("existing_tests") or [] if isinstance(t, dict)]
    test_files = [norm(f) for f in h.get("test_files") or []]
    test_files += [norm(t["file"]) for t in existing if t.get("file")]
    test_ids = [t["id"] for t in h.get("tests") or [] if t.get("id")]
    test_ids += [t["id"] for t in existing if t.get("id")]
    if not os.path.isdir(args.contracts):
        raise c.BadInput(f"the contracts folder {args.contracts} does not exist")
    contracts = sorted(glob.glob(os.path.join(args.contracts, "builder-*.json")))
    problems = []
    if not contracts:
        problems.append("There is no builder contract to check.")
    for path in contracts:
        name = os.path.basename(path)
        contract = c.read_json(path, "builder contract")
        for key, value in strings(contract):
            if key == "avoid_paths":
                if norm(value) in test_files:
                    problems.append(f"{name}: avoid_paths lists the test file {value}; it may list "
                                    f"patterns only.")
                elif not GLOB_CHARS & set(value) and not value.endswith("/"):
                    problems.append(f"{name}: avoid_paths holds {value}, which is not a pattern.")
                continue
            for base, what in banned:
                if under(value, base):
                    problems.append(f"{name}: {key} names {what} ({value}).")
            if UNDERSTANDING.search(norm(value)):
                problems.append(f"{name}: {key} names the understanding ({value}), which lists "
                                f"the existing tests.")
            if norm(value) in test_files or any(under(value, f) for f in test_files):
                problems.append(f"{name}: {key} names the test file {value}.")
            if EVALS.search(norm(value)):
                problems.append(f"{name}: {key} names an evals folder ({value}).")
            for rx, what in NAMED:
                if rx.search(value):
                    problems.append(f"{name}: {key} names {what} ({value}).")
        for key, value in strings(contract.get("inputs") or {}):
            for f in files_named(value):
                if any(under(f, b) for b, _ in banned) or UNDERSTANDING.search(norm(f)):
                    continue
                try:
                    text = c.read_text(f)
                except (c.BadInput, UnicodeDecodeError):
                    continue
                for tid in test_ids:
                    if tid in text:
                        problems.append(f"{name}: {f} holds the test id {tid}.")
                for tf in test_files:
                    if tf in text:
                        problems.append(f"{name}: {f} names the test file {tf}.")
                if c.has_section(text, "expectations"):
                    problems.append(f"{name}: {f} holds an Expectations section.")
    return {"outcome": "fix", "contracts": [os.path.basename(p) for p in contracts],
            "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check what the builder is handed.")
    ap.add_argument("--contracts", required=True)
    ap.add_argument("--harness", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--understanding", default=None)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--start-head", default=None)
    args = ap.parse_args(argv)
    try:
        upath = args.understanding or os.path.join(os.path.dirname(os.path.abspath(args.harness)),
                                                   "understanding.json")
        understanding = c.read_json(upath, "understanding") if os.path.isfile(upath) else None
        if args.understanding and understanding is None:
            raise c.BadInput(f"the understanding {upath} does not exist")
        if understanding is not None and c.outcome_of(upath) == "new_need":
            report = c.new_need_report(args.repo, args.start_head)
        else:
            report = check(args, understanding)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
