#!/usr/bin/env python3
"""S14: a run of /fix-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class FixWorkRun(ManifestCase, unittest.TestCase):
    command = "fix-work"
    page_scenario = "S16"
    depth_scenario = "S15"

    def test_a_light_fix_starts_no_agent(self):
        """S15"""
        p = self.project("light")
        p.do_all()
        self.assertEqual((os.path.exists(p.issue + "/briefs"), p.agents), (False, 0))
        code, out = p.check()
        self.assertEqual(code, 0, out)
        self.assertIn("written in one session, the command's own", out["depth"])
        self.assertIn("is written by this session, with no agent and no brief", self.skill())


if __name__ == "__main__":
    unittest.main()
