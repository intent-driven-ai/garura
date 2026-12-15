#!/usr/bin/env python3
"""S13, S16, S21, S22: a run of /design-tech that skipped a step, or leaked an input, never closes as done. The tests are the shared ones
of _shared/test_manifest_support.py for a command whose roles collect their own context, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
from test_manifest_support import COMPONENTS, RoleCase, product_choice  # noqa: E402


class DesignTechRun(RoleCase, unittest.TestCase):
    command = "design-tech"

    def test_S23_the_design_is_written_for_the_product_named_else_kept_else_the_only_one(self):
        product_choice(self, "design-tech", "design")
        self.assertIn("--product", self.skill())

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_S14_S15_the_script_says_the_depth_and_the_last_page_is_one_page_it_checked(self):
        p = self.project("standard")
        self.assertIn("Depth: standard", p.started["depth"])
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask")
        self.assertLessEqual(len(out["show"].split()), 600)
        self.assertEqual(p.cli("page")[1]["show"], out["show"])

    def test_S21_each_start_says_its_model_and_effort_and_an_older_config_naming_only_writer_gets_opus_throughout(self):
        p = self.project("standard", config="evidence: full\nmodels:\n  writer: sonnet\n")
        self.assertEqual((p.started["model"], p.started["effort"]), ("opus", "medium"))
        out = (p.collect(p.started), p.choices()[1])[1]
        self.assertEqual((out["model"], out["effort"]), ("opus", "medium"))
        self.assertIn("on the `model` and at the `effort` it prints", self.skill())

    def test_S22_every_error_of_the_check_goes_to_one_new_tech_lead_once_then_the_run_stops_with_what_fails(self):
        p = self.project("standard")
        p.passes = False
        out = p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        self.assertEqual((out["next"], out["agent"], out["model"]), ("start", "tech-lead", "opus"))
        stopped = p.fixed(out["prompt"])
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(stopped["errors"])
        self.assertIn("once in a run", self.skill())

    def test_the_command_holds_the_workflow_and_names_no_skill(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        for part in ("run_check.py start --command design-tech", "handoff.py next --command design-tech", "run_check.py stop --command design-tech --issue-dir <I> --choices",
                     "handoff.py page --command design-tech", "stop_page.py --command design-tech", "run_check.py stop --command design-tech --issue-dir <I> --answer",
                     "run_check.py check --command design-tech --issue-dir <I> --summary", "agent_brief.py --agent fresh-eyes-reviewer", "reference/review-questions.md",
                     "no other word", "exactly as it is", "**incomplete**", "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command design-tech [^`]*\[--depth")
        self.assertNotIn("depth.py", skill)


if __name__ == "__main__":
    unittest.main()
