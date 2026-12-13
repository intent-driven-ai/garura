#!/usr/bin/env python3
"""S17: a run of /shape-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import gather  # noqa: E402
from test_manifest_support import ManifestCase  # noqa: E402


class ShapeWorkRun(ManifestCase, unittest.TestCase):
    command = "shape-work"
    pages_scenario = "S21"  # S21: the practice pages gathered for the run
    page_scenario = "S20"
    depth_scenario = "S18"

    def test_S8_at_light_no_page_about_the_hidden_tests_is_gathered_or_offered(self):
        for level, there in (("light", False), ("standard", True)):
            p = self.project(level)
            self.assertEqual(any("eval" in e["page"] for e in gather.read_list(p.work)["pages"]), there)
            self.assertEqual("standards/schemas/eval/" in gather.words_for_gatherer(p.run, gather.block_of(p.run.manifest())), there)
            if not there:
                self.assertIn("not on the list", gather.add(p.run, ["standards/schemas/eval/steps-browser.yaml"], "a page")["plain"])
            p.close()


if __name__ == "__main__":
    unittest.main()
