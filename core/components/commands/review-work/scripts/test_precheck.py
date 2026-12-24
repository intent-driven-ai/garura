#!/usr/bin/env python3
"""Tests for precheck.py (S1: a dirty tree, an open task or nothing ahead stops before any push).

Each test builds a throwaway git repository with a fake remote, so no real remote is touched.
Run: python3 test_precheck.py
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import precheck  # noqa: E402

DONE = "# Tasks\n\n- [x] Task 1: Book a visit\n- [x] Task 2: Cancel a visit\n- [x] Checkpoint: tests pass\n- [ ] owed: a note\n"
OPEN = "# Tasks\n\n- [x] Task 1: Book a visit\n- [ ] Task 2: Cancel a visit\n- [ ] Checkpoint: tests pass\n"


def sh(repo, *args):
    subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, text=True)


class Precheck(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.remote = os.path.join(self.root, "remote.git")
        self.repo = os.path.join(self.root, "work")
        subprocess.run(["git", "init", "--bare", "-b", "main", self.remote], check=True, capture_output=True)
        subprocess.run(["git", "init", "-b", "main", self.repo], check=True, capture_output=True)
        sh(self.repo, "config", "user.email", "dev@example.com")
        sh(self.repo, "config", "user.name", "Dev")
        self.write("README.md", "hello\n")
        sh(self.repo, "add", "README.md")
        sh(self.repo, "commit", "-m", "init")
        sh(self.repo, "remote", "add", "origin", self.remote)
        sh(self.repo, "push", "-u", "origin", "main")
        sh(self.repo, "remote", "set-head", "origin", "main")
        sh(self.repo, "checkout", "-b", "feature/42-book")

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, path, text):
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write(text)

    def commit_work(self):
        self.write("src/book.py", "def book():\n    return True\n")
        sh(self.repo, "add", "src/book.py")
        sh(self.repo, "commit", "-m", "feat: book a visit")

    def run_check(self, todo=DONE, only=None, base=None):
        return precheck.check(todo, precheck.default_git, self.repo, base, only)

    def test_S1_clean_finished_branch_passes(self):
        """S1: a clean tree, every task ticked and a commit ahead of main passes."""
        self.commit_work()
        r = self.run_check()
        self.assertTrue(r["ok"], r["problems"])
        self.assertEqual(r["base"], "main")
        self.assertEqual(r["base_ref"], "origin/main")
        self.assertEqual(r["ahead"], 1)
        self.assertTrue(r["merge_base"])
        self.assertEqual(r["tasks"], 3)  # the "owed" note is not a task

    def test_S1_dirty_tree_stops(self):
        """S1: an uncommitted change stops the run before any push."""
        self.commit_work()
        self.write("src/extra.py", "x = 1\n")
        r = self.run_check()
        self.assertFalse(r["ok"])
        self.assertEqual(r["dirty"], ["src/extra.py"])

    def test_S1_local_status_file_is_not_dirt(self):
        """S1: the run's own status file is local and never counts as an uncommitted change."""
        self.commit_work()
        self.write(".garura/project/issues/42/checkpoint/review-work.json", "{}\n")
        self.assertTrue(self.run_check()["ok"])

    def test_S1_open_task_stops(self):
        """S1: an unticked task the person did not leave out stops the run."""
        self.commit_work()
        r = self.run_check(OPEN)
        self.assertFalse(r["ok"])
        self.assertEqual(r["open_tasks"], ["2", "checkpoint-1"])

    def test_S1_named_part_may_leave_tasks_open(self):
        """S1: when the person names the part to review, only that part must be ticked."""
        self.commit_work()
        r = self.run_check(OPEN, only="1")
        self.assertTrue(r["ok"], r["problems"])
        self.assertTrue(r["partial"])
        self.assertEqual(r["left_out"], ["2", "checkpoint-1"])

    def test_S1_a_task_line_in_another_form_stops(self):
        """S1: a line that starts like a task but is not '- [x] Task <n>: <title>' is a problem."""
        self.commit_work()
        r = self.run_check(DONE + "- [ ] 3 Remind a patient\n")
        self.assertFalse(r["ok"])
        self.assertTrue(any("3 Remind a patient" in p for p in r["problems"]), r["problems"])

    def test_S1_named_part_with_unknown_task_stops(self):
        """S1: a named part that is not on the list is a problem, not a silent pass."""
        self.commit_work()
        self.assertFalse(self.run_check(OPEN, only="9")["ok"])

    def test_S1_nothing_ahead_stops(self):
        """S1: a branch with no commit ahead of its base has nothing to review."""
        r = self.run_check()
        self.assertFalse(r["ok"])
        self.assertEqual(r["ahead"], 0)

    def test_S10_with_no_remote_the_local_default_branch_is_the_base(self):
        """S10: no remote: the base is the branch here, by its own name, and the check passes."""
        self.commit_work()
        sh(self.repo, "remote", "remove", "origin")
        r = self.run_check()
        self.assertTrue(r["ok"], r["problems"])
        self.assertEqual((r["base"], r["base_ref"]), ("main", "main"))
        sh(self.repo, "branch", "-m", "main", "master")
        self.assertEqual(self.run_check()["base_ref"], "master")

    def test_S1_on_the_base_branch_stops(self):
        """S1: the base branch itself is never put up for review."""
        sh(self.repo, "checkout", "main")
        self.assertFalse(self.run_check()["ok"])

    def test_S1_empty_task_list_stops(self):
        """S1: a task list with no task means shape-work has not run."""
        self.commit_work()
        self.assertFalse(self.run_check("# Tasks\n")["ok"])

    def test_S1_an_issue_with_no_notes_is_said_and_stops_nothing(self):
        folder = ".garura/project/issues/42/"
        self.write(folder + "specs/todo.md", DONE)
        for note, said in ((None, True), ("context/grounding-questions.md", False)):
            if note:
                self.write(folder + note, '- id: "Q1"\n  question: "Which?"\n  user_answer: "All"\n')
            sh(self.repo, "add", "-A")
            sh(self.repo, "commit", "-m", "feat: book a visit")
            out, here = io.StringIO(), os.getcwd()
            os.chdir(self.repo)
            try:
                with redirect_stdout(out):
                    code = precheck.main(["--todo", folder + "specs/todo.md"])
            finally:
                os.chdir(here)
            got = json.loads(out.getvalue())
            self.assertEqual((code, got["ok"], bool(got["no_notes"])), (0, True, said), got)

    def test_main_exit_codes(self):
        """S1: exit 1 on a failed check, 2 when the task list cannot be read."""
        self.commit_work()
        todo = os.path.join(self.root, "todo.md")
        with open(todo, "w") as fh:
            fh.write(OPEN)
        out = io.StringIO()
        with redirect_stdout(out):
            code = precheck.main(["--todo", todo, "--repo", self.repo])
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(out.getvalue())["ok"])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(precheck.main(["--todo", os.path.join(self.root, "none.md"), "--repo", self.repo]), 2)


if __name__ == "__main__":
    unittest.main()
