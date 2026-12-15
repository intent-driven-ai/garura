#!/usr/bin/env python3
"""Run the project's own test suite once, when /validate-work runs no hidden test (S18).

Usage:
    own_tests.py --plan <W>/lens-plan.json --out <W>/own-tests.json [--project .] [--timeout 1800]

With the hidden tests off (what they are at light) nothing else would look at what the features do, whatever
other lens runs. lens_plan.py then plans the lens `own-tests`, with the "Test command:" line of
<arch>/DESIGN.md. This script runs that command once, in a fresh copy of the code as it stands on the
branch or after the merge, so nothing in the project changes (S13).

These are the tests that were written with the code, by the builder or beside it. They are not the hidden
tests, and the answer says so.

It prints and writes one JSON object: {"verdict": pass | fail | incomplete, "reason", "command", "exit",
"tail", "passed": how many passed, or null when the suite does not say}. pass: the command ended with 0, and no
summary of it counts a failure. incomplete: it ran no test, took too long, or could not start. Exit 0 on pass, 1 on fail or incomplete, 2 when the plan holds no such lens.
Python 3 with PyYAML.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_eval  # noqa: E402

NO_TESTS = re.compile(r"\bno tests ran\b|\bcollected 0 items\b|\bRan 0 tests\b|\bno tests? (?:found|to run)\b|\bTests:\s+0 total\b"
                      r"|\bno test files\b", re.I)
FAILED = re.compile(r"(?im)^.*\b[1-9]\d* failed\b.*\bpassed\b|\bpassed\b.*\b[1-9]\d* failed\b.*$")
CALLED = "the project's own tests %s (`%s`; these are not the hidden ones)"
TAIL = 800


def count_passed(said):
    """How many tests the suite says passed, or None."""
    found = re.findall(r"\b(\d+) passed\b", said)
    if found:
        return int(found[-1])
    ran = re.findall(r"(?m)^Ran (\d+) tests?\b", said)
    skipped = re.findall(r"\bskipped=(\d+)", said)
    return int(ran[-1]) - int(skipped[-1] if skipped else 0) if ran else None


def run(command, project, timeout):
    root = run_eval.fresh_copy(project)
    try:
        p = subprocess.run(["sh", "-c", command], cwd=root, capture_output=True, text=True, errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"verdict": "incomplete", "reason": CALLED % ("did not end within %d seconds" % timeout, command), "exit": None,
                "tail": "", "passed": None}
    finally:
        shutil.rmtree(root, ignore_errors=True)
    said = (p.stdout + "\n" + p.stderr).strip().replace(root, ".")
    out = {"exit": p.returncode, "tail": said[-TAIL:], "passed": None}
    if p.returncode == 5 or NO_TESTS.search(said):
        return dict(out, verdict="incomplete", reason=CALLED % ("ran no test", command))
    if p.returncode in (126, 127):
        return dict(out, verdict="incomplete", reason=CALLED % ("could not start", command))
    if p.returncode or FAILED.search(said):
        return dict(out, verdict="fail", reason=CALLED % ("fail", command))
    n = count_passed(said)
    return dict(out, verdict="pass", passed=n, reason=CALLED.replace("tests %s", "tests%s") % (
        ", %d passed" % n if n is not None else " passed; how many ran, it did not say", command))


def main(argv=None):
    p = argparse.ArgumentParser(description="Run the project's own tests once.")
    p.add_argument("--plan", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--project", default=".")
    p.add_argument("--timeout", type=int, default=1800)
    a = p.parse_args(argv)
    try:
        with open(a.plan, encoding="utf-8") as fh:
            lens = next((l for l in json.load(fh)["lenses"] if l["lens"] == "own-tests" and l["run"]), None)
    except (OSError, ValueError, KeyError) as exc:
        lens = None
        print("the plan cannot be read: %s" % exc, file=sys.stderr)
    if lens is None:
        print(json.dumps({"verdict": "skipped", "reason": "the plan does not ask for the project's own tests"}))
        return 2
    out = dict(run(lens["command"], a.project, a.timeout), command=lens["command"])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))
    return 0 if out["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
