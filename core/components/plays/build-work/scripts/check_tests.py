#!/usr/bin/env python3
"""
check_tests.py — decide from the check's record alone whether the work is built.

Someone other than the builder decides the work is built, by comparing the check's records with
the tests for the work. This script is that comparison. It is ok only when:
  1. every expectation of every story (each expectation bullet of parts/tests/<story-id>.md,
     counted from 1) has at least one test in harness.tests (by covers and expectation) or a
     no_test line with a why;
  2. the last `first` run shows every harness test failing (not error, skipped, missing or pass);
  3. no run up to that `first` run shows code changed since the baseline (red before any code);
  4. the latest `last` run and the latest `tidy` run show every harness test passing, and every
     test that passed at the baseline still passing;
  5. every test file's fingerprint is the same in every run after that `first` run as in it, and
     no test file went away;
  6. a `tidy` run exists, after the latest `last` run.

    python3 check_tests.py --harness <W>/harness.json --parts <W>/parts/tests/
                           --check-dir <W>/check/ --out <W>/test-check.json

Exit: 0 ok; 1 a check failed; 2 bad input.
"""

import argparse
import glob
import os
import re
import sys

import build_work_common as c

SCRIPT = "check_tests.py"


def expectations(parts_dir):
    """{story id: number of expectation bullets}."""
    out = {}
    for path in sorted(glob.glob(os.path.join(parts_dir, "*.md"))):
        sid = os.path.basename(path)[:-3]
        out[sid] = len(c.bullets(c.read_text(path)))
    return out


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


def check(args):
    h = c.read_json(args.harness, "harness")
    if not os.path.isdir(args.parts):
        raise c.BadInput(f"the test parts folder {args.parts} does not exist")
    tests = list(h.get("tests") or [])
    ids = [t["id"] for t in tests]
    problems = []

    # 1. every expectation has a test or a reason
    for sid, count in expectations(args.parts).items():
        for n in range(1, count + 1):
            has_test = any(str(t.get("covers")) == sid and str(t.get("expectation")) == str(n)
                           for t in tests)
            reasons = [x for x in h.get("no_test") or []
                       if str(x.get("story")) == sid and str(x.get("expectation")) == str(n)]
            if not has_test and not reasons:
                problems.append(f"Expectation {n} of story #{sid} has no test and no line that "
                                f"says why.")
            for x in reasons:
                if not has_test and not (x.get("why") or "").strip():
                    problems.append(f"The no-test line for expectation {n} of story #{sid} "
                                    f"gives no why.")

    base_path = os.path.join(args.check_dir, "baseline.json")
    base = c.read_json(base_path, "baseline") if os.path.isfile(base_path) else None
    if base is None:
        problems.append("There is no baseline run.")
    runs = load_runs(args.check_dir)
    firsts = [r for r in runs if r.get("run") == "first"]
    first = firsts[-1] if firsts else None

    # 2. red at the first run
    if first is None:
        problems.append("There is no first run of the new tests.")
    else:
        for tid in ids:
            res = first["results"].get(tid, "missing")
            if res != "fail":
                problems.append(f"At the first run, {tid} is {res}; it must fail.")
    # 3. red before any code
    if first is not None and base is not None:
        for r in runs:
            if r["n"] > first["n"]:
                break
            if code_changed(r, base):
                problems.append(f"Run {r['n']} ({r.get('run')}) shows code written before every "
                                f"test failed on the check's record.")
                break
    # 4. green at the last run and after the tidy
    lasts = [r for r in runs if r.get("run") == "last"]
    tidies = [r for r in runs if r.get("run") == "tidy"]
    last, tidy = (lasts[-1] if lasts else None), (tidies[-1] if tidies else None)
    if last is None:
        problems.append("There is no last run.")
    earlier = [t for t, v in (base or {}).get("results", {}).items() if v == "pass"]
    for label, r in (("last", last), ("tidy", tidy)):
        if r is None:
            continue
        for tid in ids:
            res = r["results"].get(tid, "missing")
            if res != "pass":
                problems.append(f"At the {label} run, {tid} is {res}; it must pass.")
        for tid in earlier:
            res = r["results"].get(tid, "missing")
            if res != "pass":
                problems.append(f"At the {label} run, the earlier test {tid} is {res}; it passed "
                                f"before the build.")
    # 5. no test changed or went away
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
    # 6. the tidy ran, after the last run
    if tidy is None:
        problems.append("There is no tidy run.")
    elif last is not None and tidy["n"] < last["n"]:
        problems.append("The latest tidy run comes before the latest last run.")
    return {"tests": len(ids), "first_run": first and first["n"], "last_run": last and last["n"],
            "tidy_run": tidy and tidy["n"], "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the check's record against the tests for the work.")
    ap.add_argument("--harness", required=True)
    ap.add_argument("--parts", required=True)
    ap.add_argument("--check-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
