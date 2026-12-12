#!/usr/bin/env python3
"""Tests for open_pr.py: push, then open one pull request or update the open one, on GitHub and
GitLab, through the platform adapter's verbs. git and the host are a fake runner.
Run: python3 test_open_pr.py"""
import json
import os
import sys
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
        self.assertEqual(run.calls[0], ["git", "push", "-u", "origin", "HEAD"])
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
        self.assertEqual(len(run.calls), 1)

    def test_base_that_differs_is_off_target(self):
        other = json.dumps({"number": 12, "state": "OPEN", "baseRefName": "develop"})
        run = Fake([(["gh", "pr", "view"], (0, other, ""))])
        self.assertFalse(open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)["on_target"])

    def test_unreadable_host_record_is_unknown_not_true(self):
        run = Fake([(["gh", "pr", "view"], (1, "", "")), (["gh", "pr", "create"], (0, "https://h/pull/3", ""))])
        rec = open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertIsNone(rec["on_target"])

    def test_never_merges(self):
        run = Fake([(["gh", "pr", "view"], (0, GH_OPEN, ""))])
        open_pr.open_pr(self.host("github", run), "T", "b", "main", run=run)
        self.assertFalse(any("merge" in c for c in run.calls))

    def test_unknown_platform_is_refused(self):
        with self.assertRaises(ValueError):
            open_pr.Host({"platform": "bitbucket"}, Fake([]))


if __name__ == "__main__":
    unittest.main()
