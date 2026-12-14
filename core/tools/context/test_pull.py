#!/usr/bin/env python3
"""Tests for pull.py, the Phoenix side. Run from the tool's folder: python3 test_pull.py"""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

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


class TwoAddresses(Tiers):
    """The repository of Phoenix context was called phoenix-memory before it was called phoenix-context. A copy of the
    repository stands at one address, at the other, or at both."""

    def setUp(self):
        super().setUp()
        self.host = scratch(self)
        self.new, self.old = (os.path.join(self.host, n) for n in ("phoenix-context.git", "phoenix-memory.git"))
        self.place = os.path.join(scratch(self), "core", "context")

    def serve(self, *addresses):
        for address in addresses:
            subprocess.run(["git", "clone", "-q", "--bare", self.phoenix, address], check=True, capture_output=True)

    def said(self, call, *args):
        """Run a call; return what it answered and what it told the person."""
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            answer = call(*args)
        return answer, err.getvalue()

    def test_the_other_name_of_an_address_is_known_both_ways_and_no_other_address_has_one(self):
        for a, b in (("https://github.com/acme/phoenix-context.git", "https://github.com/acme/phoenix-memory.git"),
                     ("git@github.com:acme/phoenix-context", "git@github.com:acme/phoenix-memory"), (self.new, self.old)):
            self.assertEqual((pull.other_address(a), pull.other_address(b)), (b, a))
        for alone in ("https://github.com/acme/our-context.git", "https://github.com/acme/phoenix-memory/pages.git", "", None):
            self.assertIsNone(pull.other_address(alone))

    def test_each_address_answers_alone_whichever_one_is_asked_for(self):
        for there, asked in ((self.new, self.new), (self.new, self.old), (self.old, self.new), (self.old, self.old)):
            self.serve(there)
            _, said = self.said(pull.download, asked, self.place)
            self.assertTrue(pull.files(self.place, "origin/main"), (there, asked))
            if there == asked:
                self.assertEqual(said, "")
            else:
                self.assertIn(f"{asked} did not answer, so Phoenix context was downloaded from its other name, {there}", said)
            self.assertEqual(os.listdir(os.path.dirname(self.place)), ["context"])
            shutil.rmtree(self.place)
            shutil.rmtree(there)

    def test_the_other_address_is_never_asked_when_the_first_answers(self):
        self.serve(self.new, self.old)
        asked, real = [], pull.run_limited
        with mock.patch.object(pull, "run_limited", lambda cmd, *a: asked.append(cmd) or real(cmd, *a)):
            pull.download(self.new, self.place)
        self.assertEqual([c for c in asked if self.old in c], [])
        self.assertEqual(len(asked), 1)

    def test_when_neither_answers_the_reason_names_both(self):
        with self.assertRaises(pull.Refusal) as caught:
            pull.download(self.new, self.place)
        self.assertIn(self.new, caught.exception.message)
        self.assertIn(self.old, caught.exception.message)
        self.assertEqual(os.listdir(os.path.dirname(self.place)), [])

    def test_a_stalled_network_is_not_waited_for_twice(self):
        asked = []
        with mock.patch.object(pull, "run_limited", lambda cmd, *a: asked.append(cmd) or (None, b"")):
            with self.assertRaises(pull.Refusal):
                pull.download(self.new, self.place)
        self.assertEqual(len(asked), 1)

    def test_a_copy_from_one_address_is_brought_up_to_date_from_the_other(self):
        self.serve(self.old)
        pull.download(self.old, self.place)
        shutil.rmtree(self.old)
        write(self.phoenix, "standards/rules/new.md", "# New\n")
        now = self.commit("a new page")
        self.serve(self.new)
        moved, said = self.said(pull.refresh, self.place, "origin/main")
        self.assertTrue(moved)
        self.assertEqual(pull.version(self.place, "origin/main"), now)
        self.assertIn(f"was brought up to date from its other name, {self.new}", said)


class OneFolderOnAMachine(Tiers):
    """The folder was ~/.phoenix/core/memory before it was ~/.phoenix/core/context. A machine keeps the one it has."""

    def setUp(self):
        super().setUp()
        self.core = os.path.join(scratch(self), ".phoenix", "core")
        self.new, self.old = os.path.join(self.core, "context"), os.path.join(self.core, "memory")

    def test_with_neither_folder_the_one_the_settings_name_is_used(self):
        self.assertEqual((pull.here(self.new), pull.here(self.old)), (self.new, self.old))

    def test_the_only_copy_is_used_where_it_is_whichever_name_the_settings_have(self):
        for there, named in ((self.old, self.new), (self.new, self.old)):
            pull.download(self.phoenix, there)
            self.assertEqual(pull.here(named), there)
            shutil.rmtree(there)

    def test_with_both_folders_the_one_the_settings_name_is_used(self):
        pull.download(self.phoenix, self.old)
        pull.download(self.phoenix, self.new)
        self.assertEqual((pull.here(self.new), pull.here(self.old)), (self.new, self.old))

    def test_a_folder_that_is_no_copy_is_not_taken_for_one(self):
        write(self.old, "notes.md", "a person's own notes\n")
        self.assertEqual(pull.here(self.new), self.new)

    def test_a_place_a_person_chose_has_no_other_name(self):
        chosen = os.path.join(scratch(self), "team", "context")
        pull.download(self.phoenix, os.path.join(os.path.dirname(chosen), "memory"))
        self.assertEqual(pull.here(chosen), chosen)
        self.assertIsNone(pull.here(None))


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
