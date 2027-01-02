#!/usr/bin/env python3
"""Tests of learned.py: which finished issues nobody has learned from yet, and the mark of /learn-work (#1256, #1303).

    python3 test_learned.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import learned  # noqa: E402
import settings  # noqa: E402

ISSUES = ".garura/project/issues"


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = os.path.realpath(self.dir.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")

    def git(self, *args, day=None):
        env = dict(os.environ, **({"GIT_COMMITTER_DATE": day + "T12:00:00", "GIT_AUTHOR_DATE": day + "T12:00:00"} if day else {}))
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True, env=env)

    def write(self, rel, text="x\n"):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def land(self, *names, day="2026-12-28", text="x\n"):
        """Each name is a file inside the folder of the issues."""
        for name in names:
            self.write("%s/%s" % (ISSUES, name), text)
        self.git("add", "-A")
        self.git("commit", "-qm", "work", day=day)

    def since(self, text):
        self.write(".garura/core/config.yaml", text)

    def numbers(self):
        return [d["number"] for d in learned.drift(self.root, "main")]


class WhatStandsInDrift(Base):
    def test_a_folder_that_landed_with_no_mark_stands_there_and_goes_with_the_mark_for_good(self):
        self.land("14/context/grounding-questions.md", "9/evidence/approvals.md")
        self.assertEqual(self.numbers(), [14, 9])
        learned.leave(self.root, [14])
        self.assertEqual(self.numbers(), [14, 9])  # the mark has not landed yet
        self.land()
        self.assertEqual(self.numbers(), [9])
        self.land("14/evidence/by-hand-20270101-1000.md")
        self.assertEqual(self.numbers(), [9])

    def test_what_has_not_landed_and_a_folder_of_no_issue_do_not_stand_there(self):
        self.land("_unfiled/evidence/approvals.md", "_archive/12/a.md", "capture-report/a.md", "PAY-7/evidence/approvals.md")
        self.write(ISSUES + "/15/evidence/approvals.md")
        self.assertEqual(self.numbers(), ["PAY-7"])

    def test_it_is_complete_whatever_the_number_and_the_age(self):
        self.land(*["%d/evidence/approvals.md" % n for n in range(1, 251)], day="2020-01-01")
        self.assertEqual(len(self.numbers()), 250)

    def test_a_start_date_leaves_out_what_landed_before_that_day_and_work_that_lands_later_brings_none_back(self):
        self.land("3/context/a.md", day="2026-12-23")
        self.land("4/context/a.md", day="2026-12-24")
        self.land("3/context/b.md", day="2026-12-29")
        self.assertEqual(self.numbers(), [4, 3])
        self.since("drift:\n  since: 2026-12-24\n")
        self.assertEqual(self.numbers(), [4])
        self.since("drift:\n  since: 2020-01-01\n")
        self.assertEqual(self.numbers(), [4, 3])

    def test_the_day_a_folder_landed_is_that_of_its_merge_and_not_of_its_commit(self):
        self.land("1/context/a.md", day="2026-12-20")
        self.git("checkout", "-q", "-b", "feature/3-x")
        self.land("3/context/a.md", day="2026-12-23")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "feature/3-x", day="2026-12-25")
        self.since("drift:\n  since: 2026-12-24\n")
        self.assertEqual(self.numbers(), [3])

    def test_a_start_date_that_is_no_day_is_refused_with_what_it_can_be(self):
        self.land("3/context/a.md")
        for day in ("24 December", "2026-13-01", "2026-1-1", "yesterday"):
            self.since("drift:\n  since: %s\n" % day)
            with self.assertRaises(settings.BadSetting) as said:
                self.numbers()
            self.assertEqual(str(said.exception), ".garura/core/config.yaml says the start date for Drift is %s, and it can be a day, such as 2026-12-24." % day)
        for other in ("drift: 2026-12-24\n", "drift:\n  from: 2026-12-24\n"):
            self.since(other)
            self.assertRaises(settings.BadSetting, self.numbers)
        for none in ("drift:\n", "drift:\n  since:\n"):
            self.since(none)
            self.assertEqual(self.numbers(), [3])

    def test_what_an_issue_is_about_is_read_from_its_folder_and_said_to_be_unknown_when_nothing_says_it(self):
        given, note, plan = "%s/context/sources/issue-%s.md", "%s/evidence/by-hand-2026122%d-1000.md", "%s/specs/plan.md"
        self.write("%s/%s" % (ISSUES, given % (1, 1)), "# Cancel a visit\x1b[31m\n\n# Another heading\n")
        self.write("%s/%s" % (ISSUES, given % (1, 2)), "# Of another issue\n")
        self.write("%s/%s" % (ISSUES, note % (2, 1)), "- About: Old words\n")
        self.write("%s/%s" % (ISSUES, note % (2, 2)), "- Decided: x\n- About: First\n- About: Remind once\n")
        self.write("%s/%s" % (ISSUES, plan % 3), "# Plan: patients book a visit\n")
        self.write("%s/4/evidence/fix-work-20261225-091111.md" % ISSUES, "# /fix-work, #4\n\nAbout: The list prints twice\n")
        self.write("%s/5/context/sources/issue-5.md" % ISSUES, "no heading\n")
        self.land()
        self.assertEqual([(d["number"], d["title"]) for d in learned.drift(self.root, "main")],
                         [(5, None), (4, "The list prints twice"), (3, "patients book a visit"), (2, "Remind once"), (1, "Cancel a visit [31m")])

    def test_a_base_that_is_not_there_is_an_error_and_never_an_empty_list(self):
        self.land("3/context/a.md")
        with self.assertRaises(learned.CannotRead):
            learned.drift(self.root, "origin/main")


class TheMark(Base):
    def test_each_issue_gets_it_in_its_own_folder_and_one_that_stands_stays(self):
        files = learned.leave(self.root, [14, "PAY-7"], run_of=14)
        self.assertEqual(files, [ISSUES + "/14/evidence/learned.json", ISSUES + "/PAY-7/evidence/learned.json"])
        with open(os.path.join(self.root, files[1]), encoding="utf-8") as fh:
            before = fh.read()
        self.assertEqual({k: v for k, v in json.loads(before).items() if k != "at"}, {"by": "/learn-work", "run_of": "#14"})
        learned.leave(self.root, ["PAY-7"])
        with open(os.path.join(self.root, files[1]), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), before)

    def test_it_is_never_written_through_a_link_out_of_the_project(self):
        with tempfile.TemporaryDirectory() as outside:
            os.makedirs(os.path.join(self.root, ISSUES))
            os.symlink(outside, os.path.join(self.root, ISSUES, "14"))
            self.assertRaises(ValueError, learned.leave, self.root, [14])
            self.assertEqual(os.listdir(outside), [])


if __name__ == "__main__":
    unittest.main()
