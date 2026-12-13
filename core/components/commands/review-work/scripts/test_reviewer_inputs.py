#!/usr/bin/env python3
"""Tests for reviewer_inputs.py (S3: every reviewer gets the change, the feature pages and the
design, and never the hidden eval, the run records, the author's plan or another reviewer's
findings). Each test builds a throwaway git repository. Run: python3 test_reviewer_inputs.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reviewer_inputs as ri  # noqa: E402

INDEX = """features:
  - {id: fn-book-visit, capability: cap-booking, intents: [bi-1], stage: proposed, page: booking/fn-book-visit.md}
  - {id: fn-cancel-visit, capability: cap-booking, intents: [bi-1], stage: proposed, page: booking/fn-cancel-visit.md}
"""


def sh(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, text=True).stdout


class ReviewerInputs(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        sh(self.repo, "init", "-b", "main")
        sh(self.repo, "config", "user.email", "dev@example.com")
        sh(self.repo, "config", "user.name", "Dev")
        self.write("product/_index.yaml", INDEX)
        self.write("product/booking/fn-book-visit.md", "# Feature: Book a visit\n")
        self.write("product/booking/capability.md", "# Capability: Booking\n")
        self.write("design/DESIGN.md", "Test command: pytest\n")
        self.write("CONSTRAINTS.md", "# Constraints\n")
        self.write("src/old.py", "x = 1\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "base")
        self.base = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-b", "feature/42-book")
        self.write("src/book.py", "def book():\n    return True\n")
        self.write("tests/test_book.py", "def test_book():\n    assert True\n")
        self.write(".garura/project/issues/42/eval/fn-book-visit.feature.md", "Scenario: hidden\n")
        self.write(".garura/project/issues/42/runs/build-work-20261212.md", "I chose X because\n")
        self.write("tasks/plan.md", "# Plan: book\n")
        os.remove(os.path.join(self.repo, "src/old.py"))
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "feat: book a visit, because the builder reasoned so")
        self.out = os.path.join(self.repo, ".garura/project/issues/42/context/review-work/inputs")

    def tearDown(self):
        shutil.rmtree(self.repo)

    def write(self, path, text):
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write(text)

    def collect(self, criteria=("fn-book-visit/criterion-1", "fn-book-visit/never-1")):
        return ri.collect(self.base, self.out, list(criteria), "product", self.repo)

    def test_S3_reviewers_get_change_pages_and_design(self):
        """S3: the change, the touched files, the feature pages and the design go to every reviewer."""
        r = self.collect()
        self.assertTrue(r["ok"], r)
        with open(r["inputs"]) as fh:
            inputs = json.load(fh)
        self.assertEqual(inputs["touched"], ["src/book.py", "tests/test_book.py"])
        self.assertEqual(inputs["feature_pages"], ["product/booking/fn-book-visit.md"])
        self.assertEqual(inputs["actions_tables"], ["product/booking/capability.md"])
        self.assertEqual(inputs["contract"], ["design/DESIGN.md", "CONSTRAINTS.md"])
        self.assertEqual(inputs["criteria"], ["fn-book-visit/criterion-1", "fn-book-visit/never-1"])

    def test_S3_hidden_eval_run_records_and_plan_never_reach_a_reviewer(self):
        """S3: the eval, the builder's run records, the plan and commit messages are not in the diff."""
        r = self.collect()
        with open(os.path.join(self.out, "change.diff")) as fh:
            diff = fh.read()
        self.assertIn("src/book.py", diff)
        for hidden in ("eval/", "Scenario: hidden", "runs/", "I chose X", "tasks/plan.md", "because the builder"):
            self.assertNotIn(hidden, diff)
        with open(r["inputs"]) as fh:
            text = fh.read()
        self.assertNotIn("/eval/", text.replace("issues/<issue>/eval/", ""))
        self.assertNotIn("runs/", text)

    def test_S3_another_reviewers_findings_are_refused(self):
        """S3: a path holding another reviewer's findings or the self-review is refused."""
        self.write("security-findings.json", "{}\n")
        self.write("docs/self-review.md", "- [x] safe\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "oops")
        r = self.collect()
        self.assertEqual(sorted(r["refused"]), ["docs/self-review.md", "security-findings.json"])
        with open(r["inputs"]) as fh:
            self.assertNotIn("security-findings.json", json.load(fh)["touched"])

    def test_S3_page_the_index_lacks_is_named(self):
        """S3: a criterion whose feature has no page is named, never guessed."""
        r = self.collect(["fn-cancel-visit/criterion-1", "fn-gone/never-1"])
        self.assertEqual(r["missing_pages"], ["fn-cancel-visit", "fn-gone"])

    def test_empty_change_is_not_ok(self):
        r = ri.collect(sh(self.repo, "rev-parse", "HEAD").strip(), self.out, [], "product", self.repo)
        self.assertFalse(r["ok"])


if __name__ == "__main__":
    unittest.main()
