#!/usr/bin/env python3
"""S11: a run of /review-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import COMPONENTS, ManifestCase  # noqa: E402


class ReviewWorkRun(ManifestCase, unittest.TestCase):
    command = "review-work"
    pages_scenario = "S18"  # S18: no page is copied and no gatherer starts; each reviewer asks for its own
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


    def test_S18_a_reviewer_that_handed_nothing_in_never_lets_the_run_close(self):
        p = self.project()
        p.do_all()
        path = p.work + "/handoffs.json"
        with open(path, encoding="utf-8") as fh:
            state = json.load(fh)
        state["forms"] = [f for f in state["forms"] if f["role"] != "coverage-reviewer"]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(state, fh)
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("what the coverage-reviewer hands in (review)", " ".join(m["what"] for m in out["missing"]))

    def test_S18_the_command_holds_the_workflow_names_no_skill_and_no_page_and_starts_no_gatherer(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotIn("context-gatherer", skill)
        self.assertNotRegex(skill, r"(knowledge|standards)/[\w/-]+\.(md|yaml)")
        for part in ("self_review.py", "reviewer_inputs.py --scan", "review_run.py reports", "review_run.py page", "review_run.py keep"):
            self.assertIn(part, skill)


if __name__ == "__main__":
    unittest.main()
