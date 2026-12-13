#!/usr/bin/env python3
"""Tests for next_task.py. Run: python3 test_next_task.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "next_task.py")

TODO = """# Tasks: clinic bookings (#42)

- [x] Task 1: Store the clinic's opening hours
- [ ] Task 2: Book a visit
- [ ] Task 3: Cancel a visit
- [ ] Checkpoint: tests, build and the booking flow
- [ ] Task 4: Remind a patient by text
"""

PLAN = """# Plan: clinic bookings

Source spec: product/
Issue: #42

## Task 1: Store the clinic's opening hours

**Delivers:** the clinic's opening hours are stored.

**Depends on:** none

## Task 2: Book a visit

**Delivers:** a patient books a free slot (product/care/booking/book-visit.md).

**Depends on:** 1

## Task 3: Cancel a visit

**Delivers:** a patient cancels a booked visit.

**Depends on:** 2

## Checkpoint: tests, build and the booking flow
- [ ] The tests pass

## Task 4: Remind a patient by text

**Delivers:** the clinic sends a text the day before; the provider's API token is kept as a secret.

**Depends on:** none

## Risks

- none yet
"""


def plan_of(*tasks):
    """A plan with one block per (number, title, depends on)."""
    return "".join("## Task %s: %s\n\n**Depends on:** %s\n\n" % t for t in tasks)


def todo_of(*tasks):
    return "".join("- [ ] Task %s: %s\n" % (t[0], t[1]) for t in tasks)


def run(*args):
    p = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


class NextTask(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.todo = os.path.join(self.dir, "todo.md")
        self.plan = os.path.join(self.dir, "plan.md")
        self.write(TODO, PLAN)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, todo, plan):
        with open(self.todo, "w") as fh:
            fh.write(todo)
        with open(self.plan, "w") as fh:
            fh.write(plan)

    def test_S1_next_gives_exactly_one_task(self):
        """S1: next-task mode stops after one task: next names one open task and how many are left."""
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["next"]["id"], "2")
        self.assertEqual(out["next"]["title"], "Book a visit")
        self.assertEqual(out["open_left"], 4)

    def test_S2_auto_mode_walks_the_dependency_order(self):
        """S2: auto mode does every open task in dependency order; task 3 waits on 2 from the plan."""
        code, out = run("list", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["open_in_order"], ["2", "3", "checkpoint-1", "4"])
        three = [i for i in out["items"] if i["id"] == "3"][0]
        self.assertEqual(three["depends_on"], ["2"])

    def test_dependency_order_moves_a_task_after_what_it_needs(self):
        tasks = (("1", "Screen", "none"), ("2", "Store", "3"), ("3", "Data shape", "none"))
        self.write(todo_of(*tasks), plan_of(*tasks))
        code, out = run("list", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(out["open_in_order"], ["1", "3", "2"])

    def test_S5_tick_changes_only_the_task_line(self):
        """S5: the tick goes with its task: only that line of tasks/todo.md changes."""
        code, out = run("tick", "--todo", self.todo, "--task", "2")
        self.assertEqual(code, 0, out)
        with open(self.todo) as fh:
            after = fh.read()
        self.assertEqual(after, TODO.replace("- [ ] Task 2: Book", "- [x] Task 2: Book"))

    def test_tick_twice_is_refused(self):
        run("tick", "--todo", self.todo, "--task", "2")
        code, out = run("tick", "--todo", self.todo, "--task", "2")
        self.assertEqual(code, 1)
        self.assertIn("already ticked", out["error"])

    def test_S8_resumes_from_the_next_open_task(self):
        """S8: after task 2 is ticked, a new run starts at task 3, not at the start."""
        run("tick", "--todo", self.todo, "--task", "2")
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(out["next"]["id"], "3")

    def test_checkpoint_comes_after_the_tasks_above_it(self):
        for t in ("2", "3"):
            run("tick", "--todo", self.todo, "--task", t)
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(out["next"]["kind"], "checkpoint")

    def test_all_done(self):
        for t in ("2", "3", "checkpoint-1", "4"):
            run("tick", "--todo", self.todo, "--task", t)
        code, out = run("next", "--todo", self.todo)
        self.assertTrue(out["all_done"])
        self.assertIsNone(out["next"])

    def test_S9_risk_words_mark_a_task_to_ask_about(self):
        """S9: a task whose plan section names a secret is flagged so the command asks first."""
        for t in ("2", "3", "checkpoint-1"):
            run("tick", "--todo", self.todo, "--task", t)
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(out["next"]["id"], "4")
        self.assertIn("secret", out["risk_words"])
        self.assertIn("token", out["risk_words"])

    def test_S12_a_setup_task_is_flagged_with_its_own_check_lines(self):
        """A task whose Covers is setup names its Check lines, so no red test is asked for."""
        plan = ("# Plan\n\nSource spec: product/\nIssue: #1\n\n## Task 1: Set up the tools\n\n"
                "**Delivers:** the tools are installed.\n\n**Covers:** setup\n\n**Check:**\n"
                "- [ ] `uv --version` prints a version\n- [ ] `python3 --version` prints 3.12\n\n"
                "**Depends on:** none\n\n## Task 2: Book\n\n**Covers:** fn-a/criterion-1\n\n"
                "**Depends on:** 1\n")
        d = tempfile.mkdtemp()
        todo, pl = os.path.join(d, "todo.md"), os.path.join(d, "plan.md")
        open(todo, "w").write("- [ ] Task 1: Set up the tools\n- [ ] Task 2: Book\n")
        open(pl, "w").write(plan)
        code, out = run("next", "--todo", todo, "--plan", pl)
        self.assertEqual(out["next"]["id"], "1")
        self.assertTrue(out["setup"])
        self.assertEqual(out["setup_checks"], ["`uv --version` prints a version",
                                                "`python3 --version` prints 3.12"])
        run("tick", "--todo", todo, "--task", "1")
        code, out = run("next", "--todo", todo, "--plan", pl)
        self.assertFalse(out["setup"])
        self.assertEqual(out["setup_checks"], [])
        shutil.rmtree(d)

    def test_plain_task_has_no_risk_words(self):
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(out["risk_words"], [])

    def test_unknown_dependency_is_a_problem(self):
        tasks = (("1", "Book a visit", "9"),)
        self.write(todo_of(*tasks), plan_of(*tasks))
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 1)
        self.assertIn("9", out["error"])

    def test_cycle_is_a_problem(self):
        tasks = (("1", "A", "2"), ("2", "B", "1"))
        self.write(todo_of(*tasks), plan_of(*tasks))
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 1)
        self.assertIn("cycle", out["error"])

    def test_show_gives_the_plan_section(self):
        code, out = run("show", "--plan", self.plan, "--task", "3")
        self.assertEqual(code, 0)
        self.assertTrue(out["section"].startswith("## Task 3: Cancel a visit"))
        self.assertNotIn("Task 4", out["section"])

    def test_a_line_in_another_style_is_named_and_next_refuses(self):
        """One format: a line written another way is a mismatch, never a silent note."""
        self.write(TODO.replace("- [ ] Task 3: Cancel a visit", "- [ ] 3 Cancel a visit"), PLAN)
        code, out = run("list", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 0, out)
        self.assertTrue(any("3 Cancel a visit" in m for m in out["mismatches"]), out)
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 1)
        self.assertIn("disagree", out["error"])

    def test_a_task_with_no_plan_block_stops_next(self):
        self.write(TODO + "- [ ] Task 5: Send a receipt\n", PLAN)
        code, out = run("next", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 1)
        self.assertIn("Task 5 is in tasks/todo.md but has no block in tasks/plan.md", out["error"])

    def test_a_line_with_no_number_is_a_note_not_a_task(self):
        self.write(TODO + "- [ ] owed: one shared tracker client\n", PLAN)
        code, out = run("list", "--todo", self.todo, "--plan", self.plan)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["notes_not_built"][0]["text"], "owed: one shared tracker client")
        self.assertNotIn("owed", " ".join(out["open_in_order"]))

    def test_missing_file(self):
        code, out = run("next", "--todo", os.path.join(self.dir, "nope.md"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
