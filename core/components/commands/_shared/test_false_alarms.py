#!/usr/bin/env python3
"""A finding a person dismissed as a false alarm (#1150): kept with its reason in one place of the issue, read back by
/learn-work, never owed. review-work S17, validate-work S19 and learn-work S19 rest on it.

    python3 test_false_alarms.py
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
import false_alarms as fa  # noqa: E402
import review_record as rr  # noqa: E402

ISSUE = ".garura/project/issues/42"


class FalseAlarms(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.git("init", "-q", "-b", "feature/42-login")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "The owner")
        with open(os.path.join(self.root, "README.md"), "w") as fh:
            fh.write("x\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, check=True).stdout

    def add(self, *more):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fa.main(["add", "--issue-dir", ISSUE, "--repo", self.root] + list(more))
        return code, json.loads(out.getvalue())

    def test_a_false_alarm_is_kept_with_its_reason_in_the_issues_record_and_committed_alone(self):
        """validate-work S19: who raised it, who dismissed it, when and why, in <review>/false-alarms.md."""
        code, out = self.add("--command", "validate-work", "--raised-by", "accessibility-auditor", "--finding",
                             "the chart has no text alternative", "--where", "src/chart.tsx:40",
                             "--reason", "the chart repeats the table beside it, which a screen reader reads")
        self.assertEqual((code, out["file"]), (0, os.path.join(ISSUE, "review", "false-alarms.md")), out)
        self.assertIsNone(out["note"])
        self.assertEqual(self.git("log", "-1", "--name-only", "--format=%s").split(),
                         "docs(review): a false alarm, not a problem, for #42".split() + [out["file"]])
        (kept,) = fa.read(os.path.join(self.root, ISSUE))
        self.assertEqual((kept["raised_by"], kept["by"], kept["command"], kept["where"]),
                         (["accessibility-auditor"], "The owner", "validate-work", "src/chart.tsx:40"))
        with open(os.path.join(self.root, out["file"])) as fh:
            text = fh.read()
        self.assertIn("- Why it is not a problem: the chart repeats the table beside it", text)
        self.assertIn("accessibility-auditor raised in /validate-work: the chart has no text alternative (src/chart.tsx:40). "
                      "The owner dismissed it as not a problem, because the chart repeats the table", fa.line(kept))

    def test_with_no_reason_or_no_one_who_raised_it_nothing_is_recorded(self):
        """validate-work S19: with no reason nothing is recorded."""
        for reason in ("", "ok", "not a problem", "False alarm."):
            code, out = self.add("--command", "validate-work", "--raised-by", "security-auditor", "--finding", "x", "--reason", reason)
            self.assertEqual((code, out["ok"]), (1, False), reason)
            self.assertIn("needs the reason", out["plain"])
        code, out = self.add("--command", "design-tech", "--raised-by", "the-builder", "--finding", "x", "--reason", "it is fine here")
        self.assertIn("the-builder raises no findings", out["plain"])
        self.assertFalse(os.path.exists(os.path.join(self.root, ISSUE, "review")))

    def test_a_fresh_eyes_finding_at_a_stop_is_kept_and_a_second_one_is_added_below(self):
        """asking-a-person.md: a fresh-eyes finding the person answers at a stop goes to the same record."""
        self.add("--command", "design-tech", "--raised-by", "fresh-eyes-reviewer", "--finding", "the design names no cache",
                 "--reason", "the product serves one clinic and reads a few rows", "--no-commit")
        self.add("--command", "shape-work", "--raised-by", "fresh-eyes-reviewer", "--finding", "task 3 is too big",
                 "--reason", "it is one screen with one form", "--no-commit")
        self.assertEqual([e["command"] for e in fa.read(os.path.join(self.root, ISSUE))], ["design-tech", "shape-work"])
        self.assertEqual(self.git("status", "--porcelain").strip(), "?? .garura/")

    def test_a_folder_git_ignores_is_kept_here_and_said(self):
        with open(os.path.join(self.root, ".gitignore"), "w") as fh:
            fh.write(".garura/project/issues/*/review/\n")
        code, out = self.add("--command", "review-work", "--raised-by", "code-reviewer", "--finding", "a long function",
                             "--reason", "it reads as one list of steps")
        self.assertEqual(code, 0)
        self.assertIn("not committed", out["note"])

    def test_a_false_alarm_on_the_pull_request_blocks_no_more_and_is_never_owed(self):
        """review-work S17: a finding dismissed as not a problem stands like an acceptance, and nothing is owed for it."""
        f1 = {"id": "F1", "severity": "Required", "what": "the total is wrong"}
        f2 = {"id": "F2", "severity": "Required", "what": "a password in a test"}
        accepted = {"pr": 7, "by": "o", "at": "2026-12-14T09:00:00Z", "why": "next sprint", "until": None, "findings": [f1]}
        dismissed = {"pr": 7, "by": "o", "at": "2026-12-14T10:00:00Z", "why": "the test's own", "until": None, "findings": [f2],
                     "false_alarm": True}
        both = [accepted, dismissed]
        self.assertEqual(sorted(rr.standing(both, 7)), ["F1", "F2"])
        self.assertEqual([r["id"] for r in rr.owed(both)], ["F1"])
        review = {"data": {"findings": [f1, f2]}}
        self.assertEqual(rr.not_accepted(review, both, 7), [])
        later = dict(dismissed, at="2026-12-15T10:00:00Z", findings=[f1])  # the newest word on a finding wins
        self.assertEqual(rr.owed(both + [later]), [])


if __name__ == "__main__":
    unittest.main()
