#!/usr/bin/env python3
"""Which tests a run runs (checks.test-scope, #1151, #1167): the tests of what the work touched by default (at a checkpoint
in the middle of a run at `checkpoint`, those of what changed since the last one), the whole suite at `full` or at a
release candidate (--rc), and the whole suite, said so, when the tests cannot be narrowed. build-work S10, fix-work S6
and review-work S12 rest on it.

    python3 test_pick_tests.py
"""
import contextlib
import io
import json
import os
import shlex
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth  # noqa: E402
import pick_tests  # noqa: E402
import settings  # noqa: E402
import test_depth  # noqa: E402

DESIGN = ".garura/product/arch/DESIGN.md"


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class Picks(test_depth.Base):
    def setUp(self):
        super().setUp()
        self.config("")
        self.put(DESIGN, "Test command: `pytest -q`\n")
        for path in ("src/booking.py", "src/prices.py", "src/notes.py", "tests/test_booking.py", "tests/test_prices.py"):
            self.put(path, "x = 1\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.email=a@b.c", "-c", "user.name=A", "commit", "-q", "-m", "base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git"] + list(args), capture_output=True, text=True, check=True).stdout

    def commit(self, *paths, message="work"):
        for path in paths:
            self.put(path, "x = 2\n")
        self.git("add", "-A")
        self.git("-c", "user.email=a@b.c", "-c", "user.name=A", "commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def pick(self, command="build-work", *more, test_command=None, at="end"):
        decision = depth.write(command, self.issue, rc=True if "--rc" in more else None)
        return pick_tests.pick(".", self.base, decision, command=test_command, at=at)

    def main(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = pick_tests.main(list(args))
        return code, json.loads(out.getvalue())

    def test_changed_runs_only_the_tests_named_after_what_the_work_touched_committed_or_not(self):
        """build-work S10, fix-work S6, review-work S12: by default, the tests of what the work touched."""
        self.commit("src/booking.py")
        self.put("tests/test_cancel.py", "x = 1\n")  # a new test, not committed yet
        out = self.pick()
        self.assertEqual((out["asked"], out["scope"]), ("checkpoint", "changed"))
        self.assertEqual(out["tests"], ["tests/test_booking.py", "tests/test_cancel.py"])
        self.assertEqual(out["command"], "pytest -q tests/test_booking.py tests/test_cancel.py")
        self.assertIn("Tests of what the branch touched since it began: 2 files.", out["plain"])

    def test_outside_a_commands_run_the_projects_own_setting_counts(self):
        self.commit("src/booking.py")
        for config, scope, by in (("", "changed", "the default"), ("checks:\n  test-scope: auto\n", "changed", "the default"),
                                  ("checks:\n  test-scope: checkpoint\n", "changed", "the config"), ("checks:\n  test-scope: branch\n", "changed", "the config"), ("checks:\n  test-scope: full\n", "full", "the config")):
            self.config(config)
            code, out = self.main("--base", self.base)
            self.assertEqual((code, out["scope"], out["decided_by"]), (0, scope, by), config)
        self.config("checks:\n  test-scope: some\n")
        code, out = self.main("--base", self.base)
        self.assertEqual((code, out["ok"]), (2, False))

    def test_a_file_no_test_is_named_after_is_said(self):
        self.commit("src/booking.py", "src/notes.py", "README.md")
        out = self.pick()
        self.assertEqual((out["scope"], out["untested"]), ("changed", ["src/notes.py"]))
        self.assertIn("No test is named after src/notes.py", out["plain"])

    def test_the_whole_suite_runs_when_the_tests_cannot_be_narrowed_and_it_says_why(self):
        """build-work S10, fix-work S6, review-work S12: the whole suite, said so, when they cannot be narrowed."""
        self.commit("src/notes.py")
        out = self.pick()
        self.assertEqual((out["scope"], out["command"]), ("full", "pytest -q"))
        self.assertIn("no test is named after a file the work changed", out["plain"])
        self.commit("src/booking.py", "requirements.txt")
        out = self.pick()
        self.assertEqual(out["scope"], "full")
        self.assertIn("requirements.txt, which every test depends on", out["why"])
        self.put("requirements.txt", "x = 2\n")
        for joined in ("pytest -q && npm test", "make test", "pytest | tee log"):
            out = self.pick(test_command=joined)
            self.assertEqual((out["scope"], out["command"]), ("full", joined), joined)
            self.assertIn("cannot be held to some files", out["why"])

    def test_S10_the_files_run_apart_only_where_the_design_says_so(self):
        """build-work S10, fix-work S6, validate-work S18 (#1187): `Test files run apart: yes` and a command that takes
        paths, the files run apart; `no — <why>` or no line, one call, with the reason."""
        self.commit("src/booking.py")
        out = self.pick()
        self.assertEqual((out["apart"], out["files"]), (False, []))
        self.assertIn("They run in one call: the design does not say the test files can run apart.", out["plain"])
        self.put(DESIGN, "Test command: `pytest -q`\nTest files run apart: no \u2014 they share one database\n")
        out = self.pick()
        self.assertFalse(out["apart"])
        self.assertIn("They run in one call: the design says they share one database.", out["plain"])
        self.put(DESIGN, "Test command: `pytest -q`\nTest files run apart: yes\n")
        out = self.pick()
        self.assertEqual((out["apart"], out["files"], out["base_command"]), (True, ["tests/test_booking.py"], "pytest -q"))
        self.assertIn("The 1 test files run apart, one more only while the machine has room.", out["plain"])
        self.put("tests/fixtures/test_data.py", "x = 1\n")
        self.put("tests/test_notes.json", "{}\n")
        out = self.pick("fix-work", "--rc")
        self.assertEqual((out["scope"], out["files"]), ("full", ["tests/test_booking.py", "tests/test_prices.py"]))

    def test_a_make_target_runs_in_one_call_with_its_reason(self):
        self.put(DESIGN, "Test command: `make test`\nTest files run apart: yes\n")
        self.commit("src/booking.py")
        out = self.pick()
        self.assertFalse(out["apart"])
        self.assertIn("cannot be given one file at a time", out["apart_why"])
        self.assertIn("They run in one call:", out["plain"])

    def test_an_npm_command_gets_its_paths_after_two_dashes(self):
        self.commit("src/booking.py")
        out = self.pick(test_command="npm test")
        self.assertEqual(out["command"], "npm test -- tests/test_booking.py")

    def test_at_full_the_whole_suite_runs(self):
        """A person who sets checks.test-scope to full gets the whole suite, at every depth."""
        self.commit("src/booking.py")
        for level in settings.LEVELS:
            self.config("depth: %s\nchecks:\n  test-scope: full\n" % level)
            out = self.pick("fix-work")
            self.assertEqual((out["asked"], out["scope"], out["command"], out["decided_by"]), ("full", "full", "pytest -q", "you set it"))
            self.assertIn("checks.test-scope is full", out["plain"])

    def test_a_release_candidate_runs_the_whole_suite_whatever_the_config_says(self):
        """--rc: a release candidate runs the whole suite (build-work S10, fix-work S6, review-work S12)."""
        self.commit("src/booking.py")
        for command in ("build-work", "fix-work", "review-work"):
            out = self.pick(command, "--rc")
            self.assertEqual((out["scope"], out["decided_by"]), ("full", depth.RC), command)
            self.assertIn("this is a release candidate (--rc)", out["plain"])
            decided = load(depth.file_of(self.issue, command))
            self.assertTrue(decided["rc"])
            self.assertIn("A release candidate (--rc): the whole test suite runs.", decided["plain"])
            self.assertEqual(decided["does"]["checks.test-scope"], "the whole test suite runs")

    def test_run_check_start_keeps_rc_and_the_decision_reads_it_back(self):
        """run_check.py start --rc keeps the run as a release candidate; depth.py reads it from the run's file."""
        work = os.path.join(self.issue, "context", "fix-work")
        self.put(os.path.join(work, "run.json"), json.dumps({"rc": True}))
        self.assertEqual(depth.now(depth.decide("fix-work", self.issue), "checks.test-scope"), "full")
        self.put(os.path.join(work, "run.json"), json.dumps({}))
        decided = depth.decide("fix-work", self.issue)
        self.assertEqual((depth.now(decided, "checks.test-scope"), decided["does"]["checks.test-scope"][:14]),
                         ("checkpoint", "a checkpoint r"))
        import gather
        import run_check
        try:
            run_check.start(run_check.Run("fix-work", self.issue), rc=True)
        except gather.BadGather:
            pass  # this throwaway project has no context tool; the run and its decision are written before it is asked
        self.assertTrue(load(os.path.join(work, "run.json"))["rc"])
        self.assertTrue(load(depth.file_of(self.issue, "fix-work"))["rc"])

    def test_the_setting_takes_auto_checkpoint_branch_or_full_and_nothing_else(self):
        for value, ok in (("checkpoint", True), ("branch", True), ("full", True), ("auto", True), ("changed", True), ("some", False)):
            self.config("checks:\n  test-scope: %s\n" % value)
            code, out = self.ask("review-work")
            self.assertEqual(code == 0, ok, value)
            if not ok:
                self.assertIn("it can be auto, checkpoint, branch or full", out["cannot_run"])

    def test_S10_a_mid_run_checkpoint_picks_since_the_last_checkpoint(self):
        """build-work S10: at checkpoint (light and standard) a checkpoint in the middle of the run picks the tests of what
        changed since the last ticked checkpoint."""
        self.commit("src/booking.py")
        mark = self.commit("todo.md", message="chore(tasks): checkpoint 1 passes")
        self.commit("src/prices.py")
        for level in ("light", "standard"):
            self.config("depth: %s\n" % level)
            out = self.pick(at="checkpoint")
            self.assertEqual((out["from"], out["tests"]), (mark, ["tests/test_prices.py"]), level)
            self.assertIn("Tests of what changed since the last checkpoint (%s): 1 files." % mark[:7], out["plain"])

    def test_S10_the_end_picks_since_the_base_at_light(self):
        """build-work S10: at the plan's last checkpoint the tests of what changed since the base branch, at every depth."""
        self.commit("src/booking.py")
        self.commit("todo.md", message="chore(tasks): checkpoint 1 passes")
        self.commit("src/prices.py")
        self.config("depth: light\n")
        out = self.pick(at="end")
        self.assertEqual((out["from"], out["tests"]), (self.base, ["tests/test_booking.py", "tests/test_prices.py"]))
        self.assertIn("Tests of what the branch touched since it began: 2 files.", out["plain"])

    def test_S10_with_no_ticked_checkpoint_it_picks_since_the_base(self):
        """build-work S10: the first checkpoint of a run has no earlier one, so it picks since the base branch."""
        self.commit("src/booking.py")
        self.config("depth: light\n")
        out = self.pick(at="checkpoint")
        self.assertEqual((out["from"], out["tests"]), (self.base, ["tests/test_booking.py"]))

    def test_S10_branch_picks_since_the_base_at_every_checkpoint(self):
        """build-work S10: at branch (deep) every checkpoint picks the tests of what changed since the base branch."""
        self.commit("src/booking.py")
        self.commit("todo.md", message="chore(tasks): checkpoint 1 passes")
        self.commit("src/prices.py")
        self.config("depth: deep\n")
        for at in ("checkpoint", "end"):
            out = self.pick(at=at)
            self.assertEqual((out["asked"], out["from"]), ("branch", self.base), at)
            self.assertEqual(out["tests"], ["tests/test_booking.py", "tests/test_prices.py"], at)

    def test_the_script_writes_its_answer_and_says_when_no_test_command_is_known(self):
        self.commit("src/prices.py")
        depth.write("build-work", self.issue)
        code, out = self.main("--depth-file", depth.file_of(self.issue, "build-work"), "--base", self.base, "--out", "scope.json")
        self.assertEqual((code, out["tests"]), (0, ["tests/test_prices.py"]))
        self.assertEqual(load("scope.json")["scope"], "changed")
        os.remove(DESIGN)
        code, out = self.main("--base", self.base)
        self.assertEqual((code, out["ok"]), (2, False))
        self.assertIn("no test command", out["plain"])
        code, out = self.main("--base", self.base, "--test-command", "pytest")
        self.assertEqual((code, out["command"]), (0, "pytest " + shlex.quote("tests/test_prices.py")))



class SeveralRepositories(unittest.TestCase):
    def test_each_repository_reads_its_own_command_and_the_plain_one_where_it_has_none(self):
        design = "Test command: `npm test`\nTest command (api): `pytest -q`\nBuild command: `npm run build`\n"
        read = lambda repository: pick_tests.TEST_COMMAND.search(pick_tests.for_repository(design, repository)).group(1)  # noqa: E731
        self.assertEqual((read("api"), read("web-app"), read(None)), ("pytest -q", "npm test", "npm test"))
        self.assertIn("npm run build", pick_tests.for_repository(design, "api"))
        self.assertIsNone(pick_tests.TEST_COMMAND.search(pick_tests.for_repository("- Test command (api): `pytest`", "web-app")))


if __name__ == "__main__":
    unittest.main()
