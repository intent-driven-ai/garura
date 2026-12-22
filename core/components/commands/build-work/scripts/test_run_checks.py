#!/usr/bin/env python3
"""Tests for run_checks.py. Run: python3 test_run_checks.py

Each test builds a small project in a temporary folder. Its "test command" is a little Python
script that writes a JUnit XML report with the cases the test chooses, so no test runner has to
be installed.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "run_checks.py")

FAKE_RUNNER = r'''
import json, sys
cases = json.load(open("cases.json"))
out = ['<?xml version="1.0"?><testsuites><testsuite name="t">']
for c in cases:
    out.append('<testcase classname="%s" name="%s">' % (c.get("classname", "tests.test_booking"), c["name"]))
    if c["result"] == "fail":
        out.append('<failure message="%s">tests/test_booking.py:41: in test\n    assert resp.status == 409</failure>' % c.get("message", ""))
    if c["result"] == "error":
        out.append('<error message="%s"/>' % c.get("message", ""))
    if c["result"] == "skipped":
        out.append('<skipped/>')
    out.append('</testcase>')
out.append('</testsuite></testsuites>')
open("report.xml", "w").write("".join(out))
sys.exit(1 if any(c["result"] in ("fail", "error") for c in cases) else 0)
'''

FEATURE_PAGE = """# Feature: Book a visit

Serves: bi-1   ·   Stage: confirmed

## Expectation
- Acceptance criteria:
  - Given a free slot, when a patient books it, then the visit is booked and the slot is taken
  - Given a slot in the past, when a patient books it, then the booking is refused
  - Must never: two patients hold the same slot
  - Must never: a patient books for someone else
- Example: Pat books 9:00 on Monday.
"""


class RunChecks(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.write("runner.py", FAKE_RUNNER)
        self.write(".garura/product/arch/DESIGN.md", "# Design\n\n## Tests\nTest command: `%s runner.py`\n"
                                       "Build command: `%s -c \"import sys; sys.exit(0)\"`\n"
                   % (sys.executable, sys.executable))
        self.write(".garura/product/product/_index.yaml",
                   "features:\n  - {id: fn-book-visit, capability: cap-booking, page: care/booking/book-visit.md}\n")
        self.write(".garura/product/product/care/booking/book-visit.md", FEATURE_PAGE)
        self.write("tests/test_booking.py",
                   'def test_books_a_free_slot():\n    """fn-book-visit criterion-1: a free slot is booked."""\n'
                   '    assert book(1) == "booked"\n\n'
                   'def test_fn_book_visit__never_1_no_double_booking():\n    assert False\n')

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def run_check(self, cases, *args):
        self.write("cases.json", json.dumps(cases))
        p = subprocess.run([sys.executable, SCRIPT, "--repo", self.dir, "--junit", "report.xml",
                            "--product", ".garura/product/product", "--test-file", "tests/test_booking.py"] + list(args),
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_S3_red_passes_when_every_criterion_fails_before_code(self):
        """S3: tests are written and fail before any code: red mode is ok when each criterion fails."""
        code, out = self.run_check(
            [{"name": "test_books_a_free_slot", "result": "fail", "message": "NameError: name 'book' is not defined"},
             {"name": "test_fn_book_visit__never_1_no_double_booking", "result": "fail"}],
            "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:never-1")
        self.assertEqual(code, 0, out)
        self.assertEqual({c["criterion"]: c["result"] for c in out["criteria"]}, {"criterion-1": "fail", "never-1": "fail"})
        self.assertEqual(out["build"]["result"], "skipped")

    def test_S3_red_refuses_a_test_that_passes_before_code(self):
        """S3: a test that passes before any code exists sends the task back to the test writer."""
        code, out = self.run_check(
            [{"name": "test_books_a_free_slot", "result": "pass"},
             {"name": "test_fn_book_visit__never_1_no_double_booking", "result": "fail"}],
            "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:never-1")
        self.assertEqual(code, 1)
        self.assertTrue(any("criterion-1" in p and "does not fail" in p for p in out["problems"]), out["problems"])

    def test_S3_red_refuses_a_criterion_with_no_test(self):
        """S3: every criterion of the task needs a failing test before the builder starts."""
        code, out = self.run_check(
            [{"name": "test_books_a_free_slot", "result": "fail"}],
            "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:criterion-2")
        self.assertEqual(code, 1)
        self.assertTrue(any("criterion-2 has no test" in p for p in out["problems"]))

    def test_S14_light_work_never_changes_a_test_after_it_was_seen_to_fail(self):
        """S14: at the light depth one agent writes tests and code, so the green check compares the tests."""
        red = os.path.join(self.dir, "red.json")
        both = [{"name": "test_books_a_free_slot", "result": "fail"}]
        self.run_check(both, "--expect", "red", "--criteria", "fn-book-visit:criterion-1", "--out", red)
        passing = [{"name": "test_books_a_free_slot", "result": "pass"}]
        code, out = self.run_check(passing, "--since-red", red)
        self.assertEqual((code, out["tests_unchanged"]), (0, True))
        self.assertNotIn("tests_unchanged", self.run_check(passing)[1])
        self.write("tests/test_booking.py", "def test_books_a_free_slot():\n    assert True\n")
        code, out = self.run_check(passing, "--since-red", red)
        self.assertEqual((code, out["tests_unchanged"]), (1, False))
        self.assertIn("changed after it was seen to fail", " ".join(out["problems"]))
        self.assertEqual(self.run_check(passing, "--since-red", os.path.join(self.dir, "none.json"))[0], 2)

    def test_S4_plain_result_holds_no_test_code_or_path(self):
        """S4: the builder never receives test code or the eval: the plain result has the criterion
        words and the message, never a test file's path, an assert line or the eval folder."""
        code, out = self.run_check(
            [{"name": "test_books_a_free_slot", "result": "pass"},
             {"name": "test_fn_book_visit__never_1_no_double_booking", "result": "fail",
              "message": "AssertionError: assert 2 == 1 (tests/test_booking.py:9)"}])
        self.assertEqual(code, 1)
        plain = out["plain"]
        self.assertIn("fn-book-visit never-1", plain)
        self.assertIn("two patients hold the same slot", plain)
        self.assertIn("2 == 1", plain)
        for leak in ("tests/test_booking.py", "test_booking", "assert ", "resp.status", "eval/", ":9"):
            self.assertNotIn(leak, plain)

    def test_S11_red_warns_when_new_tests_are_more_than_three_times_the_criteria(self):
        """S11: one test for each criterion; a fan-out of near-identical cases earns a warning."""
        cases = [{"name": "test_fn_book_visit__criterion_1_case_%d" % i, "result": "fail"} for i in range(7)]
        code, out = self.run_check(
            cases + [{"name": "test_fn_book_visit__never_1_one", "result": "fail"}],
            "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:never-1")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(out["warnings"]), 1)
        self.assertIn("8 new tests for 2 criteria", out["warnings"][0])
        self.assertIn("Warning:", out["plain"])

    def test_S11_red_does_not_warn_at_three_tests_for_each_criterion_or_fewer(self):
        cases = [{"name": "test_fn_book_visit__criterion_1_case_%d" % i, "result": "fail"} for i in range(3)]
        cases += [{"name": "test_fn_book_visit__never_1_case_%d" % i, "result": "fail"} for i in range(3)]
        code, out = self.run_check(cases, "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:never-1")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["warnings"], [])

    def test_S10_a_task_round_runs_the_focus_tests_and_leaves_the_build_for_the_checkpoint(self):
        """S10: per task, the focused tests only and no build; at a checkpoint, the whole suite and the build."""
        self.write(".garura/product/arch/DESIGN.md", "Test command: `%s runner.py`\nBuild command: `%s -c \"import sys; sys.exit(1)\"`\n"
                   % (sys.executable, sys.executable))
        cases = [{"name": "test_books_a_free_slot", "result": "pass"}]
        code, out = self.run_check(cases, "--focus", "tests/test_booking.py", "--skip-build")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["scope"], "task")
        self.assertEqual(out["build"]["result"], "skipped")
        self.assertTrue(out["test_command"].endswith("runner.py tests/test_booking.py"), out["test_command"])
        code, out = self.run_check(cases)
        self.assertEqual(code, 1)
        self.assertEqual(out["scope"], "full")
        self.assertEqual(out["build"]["result"], "fail")

    def test_S10_at_a_checkpoint_the_tests_checks_test_scope_picked_run_with_the_build(self):
        """S10: at changed only the tests pick_tests.py named run, at full or --rc the whole suite; the build runs either way."""
        cases = [{"name": "test_books_a_free_slot", "result": "pass"}]
        self.write("scope.json", json.dumps({"ok": True, "scope": "changed", "tests": ["tests/test_booking.py"],
                                             "why": "the tests of the 1 files the work changed"}))
        code, out = self.run_check(cases, "--scope-file", os.path.join(self.dir, "scope.json"))
        self.assertEqual((code, out["scope"], out["build"]["result"]), (0, "changed", "pass"), out)
        self.assertTrue(out["test_command"].endswith("runner.py tests/test_booking.py"), out["test_command"])
        self.write("scope.json", json.dumps({"ok": True, "scope": "full", "tests": [], "why": "this is a release candidate (--rc)"}))
        code, out = self.run_check(cases, "--scope-file", os.path.join(self.dir, "scope.json"))
        self.assertEqual((out["scope"], out["scope_why"]), ("full", "this is a release candidate (--rc)"))
        self.assertTrue(out["test_command"].endswith("runner.py"), out["test_command"])
        self.write("scope.json", json.dumps({"ok": False, "plain": "The tests cannot be picked: no test command."}))
        code, out = self.run_check(cases, "--scope-file", os.path.join(self.dir, "scope.json"))
        self.assertEqual(code, 2)
        self.assertIn("no test command", out["plain"])

    def run_apart(self, *args):
        """run_checks in this process, with a fake load and free memory that always leave room (#1187)."""
        import contextlib
        import io
        sys.path.insert(0, HERE)
        import run_checks
        import ramp_tests
        saved = ramp_tests.load_now, ramp_tests.free_now, ramp_tests.STEP
        ramp_tests.load_now, ramp_tests.free_now, ramp_tests.STEP = (lambda: 0.1), (lambda: 90), 0.05
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = run_checks.main(["--repo", self.dir, "--product", ".garura/product/product"] + list(args))
        finally:
            ramp_tests.load_now, ramp_tests.free_now, ramp_tests.STEP = saved
        return code, json.loads(out.getvalue())

    def apart_project(self, apart="yes"):
        self.write(".garura/product/arch/DESIGN.md", "## Tests\nTest command: `%s`\nTest files run apart: %s\n"
                   "Build command: none \u2014 a script project\n" % (sys.executable, apart))
        busy = os.path.join(self.dir, "busy")
        self.write("tests/test_booking.py", "import sys, time\ntime.sleep(0.3)\n"
                   "print('FAILED tests/test_booking.py::test_fn_book_visit__criterion_2_refuses_the_past - the past was booked')\n"
                   "sys.exit(1)\n")
        self.write("tests/test_slots.py", "import os, time\nopen(%r, 'w').close()\ntime.sleep(1.0)\nos.remove(%r)\n" % (busy, busy))
        self.write("tests/test_prices.py", "import os, sys, time\ntime.sleep(0.4)\n"
                   "print('FAILED tests/test_prices.py::test_fn_book_visit__never_2_for_someone_else - busy') if os.path.exists(%r) else None\n"
                   "sys.exit(1 if os.path.exists(%r) else 0)\n" % (busy, busy))
        return ["--focus", "tests/test_slots.py", "--focus", "tests/test_booking.py", "--focus", "tests/test_prices.py"]

    def test_S10_where_the_design_says_so_the_files_run_apart_and_the_joined_output_names_each_criterion(self):
        """S10 (#1187): `Test files run apart: yes`, the files run apart while the (fake) machine has room; the joined
        output still names the criterion that fails; a file that fails only beside others passes alone and is listed."""
        code, out = self.run_apart(*self.apart_project())
        self.assertEqual(code, 1, out)
        self.assertTrue(out["run"]["apart"], out["run"])
        self.assertEqual(out["run"]["files"], 3)
        self.assertGreaterEqual(out["run"]["most"], 2)
        self.assertEqual(out["run"]["fails_only_beside_others"], ["tests/test_prices.py"])
        failing = [(c["criterion"], c["result"]) for c in out["criteria"] if c["result"] != "pass"]
        self.assertEqual(failing, [("criterion-2", "fail")])
        self.assertIn("at a time while the machine had room", out["plain"])
        self.assertIn("1 failed only beside others and passed alone", out["plain"])
        self.assertNotIn("tests/test_prices.py", out["plain"])

    def test_S10_run_apart_no_or_a_missing_line_means_one_call_as_before(self):
        """S10 (#1187): `no — <why>`, or no line at all, the tests run in one call and the answer says why."""
        focus = self.apart_project("no \u2014 they share one database")
        code, out = self.run_apart(*focus)
        self.assertFalse(out["run"]["apart"])
        self.assertIn("Test files: run in one call: the design says they share one database.", out["plain"])
        self.write(".garura/product/arch/DESIGN.md", "Test command: `%s`\n" % sys.executable)
        code, out = self.run_apart(*focus)
        self.assertEqual(out["run"], {"apart": False, "why": "the design does not say the test files can run apart"})

    def test_S7_green_says_stop_and_ask_on_the_last_try(self):
        """S7: a task that cannot pass in the tries stops and asks: stop_and_ask on the last round."""
        cases = [{"name": "test_fn_book_visit__never_1_no_double_booking", "result": "fail"}]
        code, out = self.run_check(cases, "--round", "2", "--tries", "3")
        self.assertEqual(code, 1)
        self.assertFalse(out["stop_and_ask"])
        code, out = self.run_check(cases, "--round", "3", "--tries", "3")
        self.assertTrue(out["stop_and_ask"])

    def test_green_passes_when_tests_and_build_pass(self):
        code, out = self.run_check([{"name": "test_books_a_free_slot", "result": "pass"},
                                    {"name": "test_fn_book_visit__never_1_no_double_booking", "result": "pass"}])
        self.assertEqual(code, 0, out)
        self.assertEqual(out["build"]["result"], "pass")
        self.assertIn("Tests: 2 ran, 0 fail. Build passes.", out["plain"])

    def test_green_fails_when_the_build_breaks(self):
        self.write(".garura/product/arch/DESIGN.md", "Test command: `%s runner.py`\nBuild command: `%s -c \"import sys; "
                   "print('error: cannot find module booking'); sys.exit(2)\"`\n" % (sys.executable, sys.executable))
        code, out = self.run_check([{"name": "test_books_a_free_slot", "result": "pass"}])
        self.assertEqual(code, 1)
        self.assertEqual(out["build"]["result"], "fail")
        self.assertIn("Build breaks", out["plain"])

    def test_an_earlier_test_that_fails_is_named_as_a_regression(self):
        code, out = self.run_check([{"name": "test_opening_hours_are_kept", "result": "fail", "message": "1 != 2"}])
        self.assertEqual(out["other_failures"][0]["test"], "opening hours are kept")
        self.assertIn("regression", out["plain"])

    def test_a_file_that_cannot_load_fails_every_test_in_it(self):
        """A collection error names the module; each test in the file counts as an error of its criterion."""
        code, out = self.run_check(
            [{"name": "tests.test_booking", "classname": "", "result": "error",
              "message": "ModuleNotFoundError: No module named 'clinic.booking'"}],
            "--expect", "red", "--criteria", "fn-book-visit:criterion-1,fn-book-visit:never-1")
        self.assertEqual(code, 0, out)
        self.assertEqual({c["criterion"]: c["result"] for c in out["criteria"]}, {"criterion-1": "error", "never-1": "error"})

    def test_no_test_command_cannot_run(self):
        self.write(".garura/product/arch/DESIGN.md", "# Design\n")
        code, out = self.run_check([])
        self.assertEqual(code, 2)
        self.assertIn("no test command", out["cannot_run"])

    def test_zero_tests_is_not_a_pass(self):
        self.write(".garura/product/arch/DESIGN.md", "Test command: `%s -c \"print('collected 0 items')\"`\n" % sys.executable)
        p = subprocess.run([sys.executable, SCRIPT, "--repo", self.dir], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)

    def test_output_lines_are_read_when_there_is_no_report(self):
        self.write(".garura/product/arch/DESIGN.md", "Test command: `%s -c \"print('FAILED tests/test_booking.py::"
                   "test_fn_book_visit__criterion_2_refuses_the_past - assert 200 == 409'); raise SystemExit(1)\"`\n"
                   % sys.executable)
        p = subprocess.run([sys.executable, SCRIPT, "--repo", self.dir, "--product", ".garura/product/product"],
                           capture_output=True, text=True)
        out = json.loads(p.stdout)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(out["criteria"][0]["criterion"], "criterion-2")
        self.assertIn("a slot in the past", out["plain"])


class TestIds(unittest.TestCase):
    def test_both_forms_and_the_defect_tag_are_read(self):
        sys.path.insert(0, HERE)
        import run_checks
        self.assertEqual(run_checks.ids_of("fn-book-visit criterion-2: refuses the past"),
                         [("fn-book-visit", "criterion-2")])
        self.assertEqual(run_checks.ids_of("fn-book-visit/never-1"), [("fn-book-visit", "never-1")])
        self.assertEqual(run_checks.ids_of("tests.test_booking test_fn_book_visit__never_1_one_slot"),
                         [("fn-book-visit", "never-1")])
        self.assertEqual(run_checks.ids_of("test_fn_book_visit__criterion_12_x"), [("fn-book-visit", "criterion-12")])
        self.assertEqual(run_checks.ids_of("defect: a code comes off twice"), [])


if __name__ == "__main__":
    unittest.main()
