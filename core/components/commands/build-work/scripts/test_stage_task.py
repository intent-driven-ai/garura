#!/usr/bin/env python3
"""Tests for stage_task.py. Run: python3 test_stage_task.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "stage_task.py")

PLAN = """# Plan

## Task 2: Book a visit

**Depends on:** 1
**Files likely touched:** src/booking.py, tests/test_booking.py

## Task 3: Cancel a visit
"""


class StageTask(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.git("init", "-q")
        self.git("config", "user.email", "builder@example.com")
        self.git("config", "user.name", "builder")
        self.write("src/clinic.py", "hours = 9\n")
        self.write(".garura/project/issues/42/specs/todo.md", "- [x] 1 Hours\n- [ ] 2 Book a visit\n")
        self.write(".garura/project/issues/42/specs/plan.md", PLAN)
        self.git("add", ".")
        self.git("commit", "-qm", "start")
        self.start = os.path.join(self.repo, ".garura/project/issues/42/checkpoint/build-work-task.json")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args), capture_output=True, text=True, check=True)

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def run_script(self, *args):
        p = subprocess.run([sys.executable, SCRIPT, args[0], "--repo", self.repo] + list(args[1:]),
                           capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_S2_auto_mode_needs_a_clean_tree(self):
        """S2: auto mode needs a clean tree: a change outside <specs> is found and stops it."""
        self.write(".garura/project/issues/42/specs/todo.md", "- [x] 1 Hours\n- [ ] 2 Book a visit\n- [ ] 3 Cancel\n")
        code, out = self.run_script("tree")
        self.assertEqual(code, 0, out)
        self.write("src/clinic.py", "hours = 10\n")
        code, out = self.run_script("tree")
        self.assertEqual(code, 1)
        self.assertEqual(out["outside_allowed"], ["src/clinic.py"])

    def test_S5_one_commit_per_task_stages_only_its_files_and_tick(self):
        """S5: one commit per task with its tick: the task's new files and <specs>/todo.md, and
        nothing that was already changed before the task began."""
        self.write("notes.txt", "a person's own work in progress\n")
        code, out = self.run_script("start", "--out", self.start)
        self.assertEqual(code, 0, out)
        self.write("src/booking.py", "def book(slot):\n    return slot\n")
        self.write("tests/test_booking.py", "def test_book():\n    assert book(1) == 1\n")
        self.write(".garura/project/issues/42/specs/todo.md", "- [x] 1 Hours\n- [x] 2 Book a visit\n")
        self.write(".garura/project/issues/42/evidence/build-work-1.md", "record\n")
        code, out = self.run_script("files", "--start", self.start, "--plan",
                                    os.path.join(self.repo, ".garura/project/issues/42/specs/plan.md"), "--task", "2")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["stage"], [".garura/project/issues/42/specs/todo.md", "src/booking.py", "tests/test_booking.py"])
        left = {x["path"]: x["why"] for x in out["left_out"]}
        self.assertIn("notes.txt", left)
        self.assertIn("untouched", left["notes.txt"])
        self.assertTrue(any(p.startswith(".garura/") for p in left))
        self.assertEqual(out["outside_plan"], [])

    def test_a_file_changed_before_and_during_the_task_is_left_out_and_named(self):
        self.write("src/clinic.py", "hours = 10\n")
        self.run_script("start", "--out", self.start)
        self.write("src/clinic.py", "hours = 11\n")
        code, out = self.run_script("files", "--start", self.start)
        self.assertEqual(code, 1)
        left = {x["path"]: x["why"] for x in out["left_out"]}
        self.assertIn("ask the person", left["src/clinic.py"])

    def test_a_file_the_plan_does_not_name_is_reported(self):
        self.run_script("start", "--out", self.start)
        self.write("src/booking.py", "x = 1\n")
        self.write("src/payments.py", "y = 2\n")
        code, out = self.run_script("files", "--start", self.start, "--plan",
                                    os.path.join(self.repo, ".garura/project/issues/42/specs/plan.md"), "--task", "2")
        self.assertEqual(out["outside_plan"], ["src/payments.py"])

    def test_S5_a_rename_names_both_places_and_any_letter_can_be_in_a_name(self):
        self.write("caf\u00e9 au lait.py", "x = 1\n")
        self.run_script("start", "--out", self.start)
        self.git("mv", "src/clinic.py", "src/surgery.py")
        self.write("\u65e5\u672c.py", "x = 1\n")
        code, out = self.run_script("files", "--start", self.start)
        self.assertEqual(out["stage"], ["src/clinic.py", "src/surgery.py", "\u65e5\u672c.py"])
        self.assertEqual([x["path"] for x in out["left_out"] if not x["path"].startswith(".garura/")], ["caf\u00e9 au lait.py"])
        self.git("add", "src", "\u65e5\u672c.py")
        self.git("commit", "-qm", "done")
        self.assertEqual(self.run_script("files", "--start", self.start)[1]["stage"], ["src/clinic.py", "src/surgery.py", "\u65e5\u672c.py"])

    def test_other_task_files_are_not_staged(self):
        self.run_script("start", "--out", self.start)
        self.write(".garura/project/issues/42/specs/plan.md", PLAN + "\nedited\n")
        self.write("src/booking.py", "x = 1\n")
        code, out = self.run_script("files", "--start", self.start)
        self.assertNotIn(".garura/project/issues/42/specs/plan.md", out["stage"])

    def test_S10_related_names_the_task_tests_and_the_tests_of_touched_files(self):
        """S10: per task, run the task's own tests and the tests of the files it touched."""
        self.write("src/hours.py", "open = 9\n")
        self.write("tests/test_hours.py", "def test_hours():\n    assert True\n")
        self.write("tests/test_other.py", "def test_other():\n    assert True\n")
        self.git("add", ".")
        self.git("commit", "-qm", "more")
        self.run_script("start", "--out", self.start)
        self.write("src/hours.py", "open = 10\n")
        self.write("src/booking.py", "x = 1\n")
        self.write("tests/test_booking.py", "def test_book():\n    assert True\n")
        code, out = self.run_script("related", "--start", self.start)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["focus"], ["tests/test_booking.py", "tests/test_hours.py"])

    def test_not_a_repo_cannot_run(self):
        empty = tempfile.mkdtemp()
        try:
            p = subprocess.run([sys.executable, SCRIPT, "tree", "--repo", empty], capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
        finally:
            shutil.rmtree(empty, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
