#!/usr/bin/env python3
"""Tests for issue_id.py: what counts as the id of an issue, with numbers and with keys.

    python3 test_issue_id.py
"""
import argparse
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import issue_id  # noqa: E402

NUMBERS, KEYS = issue_id.Ids(), issue_id.Ids("PAY")
LOOKALIKES = "UTF-8, SHA-256, ADR-080, XPAY-12, PAY-12x, PAY-0 and REPAY-3"


class Numbers(unittest.TestCase):
    def test_a_typed_number_with_or_without_its_sign(self):
        self.assertEqual([NUMBERS.value(t) for t in ("12", "#12", 12, " 12 ")], [12] * 4)

    def test_what_is_no_number_is_none(self):
        self.assertEqual([NUMBERS.value(t) for t in ("PAY-123", "", None, "12a", "_unfiled", "UTF-8")], [None] * 6)

    def test_words_that_start_with_a_number(self):
        self.assertEqual((NUMBERS.typed("#12 the link"), NUMBERS.typed("the link of #12")), (12, None))

    def test_the_branches_the_commands_cut(self):
        self.assertEqual((NUMBERS.in_branch("feature/12-reset-link"), NUMBERS.in_branch("fix/7-x")), (12, 7))

    def test_a_date_in_a_release_branch_is_no_issue(self):
        self.assertEqual([NUMBERS.in_branch(b) for b in ("release/2026-12-cut", "main", "", None, "feature/PAY-123-x")], [None] * 5)
        self.assertEqual([NUMBERS.in_branch(b, loose=True) for b in ("release/2026-12-cut", "2026-12-cut", "v2/12")], [None] * 3)
        self.assertEqual((NUMBERS.in_branch("feature/2026-12-factor-app"), NUMBERS.in_branch("chore/2026-13-x"), NUMBERS.in_branch("release/2026-cut")), (2026,) * 3)

    def test_other_kinds_of_branch_count_as_they_did(self):
        self.assertEqual([NUMBERS.in_branch(b) for b in ("chore/12-x", "bug.fix/12-x", "12-x", "dana/fix/12-x", "feature/x-12-y")], [12, 12, None, None, None])
        self.assertEqual([NUMBERS.in_branch(b, loose=True) for b in ("chore/12-x", "12-x", "dana/fix/12-x", "feature/12-x/y")], [12, 12, 12, None])

    def test_where_only_a_plain_word_may_stand_before_the_issue(self):
        names = ("john.smith/404-page", "sam_dev/2-factor-login", "hotfix-v2/500-errors", "chore/12-x", "feature/12-x", "release/2026-12-cut")
        self.assertEqual([NUMBERS.in_branch(b, strict=True) for b in names], [None, None, None, 12, 12, None])
        self.assertEqual([NUMBERS.in_branch(b) for b in names[:3]], [404, 2, 500])

    def test_a_number_with_a_letter_behind_it(self):
        self.assertEqual((NUMBERS.named("#12a and #13"), NUMBERS.named("#12a and #13", whole=True)), ([12, 13], [13]))

    def test_an_issue_kept_as_a_person_typed_it(self):
        self.assertEqual([issue_id.typed_text(t) for t in ("12", "#12", "_unfiled", "pay-1", "#PAY-1", "the link")], ["12", "#12", "_unfiled", "PAY-1", "PAY-1", "the link"])

    def test_a_merge_names_its_branch(self):
        self.assertEqual([NUMBERS.in_merge(t) for t in ("Merge branch 'feature/12-x' into 'main'", "Merge pull request #5 from acme/fix/7-y", "Merge branch 'release/2026-12-cut'")], [12, 7, None])

    def test_named_closed_and_on_its_line(self):
        text = "Fixes #12 and closes #7, see #9\n\nIssue: #12"
        self.assertEqual((NUMBERS.named(text), NUMBERS.closed(text), NUMBERS.on_line(text)), ([12, 7, 9, 12], [12, 7], 12))

    def test_how_it_is_written(self):
        self.assertEqual((issue_id.shown(12), issue_id.shown("#12"), issue_id.closing("12")), ("#12", "#12", "Closes #12"))


class Keys(unittest.TestCase):
    def test_a_typed_key_in_any_case(self):
        self.assertEqual([KEYS.value(t) for t in ("PAY-123", "pay-123", "#PAY-123")], ["PAY-123"] * 3)

    def test_a_number_or_another_projects_key_is_none(self):
        self.assertEqual([KEYS.value(t) for t in ("123", "#123", "OPS-123", "PAY-", "PAY-0")], [None] * 5)

    def test_words_that_start_with_a_key(self):
        self.assertEqual((KEYS.typed("pay-123 the link"), KEYS.typed("PAY-123-x"), KEYS.typed("UTF-8 is broken")), ("PAY-123", None, None))

    def test_the_branch(self):
        self.assertEqual([KEYS.in_branch(b) for b in ("fix/PAY-123-reset-link", "feature/PAY-1-2-steps", "feature/12-x", "fix/UTF-8-names", "release/PAY-1-x")],
                         ["PAY-123", "PAY-1", None, None, "PAY-1"])
        self.assertEqual((KEYS.in_branch("dana/fix/PAY-2-x", loose=True), KEYS.in_merge("Merge branch 'fix/PAY-3-x'")), ("PAY-2", "PAY-3"))

    def test_words_that_look_like_keys_are_none(self):
        self.assertEqual((KEYS.named(LOOKALIKES), NUMBERS.named(LOOKALIKES)), ([], []))

    def test_a_pull_requests_number_is_no_issue(self):
        self.assertEqual(KEYS.named("fix(login): the link expires (PAY-123) (#57)"), ["PAY-123"])

    def test_a_key_at_the_end_of_a_sentence_and_in_a_path(self):
        self.assertEqual(KEYS.named("Done in PAY-1. See fix/PAY-2-reset."), ["PAY-1", "PAY-2"])

    def test_the_line_that_ends_a_pull_request_never_says_closes(self):
        self.assertEqual(issue_id.closing("PAY-123"), "Issue: PAY-123")
        self.assertEqual(KEYS.closed("Closes #123\n\n" + issue_id.closing("PAY-123")), ["PAY-123"])

    def test_where_only_an_issue_can_stand_any_key_is_read(self):
        self.assertEqual([issue_id.of_folder(n) for n in ("PAY-123", "12", "pay-123", "_unfiled", None)], ["PAY-123", 12, None, None, None])
        self.assertEqual([KEYS.on_line(t) for t in ("# Plan\n\nIssue: PAY-7\n", "Issue: #7", "Issue: UTF-8", "Issue: 7", "The Issue: #7", "")], ["PAY-7", 7, None, None, None, None])
        self.assertEqual([NUMBERS.on_line(t) for t in ("Issue: #7", "Issue: UTF-8 names break", "Issue: PAY-7")], [7, None, None])

    def test_a_text_that_names_one_issue(self):
        self.assertEqual([bool(issue_id.names("PAY-12").search(t)) for t in ("(PAY-12)", "PAY-123", "XPAY-12", "PAY-12: x")], [True, False, False, True])
        self.assertEqual([bool(issue_id.names(12).search(t)) for t in ("(#12)", "#123", "12")], [True, False, False])

    def test_the_order_of_issues(self):
        self.assertEqual((sorted(["PAY-10", "PAY-9", 12], key=issue_id.order), sorted([10, 9], key=issue_id.order)), ([12, "PAY-9", "PAY-10"], [9, 10]))

    def test_a_key_like_a_pattern_is_read_as_it_is(self):
        self.assertEqual(issue_id.Ids("A_1").value("a_1-4"), "A_1-4")
        with self.assertRaises(ValueError):
            issue_id.Ids("PAY.*")


class Settings(unittest.TestCase):
    def ids(self, text):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, ".garura", "core"))
            with open(os.path.join(root, issue_id.CONFIG), "w", encoding="utf-8") as fh:
                fh.write(text)
            return issue_id.of(root)

    def test_keys_only_when_the_settings_name_a_tracker_for_issues_with_a_project(self):
        self.assertEqual(self.ids("tracker:\n  platform: github\n  issues: jira\njira:\n  project: PAY\n").project, "PAY")

    def test_numbers_in_every_other_project(self):
        for text in ("", "tracker:\n  platform: github\n", "tracker:\n  platform: github\njira:\n  project: PAY\n",
                     "tracker:\n  issues: github\ngithub:\n  owner: acme\n", "tracker:\n  platform: jira\n"):
            self.assertIsNone(self.ids(text).project, text)

    def test_no_settings_means_numbers(self):
        self.assertIsNone(issue_id.of("/nonexistent").project)

    def test_a_wrong_project_key_stops_no_script_here(self):
        self.assertIsNone(self.ids("tracker:\n  issues: jira\njira:\n  project: PAY 1\n").project)  # read_config refuses it, in one line

    def test_an_argument_is_a_number_or_a_key_wherever_the_script_runs(self):
        self.addCleanup(os.chdir, os.getcwd())
        with tempfile.TemporaryDirectory() as root:  # a folder with no settings: another option says where the project is
            os.chdir(root)
            self.assertEqual([issue_id.argument(t) for t in ("12", "#12", "pay-1", "PAY-1")], [12, 12, "PAY-1", "PAY-1"])
            os.makedirs(".garura/core")
            with open(issue_id.CONFIG, "w", encoding="utf-8") as fh:
                fh.write("tracker:\n  platform: github\n")
            with self.assertRaisesRegex(argparse.ArgumentTypeError, "PAY-1 is no issue of this project: it is written 12"):
                issue_id.argument("PAY-1")
            os.chdir(tempfile.gettempdir())
        for text in ("the link", "PAY", "PAY-0", ""):
            with self.assertRaisesRegex(argparse.ArgumentTypeError, "PAY-123"):
                issue_id.argument(text)


if __name__ == "__main__":
    unittest.main()
