#!/usr/bin/env python3
"""S11: a run of /review-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class ReviewWorkRun(ManifestCase, unittest.TestCase):
    command = "review-work"
    pages_scenario = "S18"  # S18: the practice pages gathered for the run
    page_scenario = "S13"
    depth_scenario = "S12"
    not_here = ("accept",)  # a review accepts nothing; the run of --accept is checked below

    def accepting(self, words, said):
        p = self.project()
        p.put(p.work + "/accept.json", {"ok": True, "words": words})
        p.say("/review-work --accept F1 --reason \"%s\"" % said)
        p.put(p.issue + "/evidence/review-work-20261213-0900.md")
        return p.check()

    def test_S17_a_run_that_only_records_an_acceptance_closes_as_done(self):
        code, out = self.accepting("the report is gone next week", "the report is gone next week")
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_S17_an_acceptance_whose_reason_no_person_typed_never_closes(self):
        code, out = self.accepting("it is low risk", "the report is gone next week")
        self.assertEqual((code, [m["step"] for m in out["missing"]]), (1, ["accept"]))


if __name__ == "__main__":
    unittest.main()
