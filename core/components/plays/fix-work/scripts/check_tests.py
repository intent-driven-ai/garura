#!/usr/bin/env python3
"""
check_tests.py — decide from the check's record alone whether the defect is fixed.

Someone other than the builder decides the defect is fixed, by comparing the check's records with
the tests the test writer wrote. This script is that comparison. It is ok only when:
  1. every wrong result of parts/tests.md ("## Wrong result <n>") has at least one test in
     harness.tests (by wrong_result) or a no_test line ({wrong_result, why}) with a why;
  2. every corrected test ({id, file, reason} in harness.corrected) gives a reason, is listed in
     harness.tests, and its file is in harness.test_files;
  3. a test file that existed at the baseline and changed by the first run is the file of a
     corrected test or holds a new test (a test may be corrected only with its reason);
  4. the last `first` run shows every harness test failing (not error, skipped, missing or pass);
  5. no run up to that `first` run shows code changed since the baseline (red before any code);
  6. the latest `last` run and the latest `tidy` run hold every test of the project — each test
     of the baseline and each harness test — and every one of them passes; a run that holds fewer
     fails as "ran only part of the project's tests";
  7. every test file's fingerprint is the same in every run after that `first` run as in it, and
     no test file went away (a correction is allowed only up to the first run, never after);
  8. a `tidy` run exists, after the latest `last` run.

A new need: when the understanding's outcome is new_need, nothing was tested; the check is ok with
the note "new need: nothing fixed" once git shows no test or code file changed since the start head.

    python3 check_tests.py --harness <W>/harness.json --parts <W>/parts/tests.md
                           --check-dir <W>/check/ --understanding <W>/understanding.json
                           --out <W>/test-check.json [--repo .] [--start-head <sha>]

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import glob
import os
import re
import sys

import fix_work_common as c

SCRIPT = "check_tests.py"


def load_runs(check_dir):
    runs = []
    for path in glob.glob(os.path.join(check_dir, "run-*.json")):
        m = re.search(r"run-(\d+)\.json$", path)
        if m:
            rec = c.read_json(path, "run record")
            rec["n"] = int(m.group(1))
            runs.append(rec)
    return sorted(runs, key=lambda r: r["n"])


def code_changed(run, base):
    """Did this run see code written since the baseline?"""
    if run.get("head") != base.get("head"):
        return True
    base_fp = base.get("dirty_fingerprints") or {f: None for f in base.get("dirty_code_files") or []}
    run_fp = run.get("dirty_fingerprints") or {f: None for f in run.get("dirty_code_files") or []}
    for f, fp in run_fp.items():
        if f not in base_fp or (fp is not None and base_fp[f] is not None and fp != base_fp[f]):
            return True
    return False


def baseline_fingerprint(base, f, repo):
    """The file's fingerprint at the baseline: from the baseline record, else the committed
    version at the baseline's head (None when it did not exist)."""
    fps = base.get("fingerprints") or {}
    if f in fps:
        return fps[f]
    if base.get("head"):
        data = c.git(repo, "show", f"{base['head']}:{f}", raw=True)
        if data is not None:
            return c.sha256_bytes(data)
    return None


def check(args):
    h = c.read_json(args.harness, "harness")
    tests = list(h.get("tests") or [])
    ids = [t["id"] for t in tests]
    corrected = [x for x in h.get("corrected") or [] if isinstance(x, dict)]
    test_files = list(h.get("test_files") or [])
    problems = []

    # 1. every wrong result has a test or a reason
    if not os.path.isfile(args.parts):
        raise c.BadInput(f"the test writer's part {args.parts} does not exist")
    numbers = c.wrong_results(c.read_text(args.parts))
    if not numbers:
        problems.append("The test writer's part holds no wrong result.")
    for n in numbers:
        has_test = any(str(t.get("wrong_result")) == str(n) for t in tests)
        reasons = [x for x in h.get("no_test") or [] if str(x.get("wrong_result")) == str(n)]
        if not has_test and not reasons:
            problems.append(f"Wrong result {n} has no test and no line that says why.")
        for x in reasons:
            if not has_test and not (x.get("why") or "").strip():
                problems.append(f"The no-test line for wrong result {n} gives no why.")

    # 2. each correction has its reason
    for x in corrected:
        name = x.get("id") or x.get("file") or "a corrected test"
        if not (x.get("reason") or "").strip():
            problems.append(f"The corrected test {name} gives no reason.")
        if x.get("id") not in ids:
            problems.append(f"The corrected test {name} is not listed in harness.tests.")
        if x.get("file") not in test_files:
            problems.append(f"The corrected test {name}'s file {x.get('file')} is not in "
                            f"harness.test_files.")

    base_path = os.path.join(args.check_dir, "baseline.json")
    base = c.read_json(base_path, "baseline") if os.path.isfile(base_path) else None
    if base is None:
        problems.append("There is no baseline run.")
    runs = load_runs(args.check_dir)
    firsts = [r for r in runs if r.get("run") == "first"]
    first = firsts[-1] if firsts else None

    # 3. a test file changed before the first run only for a new test or a reasoned correction
    if first is not None and base is not None:
        allowed = {x.get("file") for x in corrected if (x.get("reason") or "").strip()}
        allowed |= {t.get("file") for t in tests if t.get("file")}
        for f, fp in (first.get("fingerprints") or {}).items():
            before = baseline_fingerprint(base, f, args.repo)
            if before is not None and fp != before and f not in allowed:
                problems.append(f"The test file {f} changed between the baseline and the first "
                                f"run with no corrected test and no new test in it.")

    # 4. red at the first run
    if first is None:
        problems.append("There is no first run of the new tests.")
    else:
        for tid in ids:
            res = first["results"].get(tid, "missing")
            if res != "fail":
                problems.append(f"At the first run, {tid} is {res}; it must fail.")
    # 5. red before any code
    if first is not None and base is not None:
        for r in runs:
            if r["n"] > first["n"]:
                break
            if code_changed(r, base):
                problems.append(f"Run {r['n']} ({r.get('run')}) shows code written before every "
                                f"test failed on the check's record.")
                break
    # 6. every test of the project, all passing, at the last run and after the tidy
    lasts = [r for r in runs if r.get("run") == "last"]
    tidies = [r for r in runs if r.get("run") == "tidy"]
    last, tidy = (lasts[-1] if lasts else None), (tidies[-1] if tidies else None)
    if last is None:
        problems.append("There is no last run.")
    every = list(dict.fromkeys(list((base or {}).get("results", {})) + ids))
    for label, r in (("last", last), ("tidy", tidy)):
        if r is None:
            continue
        held = [t for t in every if r["results"].get(t, "missing") != "missing"]
        if len(held) < len(every):
            gone = [t for t in every if t not in held]
            problems.append(f"At the {label} run, the check ran only part of the project's tests: "
                            f"{len(held)} of {len(every)} (not run: {', '.join(gone)}).")
        for tid in held:
            res = r["results"][tid]
            if res != "pass":
                problems.append(f"At the {label} run, {tid} is {res}; it must pass.")
    # 7. no test changed or went away after the first run
    if first is not None:
        for r in runs:
            if r["n"] <= first["n"]:
                continue
            for f, fp in (first.get("fingerprints") or {}).items():
                now = (r.get("fingerprints") or {}).get(f)
                if now is None:
                    problems.append(f"The test file {f} is gone at run {r['n']} ({r.get('run')}).")
                elif now != fp:
                    problems.append(f"The test file {f} changed between the first run and run "
                                    f"{r['n']} ({r.get('run')}).")
    # 8. the tidy ran, after the last run
    if tidy is None:
        problems.append("There is no tidy run.")
    elif last is not None and tidy["n"] < last["n"]:
        problems.append("The latest tidy run comes before the latest last run.")
    return {"outcome": "fix", "tests": len(ids), "project_tests": len(every),
            "corrected": [x.get("id") for x in corrected], "first_run": first and first["n"],
            "last_run": last and last["n"], "tidy_run": tidy and tidy["n"], "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the check's record against the fix's tests.")
    ap.add_argument("--harness", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--check-dir", required=True)
    ap.add_argument("--understanding", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--start-head", default=None)
    args = ap.parse_args(argv)
    try:
        if c.outcome_of(args.understanding) == "new_need":
            report = c.new_need_report(args.repo, args.start_head)
        else:
            report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
