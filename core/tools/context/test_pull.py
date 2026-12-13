#!/usr/bin/env python3
"""Tests for pull.py, the Phoenix side. Run from the tool's folder: python3 test_pull.py"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pull  # noqa: E402


def git(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


def scratch(case):
    """A temporary folder removed when the test ends."""
    path = tempfile.mkdtemp()
    case.addCleanup(shutil.rmtree, path, ignore_errors=True)
    return path


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Tiers(unittest.TestCase):
    def setUp(self):
        self.phoenix = scratch(self)
        self.garura = scratch(self)
        git(self.phoenix, "init", "-q", "-b", "main")
        # Demo address: sample data for this throwaway repository, not personal data.
        # Approved exception to PR rule DATA-18 (review of PR #671, 2026-10-18).
        git(self.phoenix, "config", "user.email", "t@example.com")
        git(self.phoenix, "config", "user.name", "test")
        write(self.phoenix, "standards/rules/commits.md", "# Commits\nSubject under 72.\n")
        write(self.phoenix, "standards/templates/adr.md", "# ADR template\n")
        write(self.phoenix, "knowledge/domains/payments.md", "# Payments\n")
        self.commit("seed")

    def commit(self, message):
        git(self.phoenix, "add", "-A")
        git(self.phoenix, "commit", "-q", "-m", message)
        return pull.version(self.phoenix)


class Refresh(Tiers):
    """A copy already on this machine follows its source; its own files and branches never change."""

    def setUp(self):
        super().setUp()
        self.copy = os.path.join(scratch(self), "copy")
        pull.download(self.phoenix, self.copy)
        self.was = pull.version(self.copy, "origin/main")
        write(self.phoenix, "standards/rules/new.md", "# New\n")
        self.now = self.commit("a new page")

    def test_the_approved_version_moves_to_the_sources_and_nothing_else_does(self):
        self.assertIsNone(pull.show(self.copy, "standards/rules/new.md", "origin/main"))
        self.assertTrue(pull.refresh(self.copy, "origin/main"))
        self.assertEqual(pull.version(self.copy, "origin/main"), self.now)
        self.assertEqual(pull.show(self.copy, "standards/rules/new.md", "origin/main"), b"# New\n")
        self.assertEqual(pull.version(self.copy), self.was)
        self.assertFalse(os.path.exists(os.path.join(self.copy, "standards/rules/new.md")))
        self.assertFalse(pull.refresh(self.copy, "origin/main"))  # nothing new: it says so

    def test_with_no_answer_from_the_source_the_copy_stays(self):
        shutil.rmtree(self.phoenix)
        self.assertFalse(pull.refresh(self.copy, "origin/main"))
        self.assertEqual(pull.version(self.copy, "origin/main"), self.was)

    def test_a_repository_with_no_source_is_left_alone(self):
        self.assertFalse(pull.refresh(self.phoenix, "origin/main"))
        self.assertFalse(pull.refresh(self.phoenix, "main"))


class PhoenixSide(Tiers):
    """Phoenix context is read at its approved version only, and nothing here writes."""

    def test_version_is_the_approved_commit(self):
        run = subprocess.run(["git", "-C", self.phoenix, "rev-parse", "--short=12", "HEAD"],
                             capture_output=True, text=True, check=True)
        self.assertEqual(pull.version(self.phoenix), run.stdout.strip())

    def test_files_lists_the_approved_tree_without_git_internals(self):
        write(self.phoenix, "knowledge/domains/unapproved.md", "# Not committed\n")
        self.assertEqual(pull.files(self.phoenix), ["knowledge/domains/payments.md",
                                                    "standards/rules/commits.md", "standards/templates/adr.md"])

    def test_show_reads_the_approved_text_only(self):
        write(self.phoenix, "standards/rules/commits.md", "# Commits\nAn edit nobody approved.\n")
        self.assertEqual(pull.show(self.phoenix, "standards/rules/commits.md"), b"# Commits\nSubject under 72.\n")
        self.assertIsNone(pull.show(self.phoenix, "standards/missing.md"))

    def test_a_folder_that_is_not_a_repository(self):
        with self.assertRaises(pull.Refusal) as caught:
            pull.version(scratch(self))
        self.assertEqual((caught.exception.code, caught.exception.tier), ("tier_missing", "phoenix"))

    def test_there_is_no_copy_command(self):
        self.assertFalse(hasattr(pull, "pull") or hasattr(pull, "pulled"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
