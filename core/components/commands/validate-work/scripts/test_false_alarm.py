#!/usr/bin/env python3
"""S19: /validate-work --not-a-problem keeps an auditor's finding that the person dismissed, with the reason, in the
issue's <review>/false-alarms.md; with no reason nothing is kept, and the verdict posted is not changed.

    python3 test_false_alarm.py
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
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import false_alarms  # noqa: E402

ISSUE = ".garura/project/issues/42"


class FalseAlarm(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        for args in (("init", "-q", "-b", "feature/42-chart"), ("config", "user.name", "QA"), ("config", "user.email", "q@example.com"),
                     ("commit", "-q", "--allow-empty", "-m", "start")):
            subprocess.run(["git", "-C", self.root] + list(args), check=True)
        self.status = os.path.join(self.root, ISSUE, "checkpoint", "validate-work.json")
        os.makedirs(os.path.dirname(self.status))
        with open(self.status, "w") as fh:
            json.dump({"verdict": {"overall": "fail"}}, fh)

    def add(self, reason):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = false_alarms.main(["add", "--issue-dir", ISSUE, "--repo", self.root, "--command", "validate-work",
                                      "--raised-by", "accessibility-auditor", "--finding", "the chart has no text alternative",
                                      "--where", "src/chart.tsx:40", "--reason", reason])
        return code, json.loads(out.getvalue())

    def test_S19_a_dismissed_finding_is_kept_with_who_when_and_why_and_the_verdict_stays(self):
        code, out = self.add("the table beside the chart says the same, and a screen reader reads it")
        self.assertEqual(code, 0, out)
        (kept,) = false_alarms.read(os.path.join(self.root, ISSUE))
        self.assertEqual((kept["command"], kept["raised_by"], kept["by"]), ("validate-work", ["accessibility-auditor"], "QA"))
        self.assertTrue(kept["at"] and kept["why"].startswith("the table beside the chart"))
        with open(self.status) as fh:
            self.assertEqual(json.load(fh), {"verdict": {"overall": "fail"}})

    def test_S19_with_no_reason_nothing_is_recorded(self):
        code, out = self.add("ok")
        self.assertEqual((code, out["ok"]), (1, False))
        self.assertEqual(false_alarms.read(os.path.join(self.root, ISSUE)), [])


if __name__ == "__main__":
    unittest.main()
