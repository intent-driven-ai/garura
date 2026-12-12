#!/usr/bin/env python3
"""Tests for resolve_issue.py. The tracker is always a fake: no test reaches gh or glab.

    python3 test_resolve_issue.py

Each test names the scenario of reference/ice.md it checks (S1, S2, S10).
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resolve_issue as ri  # noqa: E402


class FakeTracker:
    """A tracker in memory that records every call."""

    def __init__(self, issues=(), can_edit_body=True):
        self.issues = {i["number"]: dict(i, body=i.get("body", "")) for i in issues}
        self.calls = []
        self.can_edit_body = can_edit_body

    def view_issue(self, number):
        self.calls.append(("view-issue", number))
        return self.issues.get(int(number))

    def list_issues(self, query):
        self.calls.append(("list-issues", query))
        return [i for i in self.issues.values() if i["state"] == "open"]

    def create_issue(self, title, body):
        self.calls.append(("create-issue", title))
        number = max(self.issues or [0]) + 1
        self.issues[number] = {"number": number, "title": title, "state": "open", "body": body, "url": None}
        return self.issues[number]

    def edit_issue_body(self, number, body):
        if not self.can_edit_body:
            raise ri.Unsupported("edit-issue-body")
        self.calls.append(("edit-issue-body", number))
        self.issues[number]["body"] = body

    def comment_issue(self, number, body):
        self.calls.append(("comment-issue", number, body))

    def created(self):
        return [c for c in self.calls if c[0] == "create-issue"]


OPEN = [
    {"number": 12, "title": "Patients book their own visits", "state": "open"},
    {"number": 13, "title": "Clinic manager sees the day's bookings", "state": "open"},
    {"number": 9, "title": "Patients cancel visits", "state": "closed"},
]


class TestResolve(unittest.TestCase):
    def test_S1_a_typed_issue_is_read_and_nothing_is_created(self):
        t = FakeTracker(OPEN)
        result = ri.resolve(t, issue=12, title="anything")
        self.assertEqual((result["action"], result["issue"]["number"]), ("read", 12))
        self.assertEqual(result["branch"], "feature/12-patients-book-their-own-visits")
        self.assertEqual(t.created(), [])

    def test_S1_the_branch_number_is_used_when_none_is_typed(self):
        t = FakeTracker(OPEN)
        result = ri.resolve(t, branch="feature/13-day-view", title="other words")
        self.assertEqual(result["issue"]["number"], 13)
        self.assertTrue(result["on_branch"])
        self.assertEqual(result["branch"], "feature/13-day-view")

    def test_S1_a_closed_or_missing_issue_stops(self):
        t = FakeTracker(OPEN)
        self.assertEqual(ri.resolve(t, issue=9)["action"], "closed")
        self.assertEqual(ri.resolve(t, issue=99)["action"], "missing")
        self.assertEqual(t.created(), [])

    def test_S1_an_open_issue_whose_title_matches_is_used(self):
        t = FakeTracker(OPEN)
        result = ri.resolve(t, title="Patients book their visits", summary="x")
        self.assertEqual((result["action"], result["issue"]["number"]), ("found", 12))
        self.assertEqual(t.created(), [])

    def test_S1_a_closed_issue_never_matches(self):
        t = FakeTracker(OPEN)
        result = ri.resolve(t, title="Patients cancel visits", summary="Patients cancel a booked visit.")
        self.assertEqual(result["action"], "created")

    def test_S1_no_match_creates_exactly_one_issue_with_a_short_body(self):
        t = FakeTracker(OPEN)
        summary = "A patient can cancel a visit up to a day before it,\n and the slot opens for others."
        result = ri.resolve(t, title="Patients cancel visits online", summary=summary)
        self.assertEqual(result["action"], "created")
        self.assertEqual(len(t.created()), 1)
        body = t.issues[result["issue"]["number"]]["body"]
        self.assertIn("tasks/plan.md", body)
        self.assertEqual(body.split("\n\n")[0], " ".join(summary.split()))  # one paragraph
        self.assertEqual(len(body.split("\n\n")), 2)
        self.assertEqual(result["branch"], "feature/14-patients-cancel-visits-online")

    def test_S1_no_match_and_no_summary_creates_nothing(self):
        t = FakeTracker(OPEN)
        result = ri.resolve(t, title="Patients cancel visits online")
        self.assertFalse(result["ok"])
        self.assertEqual(t.created(), [])

    def test_S1_two_equal_matches_go_back_to_the_person(self):
        t = FakeTracker(OPEN + [{"number": 20, "title": "Patients book their own visits", "state": "open"}])
        result = ri.resolve(t, title="Patients book their own visits", summary="x")
        self.assertEqual(result["action"], "ambiguous")
        self.assertEqual(sorted(c["number"] for c in result["candidates"]), [12, 20])
        self.assertEqual(t.created(), [])

    def test_S1_nothing_to_go_on_stops(self):
        self.assertEqual(ri.resolve(FakeTracker(OPEN))["action"], "missing")


class TestBranch(unittest.TestCase):
    def test_S2_the_branch_name_is_feature_n_slug(self):
        self.assertEqual(ri.branch_for(42, "Patients: book & cancel!"), "feature/42-patients-book-cancel")
        long = ri.branch_for(7, "A very long title that goes on and on about many many things")
        self.assertTrue(long.startswith("feature/7-"))
        self.assertLessEqual(len(long.split("-", 1)[1]), 40)
        self.assertFalse(long.endswith("-"))

    def test_S2_the_number_in_a_branch(self):
        self.assertEqual(ri.number_in_branch("feature/42-x"), 42)
        self.assertIsNone(ri.number_in_branch("main"))
        self.assertIsNone(ri.number_in_branch(None))


class TestMarkPlan(unittest.TestCase):
    CONFIG = {"platform": "github", "repo": "https://github.com/acme/clinic.git"}

    def test_S10_the_issue_body_gets_one_link_to_the_plan(self):
        t = FakeTracker([{"number": 12, "title": "t", "state": "open", "body": "What the work delivers."}])
        link = ri.plan_link(self.CONFIG, "feature/12-t")
        self.assertEqual(link, "[tasks/plan.md](https://github.com/acme/clinic/blob/feature/12-t/tasks/plan.md)"
                               " on the branch `feature/12-t`")
        self.assertEqual(ri.mark_plan(t, 12, link)["action"], "body")
        self.assertEqual(ri.mark_plan(t, 12, link)["action"], "unchanged")
        body = t.issues[12]["body"]
        self.assertTrue(body.startswith("What the work delivers."))
        self.assertEqual(body.count(ri.MARK), 1)
        ri.mark_plan(t, 12, ri.plan_link(self.CONFIG, "feature/12-renamed"))
        self.assertEqual(t.issues[12]["body"].count(ri.MARK), 1)
        self.assertIn("feature/12-renamed", t.issues[12]["body"])

    def test_S10_a_tracker_that_cannot_edit_a_body_gets_a_comment(self):
        t = FakeTracker([{"number": 12, "title": "t", "state": "open"}], can_edit_body=False)
        link = ri.plan_link({"platform": "gitlab", "repo": "https://gitlab.com/acme/clinic"}, "feature/12-t")
        self.assertIn("/-/blob/feature/12-t/tasks/plan.md", link)
        self.assertEqual(ri.mark_plan(t, 12, link)["action"], "comment")


class TestAdapterClient(unittest.TestCase):
    """The real client builds the platform adapter's commands; a fake runner stands in for gh."""

    def runner(self, replies):
        seen = []

        def run(argv):
            seen.append(argv)
            return replies.pop(0)
        return run, seen

    def test_S1_github_commands(self):
        run, seen = self.runner([
            (0, json.dumps({"number": 5, "title": "T", "state": "OPEN", "body": "b", "url": "u"}), ""),
            (0, json.dumps([{"number": 5, "title": "T", "state": "OPEN"}]), ""),
            (0, "https://github.com/acme/clinic/issues/6\n", ""),
            (0, "", ""),
        ])
        c = ri.AdapterClient({"platform": "github", "owner": "acme", "name": "clinic"}, run=run)
        self.assertEqual(c.view_issue(5)["state"], "open")
        self.assertEqual(c.list_issues("T")[0]["number"], 5)
        self.assertEqual(c.create_issue("New", "body")["number"], 6)
        c.edit_issue_body(6, "new body")
        self.assertEqual(seen[0][:4], ["gh", "issue", "view", "5"])
        self.assertEqual(seen[1][:3], ["gh", "issue", "list"])
        self.assertEqual(seen[2][:3], ["gh", "issue", "create"])
        self.assertEqual(seen[3][:5], ["gh", "api", "-X", "PATCH", "repos/acme/clinic/issues/6"])

    def test_S1_gitlab_commands(self):
        run, seen = self.runner([
            (0, json.dumps({"iid": 5, "title": "T", "state": "opened", "description": "d"}), ""),
            (0, "https://gitlab.com/acme/clinic/-/issues/6\n", ""),
        ])
        c = ri.AdapterClient({"platform": "gitlab"}, run=run)
        issue = c.view_issue(5)
        self.assertEqual((issue["number"], issue["state"], issue["body"]), (5, "open", "d"))
        self.assertEqual(c.create_issue("New", "body")["number"], 6)
        self.assertEqual(seen[1][:3], ["glab", "issue", "create"])
        with self.assertRaises(ri.Unsupported):
            c.edit_issue_body(6, "x")

    def test_a_missing_issue_reads_as_none(self):
        run, _ = self.runner([(1, "", "not found")])
        self.assertIsNone(ri.AdapterClient({"platform": "github"}, run=run).view_issue(5))

    def test_read_config(self):
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as fh:
            fh.write("platform: github\n\ngithub:\n  repo: https://github.com/acme/clinic.git\n"
                     "  owner: acme   # the owner\n  name: clinic\n\ntrackers:\n  work:\n    platform: github\n")
        self.addCleanup(os.remove, fh.name)
        config = ri.read_config(fh.name)
        self.assertEqual((config["platform"], config["owner"], config["name"]), ("github", "acme", "clinic"))
        self.assertEqual(config["repo"], "https://github.com/acme/clinic.git")

    def test_S1_the_cli_uses_the_injected_tracker(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ri.main(["x", "resolve", "--issue", "12", "--config", "/nonexistent"], client=FakeTracker(OPEN))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["issue"]["number"], 12)


if __name__ == "__main__":
    unittest.main()
