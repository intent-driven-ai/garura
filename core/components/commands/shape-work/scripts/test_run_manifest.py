#!/usr/bin/env python3
"""S8, S9, S10, S12, S17, S18, S20, S21, S22: a run of /shape-work, whose roles collect their own context (handoff.py, ADR 079).
The delivery lead plans and the eval engineer writes the hidden eval, and neither sees the other's work. A run that skipped a step,
or leaked an input, never closes as done.

    python3 test_run_manifest.py
"""
import json
import os
import re
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import agent_brief  # noqa: E402
import handoff  # noqa: E402
import hidden_eval  # noqa: E402
import run_check  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleProject, call, fixture_pages, write, product_choice  # noqa: E402

FEATURE = """# Feature: Book a visit

## Expectation
- Acceptance criteria:
  - Given a free time, when the person books it, then the time is theirs
"""
PLAN = """# Plan: patients book a visit

Source spec: .garura/product/product/
Issue: #9
Features: fn-book

## Overview
Patients book a free time by themselves.

## Decisions
- The booking interface follows the design.

## Dependency graph
stored visits -> the booking interface

## Task 1: A patient books a free time

**Delivers:** A patient books a free time and sees it as theirs.
**Covers:** fn-book/criterion-1
**Files likely touched:** src/book.py
**Check:**
- [ ] Tests pass: `pytest -q`
**Depends on:** none
**Size:** S
**Estimate:** 1h
**Risk:** high: the first slice

## Checkpoint: after task 1
- [ ] The tests pass

## Risks
| Risk | Impact | What reduces it |
|------|--------|-----------------|

## Open questions
- none
"""
TODO = "# Tasks\n\n- [ ] Task 1: A patient books a free time\n- [ ] Checkpoint: after task 1\n"
EVAL = """`@feature-fn-book`
# Feature: fn-book — Book a visit

Written from the feature page `.garura/product/product/fn-book.md`. Surface kind: command line.

`@criterion-1`
## Scenario: the person books a free time
* When I run [the booking command]
* Then the exit code is 0

## Names

- `[the booking command]`: the command that books a time

## Lines covered

- `@criterion-1`: Given a free time, when the person books it, then the time is theirs
"""
PICKS = {"delivery-lead": [{"sections": ["interfaces.1"]}], "eval-engineer": [{"sections": ["interfaces.1"]}],
         "fresh-eyes-reviewer": [{"sections": ["doubt.1"]}]}
LIBRARY = os.path.join(fixture_pages(), "context", "standards", "schemas", "eval", "steps-command-line.yaml")
QUESTION = {"decides": "product", "question": "May a person book for someone else?", "propose": "No, only for themselves.",
            "why": "Booking for others needs a second check.", "matters": "a wrong visit is booked", "example": "a pharmacy, a gym, a salon",
            "rests_on": ".garura/product/product/fn-book.md:5"}


class ShapeProject(RoleProject):
    def __init__(self, *args, **more):
        super().__init__(*args, picks=PICKS, **more)
        write(".garura/product/product/fn-book.md", FEATURE)
        library = ".garura/core/context/standards/schemas/eval/steps-command-line.yaml"
        os.makedirs(os.path.dirname(library), exist_ok=True)
        shutil.copy(LIBRARY, library)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the feature and the step library")
        self.eval_good = True

    def plan_it(self, prompt):
        """The delivery lead asks, writes the plan and the task list, and hands them in."""
        call_ = self.ask(self.lead, work="cut the bookings into tasks", project="a clinic's booking service in Java 21")
        write(self.issue + "/specs/plan.md", PLAN)
        write(self.issue + "/specs/todo.md", TODO)
        return self.work_of(prompt, self.lead, [call_], {"status": "done", "says": "The plan is there.", "product": "the bookings of a clinic",
                                                         "approve": "One task, the booking itself, comes first because it is the riskiest."})

    def eval_it(self, out, ask=False):
        """The eval engineer asks, writes the eval, and hands it in; then the command's script says what is next."""
        call_ = self.ask("eval-engineer", work="write the hidden eval of the bookings", project="a clinic's booking service in Java 21")
        self.agent("eval-engineer", out["prompt"], [("Read", {"file_path": out["prompt"].split()[1]}), call_])
        eval_dir = self.issue + "/evidence/eval"
        write(eval_dir + "/fn-book.feature", EVAL if self.eval_good else EVAL.replace("* Then the exit code is 0", "* Then it works"))
        shutil.copy(eval_dir + "/libraries/steps-command-line.yaml", eval_dir + "/steps-command-line.yaml")
        form = {"status": "done", "says": "The eval is there.", **({"ask": [QUESTION]} if ask else {})}
        code, said = self.cli("hand-in", "--role", "eval-engineer", text=form)
        assert code == 0, said
        return self.hidden("next")

    def hidden(self, do):
        return call(hidden_eval.main, [do, "--issue-dir", self.issue, "--manifest", self.run.manifest_file])[1]

    def whole(self, rounds=1, leave_out=None, light=False):
        """Every step of a run, less the one named."""
        if leave_out != "docs":
            write(self.work + "/docs.json", {"ok": True, "action": "none"})
        if leave_out != "guard":
            write(self.work + "/guard.json", {"state": "none", "open": 0})
        if leave_out == "plan":
            write(self.issue + "/specs/plan.md", PLAN)
            write(self.issue + "/specs/todo.md", TODO)
            return
        out = self.plan_it(self.started["prompt"])
        assert out["next"] == "go-on", out
        for n in range(1, rounds + 1):
            if leave_out != ("review" if n == 1 else "second-review"):
                self.review(n=n)
        if leave_out == "check":
            os.remove(self.work + "/check.json")
        started = self.hidden("start")
        if leave_out != "eval" and started["next"] == "start":
            assert self.eval_it(started)["next"] == "go-on"
        if leave_out != "stop":
            self.last_page()
        if leave_out != "mark":
            write(self.work + "/mark.json", {"ok": True, "action": "body"})
        if leave_out == "snapshot":
            os.remove(self.issue + "/checkpoint/shape-work-snapshot.json")
        if leave_out != "record":
            write(self.issue + "/evidence/shape-work-20261215-1200.md", "# The run\n")


class ShapeWorkRun(unittest.TestCase):
    command = "shape-work"

    def test_S23_the_plan_rests_on_the_product_named_else_kept_else_the_only_one(self):
        product_choice(self, "shape-work", "product")
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("--product", fh.read())

    def project(self, level="standard", config="evidence: full\n"):
        p = ShapeProject(self.command, None, absent=(".garura/project/issues/9/specs/plan.md", ".garura/project/issues/9/specs/todo.md"), level=level, config=config)
        self.addCleanup(p.close)
        p.started = p.start()
        self.assertTrue(p.started["ok"], p.started)
        return p

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_S12_S17_S21_a_run_that_did_every_step_closes_as_done_at_every_depth_and_says_what_each_role_was_told(self):
        for level, rounds in (("light", 0), ("standard", 1), ("deep", 2)):
            with self.subTest(level=level):
                p = self.project(level)
                p.whole(rounds)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (0, True), out)
                self.assertEqual(out["leaks"], {"checked": True, "found": []})
                self.assertIn("The delivery lead was told", out["pages"]["plain"])
                if level != "light":
                    self.assertIn("The eval engineer was told", out["pages"]["plain"])
                p.close()

    def test_S17_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        self.assertEqual(run_check.manifest_problems(data, self.command), [])
        for step in [s["id"] for s in data["steps"]]:
            with self.subTest(step=step):
                p = self.project("deep")
                p.whole(2, leave_out=step)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (1, False), step)
                named = [m["step"] for m in out["missing"]] + ["stop" for s in out["stops"] if not s["ok"]]
                self.assertIn({"review": "second-review"}.get(step, step), named, out["plain"])
                self.assertEqual(p.closed_as()["step"], "incomplete")
                p.close()

    def test_S8_S18_at_light_no_eval_engineer_starts_and_the_reply_says_there_are_no_hidden_tests(self):
        p = self.project("light")
        out = p.hidden("start")
        self.assertEqual(out["next"], "go-on")
        self.assertIn("no hidden eval is written", out["plain"])
        self.assertFalse(os.path.exists(p.issue + "/evidence/eval"))
        self.assertIn("there are no hidden tests", self.skill())

    def test_S8_S9_the_planner_never_gets_the_eval_and_the_eval_engineer_never_gets_the_plan(self):
        p = self.project()
        write(p.issue + "/evidence/eval/fn-book.feature", EVAL)
        write(p.issue + "/specs/plan.md", PLAN)
        for agent, path in (("delivery-lead", p.issue + "/evidence/eval/fn-book.feature"), ("eval-engineer", p.issue + "/specs/plan.md"),
                            ("fresh-eyes-reviewer", p.issue + "/evidence/eval")):
            code, out = call(agent_brief.main, ["--agent", agent, "--job", {"delivery-lead": "plan", "eval-engineer": "eval"}.get(agent, "review"),
                                                "--run", p.work, "--manifest", p.run.manifest_file, "--input", "it=" + path])
            self.assertEqual(code, 1, (agent, out))

    def test_S8_S20_S9_the_eval_engineers_question_reaches_the_page_and_never_a_new_delivery_lead(self):
        p = self.project()
        p.plan_it(p.started["prompt"])
        started = p.hidden("start")
        self.assertEqual((started["agent"], started["model"]), ("eval-engineer", "opus"))
        with open(p.work + "/to-eval-engineer-criteria.json", encoding="utf-8") as fh:
            given = json.load(fh)
        self.assertEqual((list(given["features"]), given["libraries"]), (["fn-book"], ["steps-command-line.yaml"]))
        self.assertEqual(p.eval_it(started, ask=True)["next"], "go-on")
        page = p.cli("page")[1]
        self.assertEqual(page["next"], "ask")
        self.assertIn("May a person book for someone else?", page["show"])
        self.assertIn("# Approve: the bookings of a clinic, in tasks a builder takes one at a time", page["show"])
        self.assertLessEqual(len(page["show"].split()), 600)
        out = p.cli("fix", "--say", "split the booking in two")[1]
        self.assertEqual(out["agent"], "delivery-lead")
        with open(p.work + "/to-delivery-lead-decided.json", encoding="utf-8") as fh:
            self.assertNotIn("someone else", fh.read())

    def test_S22_every_error_of_the_eval_check_goes_to_one_new_eval_engineer_once_then_the_run_stops(self):
        p = self.project()
        p.plan_it(p.started["prompt"])
        p.eval_good = False
        out = p.eval_it(p.hidden("start"))
        self.assertEqual((out["next"], out["agent"]), ("start", "eval-engineer"))
        with open(p.work + "/to-eval-engineer-1.json", encoding="utf-8") as fh:
            self.assertIn("not one sentence of the step library", fh.read())
        stopped = p.eval_it(out)
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(stopped["errors"])
        self.assertIn("once in a run", self.skill())

    def test_S22_the_plans_check_goes_to_one_new_delivery_lead_on_the_model_the_script_names(self):
        p = self.project()
        self.assertEqual((p.started["agent"], p.started["model"]), ("delivery-lead", "opus"))
        with open(p.started["prompt"].split()[1], encoding="utf-8") as fh:
            self.assertNotIn("needs-person", fh.read())
        call_ = p.ask(p.lead, work="cut the bookings into tasks")
        write(p.issue + "/specs/plan.md", PLAN.replace("Issue: #9", "Issue: #8"))
        write(p.issue + "/specs/todo.md", TODO)
        out = p.work_of(p.started["prompt"], p.lead, [call_], {"status": "done", "says": "There.", "product": "the bookings of a clinic",
                                                               "approve": "One task comes first."})
        self.assertEqual((out["next"], out["agent"]), ("start", "delivery-lead"))
        self.assertIn("on the `model` and at the `effort` it prints", self.skill())

    def test_the_command_holds_the_workflow_names_no_skill_and_no_page(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(?:knowledge|standards)/[\w/-]+\.(?:md|yaml)")
        for part in ("run_check.py start --command shape-work", "handoff.py next --command shape-work", "handoff.py page --command shape-work",
                     "stop_page.py --command shape-work", "run_check.py stop --command shape-work --issue-dir <I> --answer",
                     "run_check.py check --command shape-work --issue-dir <I> --summary", "agent_brief.py --agent fresh-eyes-reviewer",
                     "reference/review-questions.md", "hidden_eval.py start", "hidden_eval.py next", "resolve_issue.py switch",
                     "no other word", "exactly as it is", "**incomplete**", "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command shape-work [^`]*\[--depth")
        self.assertNotIn("depth.py", skill)


if __name__ == "__main__":
    unittest.main()
