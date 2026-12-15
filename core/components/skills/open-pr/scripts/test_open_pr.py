#!/usr/bin/env python3
"""Tests for open_pr.py: push, then open one pull request or update the open one, on GitHub and
GitLab, through the platform adapter's verbs. git and the host are a fake runner.
Run: python3 test_open_pr.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import open_pr  # noqa: E402

GH_OPEN = json.dumps({"number": 12, "state": "OPEN", "baseRefName": "main", "url": "https://h/pull/12"})
GL_OPEN = json.dumps({"iid": 5, "state": "opened", "target_branch": "main", "web_url": "https://h/mr/5"})


class Fake:
    """Answers by the first words of a command; records every call."""

    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def __call__(self, argv):
        self.calls.append(argv)
        for prefix, answer in self.answers:
            if argv[:len(prefix)] == prefix:
                if callable(answer):
                    return answer()
                return answer
        return 0, "", ""


def views(*answers):
    """view-pr answers in turn: first call, second call..."""
    seq = list(answers)
    return lambda: seq.pop(0) if len(seq) > 1 else seq[0]


class OpenPr(unittest.TestCase):
    def host(self, platform, run):
        return open_pr.Host({"platform": platform, "owner": "acme", "name": "clinic"}, run)

    def test_github_opens_one_when_none_is_open(self):
        run = Fake([(["gh", "pr", "view"], views((1, "", "no pull requests"), (0, GH_OPEN, ""))),
                    (["gh", "pr", "create"], (0, "https://h/pull/12\n", ""))])
        rec = open_pr.open_pr(self.host("github", run), "Book (#42)", "body\n\nCloses #42", "main", run=run)
        self.assertEqual((rec["action"], rec["number"], rec["on_target"]), ("opened", 12, True))
        self.assertEqual(run.calls[1], ["git", "push", "-u", "origin", "HEAD"])
        self.assertEqual((rec["pushed"], rec["note"]), (True, None))
        create = [c for c in run.calls if c[:3] == ["gh", "pr", "create"]][0]
        self.assertEqual(create, ["gh", "pr", "create", "--title", "Book (#42)", "--body", "body\n\nCloses #42", "--base", "main"])

    def test_github_updates_the_open_one_and_never_opens_a_second(self):
        run = Fake([(["gh", "pr", "view"], (0, GH_OPEN, ""))])
        rec = open_pr.open_pr(self.host("github", run), "T", "new body", "main", run=run)
        self.assertEqual((rec["action"], rec["updated"]), ("updated", "body"))
        self.assertFalse(any(c[:3] == ["gh", "pr", "create"] for c in run.calls))
        self.assertIn(["gh", "api", "-X", "PATCH", "repos/acme/clinic/issues/12", "-f", "body=new body"], run.calls)

    def test_gitlab_opens_and_updates_through_its_verbs(self):
        run = Fake([(["glab", "mr", "view"], views((1, "", ""), (0, GL_OPEN, ""))),
                    (["glab", "mr", "create"], (0, "https://h/mr/5\n", ""))])
        rec = open_pr.open_pr(self.host("gitlab", run), "T", "b", "main", run=run)
        self.assertEqual((rec["action"], rec["number"], rec["on_target"]), ("opened", 5, True))
        self.assertIn(["glab", "mr", "create", "--title", "T", "--description", "b", "--target-branch", "main", "--yes"], run.calls)
        run = Fake([(["glab", "mr", "view"], (0, GL_OPEN, ""))])
        rec = open_pr.open_pr(self.host("gitlab", run), "T", "b2", "main", run=run)
        self.assertEqual(rec["updated"], "comment")
        self.assertEqual(run.calls[-1][:4], ["glab", "mr", "note", "5"])

    def test_failed_push_opens_nothing(self):
        run = Fake([(["git", "push"], (1, "", "rejected"))])
        rec = open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertFalse(rec["ok"])
        self.assertFalse(any(c[0] == "gh" for c in run.calls))

    def test_base_that_differs_is_off_target(self):
        other = json.dumps({"number": 12, "state": "OPEN", "baseRefName": "develop"})
        run = Fake([(["gh", "pr", "view"], (0, other, ""))])
        self.assertFalse(open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)["on_target"])

    def test_unreadable_host_record_is_unknown_not_true(self):
        run = Fake([(["gh", "pr", "view"], (1, "", "")), (["gh", "pr", "create"], (0, "https://h/pull/3", ""))])
        rec = open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertIsNone(rec["on_target"])

    def test_a_host_that_cannot_say_whether_one_is_open_gets_no_second_one(self):
        run = Fake([(["gh", "pr", "view"], (1, "", "HTTP 502"))])
        rec = open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertIn("HTTP 502", rec["error"])
        self.assertFalse(any(c[:3] == ["gh", "pr", "create"] for c in run.calls))

    def test_never_merges(self):
        run = Fake([(["gh", "pr", "view"], (0, GH_OPEN, ""))])
        open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertFalse(any("merge" in c for c in run.calls))

    def test_unknown_platform_is_refused(self):
        with self.assertRaises(ValueError):
            open_pr.Host({"platform": "bitbucket"}, Fake([]))

    def test_with_tracking_off_the_branch_is_pushed_and_no_pull_request_is_written(self):
        run = Fake([])
        rec = open_pr.open_pr(self.host("none", run), "T", "b", "main", run=run)
        self.assertEqual((rec["ok"], rec["pushed"], rec["number"], rec["action"]), (True, True, None, "off"))
        self.assertTrue(rec["off"].startswith("Tracking is off"))
        self.assertEqual([c[:2] for c in run.calls], [["git", "remote"], ["git", "push"]])

    def test_a_tracker_not_built_yet_is_refused_in_one_line(self):
        with self.assertRaises(ValueError) as said:
            open_pr.Host({"platform": "jira"}, Fake([]))
        self.assertIn("The jira tracker is not built yet", str(said.exception))

    def test_with_no_remote_the_push_is_skipped_and_the_local_pull_request_opens(self):
        """No tracker, no remote: the real client and real git; nothing reaches a host."""
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"],
                     ["config", "user.name", "Tester"], ["commit", "-q", "--allow-empty", "-m", "init"],
                     ["checkout", "-q", "-b", "feature/42-book"], ["commit", "-q", "--allow-empty", "-m", "feat: book"]):
            subprocess.run(["git", "-C", root] + args, check=True)
        calls = []

        def run(argv):
            calls.append(argv)
            return open_pr.default_run(argv if argv[:2] == ["git", "-C"] else ["git", "-C", root] + argv[1:])
        host = open_pr.Host({"platform": "local", "root": root}, run)
        rec = open_pr.open_pr(host, "Book (#42)", "Closes #42", "main", run=run)
        self.assertEqual((rec["ok"], rec["action"], rec["number"], rec["on_target"]), (True, "opened", 42, True))
        self.assertEqual((rec["pushed"], rec["note"]), (False, open_pr.NO_REMOTE))
        rec = open_pr.open_pr(host, "Book (#42)", "new body\n\nCloses #42", "main", run=run)
        self.assertEqual((rec["action"], rec["updated"], rec["number"]), ("updated", "body", 42))
        self.assertEqual(host.tracker.view_pr(42)["body"], "new body\n\nCloses #42")
        self.assertFalse(any("push" in c or c[0] != "git" for c in calls))


if __name__ == "__main__":
    unittest.main()
