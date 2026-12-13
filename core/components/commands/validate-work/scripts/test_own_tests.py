#!/usr/bin/env python3
"""own_tests.py: the project's own suite, run once on a fresh copy when nothing else would be checked (S18)."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_tests  # noqa: E402


class OwnTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.project = os.path.join(self.root, "project")
        os.makedirs(self.project)
        self.out = os.path.join(self.root, "out", "own-tests.json")

    def run_it(self, command, *more, run=True):
        plan = os.path.join(self.root, "plan.json")
        with open(plan, "w") as fh:
            json.dump({"lenses": [{"lens": "own-tests", "run": run, "command": command}]}, fh)
        said = io.StringIO()
        with redirect_stdout(said):
            code = own_tests.main(["--plan", plan, "--out", self.out, "--project", self.project] + list(more))
        return code, json.loads(said.getvalue())

    def test_S18_the_suite_runs_once_on_a_copy_and_is_called_the_projects_own(self):
        code, out = self.run_it("echo ran >> %s/count; echo x > made.txt; echo '3 passed'" % self.root)
        self.assertEqual((code, out["verdict"]), (0, "pass"), out)
        self.assertIn("the project's own tests", out["reason"])
        self.assertIn("not the hidden ones", out["reason"])
        self.assertEqual(os.listdir(self.project), [])  # S13: the project is as it was
        with open(os.path.join(self.root, "count")) as fh:
            self.assertEqual(fh.read(), "ran\n")
        with open(self.out) as fh:
            self.assertEqual(json.load(fh), out)

    def test_S18_the_number_of_tests_that_passed_is_said_and_one_nobody_gave_is_not_made_up(self):
        for said, count in (("===== 12 passed, 1 skipped in 0.1s =====", 12), ("Tests:       7 passed, 7 total", 7), ("Ran 9 tests in 0.1s\n\nOK (skipped=2)", 7),
                            ("ok   clinic/book 0.2s", None)):
            code, out = self.run_it("printf '%s\n'" % said)
            self.assertEqual((code, out["passed"]), (0, count), said)
            self.assertIn("the project's own tests, %d passed" % count if count else "how many ran, it did not say", out["reason"])

    def test_S18_a_suite_that_hides_its_failure_behind_a_zero_is_no_pass(self):
        self.assertEqual(self.run_it("echo '2 failed, 10 passed in 0.4s'")[1]["verdict"], "fail")

    def test_S18_a_failing_suite_fails_and_shows_its_last_words(self):
        code, out = self.run_it("echo '1 failed: books twice'; exit 1")
        self.assertEqual((code, out["verdict"], out["tail"]), (1, "fail", "1 failed: books twice"))

    def test_S18_a_suite_that_ran_no_test_could_not_start_or_never_ended_is_no_pass(self):
        for command, more in (("echo 'collected 0 items'", ()), ("no-such-command-here", ()), ("sleep 5", ("--timeout", "1"))):
            self.assertEqual(self.run_it(command, *more)[1]["verdict"], "incomplete", command)

    def test_it_runs_nothing_the_plan_did_not_ask_for(self):
        self.assertEqual(self.run_it("echo x", run=False)[0], 2)


if __name__ == "__main__":
    unittest.main()
