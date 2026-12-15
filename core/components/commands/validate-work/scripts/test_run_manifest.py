#!/usr/bin/env python3
"""S14: a run of /validate-work that skipped a step, or leaked an input, never closes as done. The tests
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


class ValidateWorkRun(ManifestCase, unittest.TestCase):
    command = "validate-work"
    pages_scenario = "S17"  # S17: no page is copied and no gatherer starts; each role asks for its own
    page_scenario = "S15"
    depth_scenario = "S16"
    not_here = ("own-tests",)  # only a run with nothing else to check has it; below
    files = {"lens-plan.json": {"lenses": [{"lens": n, "run": True} for n in (
        "functional", "performance", "accessibility", "security")]}}

    def test_S18_a_run_that_plans_the_projects_own_tests_needs_their_result(self):
        for left_out in (None, "own-tests"):
            self.files = {"lens-plan.json": {"lenses": [{"lens": "functional", "run": False}, {"lens": "own-tests", "run": True}]}}
            p = self.project("light")
            p.do_all(leave_out=left_out)
            _, out = p.check()
            self.assertEqual([m["step"] for m in out["missing"]], [left_out] if left_out else [], out)
            p.close()


    def test_S17_an_auditor_or_the_test_engineer_that_handed_nothing_in_never_lets_the_run_close(self):
        for role, job in (("accessibility-auditor", "audit"), ("test-engineer", "names")):
            p = self.project()
            p.do_all()
            path = p.work + "/handoffs.json"
            with open(path, encoding="utf-8") as fh:
                state = json.load(fh)
            state["forms"] = [f for f in state["forms"] if f["role"] != role]
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(state, fh)
            code, out = p.check()
            self.assertEqual(code, 1)
            self.assertIn("what the %s hands in (%s)" % (role, job), " ".join(m["what"] for m in out["missing"]))
            p.close()

    def test_S17_the_command_holds_the_workflow_names_no_skill_and_no_page_and_starts_no_gatherer(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotIn("context-gatherer", skill)
        self.assertNotRegex(skill, r"(knowledge|standards)/[\w/-]+\.(md|yaml)")
        for part in ("agent_brief.py --agent test-engineer --job names", "lens_run.py reports", "lens_run.py page", "lens_run.py keep"):
            self.assertIn(part, skill)


if __name__ == "__main__":
    unittest.main()
