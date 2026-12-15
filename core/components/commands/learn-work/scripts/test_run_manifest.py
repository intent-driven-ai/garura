#!/usr/bin/env python3
"""S6, S8, S11, S12, S13, S14, S15, S16: a run of /learn-work, whose lessons analyst collects its own context (handoff.py,
ADR 079). The command holds the workflow; a script makes the page; the decision records are drafted after the yes. A run that
skipped a step, or leaked an input, never closes as done.

    python3 test_run_manifest.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import lessons as lessons_py  # noqa: E402
import run_check  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleProject, call, write  # noqa: E402

ROLE = "lessons-analyst"
INPUT = {"ok": True, "issues": [9], "evidence": [{"id": "E1", "kind": "review", "issue": 9, "source": "the review of #9", "text": "the lint ran by hand"},
                                                 {"id": "E2", "kind": "fix", "issue": 9, "source": "fix-work", "text": "the clock was read twice"}],
         "owed": ["F2 on pull request #4, accepted by the owner until 2027-01-31: the slow query stays for now"], "problems": [], "empty": False}
LESSONS = {"lessons": [
    {"id": "L1", "issue": 9, "goes_to": "changelog", "rule": "When a patient books, they see the time at once, because it is kept.", "evidence": ["E1"],
     "changelog": {"section": "Added", "text": "Patients book a free time by themselves.", "ref": "#9"}},
    {"id": "L2", "issue": 9, "goes_to": "adr", "rule": "When the time of a visit is read, read the one clock, because two clocks disagreed.",
     "evidence": ["E2"], "adr": {"decision": "The service reads the time from one clock", "reasons": ["E2"], "alternatives": ["each part reads its own"],
                                 "affects": ["the booking interface"]}}]}
ADR = """# ADR 001 — The service reads the time from one clock

**Status:** Proposed
**Date:** 2026-12-15

## Context
Two clocks disagreed.
"""
PICKS = {ROLE: [{"sections": ["interfaces.1"]}], "fresh-eyes-reviewer": [{"sections": ["doubt.1"]}]}
QUESTION = {"decides": "product", "question": "Is the slow query still wanted for now?", "propose": "Yes, until the end of January.",
            "why": "Otherwise it is fixed first.", "matters": "the owed finding is forgotten", "example": "a shop, a school, a garage", "rests_on": "E1"}


class LearnProject(RoleProject):
    def __init__(self, *args, empty=False, **more):
        super().__init__(*args, picks=PICKS, **more)
        write(".garura/project/issues/9/context/learn-work/lessons-input.json", dict(INPUT, empty=True) if empty else INPUT)

    def draft(self, prompt, ask=False, good=True):
        """The lessons analyst asks, writes the lessons and hands them in."""
        call_ = self.ask(ROLE, work="draw the lessons of #9", project="a clinic's booking service")
        write(self.work + "/lessons.json", LESSONS if good else {"lessons": [dict(LESSONS["lessons"][0], evidence=["E9"])]})
        return self.work_of(prompt, ROLE, [call_], {"status": "done", "says": "Two lessons.", **({"ask": [QUESTION]} if ask else {})})

    def lessons(self, *argv):
        return call(lessons_py.main, list(argv))[1]

    def draft_records(self):
        """After the yes: a new lessons analyst drafts the record, and the script lists it."""
        out = self.lessons("decisions", "--issue-dir", self.issue, "--manifest", self.run.manifest_file)
        assert out["next"] == "start", out
        call_ = self.ask(ROLE, work="draft the decision records of #9", project="a clinic's booking service")
        write(".garura/product/arch/adr/001-one-clock.md", ADR)
        said = self.work_of(out["prompt"], ROLE, [call_], {"status": "done", "says": "One record.", "decisions": [
            {"decision": "The service reads the time from one clock", "rests_on": ["E2"], "record": ".garura/product/arch/adr/001-one-clock.md"}]})
        assert said["next"] == "go-on", said
        return self.lessons("decisions", "--issue-dir", self.issue)

    def whole(self, leave_out=None):
        """Every step of a run, less the one named."""
        if leave_out == "lessons":
            write(self.work + "/lessons.json", LESSONS)
        else:
            assert self.draft(self.started["prompt"])["next"] == "go-on"
        if leave_out != "stop" and leave_out != "lessons":
            self.last_page()
        if leave_out != "propose":
            write(self.work + "/proposed.json", {"proposed": []})
        if leave_out != "changelog":
            write(self.work + "/changelog.json", {"ok": True})
            write(self.work + "/changelog-check.json", {"ok": True})
        if leave_out not in ("decisions", "lessons"):
            assert self.draft_records()["next"] == "go-on"
        if leave_out == "check":  # the check runs each time an agent hands in: a run in which it never ran has no answer of it
            os.remove(self.work + "/lessons-check.json")
        if leave_out != "uat":
            write(self.work + "/uat.json", {"ok": True, "posted": True})
        if leave_out == "collect":
            os.remove(self.work + "/lessons-input.json")
        if leave_out != "record":
            write(self.issue + "/evidence/learn-work-20261215-1200.md", "# The run\n")


class LearnWorkRun(unittest.TestCase):
    command = "learn-work"

    def project(self, level="standard", config="evidence: full\n", empty=False):
        p = LearnProject(self.command, None, level=level, config=config, empty=empty)
        self.addCleanup(p.close)
        p.started = p.start()
        self.assertTrue(p.started["ok"], p.started)
        return p

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_S9_S12_S15_a_run_that_did_every_step_closes_as_done_and_says_what_the_lessons_analyst_was_told(self):
        for level in ("light", "standard", "deep"):
            with self.subTest(level=level):
                p = self.project(level)
                self.assertEqual((p.started["agent"], p.started["model"]), (ROLE, "opus"))
                p.whole()
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (0, True), out)
                self.assertEqual(out["leaks"], {"checked": True, "found": []})
                self.assertIn("The lessons analyst was told", out["pages"]["plain"])
                p.close()

    def test_S12_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        self.assertEqual(run_check.manifest_problems(data, self.command), [])
        for step in [s["id"] for s in data["steps"] if s["id"] != "uat"]:  # the sign-off may be left out, when it is recorded as skipped
            with self.subTest(step=step):
                p = self.project()
                p.whole(leave_out=step)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (1, False), step)
                named = [m["step"] for m in out["missing"]] + ["stop" for s in out["stops"] if not s["ok"]]
                self.assertIn(step, named, out["plain"])
                p.close()

    def test_S11_with_nothing_to_learn_from_nobody_starts_and_the_run_closes_with_its_record(self):
        p = self.project(empty=True)
        self.assertEqual(p.started["next"], "go-on")
        self.assertNotIn("prompt", p.started)
        write(p.issue + "/evidence/learn-work-20261215-1200.md", "# The run\nNothing to learn from yet.\n")
        code, out = p.check()
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_S13_S14_S7_the_page_is_made_by_a_script_and_holds_the_lessons_what_is_owed_and_every_question(self):
        p = self.project()
        p.draft(p.started["prompt"], ask=True)
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        page = out["show"]
        self.assertLessEqual(len(page.split()), 600)
        for part in ("When the time of a visit is read, read the one clock", "Added: Patients book a free time by themselves.",
                     "F2 on pull request #4", "Is the slow query still wanted for now?", "No sign-off was given"):
            self.assertIn(part, page)
        self.assertIn("exactly as it is", self.skill())
        self.assertIn("stop_page.py --command learn-work", self.skill())

    def test_S6_S8_no_record_is_written_before_the_yes_and_none_is_accepted_after_it(self):
        p = self.project()
        p.draft(p.started["prompt"])
        self.assertFalse(os.path.exists(".garura/product/arch/adr"))
        p.last_page()
        listed = p.draft_records()
        self.assertEqual(listed["records"], [".garura/product/arch/adr/001-one-clock.md"])
        with open(".garura/product/arch/adr/001-one-clock.md", encoding="utf-8") as fh:
            self.assertIn("**Status:** Proposed", fh.read())

    def test_S16_every_error_of_the_lessons_check_goes_to_one_new_lessons_analyst_once_then_the_run_stops(self):
        p = self.project()
        out = p.draft(p.started["prompt"], good=False)
        self.assertEqual((out["next"], out["agent"], out["model"]), ("start", ROLE, "opus"))
        stopped = p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "Put right."})
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(any("E9" in e for e in stopped["errors"]))
        self.assertIn("once in a run", self.skill())

    def test_the_command_holds_the_workflow_names_no_skill_and_no_page(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(?:knowledge|standards)/[\w/-]+\.(?:md|yaml)")
        for part in ("run_check.py start --command learn-work", "handoff.py next --command learn-work", "handoff.py page --command learn-work",
                     "run_check.py stop --command learn-work --issue-dir <I> --answer", "run_check.py check --command learn-work --issue-dir <I> --summary",
                     "lessons.py decisions --issue-dir <I>", "no other word", "**incomplete**", "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command learn-work [^`]*\[--depth")


if __name__ == "__main__":
    unittest.main()
