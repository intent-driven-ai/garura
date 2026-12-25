#!/usr/bin/env python3
"""Run one of the project's test commands and say whether it ended the way it had to.

Usage:
    python3 run_tests.py --cmd "<the project's test command>" --expect fail|pass
                         --log <W>/checks/<name>.log --out <W>/checks/<name>.json
                         [--says "<the wrong result, in plain words>"] [--scope-file <W>/checks/test-scope.json]
                         [--repo .] [--timeout 900]

--expect fail is the show-the-bug-first check: the defect's test must fail on the code as it is, and fail
because the defect is there. A run that collected no test, or stopped on an import, syntax or
compile error, did not test the defect: it is "did_not_run", never a red.
--expect pass is the check after a fix: the defect's test, then the tests _shared/pick_tests.py picks (the whole
suite at checks.test-scope full or with --rc).

With --scope-file (the answer of _shared/pick_tests.py) whose "apart" is true, because the design says `Test files run
apart: yes` and the command takes paths, its files run apart through _shared/ramp_tests.py instead of --cmd: one at a
time, one more only while the load is under 70% of the cores and 30% of the memory is free. A file that fails beside
others runs again alone; when it passes alone it counts as passed, and the log lists it under "fails only beside
others". Otherwise --cmd runs in one call, as before, and "run" says why.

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
import json
import os
import re
import subprocess
import sys

from fix_common import BadInput, bad, emit, folders
import ramp_tests  # noqa: E402  (fix_common puts _shared on the path)
import where  # noqa: E402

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


def classify(code, output):
    if code is None:
        return "timed_out"
    if code == 0:
        return "did_not_run" if NO_TESTS.search(output) else "passed"
    if code == 5 or NO_TESTS.search(output) or (DID_NOT_RUN.search(output) and not FAILED_CHECK.search(output)):
        return "did_not_run"
    return "failed"


def picked_apart(args):
    """The scope file's answer when its files run apart, else (None, why they run in one call)."""
    if not getattr(args, "scope_file", None):  # guard_check.py builds its own arguments, with no scope file
        return None, None
    with open(args.scope_file, encoding="utf-8") as fh:
        picked = json.load(fh)
    if picked.get("apart") and picked.get("files"):
        return picked, None
    return None, picked.get("apart_why") or "no test file was named to run apart"


def run_apart(args, picked):
    """(result, log text, how it ran) of the picked files run apart: a real failure wins, then a file that did not run."""
    ran = ramp_tests.run_files(picked["files"], lambda f: ramp_tests.with_path(picked["base_command"], f),
                               cwd=args.repo, timeout=args.timeout)
    each = [classify(e["exit"], e["output"]) for e in ran["files"]]
    result = next((r for r in ("failed", "timed_out", "did_not_run") if r in each), "passed")
    log = "".join("$ %s\n%s\n" % (ramp_tests.with_path(picked["base_command"], e["file"]), e["output"]) for e in ran["files"])
    if ran["only_beside"]:
        log += "fails only beside others (passed alone): %s\n" % ", ".join(ran["only_beside"])
    how = {"apart": True, "files": len(ran["files"]), "most": ran["most"], "seconds": ran["seconds"],
           "fails_only_beside_others": len(ran["only_beside"]), "plain": ran["plain"]}
    return result, log, how


def run(args):
    picked, why = picked_apart(args)
    code = 0
    if picked:
        result, log, how = run_apart(args, picked)
        code = 0 if result == "passed" else 1
    else:
        how = {"apart": False, "why": why} if why else None
        try:
            proc = subprocess.run(args.cmd, shell=True, cwd=args.repo, capture_output=True, text=True,
                                  timeout=args.timeout)
            output, code = (proc.stdout or "") + (proc.stderr or ""), proc.returncode
        except subprocess.TimeoutExpired as exc:
            output = ((exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout, bytes)
                      else (exc.stdout or "")) + "\n[timed out after %ss]" % args.timeout
            code = None
        result, log = classify(code, output), "$ %s\n%s" % (args.cmd, output)
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    with open(args.log, "w", encoding="utf-8") as fh:
        fh.write(log)
    wanted = "failed" if args.expect == "fail" else "passed"
    out = {"ok": result == wanted, "expect": args.expect, "result": result, "exit": code}
    if how:
        out["run"] = how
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
    p.add_argument("--scope-file")
    where.arguments(p)
    p.add_argument("--timeout", type=int, default=900)
    args = p.parse_args(argv)
    try:
        folders(args)
        return emit(run(args), args.out)
    except (BadInput, OSError, ValueError) as exc:
        return bad("run_tests.py", exc)


if __name__ == "__main__":
    sys.exit(main())
