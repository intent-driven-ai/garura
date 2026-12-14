#!/usr/bin/env python3
"""S14: a run of /fix-work that skipped a step, or leaked an input, never closes as done, for a defect and
for each kind of finding of a review (S17). The tests are the shared ones of
_shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
from test_manifest_support import ManifestCase  # noqa: E402

TEST_STEPS = ("guard-analysis", "light-guard", "guard")
RISKY_STEPS = ("doubt", "second-doubt", "risky-yes")  # only a fix that touches something risky has them: RiskyFixRun
CODE_STEPS = ("analysis", "light-red", "red", "light-green", "fix")


class FixWorkRun(ManifestCase, unittest.TestCase):
    command = "fix-work"
    pages_scenario = "S20"  # S20: the practice pages gathered for the run
    page_scenario = "S16"
    depth_scenario = "S15"
    not_here = ("finding", "restore") + TEST_STEPS + RISKY_STEPS

    def test_a_light_fix_starts_no_agent(self):
        """S15"""
        p = self.project("light")
        p.do_all()
        # only the one that gathers the pages; a lowered bar needs no page chosen, so not even that one
        self.assertEqual({a["agentType"] for a in p.started()}, set() if "pages" in self.not_here else {"context-gatherer"})
        code, out = p.check()
        self.assertEqual(code, 0, out)
        self.assertIn("written in one session, the command's own", out["depth"])
        self.assertIn("is written by this session, with no agent and no brief", self.skill())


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
    not_here = ("finding", "restore") + CODE_STEPS + RISKY_STEPS


class LoweredBarRun(FindingRun):
    """S19: a lowered bar is put back; no test is written and no agent starts."""

    kind = "bar"
    depth_scenario = None
    not_here = ("finding", "freeze", "floor", "pages") + TEST_STEPS + CODE_STEPS + RISKY_STEPS


class RiskyFixRun(FixWorkRun):
    """S21: a fix that touches something risky has its doubt and one yes before its first test; that yes
    answers human.fix-work too, so there is one stop."""

    files = {"analysis.json": {"risky": True}}
    not_here = ("finding", "restore", "stop", "doubt", "second-doubt") + TEST_STEPS  # with no doubt the yes is refused; below

    def test_S21_no_yes_is_recorded_before_the_doubt(self):
        p = self.project()
        self.assertIn("doubt.md", run_check.record_beside(p.run, "yes, approved")["plain"])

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
            self.assertTrue(out["stops"][0]["ok"])
            p.close()


if __name__ == "__main__":
    unittest.main()
