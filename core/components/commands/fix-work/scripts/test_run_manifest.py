#!/usr/bin/env python3
"""S14: a run of /fix-work that skipped a step, or leaked an input, never closes as done, for a defect and
for each kind of finding of a review (S17). The tests are the shared ones of
_shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import analysis  # noqa: E402
import run_check  # noqa: E402
import stop_page
from test_manifest_support import ANALYSIS, REPORT, RISKY_FIX, ManifestCase, call, write

TEST_STEPS = ("guard-analysis", "guard")
RISKY_STEPS = ("approach", "doubt", "second-doubt", "risky-yes")  # only a fix that touches something risky has them: RiskyFixRun
CODE_STEPS = ("analysis", "light-red", "red", "light-green", "fix")


class FixWorkRun(ManifestCase, unittest.TestCase):
    command = "fix-work"
    pages_scenario = "S20"  # S20: each role asks for what it must know; no page is gathered for the run
    page_scenario = "S16"
    depth_scenario = "S15"
    not_here = ("finding", "restore") + TEST_STEPS + RISKY_STEPS
    light_agents = {"defect-analyst", "code-builder"}  # the analyst, then one builder for the test and the fix

    def test_a_light_fix_has_one_builder_for_the_test_and_the_fix_and_no_test_writer(self):
        """S15: the command writes nothing itself; at same one builder writes the test first and then the fix."""
        p = self.project("light")
        p.do_all()
        self.assertEqual({a["agentType"] for a in p.started()}, self.light_agents)
        code, out = p.check()
        self.assertEqual(code, 0, out)
        self.assertIn("one builder writes the tests and the code", out["depth"])
        self.assertIn("no test writer starts", self.skill())

    def test_the_command_names_no_skill_and_no_page_and_starts_no_gatherer(self):
        """S20, S8: the analysis is the defect analyst's; the command holds the workflow."""
        skill = self.skill()
        for words in ("No gatherer starts", "`defect-analyst`, job `analysis`", "fix_run.py branch", "fix_run.py commit"):
            self.assertIn(words, skill)
        for words in ("author-defect-analysis", "author-failing-tests", "author-code", "commit-files", "cut-branch", "<pages>"):
            self.assertNotIn(words, skill)
        for name in os.listdir(os.path.join(HERE, "..", "reference")):
            with open(os.path.join(HERE, "..", "reference", name), encoding="utf-8") as fh:
                self.assertNotRegex(fh.read(), r"author-|commit-files|cut-branch|context-gatherer", name)

    def test_an_agent_that_never_asked_what_its_role_must_know_leaves_the_run_incomplete(self):
        """S20"""
        if self.kind_of() == "bar":
            return
        p = self.project()
        p.do_all()
        path, at = p.brief("defect-analyst", "analysis")
        p.agent("defect-analyst", "Read %s and do what it says." % path, [("Read", {"file_path": path})], at)
        p.hand_in("defect-analyst")
        _, out = p.check()
        self.assertIn("the defect-analyst never asked what it must know", " ".join(m["what"] for m in out["missing"]))

    def test_the_builders_fix_job_collects_its_own_context_as_every_role_does(self):
        """S20: `fix` is the builder's own job here, never a lead's round of fixes that starts from what is wrong."""
        if self.kind_of() != "defect":
            return
        p = self.project()
        path, _ = p.brief("code-builder", "fix")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Collect what you must know yourself", text)
        self.assertIn("handoff.md", text)

    def kind_of(self):
        return getattr(self, "kind", "defect")

    def test_S22_an_analyst_mid_job_hands_in_mid_job_and_is_woken_while_its_wake_setting_allows_and_a_question_comes_back_to_ask(self):
        import handoff
        if self.kind_of() == "bar":
            return
        p = self.project()
        p.brief("defect-analyst", "analysis")
        argv = ["hand-in", "--command", "fix-work", "--issue-dir", p.issue, "--role", "defect-analyst", "--manifest", p.run.manifest_file]
        with unittest.mock.patch("sys.stdin", __import__("io").StringIO('{"status": "done", "says": "fix, fn-book, one file."}')):
            code, out = call(handoff.main, argv)
        self.assertEqual(code, 1)  # the analysis is one step of the job that lasts until the person's yes
        self.assertIn("mid-job", out["plain"])
        write(p.work + "/defect-analyst/handoff.md", "Done: the cause. Next: the page, once the check passes.\n")
        for size, woken in ((1000, True), (900000, False)):
            with unittest.mock.patch.object(handoff, "held", return_value=size):
                out = p.hand_in("defect-analyst", {"status": "mid-job", "says": "fix, fn-book, one file."})
                self.assertEqual((out["wake"], out["handoff"].endswith("defect-analyst/handoff.md")), (woken, True))
        question = {"decides": "product", "question": "Is a visit at midnight on the day it starts or the day before?",
                    "propose": "The day it starts", "matters": "the wrong day is shown otherwise", "example": "a ward, a hotel",
                    "rests_on": "the feature page"}
        p.brief("defect-analyst", "analysis")
        write(p.work + "/defect-analyst/handoff.md", "Done: the cause. Next: the page.\n")
        out = p.hand_in("defect-analyst", {"status": "mid-job", "says": "needs_decision, fn-book.", "ask": [question]})
        self.assertEqual(out["ask"][0]["propose"], "The day it starts")
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            self.assertTrue(handoff.may_wake(p.run, handoff.read(p.run), "defect-analyst"))
            code, out = call(handoff.main, ["end", "--command", "fix-work", "--issue-dir", p.issue, "--role", "defect-analyst", "--manifest", p.run.manifest_file])
            self.assertEqual((code, out["ended"]), (0, "defect-analyst"))
            self.assertFalse(handoff.may_wake(p.run, handoff.read(p.run), "defect-analyst"))  # after the yes, a new analyst starts
        skill = self.skill()
        for words in ("SendMessage", "`wake` was true", "handoff.md", "never the chat", "handoff.py end --command fix-work", "`mid-job`"):
            self.assertIn(words, skill)

    def test_S22_the_builders_fix_rounds_are_mid_job_and_its_tidy_ends_the_job(self):
        import handoff
        if self.kind_of() != "defect":
            return
        p = self.project()
        for job, mid in (("fix", True), ("tests-and-code", True), ("tidy", False), ("test", False), ("guard", False)):
            self.assertEqual(handoff.mid_step(p.run, job), mid, job)
        p.brief("code-builder", "tidy")
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            self.assertFalse(p.hand_in("code-builder", {"status": "done", "says": "Tidied."})["wake"])


class FindingRun(FixWorkRun):
    """S17: a run for a finding that is wrong behaviour has every step of a defect."""

    kind = "behaviour"
    not_here = ("finding", "restore") + TEST_STEPS + RISKY_STEPS

    def project(self, level="standard"):
        self.files = {"finding.json": {"id": "F3", "kind": self.kind}}  # what the step leaves again
        p = super().project(level)
        p.put(p.work + "/finding.json", self.files["finding.json"])
        return p


class MissingTestRun(FindingRun):
    """S18: a missing test needs its proof on the broken copy, and no red and no fix."""

    kind = "test"
    light_agents = {"defect-analyst", "test-engineer"}  # no code is written, so the guard's test is the test writer's at every value
    not_here = ("finding", "restore") + CODE_STEPS + RISKY_STEPS


class LoweredBarRun(FindingRun):
    """S19: a lowered bar is put back; no test is written and no agent starts."""

    kind = "bar"
    depth_scenario = None
    light_agents = set()
    not_here = ("finding", "freeze", "floor") + TEST_STEPS + CODE_STEPS + RISKY_STEPS


class RiskyFixRun(FixWorkRun):
    """S21: a fix that touches something risky has its doubt and one yes before its first test; that yes
    answers human.fix-work too, so there is one stop."""

    files = {"analysis.json": dict(ANALYSIS, **RISKY_FIX)}
    not_here = ("finding", "restore", "stop", "doubt", "second-doubt") + TEST_STEPS  # with no doubt the yes is refused; below

    def test_S21_no_yes_is_recorded_before_the_doubt(self):
        p = self.project()
        self.assertIn("doubt.md", run_check.record_beside(p.run, "yes, approved")["plain"])

    def test_S21_the_ordinary_yes_does_not_stand_for_the_yes_to_a_risky_fix(self):
        p = self.project()
        for step in p.run.manifest()["steps"]:
            if step["id"] in ("report", "analysis", "approach", "doubt"):
                p.do_step(step)
        page = call(analysis.main, ["page", "--command", "fix-work", "--issue-dir", p.issue])[1]  # with no --doubt said
        self.assertIn("### What the doubt check found", page["show"])
        self.assertIn("this fix is risky", run_check.record_stop(p.run, "yes, approved")["plain"])
        self.assertTrue(run_check.record_beside(p.run, "yes, approved")["ok"])

    def test_S21_at_deep_a_second_new_reviewer_doubts_it_before_the_yes(self):
        p = self.project("deep")
        p.do_all()
        self.assertEqual(p.check()[0], 0)
        self.assertEqual([a["agentType"] for a in p.started()].count("fresh-eyes-reviewer"), 2)
        os.remove(p.work + "/doubt-2.md")
        self.assertIn("second-doubt", [m["step"] for m in p.check()[1]["missing"]])

    def test_S21_the_one_yes_is_asked_for_with_the_stop_off_too(self):
        self.settings = {"fix-work": "off"}
        for left_out in (None, "risky-yes"):
            p = self.project()
            p.do_all(leave_out=left_out)
            if left_out:
                run_check.record_stop(p.run, skipped=True)
            _, out = p.check()
            self.assertEqual([m["step"] for m in out["missing"]], [left_out] if left_out else [], out)
            self.assertEqual(out["stops"][0]["ok"], not left_out)  # a skip is refused, whatever the config says
            p.close()

    def later(self, evidence="full", session=None, typed=None):
        """A run that got as far as the yes, and a later one for the same defect that fixed it and went on to the end."""
        p = self.project(config="evidence: %s\n" % evidence)
        steps = p.run.manifest()["steps"]
        asked = ("report", "analysis", "approach", "doubt", "second-doubt", "risky-yes")
        for step in steps:
            if step["id"] in asked[:-1]:
                p.do_step(step)
            if step["id"] == "report":
                p.put(p.work + "/report.md", REPORT, p.now())
        p.doubt_answer(words="yes, that way", typed=typed)
        p.later_run(session)
        p.put(p.work + "/report.md", REPORT, p.now())  # each run copies the issue again, word for word
        for step in steps:
            if step["id"] not in asked + ("stop",):
                p.do_step(step)
        return p, lambda: p.check(*(["--summary", "The defect is fixed."] if evidence == "summary" else []))

    def test_S21_a_later_run_that_goes_on_with_the_yes_wants_no_new_analysis_and_closes_as_done(self):
        """fn-doubt-risky-fix criterion-4"""
        for evidence, session in (("summary", None), ("full", "0001-session")):  # in the same session of Claude Code, and in another one
            with self.subTest(evidence=evidence, session=session):
                p, check = self.later(evidence, session)
                p.show_page()
                p.change(p.work + "/stop-draft.md", "by themselves", "on their own")
                call(stop_page.main, ["--command", "fix-work", "--issue-dir", p.issue, "--draft", p.work + "/stop-draft.md", "--doubt"])
                code, out = check()
                self.assertEqual((code, out["missing"], out["out_of_order"]), (0, [], []), out["plain"])
                p.close()
        p, check = self.later(typed="no, not yet")
        code, out = check()
        self.assertEqual(code, 1)
        self.assertIn("analysis", [m["step"] for m in out["missing"]])  # they never typed that yes, so the run starts over


if __name__ == "__main__":
    unittest.main()
