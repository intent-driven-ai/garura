#!/usr/bin/env python3
"""Tests for tracker.py. A fake runner stands in for gh and glab, and the local platform
runs on real git in a temporary repository: no test reaches a host.

    python3 test_tracker.py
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
        path = self.write("tracker:\n  platform: github\n\ngithub:\n  repo: https://github.com/acme/clinic.git\n"
                          "  owner: acme   # the owner\n  name: clinic\n\nhuman:\n  merge-work: off   # no stop\n"
                          "merge-work:\n  style: rebase\n")
        c = tracker.read_config(path)
        self.assertEqual((c["platform"], c["owner"], c["name"]), ("github", "acme", "clinic"))
        self.assertEqual(c["repo"], "https://github.com/acme/clinic.git")
        self.assertEqual(c["work"], {"platform": "github", "owner": "acme", "name": "clinic", "host": None})
        self.assertEqual(c["merge_style"], "rebase")
        self.assertEqual(tracker.human_stop(c, "merge-work"), "off")
        self.assertEqual(tracker.human_stop(c, "shape-work"), "on")

    def test_a_missing_config_means_local_squash_and_every_stop_on(self):
        c = tracker.read_config("/nonexistent/config.yaml")
        self.assertEqual((c["platform"], c["merge_style"]), ("local", "squash"))
        self.assertEqual(tracker.human_stop(c, "merge-work"), "on")

    def test_an_unknown_merge_style_falls_back_to_squash(self):
        self.assertEqual(tracker.read_config(self.write("merge-work:\n  style: octopus\n"))["merge_style"], "squash")

    def test_gitlab_builds_its_address(self):
        c = tracker.read_config(self.write("tracker:\n  platform: gitlab\ngitlab:\n  host: git.example.com\n"
                                           "  owner: acme/web\n  name: clinic\n"))
        self.assertEqual(c["repo"], "https://git.example.com/acme/web/clinic")
        self.assertEqual(c["work"]["platform"], "gitlab")


class TrackerSetting(unittest.TestCase):
    """One setting, tracker.platform, says where issues and pull requests live; nothing guesses it."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "-b", "main", self.root], check=True)
        subprocess.run(["git", "-C", self.root, "remote", "add", "origin", "https://github.com/acme/clinic.git"], check=True)

    def config(self, text):
        path = os.path.join(self.root, ".garura", "core", "config.yaml")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return tracker.read_config(path)

    def test_nothing_set_is_local_even_with_a_git_remote(self):
        self.assertEqual(self.config("depth: standard\n")["platform"], "local")
        self.assertEqual(self.config("tracker:\n  platform: \"\"\n")["platform"], "local")

    def test_each_value_is_read_as_written(self):
        for value in ("local", "github", "gitlab", "jira", "ado", "linear"):
            c = self.config("tracker:\n  platform: %s   # where issues live\n" % value)
            self.assertEqual((c["platform"], c["work"]["platform"]), (value, value))

    def test_an_unknown_value_names_the_ones_allowed(self):
        with self.assertRaises(ValueError) as said:
            self.config("tracker:\n  platform: trello\n")
        self.assertIn("local, github, gitlab, jira, ado or linear", str(said.exception))

    def test_the_hosts_details_stay_under_its_block(self):
        c = self.config("tracker:\n  platform: gitlab\n\ngitlab:\n  host: git.example.com\n  owner: team/web\n  name: app\n")
        self.assertEqual((c["owner"], c["name"], c["host"]), ("team/web", "app", "git.example.com"))

    def test_an_older_config_keeps_working(self):
        self.assertEqual(self.config("platform: github\n")["platform"], "github")
        self.assertEqual(self.config("platform: github\ntrackers:\n  work:\n    platform: local\n")["platform"], "local")
        self.assertEqual(self.config("trackers:\n  work:\n    platform: gitlab\n")["platform"], "gitlab")
        self.assertEqual(self.config("tracker:\n  platform: gitlab\nplatform: github\n")["platform"], "gitlab")

    def test_nothing_reads_the_git_remote_to_choose(self):
        self.assertFalse(hasattr(tracker, "has_remote") and "has_remote" in tracker.read_config.__code__.co_names)

    def test_a_none_left_in_a_config_is_read_as_local_with_one_line_to_run_the_install(self):
        c = self.config("tracker:\n  platform: none\n")
        self.assertEqual((c["platform"], c["work"]["platform"]), ("local", "local"))
        self.assertIn("run the Garura install", c["notice"])
        self.assertIsNone(self.config("tracker:\n  platform: local\n")["notice"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            tracker.main(["--config", self.write_config("tracker:\n  platform: none\n"), "list-issues"])
        self.assertIn("run the Garura install", json.loads(out.getvalue())["notice"])

    def write_config(self, text):
        self.config(text)
        return os.path.join(self.root, ".garura", "core", "config.yaml")

    def test_a_tracker_not_built_yet_stops_in_one_plain_line(self):
        for value in ("ado", "linear"):  # jira keeps issues only: test_issues_elsewhere.py
            t = tracker.Tracker({"platform": value, "root": self.root}, run=lambda argv: self.fail("no call"))
            with self.assertRaises(tracker.HostError) as said:
                t.view_issue(3)
            self.assertEqual(str(said.exception), "The %s tracker is not built yet: set tracker.platform to local, github or "
                                                  "gitlab." % value)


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
            {"author": {"login": "qa"}, "body": "## QA verdict for #5: pass", "createdAt": "t1", "authorAssociation": "MEMBER"}]}
        run, seen = runner([ok(raw), ok(raw)])
        t = tracker.Tracker(GITHUB, run=run)
        issue = t.view_issue(5, comments=True)
        self.assertEqual(issue["comments"], [{"author": "qa", "body": "## QA verdict for #5: pass", "at": "t1", "member": True}])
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

    def test_who_wrote_an_issue_counts_by_the_rule_of_comments(self):
        for said, member in (("OWNER", True), ("MEMBER", True), ("COLLABORATOR", True), ("CONTRIBUTOR", False), ("NONE", False), (None, None)):
            run, seen = runner([ok({"user": {"login": "sam"}, "author_association": said})])
            self.assertEqual(tracker.Tracker(GITHUB, run=run).author_of(9), {"by": "sam", "member": member})
        self.assertEqual((seen[0][:2], seen[0][2].endswith("/issues/9")), (["gh", "api"], True))
        for level, member in ((40, True), (20, False)):
            run, _ = runner([ok({"author": {"id": 4, "username": "sam"}}), ok({"access_level": level, "state": "active"})])
            self.assertEqual(tracker.Tracker(GITLAB, run=run).author_of(9), {"by": "sam", "member": member})
        run, _ = runner([(1, "", "could not connect")])
        with self.assertRaises(tracker.HostError):
            tracker.Tracker(GITHUB, run=run).author_of(9)

    def test_latest_gives_what_is_open_and_what_was_finished_newest_first(self):
        run, seen = runner([ok([{"number": 9, "title": "Open", "state": "OPEN", "labels": [], "body": "b", "url": "u"}]),
                            ok([{"number": 5, "title": "Fixed", "closedAt": "2026-12-20T10:00:00Z", "stateReason": "COMPLETED", "body": "Serves: clinic fn-a"},
                                {"number": 6, "title": "Not wanted", "closedAt": "2026-12-21T10:00:00Z", "stateReason": "NOT_PLANNED"},
                                {"number": 8, "title": "Said twice", "closedAt": "2026-12-21T11:00:00Z", "stateReason": "DUPLICATE"}]),
                            ok([{"number": 7, "title": "fix: it (#5)", "mergedAt": "2026-12-20T09:00:00Z", "body": "Closes #4. See #3."}])])
        found = tracker.Tracker(GITHUB, run=run).latest()
        self.assertEqual([i["number"] for i in found["open"]], [9])
        self.assertEqual([(d["number"], d["kind"], d["names"]) for d in found["done"]], [(5, "issue", []), (7, "pull request", [4, 5])])
        self.assertEqual(found["done"][0]["body"], "Serves: clinic fn-a")
        self.assertEqual([a[:5] for a in seen], [["gh", "issue", "list", "--state", "open"], ["gh", "issue", "list", "--state", "closed"],
                                                ["gh", "pr", "list", "--state", "merged"]])

    def test_latest_on_gitlab_asks_for_the_newest_closed_and_merged(self):
        run, seen = runner([ok([{"iid": 9, "title": "Open", "state": "opened"}]), ok([{"iid": 5, "title": "Done", "closed_at": "2026-12-20"}]),
                            ok([{"iid": 2, "title": "Fix", "description": "Closes #5", "merged_at": "2026-12-19"}])])
        found = tracker.Tracker(GITLAB, run=run).latest()
        self.assertEqual(([i["number"] for i in found["open"]], [(d["number"], d["names"]) for d in found["done"]]), ([9], [(5, []), (2, [5])]))
        self.assertTrue(all(argv[:2] == ["glab", "api"] for argv in seen))

    def test_latest_that_cannot_be_reached_is_a_host_error(self):
        run, _ = runner([(1, "", "could not connect")])
        with self.assertRaises(tracker.HostError):
            tracker.Tracker(GITHUB, run=run).latest()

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
             "reviews": [{"author": {"login": "lead"}, "authorAssociation": "MEMBER", "state": "APPROVED",
                          "submittedAt": "2026-12-12T09:00:00Z", "commit": {"oid": "abc123"}}],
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
        run, seen = runner([ok(raw), ok(notes), ok({"approved_by": [{"user": {"username": "lead"}}]}),
                            ok({"reset_approvals_on_push": True})])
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


class WhoSaidIt(unittest.TestCase):
    """A verdict or an acceptance counts only from someone who may write to the repository, and an approval only
    for the commit it was given on. What the host cannot say is an error or a reason, never an empty answer."""

    PR = dict(PullRequests.GH_PR, headRefOid="bbb222", isCrossRepository=False)
    MR = {"iid": 7, "title": "T", "state": "opened", "source_branch": "feature/12-x", "target_branch": "main", "sha": "bbb222",
          "source_project_id": 1, "target_project_id": 1, "detailed_merge_status": "mergeable"}
    VERDICT = "<!-- review-work:verdict bbb222 -->\n## Review: approved"

    def github(self, **raw):
        return tracker.Tracker(GITHUB, run=runner([ok(dict(self.PR, **raw))])[0]).view_pr(7)

    def gitlab(self, notes=(), answers=None, **raw):
        """`answers`: {a part of the address: the reply}. Anything else is refused by the host."""
        answers = dict(answers or {}, **{k: v for k, v in (("/notes", ok(list(notes))), ("/approvals", ok({"approved_by": []}))) if k not in (answers or {})})

        def run(argv):
            if argv[:3] == ["glab", "mr", "view"]:
                return ok(dict(self.MR, **raw))
            found = [v for k, v in answers.items() if k in argv[2]]
            return (found[0](argv[2]) if callable(found[0]) else found[0]) if found else (1, "", "HTTP 403")
        return tracker.Tracker(GITLAB, run=run).view_pr(7)

    def test_github_says_who_may_write(self):
        said = [{"author": {"login": who}, "body": "x", "createdAt": "t", "authorAssociation": assoc, "viewerDidAuthor": me}
                for who, assoc, me in (("lead", "OWNER", False), ("dev", "MEMBER", False), ("helper", "COLLABORATOR", False),
                                       ("stranger", "NONE", False), ("past", "CONTRIBUTOR", False), ("garura-bot", "NONE", True))]
        self.assertEqual([c["member"] for c in self.github(comments=said)["comments"]], [True, True, True, False, False, True])

    def test_gitlab_asks_whether_the_one_who_left_a_verdict_is_a_member(self):
        note = {"author": {"username": "dev", "id": 5}, "body": self.VERDICT, "created_at": "t", "system": False}
        for reply, want in ((ok({"id": 5, "access_level": 30, "state": "active"}), True), (ok({"id": 5, "access_level": 20}), False),
                            ((1, "", "404 Not found"), False), ((1, "", "HTTP 500"), None)):
            pr = self.gitlab([note], {"/members/all/5": reply})
            self.assertIs(pr["comments"][0]["member"], want)

    def test_fn_find_lessons_B6_on_gitlab_a_members_comment_and_remark_at_a_line_both_come_back_as_a_members(self):
        def note(body, **more):
            return dict({"author": {"username": "dev", "id": 5}, "body": body, "created_at": "t", "system": False}, **more)
        remark = note("REMARKATALINE name this function.", type="DiffNote", position={"position_type": "text", "new_path": "app/book.py", "old_path": "app/book.py", "new_line": 3})
        pr = self.gitlab([note("PLAINCOMMENT parse the date first."), remark], {"/members/all/5": ok({"id": 5, "access_level": 30, "state": "active"})})
        (plain,) = [c for c in pr["comments"] if "PLAINCOMMENT" in c["body"]]
        self.assertIs(plain["member"], True)
        (at_line,) = [c for c in pr["line_comments"] if "REMARKATALINE" in c["body"]]
        self.assertEqual((at_line["member"], at_line["path"], at_line["line"]), (True, "app/book.py", 3))

    def test_a_gitlab_notes_call_that_fails_is_an_error_and_every_page_is_read(self):
        with self.assertRaises(tracker.HostError):
            self.gitlab(answers={"/notes": (1, "", "HTTP 502")})
        row = {"author": {"username": "a", "id": 1}, "body": "x", "created_at": "t", "system": False}

        def paged(path):
            return ok([row] * (100 if path.endswith("&page=1") else 100 if path.endswith("&page=2") else 3))
        self.assertEqual(len(self.gitlab(answers={"/notes": paged})["comments"]), 203)
        run, seen = runner([ok({"iid": 5, "title": "T", "state": "opened"}), ok([row] * 100), ok([row])])
        self.assertEqual(len(tracker.Tracker(GITLAB, run=run).view_issue(5, comments=True)["comments"]), 101)

    def test_a_pull_request_the_host_cannot_show_is_an_error_not_a_missing_one(self):
        for config, words in ((GITHUB, "HTTP 502"), (GITHUB, "could not resolve host: api.github.com"), (GITLAB, "dial tcp: no route to host")):
            with self.assertRaises(tracker.HostError, msg=words):
                tracker.Tracker(config, run=runner([(1, "", words)])[0]).view_pr(7)
            with self.assertRaises(tracker.HostError, msg=words):
                tracker.Tracker(config, run=runner([(1, "", words)])[0]).view_issue(7)
        for config, words in ((GITHUB, 'no pull requests found for branch "x"'), (GITLAB, 'no open merge request available for "x"'),
                              (GITHUB, "GraphQL: Could not resolve to a PullRequest with the number of 7. (repository.pullRequest)")):
            self.assertIsNone(tracker.Tracker(config, run=runner([(1, "", words)])[0]).view_pr(7))

    def test_github_counts_an_approval_only_on_the_head(self):
        def review(sha, state="APPROVED", who="lead", assoc="MEMBER", at="2026-12-13T10:00:00Z"):
            return {"author": {"login": who}, "authorAssociation": assoc, "state": state, "submittedAt": at, "commit": {"oid": sha}}
        pr = self.github(reviews=[review("aaa111")])
        self.assertEqual(pr["review"], "none")
        self.assertIn("lead approved commit aaa111", pr["review_note"])
        self.assertEqual(self.github(reviews=[review("aaa111"), review("bbb222", at="2026-12-13T11:00:00Z")])["review"], "approved")
        self.assertEqual(self.github(reviews=[review("bbb222"), review("bbb222", "DISMISSED", at="2026-12-13T11:00:00Z")])["review"], "none")
        self.assertEqual(self.github(reviews=[review("bbb222", assoc="NONE")])["review"], "none")
        self.assertEqual(self.github(reviewDecision="CHANGES_REQUESTED", reviews=[review("bbb222")])["review"], "changes_requested")

    def test_gitlab_counts_an_approval_only_when_it_is_for_the_last_push(self):
        by = lambda **more: ok({"approved_by": [dict({"user": {"username": "lead"}}, **more)]})  # noqa: E731
        version = ok([{"head_commit_sha": "bbb222", "created_at": "2026-12-13T10:00:00.000Z"},
                      {"head_commit_sha": "aaa111", "created_at": "2026-12-12T10:00:00.000Z"}])
        project = "clinic/approvals"

        def ask(approved, resets=False, versions=version, notes=()):
            return self.gitlab(notes, {"/7/approvals": approved, project: ok({"reset_approvals_on_push": resets}), "/versions": versions})
        self.assertEqual(ask(by(), resets=True)["review"], "approved")
        self.assertEqual(ask(by(approved_at="2026-12-13T11:00:00.000Z"))["review"], "approved")
        late = ask(by(approved_at="2026-12-13T09:00:00.000Z"))
        self.assertEqual(late["review"], "none")
        self.assertIn("lead approved before the last push", late["review_note"])
        unknown = ask(by())
        self.assertEqual(unknown["review"], "none")
        self.assertIn("cannot tell", unknown["review_note"])
        said = {"author": {"username": "lead", "id": 1}, "body": "approved this merge request", "system": True,
                "created_at": "2026-12-13T11:00:00.000Z"}
        self.assertEqual(ask(by(), notes=[said])["review"], "approved")
        self.assertEqual(ask(by(approved_at="2026-12-13T11:00:00.000Z"), versions=(1, "", "HTTP 500"))["review"], "none")

    def test_a_pull_request_from_a_fork_says_so(self):
        self.assertFalse(self.github()["fork"])
        self.assertTrue(self.github(isCrossRepository=True)["fork"])
        self.assertFalse(self.gitlab()["fork"])
        self.assertTrue(self.gitlab(source_project_id=9)["fork"])


class Local(unittest.TestCase):
    """The local platform: issues and pull requests as files, merged with git."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")
        self.commit("README.md", "clinic\n", "start")
        self.t = tracker.Tracker({"platform": "local", "root": self.root})

    def git(self, *args, at=None):
        return subprocess.run(["git", "-C", at or self.root] + list(args), capture_output=True, text=True,
                              check=True).stdout.strip()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def commit(self, rel, text, message):
        self.write(rel, text)
        self.git("add", rel)
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def pull_request(self, body="Patients book.\n\nCloses #1"):
        """Issue 1, its branch with two commits, and its open pull request."""
        if not self.t.view_issue(1):
            self.t.create_issue("Book a visit", "b")
        self.git("checkout", "-q", "-b", "feature/1-book")
        self.commit("book.py", "v1\n", "feat: book")
        head = self.commit("book.py", "v2\n", "fix: book twice")
        return self.t.open_pr(None, "main", "Book a visit", body)["number"], head

    # -- choosing the platform
    def config(self, text=None):
        path = os.path.join(self.root, ".garura/core/config.yaml")
        if text is not None:
            self.write(".garura/core/config.yaml", text)
        return tracker.read_config(path)

    def test_latest_reads_the_issue_files(self):
        first, second = self.t.create_issue("Book a visit", "b"), self.t.create_issue("Cancel a visit", "b")
        self.t.close_issue(first["number"])
        found = self.t.latest()
        self.assertEqual([i["number"] for i in found["open"]], [second["number"]])
        self.assertEqual([(d["number"], d["kind"]) for d in found["done"]], [(first["number"], "issue")])
        self.assertRegex(found["done"][0]["at"], r"^\d{4}-\d\d-\d\dT")

    def test_local_is_chosen_by_the_config_or_when_nothing_is_set(self):
        self.assertEqual(self.config()["platform"], "local")                        # no config
        self.assertEqual(self.config()["work"]["platform"], "local")
        self.assertEqual(self.config()["root"], self.root)
        c = self.config("tracker:\n  platform: local   # files\n")
        self.assertEqual((c["platform"], c["work"]["platform"], c["repo"]), ("local", "local", None))
        self.assertEqual(self.config("tracker:\n  platform: github\n")["platform"], "github")
        self.write(".garura/core/config.yaml", "human:\n  merge-work: on\n")
        self.git("remote", "add", "origin", "https://example.com/x/y.git")
        self.assertEqual(self.config()["platform"], "local")                        # a remote changes nothing

    def test_issues_can_be_local_while_pull_requests_are_on_a_host(self):
        run, seen = runner([ok("https://github.com/acme/clinic/pull/8\n")])
        t = tracker.Tracker(dict(GITHUB, root=self.root, work={"platform": "local"}), run=run)
        self.assertEqual(t.create_issue("Book", "b")["number"], 1)
        seen.clear()
        t.open_pr("feature/1-x", "main", "T", "b")
        self.assertEqual(seen[0][:3], ["gh", "pr", "create"])

    # -- issues
    def test_an_issue_is_a_file_with_front_matter_and_a_body(self):
        body = "First line.\n\n---\n\n# A heading"
        made = self.t.create_issue('Refuse: a "past" date', body, kind="Bug", labels=["bug", ""])
        with open(os.path.join(self.root, ".garura/project/issues/1/specs/issue.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertTrue(text.startswith("---\nnumber: 1\ntitle: "), text)
        self.assertIn("\nstate: open\nlabels: [\"bug\"]\ntype: \"Bug\"\n---\n", text)
        self.assertEqual(made, self.t.view_issue(1))
        self.assertEqual((made["title"], made["body"], made["labels"], made["type"], made["state"]),
                         ('Refuse: a "past" date', body, ["bug"], "Bug", "open"))
        self.assertIsNone(self.t.view_issue(9))

    def test_a_number_is_the_next_after_the_highest_folder(self):
        os.makedirs(os.path.join(self.root, ".garura/project/issues/41/runs"))
        os.makedirs(os.path.join(self.root, ".garura/project/issues/_unfiled"))
        self.assertEqual(self.t.create_issue("A", "b")["number"], 42)

    def test_an_issue_a_person_wrote_by_hand_is_read(self):
        self.write(".garura/project/issues/3/specs/issue.md",
                   "---\nnumber: 3\ntitle: Cancel a visit: online\nstate: open\nlabels: [bug, p1]\ntype:\n---\nText.\n")
        issue = self.t.view_issue(3)
        self.assertEqual((issue["title"], issue["labels"], issue["type"], issue["body"]),
                         ("Cancel a visit: online", ["bug", "p1"], None, "Text."))
        self.write(".garura/project/issues/4/specs/issue.md", "no front matter\n")
        with self.assertRaises(tracker.HostError):
            self.t.view_issue(4)

    def test_find_list_edit_and_close(self):
        self.t.create_issue("Patients book visits", "b")
        self.t.create_issue("Export the day", "b", labels=["bug"])
        self.assertEqual([i["number"] for i in self.t.list_issues()], [2, 1])
        self.assertEqual([i["number"] for i in self.t.list_issues(label="bug")], [2])
        self.assertEqual([i["number"] for i in self.t.find_issues("book a visit")], [1])
        self.t.edit_issue_body(1, "new body")
        self.assertEqual(self.t.view_issue(1)["body"], "new body")
        self.t.close_issue(1, comment="Landed.")
        issue = self.t.view_issue(1, comments=True)
        self.assertEqual((issue["state"], issue["title"]), ("closed", "Patients book visits"))
        self.assertEqual([c["body"] for c in issue["comments"]], ["Landed."])
        self.assertEqual([i["number"] for i in self.t.list_issues()], [2])
        with self.assertRaises(tracker.HostError):
            self.t.comment_issue(99, "x")

    def test_comments_keep_their_text_order_time_and_author(self):
        self.t.create_issue("A", "b")
        tricky = "## QA verdict for #1: pass\n\n<!-- comment -->\n*2026-01-01T00:00:00Z, someone*\n\nnot a new comment"
        for body in (tricky, "second"):
            self.t.comment_issue(1, body)
        found = self.t.view_issue(1, comments=True)["comments"]
        self.assertEqual([c["body"] for c in found], [tricky, "second"])
        self.assertEqual(found[0]["author"], "Dev")
        self.assertRegex(found[0]["at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_git_never_sees_the_trackers_files(self):
        self.pull_request()
        self.t.comment_issue(1, "x")
        self.t.comment_pr(1, "y")
        self.t.create_issue("B", "b")
        self.assertEqual(self.git("status", "--porcelain", "--untracked-files=all"), "")
        with open(os.path.join(self.root, ".git/info/exclude")) as fh:
            self.assertEqual(fh.read().count("/issue.md"), 1)
        self.write(".garura/project/issues/1/evidence/build-work-20261212-1030.md", "x\n")   # a run record is committed
        self.assertIn("evidence/", self.git("status", "--porcelain", "--untracked-files=all"))

    def test_a_linked_worktree_shares_the_main_folders_tracker(self):
        self.t.create_issue("A", "b")
        tree = os.path.join(self.root, "tree")
        self.git("worktree", "add", "-q", "-b", "feature/1-a", tree)
        t = tracker.Tracker({"platform": "local", "root": tree})
        self.assertEqual(t.view_issue(1)["title"], "A")
        self.assertEqual(t.create_issue("B", "b")["number"], 2)
        self.assertEqual(self.t.view_issue(2)["title"], "B")

    # -- pull requests
    def test_open_view_update_comment_and_find(self):
        number, head = self.pull_request()
        self.assertEqual(number, 1)
        pr = self.t.view_pr()                                                        # the current branch's
        self.assertEqual((pr["number"], pr["state"], pr["head"], pr["base"], pr["head_sha"], pr["mergeable"]),
                         (1, "open", "feature/1-book", "main", head, "yes"))
        later = self.commit("book.py", "v3\n", "feat: more")
        self.assertEqual(self.t.view_pr("feature/1-book")["head_sha"], later)        # as after a push
        self.t.update_pr(1, body="new\n\nCloses #1")
        self.t.comment_pr(1, "Verdict")
        pr = self.t.view_pr("1")
        self.assertEqual((pr["title"], pr["body"], pr["comments"][0]["body"]), ("Book a visit", "new\n\nCloses #1", "Verdict"))
        self.assertEqual([(p["number"], p["comments"]) for p in self.t.find_prs(issue=1)], [(1, [])])
        self.assertEqual(self.t.find_prs(branch="feature/9-x"), [])
        self.assertIsNone(self.t.view_pr("feature/9-x"))
        for head, base in ((None, "main"), ("feature/9-x", "main"), ("main", "main"), ("main", "nowhere")):
            with self.assertRaises(tracker.HostError):                                # open already, no branch, no base
                self.t.open_pr(head, base, "T", "b")

    def test_squash_lands_one_commit_closes_the_issue_and_moves_the_base_only(self):
        number, head = self.pull_request()
        out = self.t.merge_pr(number, "squash", sha=head)
        self.assertEqual(out["merge_id"], self.git("rev-parse", "main"))
        self.assertEqual(self.git("rev-list", "--count", "main"), "2")
        self.assertEqual(self.git("log", "-1", "--format=%B", "main"), "Book a visit (#1)\n\n* feat: book\n* fix: book twice")
        self.assertEqual(self.git("show", "main:book.py"), "v2")
        self.assertEqual(self.git("branch", "--show-current"), "feature/1-book")
        self.assertEqual(self.t.view_issue(1)["state"], "closed")
        self.assertEqual(len(self.git("worktree", "list").splitlines()), 1)
        self.git("checkout", "-q", "main")
        self.git("branch", "-D", "feature/1-book")
        pr = self.t.find_prs(issue=1)[0]
        self.assertEqual((pr["state"], pr["merge_id"], pr["head_sha"]), ("merged", out["merge_id"], head))
        with self.assertRaises(tracker.HostError):
            self.t.merge_pr(number)                                                  # never twice

    def test_merge_and_rebase_land_a_merge_commit(self):
        for style, noted in (("merge", False), ("rebase", True)):
            self.setUp()
            number, head = self.pull_request()
            out = self.t.merge_pr(number, style)
            self.assertEqual((out["style"], bool(out["note"])), ("merge", noted))
            self.assertEqual(self.git("rev-parse", "main^2"), head)

    def test_a_base_checked_out_in_a_worktree_moves_with_its_files(self):
        number, _ = self.pull_request()
        tree = os.path.join(self.root, "tree")
        self.git("worktree", "add", "-q", tree, "main")
        self.t.merge_pr(number)
        self.assertEqual(self.git("status", "--porcelain", at=tree), "")
        self.assertTrue(os.path.isfile(os.path.join(tree, "book.py")))

    def test_a_conflict_or_a_moved_head_lands_nothing(self):
        number, head = self.pull_request()
        with self.assertRaises(tracker.HostError):
            self.t.merge_pr(number, sha=self.git("rev-parse", "main"))
        self.git("checkout", "-q", "main")
        before = self.commit("book.py", "other\n", "other")
        self.assertEqual(self.t.view_pr(number)["mergeable"], "no")
        for style in ("squash", "merge"):
            with self.assertRaises(tracker.HostError):
                self.t.merge_pr(number, style, sha=head)
        self.assertEqual(self.git("rev-parse", "main"), before)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual((self.t.view_pr(number)["state"], self.t.view_issue(1)["state"]), ("open", "open"))

    def test_a_second_pull_request_of_an_issue_takes_the_next_number(self):
        number, _ = self.pull_request()
        self.t.merge_pr(number)
        self.git("checkout", "-q", "-b", "fix/1-again", "main")
        self.commit("book.py", "v9\n", "fix: again")
        self.assertEqual(self.t.open_pr("fix/1-again", "main", "Again", "Closes #1")["number"], 2)
        self.assertEqual([(p["number"], p["state"]) for p in self.t.find_prs(issue=1)], [(2, "open"), (1, "merged")])
        self.assertIsNone(self.t.view_issue(2))

    def test_checks_run_the_test_command_of_the_design(self):
        number, _ = self.pull_request()
        self.assertEqual(self.t.pr_checks(number)["state"], "none")
        self.assertIn("none configured", self.t.pr_checks(number)["note"])
        self.commit(".garura/product/arch/DESIGN.md", "Test command: `echo run >> ../ran-$(basename $PWD); test -f ok`\n", "docs: design")
        ran = os.path.join(os.path.dirname(self.root), "ran-" + os.path.basename(self.root))
        self.addCleanup(lambda: os.path.exists(ran) and os.remove(ran))
        self.assertEqual(self.t.pr_checks(number)["state"], "fail")
        self.write("ok", "")
        for _ in range(2):
            self.assertEqual(self.t.pr_checks(number)["state"], "pass")
        with open(ran) as fh:
            self.assertEqual(len(fh.readlines()), 2)                                 # a pass is not run again
        self.git("checkout", "-q", "main")
        self.write(".garura/product/arch/DESIGN.md", "Test command: `true`\n")
        self.assertEqual(self.t.pr_checks(number)["state"], "fail")                  # not the head: not tested

    def test_the_command_line(self):
        self.write(".garura/core/config.yaml", "platform: local\nmerge-work:\n  style: rebase\n")
        config = os.path.join(self.root, ".garura/core/config.yaml")
        self.pull_request()

        def call(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = tracker.main(["--config", config] + list(argv))
            return code, json.loads(out.getvalue())
        self.assertEqual(call("view-pr", "--ref", "feature/1-book")[1]["pr"]["number"], 1)
        self.assertEqual(call("comment-pr", "--number", "8", "--body", "x")[0], 1)
        code, out = call("merge-pr", "--number", "1")
        self.assertEqual((code, out["ok"], out["style"], out["merge_id"]), (0, True, "merge", self.git("rev-parse", "main")))


class CommandLine(unittest.TestCase):
    def call(self, argv, replies):
        run, seen = runner(replies)
        out = io.StringIO()
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as fh:
            fh.write("tracker:\n  platform: github\n")
        self.addCleanup(os.remove, fh.name)
        with contextlib.redirect_stdout(out):
            code = tracker.main(["--config", fh.name] + argv, run=run)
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



class Me(unittest.TestCase):
    """#1132: who approves is the username of the person signed in to the host, never the git name. A fake runner stands in."""

    def test_me_is_the_username_on_github_and_gitlab_and_none_on_local(self):
        run, seen = runner([ok("dwhitfield\n")])
        self.assertEqual(tracker.Tracker(GITHUB, run=run).me(), "dwhitfield")
        self.assertEqual(seen, [["gh", "api", "user", "--jq", ".login"]])
        run, seen = runner([ok({"id": 4, "username": "dwhitfield", "name": "Dana Whitfield"})])
        self.assertEqual(tracker.Tracker(GITLAB, run=run).me(), "dwhitfield")
        self.assertEqual(seen[0][:3], ["glab", "api", "user"])
        never = lambda argv: self.fail("no call: %s" % argv)  # noqa: E731
        for platform in ("local", "jira"):
            self.assertIsNone(tracker.Tracker({"platform": platform, "root": "."}, run=never).me())
        run, _ = runner([(1, "", "gh: To get started with GitHub CLI, please run:  gh auth login")])
        self.assertIsNone(tracker.Tracker(GITHUB, run=run).me())  # not signed in
        run, _ = runner([(127, "", "gh is not installed")])
        self.assertIsNone(tracker.Tracker(GITHUB, run=run).me())

    def test_the_command_line_prints_me_or_null(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        config = os.path.join(root, ".garura", "core", "config.yaml")
        os.makedirs(os.path.dirname(config))
        with open(config, "w", encoding="utf-8") as fh:
            fh.write("tracker:\n  platform: github\ngithub:\n  owner: acme\n  name: clinic\n")
        run, _ = runner([ok("dwhitfield\n")])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tracker.main(["--config", config, "me"], run=run), 0)
        self.assertEqual(json.loads(out.getvalue()), {"ok": True, "me": "dwhitfield"})
        with open(config, "w", encoding="utf-8") as fh:
            fh.write("tracker:\n  platform: local\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            tracker.main(["--config", config, "me"], run=lambda argv: self.fail("no call"))
        self.assertEqual(json.loads(out.getvalue()), {"ok": True, "me": None})


if __name__ == "__main__":
    unittest.main()
