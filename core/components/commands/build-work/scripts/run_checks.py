#!/usr/bin/env python3
"""Run the project's tests and build, and say in plain words which criteria still fail.

Usage:
    python3 run_checks.py [--design <arch>/DESIGN.md] [--test-command CMD] [--build-command CMD]
                          [--junit PATH] [--test-file F]... [--product <product>]
                          [--criteria fn-book-visit:criterion-1,fn-book-visit:never-1] [--expect red|green]
                          [--timeout 900] [--repo .] [--out result.json]
                          [--focus FILE]... [--since-start FILE] [--skip-build] [--scope-file FILE]

The test command comes from the line "Test command: `...`" of <arch>/DESIGN.md (design-tech
writes it), and the build command from "Build command: `...`" there, unless --test-command or
--build-command gives one. The project's command is never guessed.

How a test is tied to what it checks: the test writer names, in each test's name or docstring,
the feature and the line of the feature page it checks. The lines are numbered by their order on
the page, from 1, acceptance criteria and "Must never" lines each on their own count; the ids are
`<feature-id>/criterion-<n>` and `<feature-id>/never-<n>` (the same ids shape-work's
check_task_plan.py `criteria` gives, read by the same rules). A test carries the id in a form a
test name allows, in its docstring or its name:
  docstring:  "fn-book-visit criterion-2" or "fn-book-visit never-1"
  name:       test_fn_book_visit__criterion_2_refuses_the_past, ..._fn_book_visit__never_1_...
A defect test with no criterion carries `defect`; it names no criterion, so the check lists it
with the other tests that name none.

The results come from a JUnit XML report: the one --junit names, or, for a pytest command, one
this script asks pytest to write. For other runners with no report, the script reads the failure
lines pytest, go test, jest and vitest print.

--expect green (the default, the check after each builder round, S3 and S7): exit 0 when every
  test passes and the build passes; 1 when a test fails or the build breaks; 2 when no test ran or
  the result cannot be read.
  With --round and --tries (build-work.tries in .garura/core/config.yaml), "stop_and_ask" is
  true when the round that just ran was the last try and something still fails (S7).
--expect red (after the test writer, S3): exit 0 when every criterion in --criteria has at least
  one test and none of its tests passes; 1 when a criterion has no test or a test of it passes.
  The build is not run: the code does not exist yet. It keeps the fingerprint of each test file.
--since-red <red.json> (checks.test-writer is `same`: one session writes the tests and the code): the green
  check fails when a test file is not as it was when it was seen to fail. Its answer says
  "tests_unchanged", which the run check asks for at that depth.
  It also warns (it does not fail) when the task's new tests are more than three times as many as
  its criteria: one test per criterion is the aim, an edge case only where the design names a
  boundary (S11). The count is the tests that name a criterion of --criteria.

Cadence (S10). After each task's builder round, run only what the task can have changed:
--focus names the task's own test files and the tests of the files it touched
(--since-start <checkpoint>/build-work-task.json finds them, by what changed since the task began), and the script appends them to the project's test command;
--skip-build leaves the build for the checkpoint. At a checkpoint and before the run ends, run
with neither and with --scope-file, the answer of _shared/pick_tests.py: when its scope is `changed` it
runs the tests that answer names (the tests of what the work touched since the last checkpoint or the base), at `full`, with
--rc or when it could not narrow, the full suite; the build runs either way. The answer says which it was in
"scope" (task, changed or full) and why in "scope_why".

Where the design says `Test files run apart: yes` and the test command takes paths (_shared/pick_tests.py run_apart, or
the scope file's "apart"), the test files (those named, else every test file of the project) run apart through
_shared/ramp_tests.py: one at a time, one more only while the load is under 70% of the cores and 30% of the memory is
free; a file that fails beside others runs again alone, and when it passes alone it counts as passed and is listed in
"run" under "fails_only_beside_others". Their outputs are joined, so each test's criterion id is found as before. With
`no — <why>`, no such line, a make target or joined commands, or a --junit path the files would each write over, the
tests run in one call, and "run" says why.

The answer is one line of JSON. Its "plain" field is the check result the builder receives: which
criteria still fail, the criterion's own words from the feature page (with --product), and the
failure message, with file paths, line numbers and the word "assert" taken out. It never holds
test code, a test file's path or the eval (S4).

Python 3, standard library only.
"""

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import pick_tests  # noqa: E402
import places  # noqa: E402
import ramp_tests  # noqa: E402
import where  # noqa: E402

DOC_ID = re.compile(r"(?<![A-Za-z0-9_-])(fn-[a-z0-9]+(?:-[a-z0-9]+)*)[ /](criterion|never)-(\d+)(?![0-9])")
NAME_ID = re.compile(r"(?<![A-Za-z0-9])(fn(?:_[a-z0-9]+)+)__(criterion|never)_(\d+)(?![0-9])")
BULLET = re.compile(r"^(\s*)[-*]\s+(.*)$")
TEST_COMMAND = re.compile(r"(?i)test command\W*:?\W*`([^`]+)`")
BUILD_COMMAND = re.compile(r"(?i)build command\W*:?\W*`([^`]+)`")
PY_TEST = re.compile(r"^\s*(?:async\s+)?def\s+(test\w*)\s*\([^)]*\)[^:]*:\s*\n(\s*(?:\"\"\"|''')(.*?)(?:\"\"\"|'''))?",
                     re.M | re.S)
PATHLIKE = re.compile(r"(?:[\w./\\-]+[/\\])?[\w.-]+\.(?:py|js|jsx|ts|tsx|go|rb|java|kt|rs|cs)(?::\d+)*")


TEST_FAN_OUT = 3  # new tests above this many for each criterion earn a warning


class CannotRun(Exception):
    pass


# ---------------------------------------------------------------- reading the inputs

def commands_from_design(path, repository=None):
    if not path or not os.path.isfile(path):
        return None, None
    with open(path, encoding="utf-8") as fh:
        text = pick_tests.for_repository(fh.read(), repository)
    t, b = TEST_COMMAND.search(text), BUILD_COMMAND.search(text)
    return (t.group(1).strip() if t else None), (b.group(1).strip() if b else None)


def ids_of(text):
    """[(feature, "criterion-2")] named in a test's name, class or docstring."""
    out = []
    for m in DOC_ID.finditer(text):
        out.append((m.group(1), "%s-%s" % (m.group(2), int(m.group(3)))))
    for m in NAME_ID.finditer(text):
        out.append((m.group(1).replace("_", "-"), "%s-%s" % (m.group(2), int(m.group(3)))))
    return out


def scan_test_files(repo, files):
    """{test function name: {"doc": docstring, "file": path}} for Python tests, to read docstrings."""
    found = {}
    for f in files:
        p = os.path.join(repo, f)
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        for m in PY_TEST.finditer(text):
            found[m.group(1)] = {"doc": m.group(3) or "", "file": f}
    return found


def section(text, title):
    """The lines of a level-2 section, up to the next level-2 heading."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith(title.lower())
            continue
        if inside:
            out.append(line)
    return out


def page_lines(text):
    """The acceptance criteria and the "Must never" lines of a feature page, in order.
    The same rules as page_lines in shape-work's check_task_plan.py."""
    criteria, never = [], []
    in_ac, ac_indent, heading_form = False, 0, False
    for line in section(text, "Expectation"):
        if re.match(r"^#{3,}\s+Acceptance criteria", line, re.I):
            in_ac, heading_form = True, True
            continue
        if heading_form and line.startswith("#"):
            in_ac, heading_form = False, False
        m = BULLET.match(line)
        if not m:
            continue
        indent, body = len(m.group(1)), m.group(2).strip()
        if re.match(r"^\**Acceptance criteria:?\**:?\s*$", body, re.I):
            in_ac, ac_indent = True, indent
            continue
        if in_ac and not heading_form and indent <= ac_indent:
            in_ac = False
        never_m = re.match(r"^\**Must never\**:?\**\s*(.*)$", body, re.I)
        if never_m:
            never.append(never_m.group(1).strip())
        elif in_ac:
            criteria.append(body)
    return criteria, never


def criterion_texts(product, wanted_features):
    """{(feature, "criterion-1"): its line on the feature page}, from <product>/_index.yaml and the pages."""
    index = os.path.join(product or "", "_index.yaml")
    if not product or not os.path.isfile(index):
        return {}
    with open(index, encoding="utf-8") as fh:
        text = fh.read()
    out = {}
    for feature in wanted_features:
        m = re.search(r"id:\s*%s\b(.*?)(?:\bid:|\Z)" % re.escape(feature), text, re.S)
        pm = re.search(r"page:\s*['\"]?([^,'\"}\s]+)", m.group(1)) if m else None
        page = os.path.join(product, pm.group(1)) if pm else None
        if not page or not os.path.isfile(page):
            continue
        with open(page, encoding="utf-8") as fh:
            crit, never = page_lines(fh.read())
        for n, words in enumerate(crit, 1):
            out[(feature, "criterion-%d" % n)] = words
        for n, words in enumerate(never, 1):
            out[(feature, "never-%d" % n)] = words
    return out


# ---------------------------------------------------------------- running

def run(cmd, cwd, timeout):
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise CannotRun("the command `%s` ran past %d seconds" % (cmd, timeout))
    return p.returncode, (p.stdout or "") + "\n" + (p.stderr or "")


def parse_junit(path):
    """[{"name", "classname", "result": pass|fail|error|skipped, "message"}]."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise CannotRun("the JUnit report %s cannot be read: %s" % (path, exc))
    cases = []
    for case in root.iter("testcase"):
        result, message = "pass", ""
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                result = {"failure": "fail", "error": "error", "skipped": "skipped"}[child.tag]
                message = child.get("message") or (child.text or "")
                break
        cases.append({"name": case.get("name") or "", "classname": case.get("classname") or "",
                      "result": result, "message": message})
    return cases


def parse_output(out):
    """Failures printed by pytest, go test, jest or vitest, when there is no report."""
    cases = []
    for line in out.splitlines():
        m = re.match(r"^(FAILED|ERROR)\s+(\S+?)(?:\s+-\s+(.*))?$", line.strip())
        if m:
            cls, _, name = m.group(2).rpartition("::")
            cases.append({"name": name, "classname": cls, "message": m.group(3) or "",
                          "result": "fail" if m.group(1) == "FAILED" else "error"})
            continue
        m = re.match(r"^\s*--- FAIL:\s+(\S+)", line)
        if m:
            cases.append({"name": m.group(1), "classname": "", "result": "fail", "message": ""})
            continue
        m = re.match(r"^\s*[✕×]\s+(.*?)(?:\s+\(\d+\s*m?s\))?$", line)
        if m:
            cases.append({"name": m.group(1), "classname": "", "result": "fail", "message": ""})
    return cases


def no_tests_ran(code, out):
    return bool(re.search(r"(?i)no tests ran|no tests found|collected 0 items|(?<!\d)0 tests?\b(?! failed)", out)) \
        or code == 5 and "pytest" in out.lower()


# ---------------------------------------------------------------- plain words

def clean(message, test_files=()):
    """One line of the failure message, with paths, line numbers and test code words taken out."""
    line = next((ln.strip() for ln in (message or "").splitlines() if ln.strip()), "")
    line = PATHLIKE.sub("", line)
    for f in test_files:
        line = line.replace(f, "").replace(os.path.splitext(os.path.basename(f))[0], "")
    line = re.sub(r"\(\s*\)|\[\s*\]", "", line)
    line = re.sub(r"^(?:AssertionError|AssertError|Error)\s*:\s*", "", line)
    line = re.sub(r"^assert\s+", "", line)
    line = re.sub(r"\s+", " ", line).strip(" :-")
    return (line[:197] + "...") if len(line) > 200 else line


def human(name):
    name = re.sub(r"^test_?", "", name.split("::")[-1].split(".")[-1])
    return re.sub(r"[_]+", " ", name).strip()


def plain_result(r):
    lines = []
    t = r["tests"]
    build = {"pass": "passes", "fail": "breaks", "none": "has no build command", "skipped": "was not run"}
    lines.append("Tests: %d ran, %d fail. Build %s." % (t["ran"], t["failed"], build[r["build"]["result"]]))
    how = r.get("run") or {}
    if how.get("apart"):
        lines.append("Test files: %s" % how["plain"])
    elif how.get("why"):
        lines.append("Test files: run in one call: %s." % how["why"])
    if r["build"]["result"] == "fail" and r["build"]["message"]:
        lines.append("The build said: %s" % r["build"]["message"])
    failing = [c for c in r["criteria"] if c["result"] != "pass"]
    if failing:
        lines.append("Still failing:")
        for c in failing:
            words = ' "%s"' % c["text"] if c.get("text") else ""
            said = " The check said: %s" % c["message"] if c["message"] else ""
            lines.append("- %s %s%s.%s" % (c["feature"] or "a feature", c["criterion"], words, said))
    if r["other_failures"]:
        lines.append("Other tests that fail (they name no criterion; an earlier test here is a regression):")
        for o in r["other_failures"]:
            said = " The check said: %s" % o["message"] if o["message"] else ""
            lines.append('- "%s".%s' % (o["test"], said))
    for p in r["problems"]:
        lines.append("Problem: %s" % p)
    for w in r.get("warnings", []):
        lines.append("Warning: %s" % w)
    return "\n".join(lines)


# ---------------------------------------------------------------- the check

def fingerprints(repo, files):
    out = {}
    for f in files:
        path = os.path.join(repo, f)
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


def changed_since_red(repo, red_file):
    """The test files that are not as they were when the red check saw them fail."""
    try:
        with open(red_file, encoding="utf-8") as fh:
            red = json.load(fh)
    except (OSError, ValueError) as exc:
        raise CannotRun("the red check's answer cannot be read: %s" % exc)
    if not red.get("ok") or not red.get("test_files"):
        raise CannotRun("no test was seen to fail before the code was written")
    return [f for f, before in red["test_files"].items() if fingerprints(repo, [f]).get(f) != before]


def check(a):
    repo, home, place = os.path.abspath(a.repo), os.path.abspath(a.home), where.place_apart(a.repo)
    a.repository = place.repository if place else None
    design_test, design_build = commands_from_design(os.path.join(home, a.design) if a.design else None, a.repository)
    test_cmd = a.test_command or design_test
    scope, scope_why, picked = None, None, None
    if a.scope_file:
        try:
            with open(a.scope_file, encoding="utf-8") as fh:
                picked = json.load(fh)
        except (OSError, ValueError) as exc:
            raise CannotRun("the tests picked for this run cannot be read: %s" % exc)
        if not picked.get("ok"):
            raise CannotRun(picked.get("plain") or "the tests could not be picked")
        scope, scope_why = picked["scope"], picked.get("why")
        if scope == "changed":
            a.focus = list(dict.fromkeys(a.focus + picked["tests"]))
    if a.since_start:
        import stage_task
        a.focus = list(dict.fromkeys(a.focus + stage_task.cmd_related(argparse.Namespace(repo=a.repo, start=a.since_start))[1]["focus"]))
    if a.focus:
        sep = " -- " if re.match(r"^(npm|pnpm|yarn)\b", test_cmd) and " -- " not in test_cmd else " "
        test_cmd = "%s%s%s" % (test_cmd, sep, " ".join(shlex.quote(f) for f in a.focus))
    shown_cmd = test_cmd
    build_cmd = a.build_command or design_build
    if not test_cmd:
        raise CannotRun("no test command: %s has no line 'Test command%s: `...`'" % (a.design, " (%s)" % a.repository if a.repository else ""))
    base_cmd = a.test_command or design_test
    if picked:
        apart, apart_why = picked.get("apart", False), picked.get("apart_why")
    else:
        apart, apart_why = pick_tests.run_apart(home, a.design, base_cmd, a.repository)
    if apart and a.junit:
        apart, apart_why = False, "a JUnit report path is given, which each file would write over"
    if apart:
        files = a.focus or (picked or {}).get("files") or pick_tests.every_test(repo)
        if files:
            return finish(a, repo, shown_cmd, build_cmd, scope, scope_why, *run_apart_files(a, repo, base_cmd, files))
        apart, apart_why = False, "no test file was found to run apart"

    junit, tmp = a.junit, None
    if not junit and re.search(r"\bpytest\b", test_cmd) and "--junitxml" not in test_cmd:
        tmp = tempfile.NamedTemporaryFile(suffix=".xml", delete=False)
        tmp.close()
        os.remove(tmp.name)
        junit = tmp.name
        test_cmd = "%s --junitxml=%s" % (test_cmd, junit)
    junit_abs = junit if not junit or os.path.isabs(junit) else os.path.join(repo, junit)
    if junit_abs and os.path.isfile(junit_abs):
        os.remove(junit_abs)  # an old report is never read as this run's

    code, out = run(test_cmd, repo, a.timeout)
    cases = parse_junit(junit_abs) if junit_abs and os.path.isfile(junit_abs) else parse_output(out)
    if tmp and os.path.isfile(junit):
        os.remove(junit)
    return finish(a, repo, shown_cmd, build_cmd, scope, scope_why, code, out, cases, {"apart": False, "why": apart_why})


def run_apart_files(a, repo, base_cmd, files):
    """(exit, joined output, cases, what the run was) of the test files run apart, a JUnit report each for pytest."""
    reports, folder = {}, tempfile.mkdtemp(prefix="run-checks-")
    pytest = re.search(r"\bpytest\b", base_cmd) and "--junitxml" not in base_cmd

    def command_for(f):
        cmd = pick_tests.with_paths(base_cmd, [f])
        if pytest:
            reports.setdefault(f, os.path.join(folder, "%d.xml" % len(reports)))
            cmd = "%s --junitxml=%s" % (cmd, reports[f])
        return cmd
    try:
        ran = ramp_tests.run_files(files, command_for, cwd=repo, timeout=a.timeout)
        cases = []
        for e in ran["files"]:
            if e["exit"] is None:
                raise CannotRun("the test file %s ran past %d seconds" % (e["file"], a.timeout))
            report = reports.get(e["file"])
            cases += parse_junit(report) if report and os.path.isfile(report) else parse_output(e["output"])
    finally:
        import shutil
        shutil.rmtree(folder, ignore_errors=True)
    code = next((e["exit"] for e in ran["files"] if e["exit"]), 0)
    out = "\n".join(e["output"] for e in ran["files"])
    how = {"apart": True, "files": len(files), "most": ran["most"], "seconds": ran["seconds"],
           "one_at_a_time": ran["one_at_a_time"], "fails_only_beside_others": ran["only_beside"], "plain": ran["plain"]}
    return code, out, cases, how


def finish(a, repo, shown_cmd, build_cmd, scope, scope_why, code, out, cases, how):
    if not cases and no_tests_ran(code, out):
        raise CannotRun("the test command ran no test")
    if not cases and code != 0:
        raise CannotRun("the test command failed and no test result could be read")

    scanned = scan_test_files(repo, a.test_file)
    modules = {os.path.splitext(f)[0].replace("/", ".").replace("\\", "."): f for f in a.test_file}
    by_crit, others, problems, warnings = {}, [], [], []
    expanded = []
    for c in cases:
        # A file that cannot even load (its module under test is missing) fails every test in it.
        whole = c["name"] or c["classname"]
        hit = [f for m, f in modules.items()
               if c["result"] == "error" and (whole == m or whole.endswith("." + m) or m.endswith("." + whole))]
        if hit and c["name"] not in scanned:
            for name, info in scanned.items():
                if info["file"] == hit[0]:
                    expanded.append(dict(c, name=name, classname=whole))
            continue
        expanded.append(c)

    for c in expanded:
        text = " ".join([c["classname"], c["name"], scanned.get(c["name"].split("[")[0], {}).get("doc", "")])
        ids = ids_of(text)
        msg = clean(c["message"], a.test_file)
        if not ids:
            if c["result"] in ("fail", "error"):
                others.append({"test": human(c["name"]), "message": msg})
            continue
        for feature, crit in ids:
            if feature is None and a.criteria:
                feats = {x.split(":")[0] for x in a.criteria.split(",")}
                feature = feats.pop() if len(feats) == 1 else None
            key = (feature, crit)
            entry = by_crit.setdefault(key, {"feature": feature, "criterion": crit, "results": [], "message": ""})
            entry["results"].append(c["result"])
            if c["result"] in ("fail", "error") and not entry["message"]:
                entry["message"] = msg

    wanted = []
    if a.criteria:
        for x in a.criteria.split(","):
            feature, _, crit = x.strip().replace("/", ":", 1).partition(":")
            wanted.append((feature, crit))
            by_crit.setdefault((feature, crit), {"feature": feature, "criterion": crit, "results": [], "message": ""})
    texts = criterion_texts(os.path.join(os.path.abspath(a.home), a.product) if a.product else None,
                            {k[0] for k in by_crit if k[0]})

    criteria = []
    for key in sorted(by_crit, key=lambda k: (k[0] or "", k[1].split("-")[0], int(k[1].rsplit("-", 1)[1]))):
        e = by_crit[key]
        res = e["results"]
        if not res:
            result = "no test"
        elif "error" in res:
            result = "error"
        elif "fail" in res:
            result = "fail"
        elif all(r == "skipped" for r in res):
            result = "skipped"
        else:
            result = "pass"
        criteria.append({"feature": e["feature"], "criterion": e["criterion"], "text": texts.get(key, ""),
                         "result": result, "tests": len(res), "message": e["message"]})

    counted = [c for c in expanded if c["result"] != "skipped"]
    tests = {"ran": len(counted), "failed": sum(1 for c in expanded if c["result"] in ("fail", "error")),
             "skipped": sum(1 for c in expanded if c["result"] == "skipped")}

    build = {"command": build_cmd, "result": "none", "message": ""}
    if a.expect == "red":
        build["result"] = "skipped"
        bad = [c for c in criteria if (c["feature"], c["criterion"]) in wanted and c["result"] not in ("fail", "error")]
        for c in bad:
            problems.append("%s %s %s" % (c["feature"], c["criterion"],
                            "has no test" if c["result"] == "no test" else "has a test that does not fail (%s)" % c["result"]))
        ok = not bad and bool(wanted)
        n_tests = sum(c["tests"] for c in criteria if (c["feature"], c["criterion"]) in wanted)
        if wanted and n_tests > TEST_FAN_OUT * len(wanted):
            warnings.append("%d new tests for %d criteria, more than %d times as many: write one test for each "
                            "criterion, and an edge case only where the design names a boundary"
                            % (n_tests, len(wanted), TEST_FAN_OUT))
        if not wanted:
            problems.append("--expect red needs --criteria: the criteria the task's tests must cover")
    else:
        if build_cmd and a.skip_build:
            build["result"] = "skipped"
        elif build_cmd:
            bcode, bout = run(build_cmd, repo, a.timeout)
            build["result"] = "pass" if bcode == 0 else "fail"
            if bcode != 0:
                last = [ln for ln in bout.splitlines() if ln.strip()]
                build["message"] = clean(last[-1] if last else "", a.test_file)
        ok = tests["failed"] == 0 and code == 0 and build["result"] != "fail"
        if code != 0 and tests["failed"] == 0:
            problems.append("the test command exited with %d although no test failed" % code)
        changed = changed_since_red(repo, a.since_red) if a.since_red else []
        for f in changed:
            ok = False
            problems.append("%s changed after it was seen to fail; undo that and change the code" % f)

    result = {"ok": ok, "expect": a.expect, "test_command": shown_cmd,
              "scope": scope or ("task" if a.focus or a.skip_build else "full"), "scope_why": scope_why, "run": how,
              "tests": tests, "build": build, "criteria": criteria, "other_failures": others,
              "problems": problems, "warnings": warnings}
    if a.expect == "red":
        result["test_files"] = fingerprints(repo, a.test_file)
    if a.expect == "green":
        result["round"], result["tries"] = a.round, a.tries
        if a.since_red:
            result["tests_unchanged"] = not changed
        result["stop_and_ask"] = not ok and a.round >= a.tries
    result["plain"] = plain_result(result)
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--design")
    ap.add_argument("--test-command")
    ap.add_argument("--build-command")
    ap.add_argument("--junit")
    ap.add_argument("--test-file", action="append", default=[])
    ap.add_argument("--product")
    ap.add_argument("--criteria")
    ap.add_argument("--expect", choices=("red", "green"), default="green")
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--tries", type=int, default=3)
    ap.add_argument("--focus", action="append", default=[])
    ap.add_argument("--since-start")
    ap.add_argument("--skip-build", action="store_true")
    ap.add_argument("--scope-file")
    ap.add_argument("--since-red")
    ap.add_argument("--timeout", type=int, default=900)
    where.arguments(ap)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        where.folders(a)
        a.design = a.design or places.path("design", a.home)
        a.since_start = where.mine(a.since_start) if a.since_start else None
        result = check(a)
        code = 0 if result["ok"] else 1
    except (CannotRun, where.Stop, places.settings.BadSetting) as exc:
        result = {"ok": False, "cannot_run": str(exc), "plain": "The check could not run: %s." % exc}
        code = 2
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
