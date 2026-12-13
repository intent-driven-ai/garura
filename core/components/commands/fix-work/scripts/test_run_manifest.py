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
from test_manifest_support import ManifestCase  # noqa: E402

TEST_STEPS = ("guard-analysis", "light-guard", "guard")
CODE_STEPS = ("analysis", "light-red", "red", "light-green", "fix")


class FixWorkRun(ManifestCase, unittest.TestCase):
    command = "fix-work"
    pages_scenario = "S20"  # S20: the practice pages gathered for the run
    page_scenario = "S16"
    depth_scenario = "S15"
    not_here = ("finding", "restore") + TEST_STEPS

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
    not_here = ("finding", "restore") + TEST_STEPS

    def project(self, level="standard"):
        self.files = {"finding.json": {"id": "F3", "kind": self.kind}}  # what the step leaves again
        p = super().project(level)
        p.put(p.work + "/finding.json", self.files["finding.json"])
        return p


class MissingTestRun(FindingRun):
    """S18: a missing test needs its proof on the broken copy, and no red and no fix."""

    kind = "test"
    not_here = ("finding", "restore") + CODE_STEPS


class LoweredBarRun(FindingRun):
    """S19: a lowered bar is put back; no test is written and no agent starts."""

    kind = "bar"
    depth_scenario = None
    not_here = ("finding", "freeze", "floor", "pages") + TEST_STEPS + CODE_STEPS


if __name__ == "__main__":
    unittest.main()
