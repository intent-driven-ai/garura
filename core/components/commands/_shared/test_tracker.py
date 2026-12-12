#!/usr/bin/env python3
"""Tests for tracker.py. A fake runner stands in for gh and glab: no test reaches a host.

    python3 test_tracker.py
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
import tracker  # noqa: E402

GITHUB = {"platform": "github", "owner": "acme", "name": "clinic"}
GITLAB = {"platform": "gitlab", "owner": "acme/web", "name": "clinic"}


def runner(replies):
    """A runner that answers in order and records every argv."""
    seen = []

    def run(argv):
        seen.append(argv)
        return replies.pop(0) if replies else (0, "", "")
    return run, seen


def ok(payload=""):
    return 0, payload if isinstance(payload, str) else json.dumps(payload), ""


class Config(unittest.TestCase):
    def write(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as fh:
            fh.write(text)
        self.addCleanup(os.remove, fh.name)
        return fh.name

    def test_read_config(self):
        path = self.write("platform: github\n\ngithub:\n  repo: https://github.com/acme/clinic.git\n"
                          "  owner: acme   # the owner\n  name: clinic\n\ntrackers:\n  work:\n    platform: github\n"
                          "    owner: acme\n    name: tickets\n\nhuman:\n  merge-work: off   # no stop\n"
                          "merge-work:\n  style: rebase\n")
        c = tracker.read_config(path)
        self.assertEqual((c["platform"], c["owner"], c["name"]), ("github", "acme", "clinic"))
        self.assertEqual(c["repo"], "https://github.com/acme/clinic.git")
        self.assertEqual(c["work"], {"platform": "github", "owner": "acme", "name": "tickets", "host": None})
        self.assertEqual(c["merge_style"], "rebase")
        self.assertEqual(tracker.human_stop(c, "merge-work"), "off")
        self.assertEqual(tracker.human_stop(c, "shape-work"), "on")

    def test_a_missing_config_means_github_squash_and_every_stop_on(self):
        c = tracker.read_config("/nonexistent/config.yaml")
        self.assertEqual((c["platform"], c["merge_style"]), ("github", "squash"))
        self.assertEqual(tracker.human_stop(c, "merge-work"), "on")

    def test_an_unknown_merge_style_falls_back_to_squash(self):
        self.assertEqual(tracker.read_config(self.write("merge-work:\n  style: octopus\n"))["merge_style"], "squash")

    def test_gitlab_builds_its_address(self):
        c = tracker.read_config(self.write("platform: gitlab\ngitlab:\n  host: git.example.com\n"
                                           "  owner: acme/web\n  name: clinic\n"))
        self.assertEqual(c["repo"], "https://git.example.com/acme/web/clinic")
        self.assertEqual(c["work"]["platform"], "gitlab")


class Issues(unittest.TestCase):
    def test_github_issue_commands(self):
        run, seen = runner([ok({"number": 5, "title": "T", "state": "OPEN", "body": "b", "url": "u",
                                "labels": [{"name": "bug"}]}),
                            ok([{"number": 5, "title": "T", "state": "OPEN"}]),
                            ok("https://github.com/acme/clinic/issues/6\n"), ok()])
        t = tracker.Tracker(GITHUB, run=run)
        issue = t.view_issue(5)
        self.assertEqual((issue["state"], issue["labels"]), ("open", ["bug"]))
        self.assertEqual(t.find_issues("T")[0]["number"], 5)
        self.assertEqual(t.create_issue("New", "body")["number"], 6)
        t.edit_issue_body(6, "new body")
        self.assertEqual(seen[0][:4], ["gh", "issue", "view", "5"])
        self.assertEqual(seen[1][:3], ["gh", "issue", "list"])
        self.assertEqual(seen[2][:3], ["gh", "issue", "create"])
        self.assertIn("@me", seen[2])
        self.assertEqual(seen[3][:5], ["gh", "api", "-X", "PATCH", "repos/acme/clinic/issues/6"])

    def test_github_sets_the_type_when_the_repository_has_types(self):
        run, seen = runner([ok("https://github.com/acme/clinic/issues/7\n"), ok()])
        issue = tracker.Tracker(GITHUB, run=run).create_issue("Total is wrong", "b", kind="Bug", labels=["bug"])
        self.assertEqual(issue["type"], "Bug")
        self.assertEqual(seen[1][-1], "type=Bug")
        self.assertEqual(seen[0][seen[0].index("--label") + 1], "bug")

    def test_github_without_types_uses_a_label_for_the_kind(self):
        run, seen = runner([ok("https://github.com/acme/clinic/issues/7\n"), (1, "", "type not found"), ok()])
        issue = tracker.Tracker(GITHUB, run=run).create_issue("Add export", "b", kind="Task")
        self.assertIsNone(issue["type"])
        self.assertIn("task", issue["labels"])
        self.assertEqual(seen[2][:5], ["gh", "issue", "edit", "7", "--add-label"])

    def test_gitlab_issue_commands(self):
        run, seen = runner([ok({"iid": 5, "title": "T", "state": "opened", "description": "d"}),
                            ok("https://gitlab.com/acme/web/clinic/-/issues/6\n"), ok(), ok(), ok()])
        t = tracker.Tracker(GITLAB, run=run)
        issue = t.view_issue(5)
        self.assertEqual((issue["number"], issue["state"], issue["body"]), (5, "open", "d"))
        made = t.create_issue("New", "body", kind="Bug")
        self.assertEqual((made["number"], made["labels"]), (6, ["bug"]))
        self.assertEqual(seen[1][:3], ["glab", "issue", "create"])
        self.assertEqual(seen[1][seen[1].index("--label") + 1], "bug")
        t.edit_issue_body(6, "x")
        self.assertEqual(seen[2][:5], ["glab", "issue", "update", "6", "--description"])
        t.close_issue(6, comment="Landed.")
        self.assertEqual(seen[3][:3], ["glab", "issue", "note"])
        self.assertEqual(seen[4], ["glab", "issue", "close", "6"])

    def test_github_close_with_reason_and_comment(self):
        run, seen = runner([ok(), ok()])
        t = tracker.Tracker(GITHUB, run=run)
        t.close_issue(9, comment="Landed in abc.")
        t.close_issue(9, reason="not_planned")
        self.assertEqual(seen[0], ["gh", "issue", "close", "9", "--reason", "completed", "--comment", "Landed in abc."])
        self.assertEqual(seen[1][5], "not planned")

    def test_a_missing_issue_reads_as_none(self):
        run, _ = runner([(1, "", "not found")])
        self.assertIsNone(tracker.Tracker(GITHUB, run=run).view_issue(5))

    def test_a_refusal_is_a_host_error(self):
        run, _ = runner([(1, "", "HTTP 403")])
        with self.assertRaises(tracker.HostError):
            tracker.Tracker(GITHUB, run=run).comment_issue(5, "x")

    def test_github_view_issue_with_its_comments(self):
        raw = {"number": 5, "title": "T", "state": "OPEN", "comments": [
            {"author": {"login": "qa"}, "body": "## QA verdict for #5: pass", "createdAt": "t1"}]}
        run, seen = runner([ok(raw), ok(raw)])
        t = tracker.Tracker(GITHUB, run=run)
        issue = t.view_issue(5, comments=True)
        self.assertEqual(issue["comments"], [{"author": "qa", "body": "## QA verdict for #5: pass", "at": "t1"}])
        self.assertIn("comments", seen[0][seen[0].index("--json") + 1])
        self.assertNotIn("comments", t.view_issue(5))
        self.assertNotIn("comments", seen[1][seen[1].index("--json") + 1])

    def test_gitlab_view_issue_with_its_comments(self):
        notes = [{"author": {"username": "qa"}, "body": "UAT signed off", "created_at": "t", "system": False},
                 {"author": {"username": "x"}, "body": "changed the label", "system": True}]
        run, seen = runner([ok({"iid": 5, "title": "T", "state": "opened"}), ok(notes)])
        issue = tracker.Tracker(GITLAB, run=run).view_issue(5, comments=True)
        self.assertEqual([c["body"] for c in issue["comments"]], ["UAT signed off"])
        self.assertIn("projects/acme%2Fweb%2Fclinic/issues/5/notes", seen[1][2])

    def test_list_open_issues_with_a_label(self):
        run, seen = runner([ok([{"number": 9, "title": "A", "state": "OPEN", "labels": [{"name": "bug"}]},
                                {"number": 8, "title": "B", "state": "OPEN", "labels": []}]), ok([])])
        t = tracker.Tracker(GITHUB, run=run)
        self.assertEqual([i["number"] for i in t.list_issues()], [9, 8])
        self.assertEqual(seen[0][:5], ["gh", "issue", "list", "--state", "open"])
        self.assertNotIn("--label", seen[0])
        t.list_issues(label="bug")
        self.assertEqual(seen[1][seen[1].index("--label") + 1], "bug")
        run, seen = runner([ok([{"iid": 3, "title": "C", "state": "opened", "labels": ["bug"]}])])
        found = tracker.Tracker(GITLAB, run=run).list_issues(label="bug")
        self.assertEqual((found[0]["number"], found[0]["state"], found[0]["labels"]), (3, "open", ["bug"]))
        self.assertEqual(seen[0][:3], ["glab", "issue", "list"])

    def test_list_issues_that_cannot_be_reached_is_a_host_error(self):
        run, _ = runner([(1, "", "could not connect")])
        with self.assertRaises(tracker.HostError):
            tracker.Tracker(GITHUB, run=run).list_issues()

    def test_issues_on_another_repository_name_it(self):
        config = dict(GITHUB, work={"platform": "github", "owner": "acme", "name": "tickets"})
        run, seen = runner([ok(), ok()])
        t = tracker.Tracker(config, run=run)
        t.comment_issue(3, "x")
        t.comment_pr(4, "y")
        self.assertEqual(seen[0][-2:], ["-R", "acme/tickets"])
        self.assertEqual(seen[1][-2:], ["-R", "acme/clinic"])


class PullRequests(unittest.TestCase):
    GH_PR = {"number": 7, "title": "Book visits", "body": "Closes #12", "url": "u", "state": "OPEN",
             "isDraft": False, "mergeable": "MERGEABLE", "reviewDecision": "APPROVED",
             "headRefName": "feature/12-book", "headRefOid": "abc123", "baseRefName": "main",
             "mergeCommit": None, "comments": [{"author": {"login": "bot"}, "body": "Verdict: approve",
                                                "createdAt": "2026-12-12T10:00:00Z"}]}

    def test_github_pull_request_is_normalised(self):
        run, seen = runner([ok(self.GH_PR)])
        pr = tracker.Tracker(GITHUB, run=run).view_pr("feature/12-book")
        self.assertEqual((pr["state"], pr["mergeable"], pr["review"], pr["head_sha"], pr["merge_id"]),
                         ("open", "yes", "approved", "abc123", None))
        self.assertEqual(pr["comments"][0]["body"], "Verdict: approve")
        self.assertEqual(seen[0][:4], ["gh", "pr", "view", "feature/12-book"])

    def test_github_merged_pull_request_carries_its_merge_id(self):
        raw = dict(self.GH_PR, state="MERGED", mergeable="UNKNOWN", mergeCommit={"oid": "fff999"})
        run, _ = runner([ok(raw)])
        pr = tracker.Tracker(GITHUB, run=run).view_pr(7)
        self.assertEqual((pr["state"], pr["merge_id"], pr["mergeable"]), ("merged", "fff999", "unknown"))

    def test_no_pull_request_reads_as_none(self):
        run, _ = runner([(1, "", "no pull requests found")])
        self.assertIsNone(tracker.Tracker(GITHUB, run=run).view_pr("feature/1-x"))

    def test_gitlab_merge_request_is_normalised(self):
        raw = {"iid": 7, "title": "T", "description": "Closes #12", "web_url": "u", "state": "merged",
               "source_branch": "feature/12-x", "target_branch": "main", "sha": "abc",
               "has_conflicts": False, "detailed_merge_status": "mergeable", "squash_commit_sha": "sq1",
               "head_pipeline": {"status": "success"}}
        notes = [{"author": {"username": "bot"}, "body": "Verdict: approve", "created_at": "t", "system": False},
                 {"author": {"username": "x"}, "body": "added 1 commit", "system": True}]
        run, seen = runner([ok(raw), ok(notes), ok({"approved_by": [{"user": {"username": "lead"}}]})])
        pr = tracker.Tracker(GITLAB, run=run).view_pr(7)
        self.assertEqual((pr["state"], pr["merge_id"], pr["review"], pr["mergeable"]),
                         ("merged", "sq1", "approved", "yes"))
        self.assertEqual(len(pr["comments"]), 1)
        self.assertIn("projects/acme%2Fweb%2Fclinic/merge_requests/7/notes", seen[1][2])

    def test_github_find_prs_of_an_issue_includes_merged_ones(self):
        merged = dict(self.GH_PR, number=7, state="MERGED", mergeCommit={"oid": "fff"})
        reopened = dict(self.GH_PR, number=9, body="Second try, closes #12", headRefName="fix/12-again")
        other = dict(self.GH_PR, number=8, body="Closes #120", headRefName="feature/120-x")
        run, seen = runner([ok([merged, other, reopened])])
        found = tracker.Tracker(GITHUB, run=run).find_prs(issue=12)
        self.assertEqual([(p["number"], p["state"]) for p in found], [(9, "open"), (7, "merged")])
        self.assertEqual(found[1]["merge_id"], "fff")
        self.assertEqual(found[0]["comments"], [])
        self.assertEqual(seen[0][:5], ["gh", "pr", "list", "--state", "all"])
        self.assertEqual(seen[0][seen[0].index("--search") + 1], "12")

    def test_github_find_prs_of_a_branch(self):
        run, seen = runner([ok([dict(self.GH_PR, state="MERGED")])])
        found = tracker.Tracker(GITHUB, run=run).find_prs(branch="feature/12-book")
        self.assertEqual(found[0]["state"], "merged")
        self.assertEqual(seen[0][seen[0].index("--head") + 1], "feature/12-book")

    def test_gitlab_find_prs(self):
        raw = {"iid": 4, "title": "Book (#12)", "description": "", "state": "merged", "source_branch": "x",
               "target_branch": "main", "merge_commit_sha": "m1"}
        run, seen = runner([ok([raw]), ok([raw])])
        t = tracker.Tracker(GITLAB, run=run)
        self.assertEqual([p["number"] for p in t.find_prs(issue=12)], [4])
        self.assertIn("merge_requests?state=all", seen[0][2])
        self.assertIn("search=12", seen[0][2])
        t.find_prs(branch="feature/12-x")
        self.assertIn("source_branch=feature%2F12-x", seen[1][2])

    def test_find_prs_needs_an_issue_or_a_branch(self):
        with self.assertRaises(ValueError):
            tracker.Tracker(GITHUB, run=runner([])[0]).find_prs()

    def test_open_update_and_comment(self):
        run, seen = runner([ok("https://github.com/acme/clinic/pull/8\n"), ok(), ok()])
        t = tracker.Tracker(GITHUB, run=run)
        self.assertEqual(t.open_pr("feature/12-x", "main", "T", "Closes #12")["number"], 8)
        t.update_pr(8, body="new")
        t.comment_pr(8, "Verdict: approve")
        self.assertEqual(seen[0], ["gh", "pr", "create", "--title", "T", "--body", "Closes #12", "--base", "main",
                                   "--head", "feature/12-x"])
        self.assertEqual(seen[1], ["gh", "api", "-X", "PATCH", "repos/acme/clinic/issues/8", "-f", "body=new"])
        self.assertEqual(seen[2][:4], ["gh", "pr", "comment", "8"])

    def test_gitlab_open_and_merge(self):
        run, seen = runner([ok("https://gitlab.com/acme/web/clinic/-/merge_requests/3\n"), ok()])
        t = tracker.Tracker(GITLAB, run=run)
        self.assertEqual(t.open_pr("feature/1-x", "main", "T", "b")["number"], 3)
        self.assertEqual(seen[0][-3:], ["--source-branch", "feature/1-x", "--yes"])
        t.merge_pr(3, "squash", sha="abc")
        self.assertEqual(seen[1], ["glab", "mr", "merge", "3", "--yes", "--squash", "--sha", "abc"])

    def test_merge_uses_the_style_and_the_checked_head_and_never_deletes_the_branch(self):
        for style in tracker.STYLES:
            run, seen = runner([ok()])
            tracker.Tracker(GITHUB, run=run).merge_pr(7, style, sha="abc123")
            self.assertEqual(seen[0], ["gh", "pr", "merge", "7", "--" + style, "--match-head-commit", "abc123"])
            self.assertNotIn("--delete-branch", seen[0])
        with self.assertRaises(ValueError):
            tracker.Tracker(GITHUB, run=runner([])[0]).merge_pr(7, "octopus")

    def test_github_checks(self):
        cases = [([{"name": "a", "bucket": "pass"}, {"name": "b", "bucket": "skipping"}], "pass"),
                 ([{"name": "a", "bucket": "pass"}, {"name": "b", "bucket": "fail"}], "fail"),
                 ([{"name": "a", "bucket": "pending"}], "pending")]
        for rows, want in cases:
            run, _ = runner([(8 if want == "pending" else (1 if want == "fail" else 0), json.dumps(rows), "")])
            self.assertEqual(tracker.Tracker(GITHUB, run=run).pr_checks(7)["state"], want, rows)
        run, _ = runner([(1, "", "no checks reported on the 'x' branch")])
        self.assertEqual(tracker.Tracker(GITHUB, run=run).pr_checks(7)["state"], "none")
        run, _ = runner([(1, "", "HTTP 502")])
        with self.assertRaises(tracker.HostError):
            tracker.Tracker(GITHUB, run=run).pr_checks(7)

    def test_gitlab_checks_read_the_pipeline(self):
        for status, want in (("success", "pass"), ("failed", "fail"), ("running", "pending"), (None, "none")):
            run, _ = runner([ok({"iid": 7, "head_pipeline": {"status": status} if status else None})])
            self.assertEqual(tracker.Tracker(GITLAB, run=run).pr_checks(7)["state"], want)


class CommandLine(unittest.TestCase):
    def call(self, argv, replies):
        run, seen = runner(replies)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tracker.main(["--config", "/nonexistent"] + argv, run=run)
        return code, json.loads(out.getvalue()), seen

    def test_view_issue_and_a_missing_one(self):
        code, out, _ = self.call(["view-issue", "--number", "5"], [ok({"number": 5, "title": "T", "state": "OPEN"})])
        self.assertEqual((code, out["issue"]["number"]), (0, 5))
        code, out, _ = self.call(["view-issue", "--number", "6"], [(1, "", "not found")])
        self.assertEqual((code, out["ok"]), (1, False))

    def test_the_new_verbs_on_the_command_line(self):
        code, out, seen = self.call(["list-issues", "--label", "bug"], [ok([{"number": 2, "title": "T", "state": "OPEN"}])])
        self.assertEqual((code, out["issues"][0]["number"]), (0, 2))
        code, out, seen = self.call(["view-issue", "--number", "2", "--comments"],
                                    [ok({"number": 2, "title": "T", "state": "OPEN", "comments": []})])
        self.assertEqual(out["issue"]["comments"], [])
        code, out, seen = self.call(["find-prs", "--branch", "feature/2-x"], [ok([])])
        self.assertEqual((code, out["prs"]), (0, []))

    def test_merge_takes_the_configured_style_by_default(self):
        code, _, seen = self.call(["merge-pr", "--number", "7", "--sha", "abc"], [ok()])
        self.assertEqual(code, 0)
        self.assertEqual(seen[0][:5], ["gh", "pr", "merge", "7", "--squash"])

    def test_a_host_refusal_exits_1_with_the_reason(self):
        code, out, _ = self.call(["comment-pr", "--number", "7", "--body", "x"], [(1, "", "HTTP 404")])
        self.assertEqual(code, 1)
        self.assertIn("HTTP 404", out["error"])


if __name__ == "__main__":
    unittest.main()
