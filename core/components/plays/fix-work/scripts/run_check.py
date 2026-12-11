#!/usr/bin/env python3
"""
run_check.py — the separate check: run the project's tests and keep the record.

The check is never the builder. It runs the project's own test command (harness.json's
test_command, in its cwd, with a time limit), reads the JUnit XML report the command writes, and
keeps one record for each run: each test's result (pass, fail, error, skipped or missing), each
test file's fingerprint (sha256), the git HEAD, and the code files changed against HEAD outside
the test files (with their fingerprints), so a later check can see when code was first written.
It changes no file except its own records and the report the command writes.

Runs:
  baseline  before any new test: the project's earlier tests and their results, in
            check/baseline.json
  first     the new and corrected tests are written; each must fail. A harness test that
            passes, errors, is skipped or is missing goes back to the test writer, listed in
            check/sent-back.json with the wrong result it proves
  again     each builder round
  last      the builder says it is done
  tidy      after the tidy
Every run but baseline also writes failing.json for the builder: the plain names of the expected
results still failing (each harness test's expected_result: the right result, in plain words),
never a test id, a file or code.

This is /build-work's run_check.py with one change: a test sent back names its wrong_result (the
number in parts/tests.md) instead of the story it covers.

    python3 run_check.py --harness <W>/harness.json --run baseline|first|again|last|tidy
                         --out-dir <W>/check/ [--timeout 900] [--repo .] [--failing <W>/failing.json]
                         [--ignore <glob> ...]

Paths in harness.json (cwd, report.path, test_files) are relative to --repo. Changed paths under
.garura/, .claude/ and any --ignore glob are not code.
Exit: 0 recorded; 1 the command gave no report or ran past the time limit (recorded); 2 bad input.
"""

import argparse
import fnmatch
import glob
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import fix_work_common as c

SCRIPT = "run_check.py"
RUNS = ("baseline", "first", "again", "last", "tidy")
NOT_CODE = (".garura/*", ".claude/*")


def parse_junit(path):
    """{test id: pass|fail|error|skipped}; the id is '<classname or suite>::<name>'."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise c.BadInput(f"the report {path} cannot be read as JUnit XML: {exc}")
    results = {}

    def walk(el, suite):
        if el.tag == "testsuite":
            suite = el.get("name") or suite
        for child in el:
            if child.tag == "testcase":
                cls = child.get("classname") or suite or ""
                tid = f"{cls}::{child.get('name')}" if cls else child.get("name")
                tags = {x.tag for x in child}
                if "error" in tags:
                    res = "error"
                elif "failure" in tags:
                    res = "fail"
                elif "skipped" in tags:
                    res = "skipped"
                else:
                    res = "pass"
                results[tid] = res
            else:
                walk(child, suite)
    walk(root, None)
    return results


def changed_code(repo, test_files, report_path, ignores):
    out = c.git(repo, "status", "--porcelain", "--untracked-files=all", strip=False)
    if out is None:
        return None
    paths = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        if path in test_files or path == report_path:
            continue
        if any(fnmatch.fnmatch(path, g) for g in NOT_CODE + tuple(ignores)):
            continue
        paths.append(path)
    return sorted(paths)


def next_number(out_dir):
    nums = [int(m.group(1)) for p in glob.glob(os.path.join(out_dir, "run-*.json"))
            if (m := re.search(r"run-(\d+)\.json$", p))]
    return max(nums, default=0) + 1


def run(args):
    if args.run not in RUNS:
        raise c.BadInput(f"--run must be one of {', '.join(RUNS)}")
    h = c.read_json(args.harness, "harness")
    cmd = h.get("test_command")
    report = (h.get("report") or {})
    if not cmd or not report.get("path"):
        raise c.BadInput("harness.json needs test_command and report.path")
    if (report.get("format") or "junit-xml") != "junit-xml":
        raise c.BadInput("the report format must be junit-xml")
    repo = args.repo
    report_path = report["path"]
    report_abs = os.path.join(repo, report_path)
    cwd = os.path.join(repo, h.get("cwd") or ".")
    test_files = list(h.get("test_files") or [])
    tests = list(h.get("tests") or []) if args.run != "baseline" else []

    if os.path.isfile(report_abs):  # an old report is never read as this run's
        os.remove(report_abs)
    problems, exit_code = [], None
    try:
        proc = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True,
                              timeout=args.timeout)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        problems.append(f"The test command ran past the time limit of {args.timeout} seconds.")
    except OSError as exc:
        raise c.BadInput(f"the test command cannot run: {exc}")

    found = {}
    if os.path.isfile(report_abs):
        found = parse_junit(report_abs)
    else:
        problems.append(f"The test command wrote no report at {report_path}.")
    results = dict(found)
    for t in tests:
        results.setdefault(t["id"], "missing")

    fingerprints = {}
    for f in test_files:
        p = os.path.join(repo, f)
        fingerprints[f] = c.sha256_file(p) if os.path.isfile(p) else None
    dirty = changed_code(repo, test_files, report_path, args.ignore)
    dirty_fp = {}
    for f in dirty or []:
        p = os.path.join(repo, f)
        dirty_fp[f] = c.sha256_file(p) if os.path.isfile(p) else None

    record = {"run": args.run, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "exit": exit_code, "test_command": cmd, "report": report, "results": results,
              "fingerprints": fingerprints, "head": c.head_of(repo),
              "dirty_code_files": dirty if dirty is not None else [],
              "dirty_fingerprints": dirty_fp, "problems": problems}
    os.makedirs(args.out_dir, exist_ok=True)
    if args.run == "baseline":
        out = os.path.join(args.out_dir, "baseline.json")
    else:
        record["n"] = next_number(args.out_dir)
        out = os.path.join(args.out_dir, f"run-{record['n']}.json")
    c.write_json(out, record)

    if args.run != "baseline":
        failing = []
        for t in tests:
            if results.get(t["id"]) != "pass":
                name = t.get("expected_result") or "an expected result with no name"
                if name not in failing:
                    failing.append(name)
        failing_path = args.failing or os.path.join(os.path.dirname(os.path.normpath(args.out_dir)),
                                                    "failing.json")
        c.write_json(failing_path, {"still_failing": failing})
    if args.run == "first":
        reasons = {"pass": "it passes before any code is written",
                   "error": "it cannot run because of a fault of its own",
                   "skipped": "it is skipped, so it does not fail",
                   "missing": "the report does not name it"}
        sent = [{"id": t["id"], "wrong_result": t.get("wrong_result"), "result": results[t["id"]],
                 "reason": reasons[results[t["id"]]]}
                for t in tests if results.get(t["id"]) != "fail"]
        c.write_json(os.path.join(args.out_dir, "sent-back.json"),
                     {"run": record["n"], "tests": sent})
    return out, record


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the project's tests and keep the check's record.")
    ap.add_argument("--harness", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--failing", default=None)
    ap.add_argument("--ignore", action="append", default=[])
    args = ap.parse_args(argv)
    try:
        out, record = run(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    counts = {}
    for v in record["results"].values():
        counts[v] = counts.get(v, 0) + 1
    print(c.json.dumps({"script": SCRIPT, "run": args.run, "out": out, "results": counts,
                        "problems": len(record["problems"])}))
    return 1 if record["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
