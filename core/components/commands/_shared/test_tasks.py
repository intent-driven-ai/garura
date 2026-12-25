#!/usr/bin/env python3
"""Tests of tasks.py: the plan's blocks, the todo checklist, how they are joined, the order, the tick.

    python3 test_tasks.py
"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasks  # noqa: E402

PLAN = """# Plan: clinic bookings

Source spec: .garura/product/product/
Issue: #42
Features: fn-hours, fn-book

## Overview
Patients book visits in the clinic's opening hours.

## Task 1: Store the clinic's opening hours

**Delivers:** the clinic's hours are stored and read back.
**Covers:** fn-hours/criterion-1
**Files likely touched:** src/hours.py, tests/test_hours.py
**Check:**
- [ ] Tests pass: `pytest -q tests/test_hours.py`
**Depends on:** none
**Size:** S
**Risk:** low: a plain table

## Task 2: Book a visit

**Delivers:** a patient books a free slot.
**Covers:** fn-book/criterion-1, fn-book/never-1
**Files likely touched:**
- `src/booking.py`
- `tests/test_booking.py`
**Check:**
- [ ] Tests pass: `pytest -q tests/test_booking.py`
**Depends on:** 1
**Size:** M
**Risk:** high: two patients may race for one slot

## Checkpoint: after tasks 1-2
- [ ] The tests pass and the build is clean

## Task 3: Cancel a visit

**Delivers:** a patient cancels a booked visit.
**Covers:** setup
**Files likely touched:** src/booking.py
**Check:**
- [ ] Tests pass: `pytest -q`
**Depends on:** 2
**Size:** S
**Risk:** low: reuses the booking store

## Checkpoint: after task 3
- [ ] The main flow works end to end

## Risks
| Risk | Impact | What reduces it |
|------|--------|-----------------|

## Open questions
- none
"""

TODO = """# Tasks: clinic bookings (#42)

- [x] Task 1: Store the clinic's opening hours
- [ ] Task 2: Book a visit
- [ ] Checkpoint: after tasks 1-2
- [ ] Task 3: Cancel a visit
- [ ] Checkpoint: after task 3
- [ ] owed: one shared clock for every test
"""


class TestParse(unittest.TestCase):
    def test_todo_items_and_notes(self):
        todo = tasks.parse_todo(TODO)
        self.assertEqual([(i["id"], i["kind"], i["done"]) for i in todo["items"]],
                         [("1", "task", True), ("2", "task", False), ("checkpoint-1", "checkpoint", False),
                          ("3", "task", False), ("checkpoint-2", "checkpoint", False)])
        self.assertEqual(todo["items"][1]["title"], "Book a visit")
        self.assertEqual(todo["notes"], [{"line": 8, "text": "owed: one shared clock for every test"}])
        self.assertEqual(todo["mismatches"], [])

    def test_a_line_in_another_style_is_named_never_dropped(self):
        todo = tasks.parse_todo("- [ ] 2 Book a visit\n- [ ] Checkpoint 1: tests\n- [ ] **Task 3** Cancel\n")
        self.assertEqual(todo["items"], [])
        self.assertEqual(len(todo["mismatches"]), 3)
        self.assertIn("todo.md:1", todo["mismatches"][0])

    def test_a_task_listed_twice_is_a_mismatch(self):
        todo = tasks.parse_todo("- [ ] Task 1: A\n- [ ] Task 1: A again\n")
        self.assertIn("todo.md lists task 1 twice", todo["mismatches"])

    def test_plan_head_and_blocks(self):
        plan = tasks.parse_plan(PLAN)
        self.assertEqual(plan["title"], "Plan: clinic bookings")
        self.assertEqual(plan["source_spec"], ".garura/product/product/")
        self.assertEqual(plan["issue"], 42)
        self.assertEqual([b["id"] for b in plan["blocks"]], ["1", "2", "checkpoint-1", "3", "checkpoint-2"])
        two = plan["blocks"][1]
        self.assertEqual(two["depends_on"], ["1"])
        self.assertEqual(two["covers"], ["fn-book/criterion-1", "fn-book/never-1"])
        self.assertEqual(two["files"], ["src/booking.py", "tests/test_booking.py"])
        self.assertEqual(plan["blocks"][0]["files"], ["src/hours.py", "tests/test_hours.py"])
        self.assertTrue(plan["blocks"][3]["setup"])
        self.assertEqual(tasks.field_text(two, "risk"), "high: two patients may race for one slot")
        self.assertTrue(two["section"].startswith("## Task 2: Book a visit"))
        self.assertNotIn("Checkpoint", two["section"])
        self.assertNotIn("Open questions", plan["blocks"][4]["section"])

    def test_depends_on_text(self):
        self.assertEqual(tasks.ids_in("1, 2 and 3"), ["1", "2", "3"])
        self.assertEqual(tasks.ids_in("none"), [])
        self.assertEqual(tasks.ids_in("fn-book/criterion-2"), [])


class TestJoin(unittest.TestCase):
    def joined(self, plan=PLAN, todo=TODO):
        return tasks.join(tasks.parse_plan(plan), tasks.parse_todo(todo))

    def test_the_files_agree(self):
        j = self.joined()
        self.assertEqual(j["mismatches"], [])
        self.assertEqual(j["issue"], 42)
        self.assertEqual(j["items"][1]["block"]["covers"], ["fn-book/criterion-1", "fn-book/never-1"])
        self.assertEqual(j["items"][2]["depends_on"], ["1", "2"])  # a checkpoint waits on the tasks above it

    def test_a_task_in_one_file_only(self):
        j = self.joined(todo=TODO + "- [ ] Task 4: Remind a patient\n")
        self.assertIn("Task 4 is in todo.md but has no block in plan.md", j["mismatches"])
        j = self.joined(todo=TODO.replace("- [ ] Task 3: Cancel a visit\n", ""))
        self.assertIn("Task 3 has a block in plan.md but no line in todo.md", j["mismatches"])

    def test_a_title_that_differs(self):
        j = self.joined(todo=TODO.replace("Task 2: Book a visit", "Task 2: Book an appointment"))
        self.assertTrue(any("Task 2 is 'Book an appointment'" in m for m in j["mismatches"]), j["mismatches"])

    def test_a_different_order(self):
        todo = TODO.replace("- [ ] Task 3: Cancel a visit\n", "").replace(
            "- [x] Task 1:", "- [ ] Task 3: Cancel a visit\n- [x] Task 1:")
        j = self.joined(todo=todo)
        self.assertTrue(any("different order" in m for m in j["mismatches"]), j["mismatches"])

    def test_with_no_plan_only_the_todo_is_read(self):
        j = tasks.join(None, tasks.parse_todo(TODO))
        self.assertEqual(j["mismatches"], [])
        self.assertEqual(j["items"][1]["depends_on"], [])


class TestOrder(unittest.TestCase):
    def setUp(self):
        self.items = tasks.join(tasks.parse_plan(PLAN), tasks.parse_todo(TODO))["items"]

    def test_open_and_done(self):
        self.assertEqual([i["id"] for i in tasks.done_items(self.items)], ["1"])
        self.assertEqual([i["id"] for i in tasks.open_items(self.items)], ["2", "checkpoint-1", "3", "checkpoint-2"])

    def test_next_open_follows_dependencies(self):
        self.assertEqual(tasks.next_open(self.items)["next"]["id"], "2")
        todo = "- [ ] Task 1: Screen\n- [ ] Task 2: Store\n- [ ] Task 3: Data shape\n"
        plan = ("## Task 1: Screen\n**Depends on:** none\n## Task 2: Store\n**Depends on:** 3\n"
                "## Task 3: Data shape\n**Depends on:** none\n")
        items = tasks.join(tasks.parse_plan(plan), tasks.parse_todo(todo))["items"]
        self.assertEqual([i["id"] for i in tasks.dependency_order(items)], ["1", "3", "2"])

    def test_all_done(self):
        for i in self.items:
            i["done"] = True
        self.assertTrue(tasks.next_open(self.items)["all_done"])

    def test_unknown_dependency_and_cycle(self):
        plan = "## Task 1: A\n**Depends on:** 9\n"
        items = tasks.join(tasks.parse_plan(plan), tasks.parse_todo("- [ ] Task 1: A\n"))["items"]
        with self.assertRaises(tasks.Problem):
            tasks.next_open(items)
        plan = "## Task 1: A\n**Depends on:** 2\n## Task 2: B\n**Depends on:** 1\n"
        items = tasks.join(tasks.parse_plan(plan), tasks.parse_todo("- [ ] Task 1: A\n- [ ] Task 2: B\n"))["items"]
        with self.assertRaisesRegex(tasks.Problem, "cycle"):
            tasks.next_open(items)

    def test_label(self):
        self.assertEqual(tasks.label(self.items[1]), "Task 2: Book a visit")
        self.assertEqual(tasks.label(self.items[2]), "Checkpoint: after tasks 1-2")


class TestTick(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.todo = os.path.join(self.dir, "todo.md")
        with open(self.todo, "w") as fh:
            fh.write(TODO)

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_tick_changes_only_its_line(self):
        self.assertEqual(tasks.tick(self.todo, "2"), 4)
        self.assertEqual(tasks.tick(self.todo, "checkpoint-1"), 5)
        with open(self.todo) as fh:
            after = fh.read()
        self.assertEqual(after, TODO.replace("- [ ] Task 2:", "- [x] Task 2:").replace(
            "- [ ] Checkpoint: after tasks 1-2", "- [x] Checkpoint: after tasks 1-2"))

    def test_tick_refuses_a_ticked_or_unknown_item(self):
        with self.assertRaisesRegex(tasks.Problem, "already ticked"):
            tasks.tick(self.todo, "1")
        with self.assertRaisesRegex(tasks.Problem, "no item 9"):
            tasks.tick(self.todo, "9")



class SeveralRepositories(unittest.TestCase):
    PLAN = "# Plan: x\n\n" + "".join("## %s\n\n**Depends on:** %s\n**Repository:** %s\n\n" % row for row in (
        ("Task 1: a", "none", "api"), ("Checkpoint: api", "none", "api"), ("Task 2: b", "1", "web-app"), ("Task 3: c", "none", "web-app"), ("Checkpoint: app", "none", "web-app")))
    TODO = "- [ ] Task 1: a\n- [ ] Checkpoint: api\n- [ ] Task 2: b\n- [ ] Task 3: c\n- [ ] Checkpoint: app\n"

    def items(self, todo=None):
        joined = tasks.join(tasks.parse_plan(self.PLAN), tasks.parse_todo(todo or self.TODO))
        self.assertEqual(joined["mismatches"], [])
        return joined["items"]

    def test_a_task_that_rests_on_another_repository_waits_and_what_does_not_goes_first(self):
        self.assertEqual(tasks.next_open(self.items(), "web-app")["next"]["id"], "3")
        three = self.TODO.replace("[ ] Task 3", "[x] Task 3")
        self.assertEqual(tasks.next_open(self.items(three), "web-app")["waits_on"], ["1"])
        self.assertEqual(tasks.next_open(self.items(three.replace("[ ] Task 1", "[x] Task 1")), "web-app")["next"]["id"], "2")
        self.assertTrue(tasks.next_open(self.items(self.TODO.replace("[ ] Task 1", "[x] Task 1").replace("[ ] Checkpoint: api", "[x] Checkpoint: api")), "api")["all_done"])
        self.assertEqual(tasks.next_open(self.items())["next"]["id"], "1")

    def test_a_checkpoint_rests_on_the_tasks_of_its_own_repository(self):
        self.assertEqual([i["depends_on"] for i in self.items() if i["kind"] == "checkpoint"], [["1"], ["2", "3"]])

    def test_a_script_that_reads_one_repository_sees_nothing_of_the_other(self):
        plan, todo = tasks.part_of(self.PLAN, self.TODO, "web-app")
        self.assertEqual([b["title"] for b in tasks.parse_plan(plan)["blocks"]], ["b", "c", "app"])
        self.assertEqual(todo, "- [ ] Task 2: b\n- [ ] Task 3: c\n- [ ] Checkpoint: app\n")
        self.assertEqual(tasks.part_of(self.PLAN.replace("web-app", "api"), self.TODO, "api"), (self.PLAN.replace("web-app", "api"), self.TODO))


if __name__ == "__main__":
    unittest.main()
