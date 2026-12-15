#!/usr/bin/env python3
"""S13, S16: a run of /design-tech that skipped a step, or leaked an input, never closes as done. The tests are the shared ones
of _shared/test_manifest_support.py for a command whose roles collect their own context, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import COMPONENTS, RoleCase  # noqa: E402


class DesignTechRun(RoleCase, unittest.TestCase):
    command = "design-tech"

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

    def test_S21_the_lead_thinks_on_models_think_and_scribers_write_on_models_write(self):
        p = self.project("standard")
        out = p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        self.assertEqual(out["next"], "go-on")
        import handoff
        forms = handoff.read(p.run)["forms"]
        self.assertEqual([f["changed"] for f in forms if f["role"] == "tech-lead"], [[], []])
        self.assertEqual([f["unit"] for f in forms if f["role"] == "tech-scriber"], [".garura/product/arch/DESIGN.md", ".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/adr/[0-9]*.md"])
        for part in ("`tech-lead` runs on `models.think`", "each `tech-scriber` on `models.write`", "With `agents`, start every one it lists at once", "--role tech-scriber"):
            self.assertIn(part, self.skill())
        with open(os.path.join(COMPONENTS, "agents", "tech-scriber.md"), encoding="utf-8") as fh:
            head = fh.read().split("\n---", 1)[0]
        self.assertIn("wake: never", head)
        self.assertIn("model: sonnet", head)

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
