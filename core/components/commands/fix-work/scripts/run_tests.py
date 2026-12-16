#!/usr/bin/env python3
"""Run one of the project's test commands and say whether it ended the way it had to.

Usage:
    python3 run_tests.py --cmd "<the project's test command>" --expect fail|pass
                         --log <W>/checks/<name>.log --out <W>/checks/<name>.json
                         [--says "<the wrong result, in plain words>"] [--repo .] [--timeout 900]

--expect fail is the show-the-bug-first check: the defect's test must fail on the code as it is, and fail
because the defect is there. A run that collected no test, or stopped on an import, syntax or
compile error, did not test the defect: it is "did_not_run", never a red.
--expect pass is the check after a fix: the defect's test, then the tests _shared/pick_tests.py picks (the whole
suite at checks.test-scope full or with --rc).

The command's full output goes only to --log, for the command's run record. The JSON holds no
line of it, so the JSON can be shown to the builder, who never reads the tests. It holds the
verdict and, with --says, the wrong result in plain words:
    {"ok": true, "expect": "fail", "result": "failed", "exit": 1, "plain": "..."}

Exit 0 when the result is the expected one, 1 when it is not, 2 when the command cannot start.
The command line comes from the project's own files (test-first rule); it is never taken from
error output.

Python 3, standard library only.
"""
import argparse
import os
import re
import subprocess
import sys

from fix_common import bad, emit

NO_TESTS = re.compile(
    r"\bno tests ran\b|\bcollected 0 items\b|\bRan 0 tests\b|\bno tests? (?:found|to run)\b"
    r"|\b0 (?:tests|specs|examples) (?:ran|run)\b|\bTests:\s+0 total\b|\bno test files\b", re.I)
DID_NOT_RUN = re.compile(
    r"\bModuleNotFoundError\b|\bImportError\b|\bSyntaxError\b|\bIndentationError\b"
    r"|\bERROR collecting\b|\bcollection error|Cannot find module|\berror TS\d+|\bcannot find symbol\b"
    r"|\bcompilation (?:failed|error)|\bundefined: \w+|\bReferenceError: \w+ is not defined"
    r"|\bcommand not found\b", re.I)
# A test that reached its check and failed there: this wins over an error word in the output.
FAILED_CHECK = re.compile(r"\bAssertionError\b|\bExpected\b|\bReceived\b|\bexpected\b.+\bgot\b"
                          r"|^FAIL: |\bFAILED \S+::|--- FAIL", re.M)


def run(args):
    try:
        proc = subprocess.run(args.cmd, shell=True, cwd=args.repo, capture_output=True, text=True,
                              timeout=args.timeout)
        output, code = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
    except subprocess.TimeoutExpired as exc:
        output = ((exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout, bytes)
                  else (exc.stdout or "")) + "\n[timed out after %ss]" % args.timeout
        code = None
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    with open(args.log, "w", encoding="utf-8") as fh:
        fh.write("$ %s\n%s" % (args.cmd, output))
    if code is None:
        result = "timed_out"
    elif code == 0:
        result = "did_not_run" if NO_TESTS.search(output) else "passed"
    elif code == 5 or NO_TESTS.search(output) or (DID_NOT_RUN.search(output)
                                                    and not FAILED_CHECK.search(output)):
        result = "did_not_run"
    else:
        result = "failed"
    wanted = "failed" if args.expect == "fail" else "passed"
    out = {"ok": result == wanted, "expect": args.expect, "result": result, "exit": code}
    if args.says:
        out["plain"] = args.says
    if result == "did_not_run":
        out["note"] = "No test reached the defect: no test was collected, or the test stopped on an import, syntax or compile error."
    elif args.expect == "fail" and result == "passed":
        out["note"] = "The test passed on the code as it is, so it does not show the defect."
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Run a test command and check its result.")
    p.add_argument("--cmd", required=True)
    p.add_argument("--expect", required=True, choices=["fail", "pass"])
    p.add_argument("--log", required=True)
    p.add_argument("--out")
    p.add_argument("--says")
    p.add_argument("--repo", default=".")
    p.add_argument("--timeout", type=int, default=900)
    args = p.parse_args(argv)
    try:
        return emit(run(args), args.out)
    except OSError as exc:
        return bad("run_tests.py", exc)


if __name__ == "__main__":
    sys.exit(main())
