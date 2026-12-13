#!/usr/bin/env python3
"""task_step.py: one call before the first task and one between two tasks, with real git.

    python3 test_task_step.py
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import task_step  # noqa: E402

PLAN = """# The plan
Issue: #9

## Task 1: Install the tools
**Covers:** setup
**Check:**
- [ ] `true`
**Depends on:** none

## Task 2: Book a visit
**Covers:** fn-book/criterion-1
**Files likely touched:** src/book.py
**Depends on:** 1

## Task 3: Delete a visit
**Covers:** fn-book/criterion-2
**Depends on:** 2

## Checkpoint: booking works
- [ ] The tests pass
"""
TODO = "- [x] Task 1: Install the tools\n- [ ] Task 2: Book a visit\n- [ ] Task 3: Delete a visit\n- [ ] Checkpoint: booking works\n"


class Tasks(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.issue = ".garura/project/issues/9"
        self.write(".gitignore", ".garura/project/issues/*/status/\n.garura/project/issues/*/context/\n")
        self.write("tasks/plan.md", PLAN)
        self.write("tasks/todo.md", TODO)
        self.write("src/old.py", "x = 1\n")
        self.git("init", "-q", "-b", "feature/9-book")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: start")

    def write(self, path, text):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def git(self, *args):
        return subprocess.run(["git"] + list(args), check=True, capture_output=True, text=True).stdout.strip()

    def step(self, do, *more):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = task_step.main([do, "--issue-dir", self.issue] + list(more))
        return code, json.loads(out.getvalue())

    def settings(self, **values):
        self.write(self.issue + "/context/build-work/depth.json", {
            "command": "build-work", "depth": "standard", "highest": "standard", "parts": {},
            "settings": {k.replace("__", ".").replace("_", "-"): {"value": v, "now": v, "from": "you set it", "parts": {}} for k, v in values.items()}})

    def built(self, task="2", **green):
        for name, data in (("red", {"ok": True}), ("green", dict({"ok": True}, **green))):
            self.write("%s/context/build-work/task-%s/%s.json" % (self.issue, task, name), data)

    def finish(self, *more, task="2", message="feat(booking): book a visit\n\nMeets fn-book/criterion-1."):
        return self.step("finish", "--task", task, "--message", message, *more)

    def stands(self, out, words):
        """Nothing was ticked and nothing was committed."""
        self.assertIn(words, out["plain"])
        self.assertEqual(self.read("tasks/todo.md"), TODO)
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), "1")

    def test_S1_begin_gives_the_next_item_with_its_block_and_where_it_starts(self):
        code, out = self.step("begin")
        self.assertEqual((code, out["next"]["id"], out["start_head"]), (0, "2", self.git("rev-parse", "HEAD")), out)
        self.assertIn("## Task 2: Book a visit", out["section"])
        self.assertEqual((out["risk_words"], out["setup"]), ([], False))

    def test_S2_an_auto_run_begins_only_on_a_clean_tree_and_lists_the_order(self):
        self.write("src/other.py", "y = 2\n")
        code, out = self.step("begin", "--auto")
        self.assertEqual(code, 1)
        self.assertIn("src/other.py", out["plain"])
        os.remove("src/other.py")
        self.assertEqual([i["id"] for i in self.step("begin", "--auto")[1]["order"]], ["2", "3", "checkpoint-1"])

    def test_S5_one_call_ends_a_task_in_its_own_commit_and_begins_the_next(self):
        self.write("notes.txt", "somebody's, before the task\n")
        self.step("begin")
        self.write("src/book.py", "def book():\n    return True\n")
        os.remove("src/old.py")
        self.built()
        code, out = self.finish("--auto")
        self.assertEqual((code, out["guard"], out["next"]["id"]), (0, "clean", "3"), out)
        self.assertEqual(sorted(self.git("show", "--name-only", "--format=").splitlines()), ["src/book.py", "src/old.py", "tasks/todo.md"])
        self.assertEqual(out["outside_plan"], ["src/old.py"])
        self.assertEqual(self.git("log", "-1", "--format=%B"), "feat(booking): book a visit\n\nMeets fn-book/criterion-1.\n\nIssue: #9")
        self.assertIn("- [x] Task 2", self.read("tasks/todo.md"))
        self.assertEqual(out["start_head"], self.git("rev-parse", "HEAD"))
        self.assertEqual(out["risk_words"], ["delete"])  # S9: the next task is asked about before its code

    def test_S1_without_auto_it_begins_nothing_and_says_how_many_are_left(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        code, out = self.finish()
        self.assertEqual((code, out["open_left"], "next" in out), (0, 2, False))

    def test_a_task_with_no_proof_is_not_ended(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.stands(self.finish()[1], "no failing test was seen")
        self.built(ok=False)
        self.stands(self.finish()[1], "do not pass")
        self.built()
        self.settings(checks__test_writer="same")
        self.stands(self.finish()[1], "changed after it was seen to fail")
        self.settings(checks__quality_bar="every-task")
        self.stands(self.finish()[1], "the full quality bar did not pass")

    def test_S6_the_guard_stops_a_weakened_bar_and_off_means_it_did_not_run(self):
        self.step("begin")
        self.write("src/book.py", "x = f()  # type: ignore\n")
        self.built()
        code, out = self.finish()
        self.assertEqual(code, 1)
        self.stands(out, "src/book.py:1")
        self.settings(checks__quality_guard="off")
        code, out = self.finish()
        self.assertEqual((code, out["guard"]), (0, "off"))
        self.assertTrue(os.path.exists(self.issue + "/context/build-work/task-2/floor.json"))  # the answer that stopped it stays

    def test_a_file_that_held_changes_before_the_task_stops_it(self):
        self.write("src/old.py", "x = 2\n")
        self.step("begin")
        self.write("src/old.py", "x = 3\n")
        self.built()
        self.stands(self.finish()[1], "src/old.py held changes before the task")

    def test_S17_a_risky_task_does_not_end_without_the_yes_or_the_reason_its_words_do_not_mean_it(self):
        self.write("tasks/todo.md", TODO.replace("[ ] Task 2", "[x] Task 2"))
        self.git("commit", "-qam", "chore: tick")
        todo, count = self.read("tasks/todo.md"), self.git("rev-list", "--count", "HEAD")
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built("3")
        code, out = self.finish(task="3")
        self.assertEqual((code, self.read("tasks/todo.md"), self.git("rev-list", "--count", "HEAD")), (1, todo, count))
        self.assertIn('task 3 names "delete", and no one said yes to its approach', out["plain"])
        code, out = self.finish("--not-risky", "it removes a button, and no data", task="3")
        self.assertEqual((code, out["not_risky"]), (0, "it removes a button, and no data"), out)

    def test_S17_with_the_yes_on_record_or_the_check_off_the_task_ends(self):
        for prepare in (lambda: self.write(self.issue + "/context/build-work/task-3/answer.json", {"words": "yes, go"}),
                        lambda: self.settings(checks__doubt_check="off")):
            self.write("tasks/todo.md", TODO.replace("[ ] Task 2", "[x] Task 2"))
            self.git("commit", "-qam", "chore: tick", "--allow-empty")
            self.step("begin")
            self.write("src/book.py", "x = %s\n" % self.git("rev-list", "--count", "HEAD"))
            self.built("3")
            prepare()
            self.assertEqual(self.finish(task="3")[0], 0)
            shutil.rmtree(self.issue)

    def test_S17_the_next_task_says_what_a_revert_of_its_files_would_leave_behind(self):
        self.write("tasks/plan.md", PLAN.replace("src/book.py", "src/book.py, db/migrations/2_visits.sql"))
        self.assertEqual(len(self.step("begin")[1]["revert_flags"]), 1)
        self.assertIn("a data migration (db/migrations/2_visits.sql)", self.step("begin")[1]["revert_flags"][0])
        self.write("tasks/plan.md", PLAN)
        self.assertEqual(self.step("begin")[1]["revert_flags"], [])

    def test_a_message_that_is_not_conventional_or_holds_a_trailer_is_refused(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        for message in ("Booked a visit", "", "feat: book\n\nCo-Authored-By: someone"):
            self.stands(self.finish(message=message)[1], "conventional subject")

    def test_a_commit_git_refuses_takes_the_tick_back(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        self.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 1\n")
        os.chmod(".git/hooks/pre-commit", 0o755)
        self.stands(self.finish()[1], "git refused the commit")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_S12_a_set_up_task_and_a_checkpoint_need_no_test_result(self):
        self.write("tasks/todo.md", TODO.replace("[x] Task 1", "[ ] Task 1"))
        self.git("commit", "-qam", "chore: open")
        self.step("begin")
        self.write("tool.cfg", "a = 1\n")
        self.assertEqual(self.finish(task="1", message="chore: install the tools")[0], 0)
        self.write("tasks/todo.md", TODO.replace("[ ] Task", "[x] Task"))
        self.git("commit", "-qam", "chore: ticks")
        self.assertEqual(self.step("begin")[1]["next"]["kind"], "checkpoint")
        code, out = self.finish("--auto", task="checkpoint-1", message="chore(tasks): checkpoint 1 passes")
        self.assertEqual((code, out["all_done"], out["plain"]), (0, True, "Every item is done."))
        self.assertEqual(self.git("show", "--name-only", "--format="), "tasks/todo.md")


if __name__ == "__main__":
    unittest.main()
