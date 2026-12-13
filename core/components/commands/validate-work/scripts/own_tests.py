#!/usr/bin/env python3
"""Run the project's own test suite once, when /validate-work has nothing else to check (S18).

Usage:
    own_tests.py --plan <W>/lens-plan.json --out <W>/own-tests.json [--project .] [--timeout 1800]

With the hidden tests off (what they are at light) and no other lens with anything to run, the run would
end with nothing. lens_plan.py then plans the lens `own-tests`, with the "Test command:" line of
design/DESIGN.md. This script runs that command once, in a fresh copy of the code as it stands on the
branch or after the merge, so nothing in the project changes (S13).

These are the tests that were written with the code, by the builder or beside it. They are not the hidden
tests, and the answer says so.

It prints and writes one JSON object: {"verdict": pass | fail | incomplete, "reason", "command", "exit",
"tail"}. pass: the command ended with 0 and ran a test. incomplete: it ran no test, took too long, or could
not start. Exit 0 on pass, 1 on fail or incomplete, 2 when the plan holds no such lens.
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
CALLED = "the project's own tests %s (`%s`; these are not the hidden ones)"
TAIL = 800


def run(command, project, timeout):
    root = run_eval.fresh_copy(project)
    try:
        p = subprocess.run(["sh", "-c", command], cwd=root, capture_output=True, text=True, errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"verdict": "incomplete", "reason": CALLED % ("did not end within %d seconds" % timeout, command), "exit": None, "tail": ""}
    finally:
        shutil.rmtree(root, ignore_errors=True)
    said = (p.stdout + "\n" + p.stderr).strip().replace(root, ".")
    out = {"exit": p.returncode, "tail": said[-TAIL:]}
    if p.returncode == 5 or NO_TESTS.search(said):
        return dict(out, verdict="incomplete", reason=CALLED % ("ran no test", command))
    if p.returncode in (126, 127):
        return dict(out, verdict="incomplete", reason=CALLED % ("could not start", command))
    return dict(out, verdict="fail" if p.returncode else "pass", reason=CALLED % ("fail" if p.returncode else "pass", command))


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
