#!/usr/bin/env python3
"""Tests for pr_body.py (S2: the body says what the work delivers, the tasks, the criteria
covered and Closes #n). Run: python3 test_pr_body.py"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pr_body  # noqa: E402

PLAN = """# Plan: A patient books and cancels a visit

Source spec: .garura/product/product/
Issue: #42
Features: fn-book-visit, fn-cancel-visit

## Overview
A patient books a free slot and can cancel it up to a day before, so the clinic's calendar stays true.

## Decisions
- Slots are 20 minutes (DESIGN.md, Data).

## Task 1: Book a visit

**Covers:** fn-book-visit/criterion-1, fn-book-visit/never-1

## Task 2: Cancel a visit

**Covers:** fn-cancel-visit/criterion-1, fn-book-visit/never-1

## Checkpoint: the main flow works
- [ ] A patient books and cancels a visit
"""

TODO = """# Tasks

- [x] Task 1: Book a visit
- [x] Task 2: Cancel a visit
- [x] Checkpoint: the main flow works
"""


class PrBody(unittest.TestCase):
    def setUp(self):  # a project with no git host, where a number points at nothing else (#1207)
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder)

    def test_S2_body_holds_delivery_tasks_criteria_and_closes(self):
        """S2: what it delivers, every task, every criterion covered, and Closes #n."""
        r = pr_body.build(PLAN, TODO, "42")
        body = r["body_text"]
        self.assertEqual(r["title"], "A patient books and cancels a visit (#42)")
        self.assertIn("## What this delivers", body)
        self.assertIn("so the clinic's calendar stays true", body)
        self.assertIn("- [x] Task 2: Cancel a visit", body)
        self.assertIn("- [x] Checkpoint: the main flow works", body)
        self.assertEqual(r["criteria"], ["fn-book-visit/criterion-1", "fn-book-visit/never-1",
                                         "fn-cancel-visit/criterion-1"])
        self.assertIn("- `fn-book-visit/never-1` (task 1, 2)", body)
        self.assertTrue(body.rstrip().endswith("Closes #42"))

    def test_S2_criteria_come_from_the_plan_blocks_only(self):
        """S2: the criteria are read from each task block's Covers line in specs/plan.md; "setup" is not one."""
        plan = PLAN.replace("**Covers:** fn-book-visit/criterion-1, fn-book-visit/never-1", "**Covers:** setup")
        r = pr_body.build(plan, "- [x] Task 1: Book a visit\n", 42)
        self.assertEqual(r["criteria"], [])
        self.assertEqual(r["criteria_by_task"], {"1": []})

    def test_S2_partial_review_marks_tasks_left_out(self):
        """S2: in a review of part of the list, the tasks left out are marked and their criteria not claimed."""
        r = pr_body.build(PLAN, TODO.replace("- [x] Task 2", "- [ ] Task 2", 1), 42, only="1")
        self.assertIn("- [ ] Task 2: Cancel a visit  (not in this review)", r["body_text"])
        self.assertNotIn("fn-cancel-visit/criterion-1", r["criteria"])

    def test_S2_self_review_is_carried_as_information(self):
        """S2: the self-review travels in the body, marked as not the verdict."""
        r = pr_body.build(PLAN, TODO, 42, self_review="- [x] Tests present")
        self.assertIn("## Self-review", r["body_text"])
        self.assertIn("the verdict comes from the review comment", r["body_text"])

    def test_S2_plan_of_another_issue_is_refused(self):
        """S2: a plan written for another issue never becomes this pull request's body."""
        with self.assertRaises(pr_body.Refused):
            pr_body.build(PLAN, TODO, 7)

    def test_S2_plan_with_no_title_is_refused(self):
        with self.assertRaises(pr_body.Refused):
            pr_body.build("Issue: #42\n", TODO, 42)

    def test_main_writes_body_file(self):
        d = tempfile.mkdtemp()
        try:
            for name, text in (("plan.md", PLAN), ("todo.md", TODO)):
                with open(os.path.join(d, name), "w") as fh:
                    fh.write(text)
            out = io.StringIO()
            with redirect_stdout(out):
                code = pr_body.main(["--plan", os.path.join(d, "plan.md"), "--todo", os.path.join(d, "todo.md"),
                                     "--issue", "42", "--out", os.path.join(d, "body.md")])
            self.assertEqual(code, 0)
            self.assertTrue(json.loads(out.getvalue())["ok"])
            with open(os.path.join(d, "body.md")) as fh:
                self.assertIn("Closes #42", fh.read())
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
