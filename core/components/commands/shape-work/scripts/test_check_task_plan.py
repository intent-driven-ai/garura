#!/usr/bin/env python3
"""Tests for check_task_plan.py, and for the steps of shape-work that a script cannot run.

    python3 test_check_task_plan.py

Each test names the scenario of reference/ice.md it checks (S1 ... S12).
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMAND = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_task_plan as ctp  # noqa: E402

INDEX = {
    "intents": [{"id": "bi-1", "stage": "confirmed", "page": "intents/bi-1.md"}],
    "features": [
        {"id": "fn-book", "capability": "cap-booking", "intents": ["bi-1"], "stage": "confirmed",
         "page": "booking/book.md"},
        {"id": "fn-cancel", "capability": "cap-booking", "intents": ["bi-1"], "stage": "confirmed",
         "page": "booking/cancel.md"},
        {"id": "fn-deposit", "capability": "cap-booking", "intents": ["bi-1"], "stage": "superseded",
         "page": "booking/deposit.md"},
    ],
}

BOOK = """# Feature: Book a visit

Serves: bi-1   ·   Stage: confirmed

## Intent
A patient books a free slot.

## Expectation
- When it is refused: the time is taken: "That time has just gone"
- Acceptance criteria:
  - Given a free slot, when the patient books it, then the slot is theirs
  - Given a taken slot, when the patient books it, then they see "That time has just gone"
  - Must never: two patients hold the same slot
  - Must never: a patient books a slot in the past
- Example: the patient books Monday at nine

## Sources
- brief.md:4
"""

CANCEL = """# Feature: Cancel a visit

Serves: bi-1   ·   Stage: confirmed

## Expectation
### Acceptance criteria
- Given a booked visit, when the patient cancels it, then the slot is free
- Must never: a patient cancels someone else's visit

## Sources
- brief.md:6
"""

DEPOSIT = "# Feature: Pay a deposit\n\nSuperseded by the decision to drop fees.\n"

PLAN_HEAD = """# Plan: patients book and cancel visits

Source spec: .garura/product/product/
Issue: #42
Features: fn-book, fn-cancel

## Overview
Patients book and cancel their own visits.

## Decisions
- The booking interface follows .garura/product/arch/DESIGN.md, Interfaces.

## Dependency graph
stored visits -> booking interface -> cancel

"""

PLAN_TAIL = """
## Risks
| Risk | Impact | What reduces it |
|------|--------|-----------------|

## Open questions
- none
"""


def task(n, title, covers, size="S", risk="medium", depends="none", criteria=0, check=True, files="src/a.py", estimate="1h"):
    acs = "\n**Acceptance criteria:**\n%s\n" % "\n".join(
        "- [ ] condition %d" % i for i in range(1, criteria + 1)) if criteria else ""
    chk = "- [ ] Tests pass: `pytest -q`\n- [ ] Build succeeds: `make`" if check else ""
    return """## Task {n}: {title}

**Delivers:** {title}.

**Covers:** {covers}
{acs}
**Files likely touched:** {files}

**Check:**
{chk}

**Depends on:** {depends}
**Size:** {size}
{est}**Risk:** {risk}: a reason
""".format(n=n, title=title, covers=covers, acs=acs, chk=chk, depends=depends, files=files, size=size, risk=risk,
           est="**Estimate:** %s\n" % estimate if estimate else "")


CHECKPOINT = "## Checkpoint: after the tasks above\n- [ ] The tests pass\n"


def plan(*blocks):
    """<specs>/plan.md: the head, the task and checkpoint blocks in build order, then the rest."""
    return PLAN_HEAD + "\n".join(blocks) + PLAN_TAIL


def todo(*blocks):
    """<specs>/todo.md: one checklist line per block, in the same order."""
    lines = []
    for block in blocks:
        head = block.splitlines()[0][3:]
        lines.append("- [ ] %s" % head)
    return "# Tasks\n\n" + "\n".join(lines) + "\n"


GOOD_BLOCKS = (
    task(1, "Set up the linter", "setup", risk="low", files="pyproject.toml"),
    task(2, "A patient books a free slot",
         "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, fn-book/never-2", risk="high", depends="1"),
    CHECKPOINT,
    task(3, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1", depends="2"),
    CHECKPOINT,
)
PLAN = plan(*GOOD_BLOCKS)
GOOD_TODO = todo(*GOOD_BLOCKS)

CONSTRAINTS = """# Constraints

## Enforced
| Dimension | Rule | Why this number | Checked by | Runs at |

## To set up
- the linter: `pip install ruff`; prove it before it bites
"""

STEPS = """schema: { name: eval-step-library, version: 1 }
kind: command-line
matches: ["command line"]
steps:
  - {id: setup, keyword: Given, text: "{name} is set up", does: x}
  - {id: run, keyword: When, text: "I run {value}", does: x}
  - {id: exit-code, keyword: Then, text: "the exit code is {n}", does: x}
  - {id: output-has, keyword: Then, text: "the output contains {value}", does: x}
  - {id: output-lacks, keyword: Then, text: "the output does not contain {value}", does: x}
"""

BOOK_EVAL = """`@feature-fn-book`
# Feature: fn-book — Book a visit

Written from the feature page `.garura/product/product/booking/book.md`. Surface kind: command line.

## Background:
* Given [the clinic] is set up

`@criterion-1`
## Scenario: a free slot is booked
* When I run "[the book command] --slot mon-9"
* Then the exit code is 0

`@criterion-2`
## Scenario: a taken slot is refused
* When I run "[the book command] --slot taken"
* Then the output contains "That time has just gone"

`@never-1`
## Scenario: two patients never hold one slot
* When I run "[the book command] --slot mon-9 --twice"
* Then the exit code is 1

## Names

- `[the clinic]`: a test clinic with one free slot
- `[the book command]`: the command that books a slot

## Untestable

- `@never-2`: the design gives no clock to set, so "in the past" has no exact step yet

## Lines covered

- `@criterion-1`: Given a free slot, when the patient books it, then the slot is theirs
- `@criterion-2`: Given a taken slot, when the patient books it, then they see "That time has just gone"
- `@never-1`: two patients hold the same slot
- `@never-2`: a patient books a slot in the past
"""

CANCEL_EVAL = """`@feature-fn-cancel`
# Feature: fn-cancel — Cancel a visit

`@criterion-1`
## Scenario: a cancelled slot is free
* When I run "[the cancel command] --visit 1"
* Then the exit code is 0

`@never-1`
## Scenario: nobody cancels someone else's visit
* When I run "[the cancel command] --visit 2"
* Then the output does not contain "cancelled"

## Names

- `[the cancel command]`: the command that cancels a visit

## Lines covered

- `@criterion-1`: Given a booked visit, when the patient cancels it, then the slot is free
- `@never-1`: a patient cancels someone else's visit
"""


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


class Fixture(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.mkdtemp(prefix="shape-work-")
        self.addCleanup(shutil.rmtree, self.base)
        self.product = os.path.join(self.base, ".garura", "product", "product")
        self.tasks = os.path.join(self.base, ".garura", "project", "issues", "42", "specs")
        self.eval = os.path.join(self.base, ".garura", "project", "issues", "42", "evidence", "eval")
        write(self.product, "_index.yaml", json.dumps(INDEX))
        write(self.product, "booking/book.md", BOOK)
        write(self.product, "booking/cancel.md", CANCEL)
        write(self.product, "booking/deposit.md", DEPOSIT)
        write(self.base, ".garura/product/arch/DESIGN.md", "# Design\n")
        self.constraints = write(self.base, ".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS)
        self.steps = write(self.base, "work/steps-command-line.yaml", STEPS)
        write(self.tasks, "plan.md", PLAN)
        write(self.tasks, "todo.md", GOOD_TODO)
        write(self.eval, "fn-book.feature", BOOK_EVAL)
        write(self.eval, "fn-cancel.feature", CANCEL_EVAL)

    def run_check(self, eval_dir=True, snapshot=None):
        argv = ["x", "check", "--product", self.product, "--tasks", self.tasks, "--issue", "42",
                "--constraints", self.constraints]
        if eval_dir:
            argv += ["--eval", self.eval, "--steps", self.steps]
        if snapshot:
            argv += ["--snapshot", snapshot]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ctp.main(argv)
        result = json.loads(out.getvalue())
        result["code"] = code
        return result

    def with_todo(self, *blocks):
        """Write the blocks to <specs>/plan.md and their lines to <specs>/todo.md, then check."""
        write(self.tasks, "plan.md", plan(*blocks))
        write(self.tasks, "todo.md", todo(*blocks))
        return self.run_check()

    def assertFinding(self, result, check_id, text=""):
        hits = [e for e in result["errors"] if e.startswith("[%s]" % check_id) and text in e]
        self.assertTrue(hits, "no [%s] error with %r in %s" % (check_id, text, result["errors"]))
        self.assertEqual(result["code"], 1)


class TestGoodPlan(Fixture):
    def test_a_complete_plan_and_eval_pass(self):
        result = self.run_check()
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["code"], 0)
        self.assertEqual(result["summary"], {"tasks": 3, "checkpoints": 2, "ids": 6, "covered": 6})

    def test_S4_criteria_lists_live_features_with_their_ids(self):
        found = ctp.criteria(self.product)
        self.assertEqual(sorted(found), ["fn-book", "fn-cancel"])  # the superseded one is left out
        self.assertEqual(sorted(found["fn-book"]["ids"]), ["fn-book/criterion-1", "fn-book/criterion-2",
                                                          "fn-book/never-1", "fn-book/never-2"])
        self.assertEqual(found["fn-cancel"]["ids"]["fn-cancel/never-1"], "a patient cancels someone else's visit")


class TestCoverage(Fixture):
    def test_S4_a_criterion_no_task_covers_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient books a free slot", "fn-book/criterion-1, fn-book/criterion-2",
                                     risk="high", depends="1"),
                                task(3, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1",
                                     depends="2"), CHECKPOINT)
        self.assertFinding(result, "coverage", "fn-book/never-1 is covered by no task")

    def test_S4_a_task_covering_what_no_feature_asks_for_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient pays a deposit", "fn-deposit/criterion-1", depends="1"),
                                CHECKPOINT)
        self.assertFinding(result, "coverage", "fn-deposit/criterion-1, which no live feature page has")
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "Polish the logo", "nothing", depends="1"), CHECKPOINT)
        self.assertFinding(result, "coverage", "changes what no feature asks for")

    def test_S4_the_features_line_limits_the_scope(self):
        blocks = (task(1, "Set up the linter", "setup", risk="low"),
                  task(2, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1", depends="1"),
                  CHECKPOINT)
        write(self.tasks, "plan.md", plan(*blocks).replace("Features: fn-book, fn-cancel", "Features: fn-cancel"))
        write(self.tasks, "todo.md", todo(*blocks))
        os.remove(os.path.join(self.eval, "fn-book.feature"))
        result = self.run_check()
        self.assertEqual(result["errors"], [])
        self.assertTrue(any("fn-book is live but not planned here" in w for w in result["warnings"]))

    def test_S4_a_superseded_feature_on_the_features_line_fails(self):
        write(self.tasks, "plan.md", PLAN.replace("Features: fn-book, fn-cancel", "Features: fn-book, fn-cancel, fn-deposit"))
        self.assertFinding(self.run_check(), "scope", "fn-deposit, which is superseded")


class TestSize(Fixture):
    def test_S5_an_l_task_fails_like_an_xl(self):
        for size in ("XL", "L"):
            result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", size=size), CHECKPOINT)
            self.assertFinding(result, "size", "Task 1 is %s; split it: a task is M or smaller" % size)
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", size="XXL"), CHECKPOINT)
        self.assertFinding(result, "size", "is not one of XS, S, M")

    def test_S5_a_task_with_no_estimate_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", estimate=None), CHECKPOINT)
        self.assertFinding(result, "estimate", "Task 1 has no **Estimate:** line")
        self.assertFalse(any("[task-parts]" in e for e in result["errors"]), result["errors"])

    def test_S5_an_estimate_over_two_hours_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", estimate="2.5h"), CHECKPOINT)
        self.assertFinding(result, "estimate", "Task 1 is estimated at 2.5h; split it")

    def test_S5_two_hours_passes(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", estimate="2h"), CHECKPOINT)
        self.assertFalse(any("[estimate]" in e for e in result["errors"]), result["errors"])

    def test_S5_a_letter_smaller_than_its_files_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", files="a, b, c, d"), CHECKPOINT)
        self.assertFinding(result, "size-files", "Task 1 is S but touches 4 files; S is at most two files, so the task is M at least")

    def test_S5_a_letter_larger_than_its_files_passes(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", size="M", files="a"), CHECKPOINT)
        self.assertFalse(any("[size" in e for e in result["errors"]), result["errors"])

    def test_S5_four_criteria_of_one_feature_fail(self):
        page = BOOK.replace("  - Must never: two", "  - Given a slot, when it is booked, then it shows\n"
                            "  - Given a slot, when it is held, then it waits\n  - Must never: two")
        write(self.product, "booking/book.md", page)
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient books a free slot",
                                     "fn-book/criterion-1, fn-book/criterion-2, fn-book/criterion-3, fn-book/criterion-4",
                                     risk="high", depends="1"), CHECKPOINT)
        self.assertFinding(result, "criteria", "Task 2 covers 4 acceptance criteria; split it (at most three)")

    def test_S5_a_title_with_and_fails(self):
        result = self.with_todo(task(1, "Book and cancel a visit", "setup", risk="low"), CHECKPOINT)
        self.assertFinding(result, "title-and", "Book and cancel")

    def test_S5_more_than_three_criteria_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", criteria=4), CHECKPOINT)
        self.assertFinding(result, "criteria", "4 acceptance criteria")

    def test_S5_more_than_three_ids_of_different_features_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "Patients manage visits",
                                     "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, fn-book/never-2, "
                                     "fn-cancel/criterion-1, fn-cancel/never-1", depends="1"), CHECKPOINT)
        self.assertFinding(result, "criteria", "covers 6 criteria of 2 features")

    def test_S5_a_task_with_no_check_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", check=False), CHECKPOINT)
        self.assertFinding(result, "task-parts", "Check with no checkbox")

    def test_S5_a_task_missing_a_part_fails(self):
        block = task(1, "Set up the linter", "setup", risk="low").replace("**Risk:** low: a reason\n", "")
        self.assertFinding(self.with_todo(block, CHECKPOINT), "task-parts", "no **Risk:** line")

    def test_S5_more_than_five_files_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", size="M", files="a, b, c, d, e, f"), CHECKPOINT)
        self.assertFinding(result, "files", "Task 1 touches 6 files; split it: a task touches at most five")


class TestOrder(Fixture):
    def test_S6_a_dependency_cycle_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", depends="2"),
                                task(2, "A patient books a free slot",
                                     "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, fn-book/never-2",
                                     depends="1"), CHECKPOINT)
        self.assertFinding(result, "depends", "dependency cycle")

    def test_S6_a_task_depending_on_a_later_or_missing_task_fails(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low", depends="7"), CHECKPOINT)
        self.assertFinding(result, "depends", "Task 7, which does not exist")

    def test_S6_riskiest_first(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1",
                                     risk="low", depends="1"),
                                CHECKPOINT,
                                task(3, "A patient books a free slot",
                                     "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, fn-book/never-2",
                                     risk="high", depends="1"), CHECKPOINT)
        self.assertFinding(result, "risk-order", "Task 3 is riskier than Task 2")

    def test_S6_a_riskier_task_may_follow_what_it_depends_on(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1",
                                     risk="low", depends="1"),
                                CHECKPOINT,
                                task(3, "A patient books a free slot",
                                     "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, fn-book/never-2",
                                     risk="high", depends="2"), CHECKPOINT)
        self.assertFalse([e for e in result["errors"] if e.startswith("[risk-order]")])

    def test_S6_four_tasks_with_no_checkpoint_fail(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "A patient books a free slot", "fn-book/criterion-1, fn-book/criterion-2",
                                     depends="1"),
                                task(3, "A patient is kept from a double booking", "fn-book/never-1, fn-book/never-2",
                                     depends="2"),
                                task(4, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1",
                                     depends="3"), CHECKPOINT)
        self.assertFinding(result, "checkpoint", "Task 4 is the fourth task")

    def test_S6_the_last_task_needs_a_checkpoint(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"))
        self.assertFinding(result, "checkpoint", "the last task has no checkpoint")

    def test_S6_the_first_task_installs_what_to_set_up_lists(self):
        result = self.with_todo(task(1, "A patient cancels a visit", "fn-cancel/criterion-1, fn-cancel/never-1"),
                                CHECKPOINT)
        self.assertFinding(result, "setup", "task 1 must install them")
        result = self.with_todo(task(1, "Install the tools", "setup", risk="low"), CHECKPOINT)
        self.assertFinding(result, "setup", "does not name the linter")


class TestTodo(Fixture):
    def test_the_checklist_must_match_the_plan_blocks(self):
        """<specs>/todo.md lists each block of <specs>/plan.md once, in the one checklist form."""
        write(self.tasks, "todo.md", GOOD_TODO.replace("- [ ] Task 3: A patient cancels a visit\n", ""))
        self.assertFinding(self.run_check(), "todo", "Task 3 has a block in plan.md but no line")
        write(self.tasks, "todo.md", GOOD_TODO.replace("- [ ] Task 2: A patient", "- [ ] 2 A patient"))
        self.assertFinding(self.run_check(), "todo", "is not written '- [ ] Task <n>: <title>'")

    def test_task_blocks_in_the_todo_are_not_read_as_the_plan(self):
        """The full blocks live in <specs>/plan.md; a plan with none fails even when todo.md holds them."""
        write(self.tasks, "plan.md", PLAN_HEAD + PLAN_TAIL)
        write(self.tasks, "todo.md", "\n".join(GOOD_BLOCKS))
        self.assertFinding(self.run_check(), "plan-parts", "specs/plan.md holds no '## Task <n>: <title>' block")


class TestPlanHead(Fixture):
    def test_S7_the_plan_starts_with_source_spec_and_issue(self):
        write(self.tasks, "plan.md", PLAN.replace("Source spec: .garura/product/product/\n", ""))
        self.assertFinding(self.run_check(), "plan-head", "Source spec: .garura/product/product/")
        write(self.tasks, "plan.md", PLAN.replace("Issue: #42", "Issue: #7"))
        self.assertFinding(self.run_check(), "plan-head", "Issue: #42")

    def test_a_missing_plan_section_fails(self):
        write(self.tasks, "plan.md", PLAN.replace("## Risks", "## Hazards"))
        self.assertFinding(self.run_check(), "plan-parts", "## Risks")


class TestEval(Fixture):
    def test_S8_a_missing_eval_file_fails(self):
        os.remove(os.path.join(self.eval, "fn-cancel.feature"))
        self.assertFinding(self.run_check(), "eval", "fn-cancel has no hidden eval")

    def test_S8_a_line_with_no_scenario_and_no_untestable_line_fails(self):
        write(self.eval, "fn-book.feature", BOOK_EVAL.replace("- `@never-2`: the design gives no clock to set, so "
                                                              "\"in the past\" has no exact step yet\n", ""))
        self.assertFinding(self.run_check(), "eval", "fn-book/never-2 has no scenario")

    def test_S8_an_untestable_line_needs_a_reason(self):
        write(self.eval, "fn-book.feature", BOOK_EVAL.replace(
            "- `@never-2`: the design gives no clock to set, so \"in the past\" has no exact step yet", "- `@never-2`:"))
        self.assertFinding(self.run_check(), "eval", "gives no reason")

    def test_S8_a_step_outside_the_library_fails(self):
        write(self.eval, "fn-cancel.feature", CANCEL_EVAL.replace("* Then the exit code is 0",
                                                                  "* Then the page looks right"))
        self.assertFinding(self.run_check(), "eval", "not one sentence of the step library")

    def test_S8_an_unlisted_name_fails(self):
        write(self.eval, "fn-cancel.feature", CANCEL_EVAL.replace("- `[the cancel command]`: the command that cancels a visit\n", ""))
        self.assertFinding(self.run_check(), "eval", "[the cancel command] is not listed under Names")

    def test_S8_a_scenario_for_a_line_the_page_lacks_fails(self):
        write(self.eval, "fn-cancel.feature", CANCEL_EVAL.replace("`@never-1`", "`@never-1 @never-5`", 1))
        self.assertFinding(self.run_check(), "eval", "@never-5 is a scenario for a line the page does not have")

    def test_S8_a_changed_page_line_is_named_not_failed(self):
        write(self.product, "booking/cancel.md", CANCEL.replace("someone else's visit", "another patient's visit"))
        write(self.eval, "fn-cancel.feature", CANCEL_EVAL)
        result = self.run_check()
        self.assertTrue(any("changed since the scenario was written" in w for w in result["warnings"]))

    def test_S8_the_eval_inside_tasks_fails(self):
        write(self.tasks, "fn-book.feature", BOOK_EVAL)
        self.assertFinding(self.run_check(), "eval-place", "eval file inside " + self.tasks)

    def test_S8_a_pointer_to_the_eval_in_tasks_fails(self):
        write(self.tasks, "plan.md", PLAN + "\nSee .garura/project/issues/42/evidence/eval/ for the checks.\n")
        self.assertFinding(self.run_check(), "eval-place", "points to the hidden eval")


class TestDepth(Fixture):
    def test_S18_on_must_never_only_those_lines_need_a_scenario(self):
        """S18: a person who set must-never needs the never scenarios alone; else every line has one."""
        path = os.path.join(self.eval, "fn-book.feature")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        cut = text[:text.index("`@criterion-1`\n")] + text[text.index("`@never-1`\n"):]
        cut = cut.replace(cut[cut.index("- `@criterion-1`"):cut.index("- `@never-1`")], "")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(cut)
        write(self.base, "depth.json", json.dumps({"depth": "light", "highest": "light", "parts": {}, "settings": {
            "checks.hidden-tests": {"value": "must-never", "now": "must-never", "from": "you set it", "parts": {}}}}))
        decided = ctp.depths.load(os.path.join(self.base, "depth.json"))
        plan_ = ctp.criteria(self.product)
        for level, missing in ((decided, 0), (None, 4)):
            errors = []
            ctp.check_eval(self.eval, plan_, [], errors, [], level)
            self.assertEqual(len(errors), missing, errors)

    def test_S19_a_long_task_block_warns_then_fails(self):
        """S19: warned over 110 words, refused over 137; the set-up task is left out."""
        for words, errors, warnings in ((120, 0, 1), (150, 1, 0)):
            found = ([], [])
            block = task(2, "A patient books", "fn-book/criterion-1", depends="1")
            block = block.replace("**Delivers:** A patient books.", "**Delivers:** " + "word " * (words - len(block.split()) + 3))
            items = ctp.plan_items(plan(task(1, "Set up", "setup") + "word " * 300, block, CHECKPOINT))
            tasks = [i for i in items if i["kind"] == "task"]
            ctp.check_tasks(tasks, items, set(), {"fn-book/criterion-1"}, [], *found)
            self.assertEqual([len([m for m in f if "[task-size]" in m]) for f in found], [errors, warnings], found)


class TestGuard(Fixture):
    def guard(self, issue):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ctp.main(["x", "guard", "--tasks", self.tasks, "--issue", str(issue)])
        return code, json.loads(out.getvalue())

    def test_S3_an_open_plan_for_other_work_stops_the_run(self):
        code, result = self.guard(7)
        self.assertEqual(result["state"], "other-work-open")
        self.assertEqual(result["issue"], 42)
        self.assertGreater(result["open"], 0)
        self.assertEqual(code, 3)

    def test_S3_the_same_issue_replans_in_place(self):
        self.assertEqual(self.guard(42)[1]["state"], "same-issue")

    def test_S3_a_finished_plan_or_none_may_be_replaced(self):
        for name in ("plan.md", "todo.md"):
            path = os.path.join(self.tasks, name)
            with open(path) as fh:
                text = fh.read().replace("- [ ]", "- [x]")
            write(self.tasks, name, text)
        self.assertEqual(self.guard(7)[1]["state"], "done")
        shutil.rmtree(self.tasks)
        self.assertEqual(self.guard(7)[1]["state"], "none")


class TestUnchanged(Fixture):
    def test_S11_a_changed_product_or_design_file_fails(self):
        snap = os.path.join(self.base, "snap.json")
        cwd = os.getcwd()
        os.chdir(self.base)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ctp.main(["x", "snapshot", "--out", snap])
            self.assertEqual(self.run_check(snapshot=snap)["errors"], [])
            write(self.base, ".garura/product/arch/DESIGN.md", "# Design, changed\n")
            write(self.base, ".garura/product/product/new.md", "# New\n")
            result = self.run_check(snapshot=snap)
        finally:
            os.chdir(cwd)
        self.assertFinding(result, "unchanged", "DESIGN.md was changed")
        self.assertFinding(result, "unchanged", "new.md was added")


class TestTestOnly(Fixture):
    def test_S15_a_task_that_only_tests_what_earlier_tasks_built_fails(self):
        result = self.with_todo(*GOOD_BLOCKS[:4], task(4, "Check the whole book together",
                                "fn-book/criterion-1, fn-cancel/never-1", risk="low", depends="3",
                                files="tests/test_whole_book.py"), CHECKPOINT)
        hits = [e for e in result["errors"] if e.startswith("[test-only]")]
        self.assertEqual(len(hits), 1, result["errors"])
        self.assertIn("Task 4", hits[0])

    def test_S15_a_test_only_task_with_a_new_id_passes(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "Book a slot", "fn-book/criterion-1, fn-book/never-1", risk="high",
                                     depends="1", files="src/book.py"),
                                task(3, "Test the rest of booking", "fn-book/criterion-2, fn-book/never-2",
                                     depends="2", files="tests/test_book.py"), CHECKPOINT,
                                task(4, "A patient cancels", "fn-cancel/criterion-1, fn-cancel/never-1",
                                     depends="3", files="src/cancel.py"), CHECKPOINT)
        self.assertFalse([e for e in result["errors"] if e.startswith("[test-only]")], result["errors"])

    def test_S15_a_task_with_code_and_tests_passes(self):
        result = self.with_todo(*GOOD_BLOCKS[:4], task(4, "Cancel again", "fn-cancel/never-1", risk="low",
                                depends="3", files="src/cancel.py, tests/test_cancel.py"), CHECKPOINT)
        self.assertFalse([e for e in result["errors"] if e.startswith("[test-only]")])


class TestLean(Fixture):
    def test_S13_more_than_twice_as_many_tasks_as_features_warns(self):
        blocks = [task(1, "Set up the linter", "setup", risk="low")]
        ids = ["fn-book/criterion-1", "fn-book/criterion-2", "fn-book/never-1", "fn-book/never-2",
               "fn-cancel/criterion-1"]
        for n, i in enumerate(ids, 2):
            blocks.append(task(n, "Step %s" % chr(96 + n), i, size="S", risk="low", depends="1",
                               files="src/f%d.py" % n))
            if n % 3 == 0:
                blocks.append(CHECKPOINT)
        blocks += [task(7, "Last", "fn-cancel/never-1", size="S", risk="low", depends="1", files="src/g.py"),
                   CHECKPOINT]
        result = self.with_todo(*blocks)
        self.assertTrue(any(w.startswith("[task-count]") for w in result["warnings"]), result["warnings"])

    def test_S13_about_one_task_per_feature_does_not_warn(self):
        result = self.run_check()
        self.assertFalse([w for w in result["warnings"] if w.startswith(("[task-count]", "[xs-join]"))])

    def test_S13_two_xs_tasks_sharing_a_file_warn_join_them(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "Book a slot", "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, "
                                     "fn-book/never-2", size="XS", risk="high", depends="1", files="src/book.py"),
                                task(3, "Cancel a slot", "fn-cancel/criterion-1, fn-cancel/never-1", size="XS",
                                     depends="2", files="src/book.py, src/cancel.py"), CHECKPOINT)
        hits = [w for w in result["warnings"] if w.startswith("[xs-join]")]
        self.assertTrue(hits and "join them" in hits[0] and "src/book.py" in hits[0], result["warnings"])

    def test_S13_xs_tasks_on_different_files_do_not_warn(self):
        result = self.with_todo(task(1, "Set up the linter", "setup", risk="low"),
                                task(2, "Book a slot", "fn-book/criterion-1, fn-book/criterion-2, fn-book/never-1, "
                                     "fn-book/never-2", size="XS", risk="high", depends="1", files="src/book.py"),
                                task(3, "Cancel a slot", "fn-cancel/criterion-1, fn-cancel/never-1", size="XS",
                                     depends="2", files="src/cancel.py"), CHECKPOINT)
        self.assertFalse([w for w in result["warnings"] if w.startswith("[xs-join]")])

    def test_S13_a_fourth_task_without_a_checkpoint_fails(self):
        blocks = [task(1, "Set up the linter", "setup", risk="low"),
                  task(2, "Book one", "fn-book/criterion-1", risk="low", depends="1", files="a.py"),
                  task(3, "Book two", "fn-book/criterion-2", risk="low", depends="1", files="b.py"),
                  task(4, "Book three", "fn-book/never-1, fn-book/never-2", risk="low", depends="1", files="c.py"),
                  task(5, "Cancel", "fn-cancel/criterion-1, fn-cancel/never-1", risk="low", depends="1", files="d.py"),
                  CHECKPOINT]
        self.assertFinding(self.with_todo(*blocks), "checkpoint", "every three tasks")


class TestCommandSteps(unittest.TestCase):
    """The steps a script cannot run: the command's text must hold them."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            cls.skill = fh.read()

    def step(self, n):
        return " ".join(self.skill.split("## Step %d" % n)[1].split("## Step %d" % (n + 1))[0].split())

    def test_S9_the_reviewer_never_gets_the_eval_or_the_reasoning(self):
        step = self.step(5)
        self.assertIn("fresh-eyes-reviewer", step)
        self.assertIn("Never pass it", step)
        self.assertIn("the eval", step.split("Never pass it")[1])
        self.assertIn("two at `twice`", step)
        self.assertIn("With `checks.hidden-tests` off, as at light, it says `go-on` and no eval is written, also for what is risky", self.step(6))

    def test_S10_asks_once_at_one_stop_that_follows_the_config(self):
        step = self.step(7)
        self.assertIn("**`on`:**", step)
        self.assertIn("every open question", step)
        self.assertIn("is not a yes", step)
        land = self.step(8)
        self.assertIn("git add <specs>", land)
        self.assertIn("mark-plan", land)

    def test_S12_every_run_writes_status_and_a_run_record(self):
        self.assertIn("`off`: write nothing", self.skill)
        self.assertIn("the status after each step and the run record, by `_shared/keeping-records.md`", " ".join(self.skill.split()))

    def test_S2_the_branch_is_cut_from_the_default_branch_by_a_script_unless_already_on_it(self):
        step = self.step(2)
        self.assertIn("resolve_issue.py switch", step)
        self.assertIn("on_branch", step)
        self.assertIn("default branch", step)
        self.assertNotIn("cut-branch", step)


class TestTheRunsOwnPlaces(unittest.TestCase):
    """begin, check and check-eval with --issue-dir: what the delivery lead and the eval engineer run, on the issue's places."""

    def setUp(self):
        self.base, self.cwd = tempfile.mkdtemp(prefix="shape-work-"), os.getcwd()
        self.addCleanup(shutil.rmtree, self.base)
        os.chdir(self.base)
        self.addCleanup(os.chdir, self.cwd)
        write(".", ".garura/product/product/_index.yaml", json.dumps(INDEX))
        write(".", ".garura/product/product/README.md", "# Bookings\n")
        write(".", ".garura/product/product/booking/book.md", BOOK)
        write(".", ".garura/product/product/booking/cancel.md", CANCEL)
        write(".", ".garura/product/arch/DESIGN.md", "# Design\n")
        write(".", ".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS)
        self.issue = ".garura/project/issues/42"

    def cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ctp.main(["x"] + list(argv))
        return code, json.loads(out.getvalue())

    def test_S11_begin_needs_the_model_and_the_design_and_fingerprints_them(self):
        os.remove(".garura/product/arch/DESIGN.md")
        code, out = self.cli("begin", "--issue-dir", self.issue)
        self.assertEqual(code, 1)
        self.assertIn("/design-tech comes first", out["plain"])
        write(".", ".garura/product/arch/DESIGN.md", "# Design\n")
        self.assertEqual(self.cli("begin", "--issue-dir", self.issue), (0, {"ok": True}))
        self.assertTrue(os.path.isfile(self.issue + "/checkpoint/shape-work-snapshot.json"))

    def test_S4_S11_the_plans_check_finds_its_places_keeps_its_answer_and_never_reads_the_eval(self):
        self.cli("begin", "--issue-dir", self.issue)
        write(self.issue, "specs/plan.md", PLAN)
        write(self.issue, "specs/todo.md", GOOD_TODO)
        code, out = self.cli("check", "--issue-dir", self.issue)
        self.assertEqual((code, out["errors"]), (0, []))
        with open(self.issue + "/context/shape-work/check.json", encoding="utf-8") as fh:
            self.assertTrue(json.load(fh)["ok"])
        write(".", ".garura/product/arch/DESIGN.md", "# Design, changed\n")
        code, out = self.cli("check", "--issue-dir", self.issue)
        self.assertTrue(any(e.startswith("[unchanged]") for e in out["errors"]))
        self.assertFalse(any(e.startswith("[eval]") for e in out["errors"]))

    def test_S8_the_evals_check_uses_the_library_copied_beside_it_and_the_features_the_plan_names(self):
        write(self.issue, "specs/plan.md", PLAN)
        write(self.issue, "evidence/eval/fn-book.feature", BOOK_EVAL)
        write(self.issue, "evidence/eval/libraries/steps-command-line.yaml", STEPS)
        code, out = self.cli("check-eval", "--issue-dir", self.issue)
        self.assertEqual(code, 1)
        self.assertIn("[eval] fn-cancel has no hidden eval: fn-cancel.feature is missing", out["errors"])
        self.assertFalse(any("not one sentence of the step library" in e for e in out["errors"]))  # no library beside the eval: none is checked
        write(self.issue, "evidence/eval/fn-cancel.feature", CANCEL_EVAL.replace("* Then the exit code is 0", "* Then it works"))
        write(self.issue, "evidence/eval/steps-command-line.yaml", STEPS)
        code, out = self.cli("check-eval", "--issue-dir", self.issue)
        self.assertEqual(code, 1)
        self.assertTrue(any("not one sentence of the step library" in e for e in out["errors"]), out)
        write(self.issue, "evidence/eval/fn-cancel.feature", CANCEL_EVAL)
        self.assertEqual(self.cli("check-eval", "--issue-dir", self.issue)[0], 0)
        with open(self.issue + "/context/shape-work/eval-check.json", encoding="utf-8") as fh:
            self.assertTrue(json.load(fh)["ok"])


class SeveralRepositories(unittest.TestCase):
    def test_S24_each_task_names_one_repository_that_is_set_and_each_repository_ends_with_a_checkpoint(self):
        def of(*blocks, known=("api", "web-app")):
            errors = []
            with mock.patch.object(ctp.where, "setting", return_value={"x": 1}), mock.patch.object(ctp.where, "entries", return_value=dict.fromkeys(known)):
                ctp.check_repositories([{"id": str(i), "kind": k, "title": "t", "repository": r} for i, (k, r) in enumerate(blocks, 1)], errors)
            return " ".join(errors)
        self.assertEqual(of(("task", "api"), ("checkpoint", "api"), ("task", "web-app"), ("checkpoint", "web-app")), "")
        self.assertIn("Task 1 has no **Repository:** line", of(("task", None), ("checkpoint", "api")))
        self.assertIn("names shop, which is not set", of(("task", "shop"), ("checkpoint", "shop")))
        self.assertIn("the last task of api has no checkpoint", of(("task", "api"), ("task", "web-app"), ("checkpoint", "web-app")))
        self.assertEqual(of(("task", None), ("checkpoint", None), known=("api",)), "")


if __name__ == "__main__":
    unittest.main()
