#!/usr/bin/env python3
"""The key rule through the scripts themselves (#1203): in a project whose tracker names its issues by a key, every script
that takes, writes or reads an issue does so with PAY-123, and nothing that only looks like a key is one. That a project
with numbers works as before is what every other test file checks.

    python3 test_issue_keys.py
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
for name in ("shape-work", "fix-work", "review-work", "merge-work", "learn-work", "view-work", "build-work", "validate-work"):
    sys.path.append(os.path.join(COMMANDS, name, "scripts"))
import changelog  # noqa: E402
import collect_lessons_input as collect  # noqa: E402
import findings  # noqa: E402
import fix_run  # noqa: E402
import gather  # noqa: E402
import handoff  # noqa: E402
import keep_note  # noqa: E402
import lessons  # noqa: E402
import merge_run  # noqa: E402
import local_tracker  # noqa: E402
import places  # noqa: E402
import pr_body  # noqa: E402
import record_uat  # noqa: E402
import resolve_issue  # noqa: E402
import review_record  # noqa: E402
import run_check  # noqa: E402
import tasks  # noqa: E402
import tracker  # noqa: E402
import verdict  # noqa: E402
import view  # noqa: E402
import where  # noqa: E402

CONFIG = "tracker:\n  platform: github\n  issues: jira\ngithub:\n  owner: acme\n  name: clinic\njira:\n  project: PAY\n"
PLAN = "# Plan: Reset link\n\nSource spec: .garura/product/product/\nIssue: PAY-123\n\n## Overview\n\nThe link.\n\n## Task 1: Expire the link\n\n**Covers:** fn-reset criterion-1\n"
TODO = "# Tasks: Reset link (PAY-123)\n\n- [ ] Task 1: Expire the link\n"


def told(root, **typed):
    """What a script of /fix-work was told, in a project whose home and code are one folder."""
    return mock.Mock(repo=root, home=root, place=where.Place(root, root), **typed)


class Client:
    """Only what these scripts ask, with the keys an issue tracker gives."""

    def __init__(self, prs=(), issues=("PAY-123",)):
        self.prs, self.issues, self.closed = list(prs), issues, []

    def view_issue(self, number, comments=False):
        if number not in self.issues:
            return None
        return {"number": number, "title": "Reset link", "state": "closed" if number in self.closed else "open", "body": "", "comments": []}

    def list_issues(self):
        return [self.view_issue(n) for n in self.issues]

    def find_prs(self, issue=None, branch=None):
        return self.prs

    def view_pr(self, ref=None):
        return next((p for p in self.prs if ref in (p["number"], p["head"])), None)

    def close_issue(self, number, comment=None):
        self.closed.append(number)


def pr(number=57, head="fix/PAY-123-reset-link", body="Issue: PAY-123", title="Reset link (PAY-123)", state="open"):
    return {"number": number, "head": head, "body": body, "title": title, "state": state, "base": "main", "head_sha": "a" * 40, "comments": [],
            "url": None, "merge_id": None, "review": "none"}


class Project(unittest.TestCase):
    CONFIG = CONFIG

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.write(".garura/core/config.yaml", self.CONFIG)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "dana@clinic.example")
        self.git("config", "user.name", "Dana")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: begin")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def on(self, branch):
        self.git("switch", "-q", "-c", branch)


class Numbers(Project):
    """What two reviewers found that the key rule had changed for a project whose issues are numbers."""
    CONFIG = "tracker:\n  platform: github\ngithub:\n  owner: acme\n  name: clinic\n"

    def test_a_merge_closes_no_issue_that_a_persons_branch_only_seems_to_name(self):
        for head in ("john.smith/404-page", "sam_dev/2-factor-login", "hotfix-v2/500-errors"):
            self.assertIsNone(merge_run.issue_of(pr(head=head, body="A page."), None), head)
        self.assertEqual(merge_run.issue_of(pr(head="chore/12-x", body="A page."), None), 12)

    def test_fix_work_reads_no_issue_from_such_a_branch(self):
        self.on("john.smith/404-page")
        self.assertEqual(fix_run.issue(told(self.root, typed="the page"))["issue"], "_unfiled")
        self.assertIsNone(findings.in_branch("john.smith/404-page"))

    def test_the_changelog_keeps_words_in_brackets(self):
        said = lambda title: changelog.words_of("commit", self.root, None, ".garura/project/issues/_unfiled", None) if self.git("commit", "-q", "--allow-empty", "-m", title) == "" else None  # noqa: E731
        self.assertEqual([said("feat: hash tokens with (SHA-256)"), said("fix: read names (UTF-8) (#12) (#57)"), said("feat: sign in (PAY-123)")],
                         ["Hash tokens with (SHA-256)", "Read names (UTF-8)", "Sign in (PAY-123)"])

    def test_a_plan_whose_line_holds_other_words(self):
        self.assertIsNone(tasks.parse_plan("# Plan: x\n\nIssue: UTF-8 names break\n")["issue"])
        plan = PLAN.replace("Issue: PAY-123", "Issue: UTF-8")
        self.assertTrue(pr_body.build(plan, TODO, "12")["body_text"].rstrip().endswith("Closes #12"))

    def test_a_number_with_a_letter_behind_it_names_no_issue(self):
        self.assertIsNone(findings.pick(told(self.root, typed="fix the #12a page", issue=None), Client())["issue"])

    def test_a_local_pull_request_takes_its_issues_number(self):
        self.on("feature/12-x/part-2")
        made = local_tracker.LocalTracker(self.root, tracker.default_run, tracker.HostError).open_pr(None, "main", "t", "b")
        self.assertEqual(made["number"], 12)


class Keys(Project):
    def test_the_issues_folder(self):
        self.assertEqual([places.issue_dir(i) for i in ("PAY-123", "pay-123", None)],
                         [".garura/project/issues/PAY-123"] * 2 + [".garura/project/issues/_unfiled"])
        self.on("fix/PAY-123-reset-link")
        self.assertEqual(places.issue_dir(), ".garura/project/issues/PAY-123")

    def test_a_branch_that_only_looks_like_an_issue(self):
        for name in ("fix/UTF-8-names", "feature/12-x", "release/2026-12-cut", "fix/OPS-1-x"):
            self.on(name)
            self.assertTrue(places.issue_dir().endswith("/_unfiled"), name)

    def test_shape_work_cuts_a_branch_and_takes_no_other(self):
        self.assertEqual(resolve_issue.branch_for("PAY-123", "Reset link"), "feature/PAY-123-reset-link")
        self.assertTrue(resolve_issue.switch(self.root, "feature/PAY-123-reset-link", default_branch="main", pull=False)["ok"])
        for name in ("feature/12-reset-link", "feature/OPS-1-x", "feature/PAY-123"):
            self.assertFalse(resolve_issue.switch(self.root, name, on_branch=True)["ok"], name)

    def test_shape_work_finds_the_issue_it_stands_on(self):
        found = resolve_issue.resolve(Client(), branch="feature/PAY-123-reset-link")
        self.assertEqual((found["issue"]["number"], found["on_branch"], found["branch"]), ("PAY-123", True, "feature/PAY-123-reset-link"))
        self.assertEqual(resolve_issue.resolve(Client(), issue="PAY-9")["reason"], "issue PAY-9 does not exist")

    def test_fix_work_reads_what_a_person_typed(self):
        def typed(text):
            return fix_run.issue(told(self.root, typed=text))["issue"]
        self.assertEqual([typed(t) for t in ("PAY-123", "pay-123 the link stays", "UTF-8 names break", "12")], ["PAY-123", "PAY-123", "_unfiled", "_unfiled"])
        self.assertEqual(fix_run.branch(told(".", title="Reset link", issue="PAY-123", cut=False))["branch"], "fix/PAY-123-reset-link")

    def test_fix_works_commit_names_the_key(self):
        start = self.git("rev-parse", "HEAD")
        self.write("a.py", "1\n")
        self.write("test_a.py", "1\n")
        fix_run.commit(told(self.root, files=["a.py", "test_a.py"], analysis=None, subject="fix: the link expires", body=None, issue="PAY-123"))
        self.assertTrue(self.git("log", "-1", "--format=%B").endswith("Issue: PAY-123"))
        checked = fix_run.check_commit(told(self.root, start_head=start, issue="PAY-123", finding=None, tests=["test_a.py"], scope=["a.py"]))
        self.assertEqual(checked["problems"], [])
        other = fix_run.check_commit(told(self.root, start_head=start, issue="PAY-12", finding=None, tests=["test_a.py"], scope=["a.py"]))
        self.assertIn("The commit message does not name PAY-12.", other["problems"])

    def test_a_finding_is_found_on_the_issues_pull_request(self):
        self.on("fix/PAY-123-reset-link")
        got = findings.pick(told(self.root, typed="fix it", issue=None), Client([pr()]))
        self.assertEqual(got["issue"], None)
        self.assertEqual(findings.open_pr(Client([pr()]), "main", "PAY-123")["number"], 57)
        self.assertIsNone(findings.open_pr(Client([pr(head="fix/PAY-1234-x")]), "main", "PAY-123"))

    def test_a_fixed_finding_is_read_from_its_commit(self):
        self.assertTrue(review_record.FIXES.match("fix(cart): pay once (F3, PAY-12)"))
        self.assertTrue(review_record.FIXES.match("fix(cart): pay once (F3, #12)"))

    def test_a_key_typed_in_lower_case_after_issue(self):
        self.write(".garura/project/issues/PAY-123/specs/plan.md", PLAN)
        self.write(".garura/project/issues/PAY-123/specs/todo.md", TODO)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(pr_body.main(["--issue", "pay-123", "--out", "body.md"]), 0, out.getvalue())
            fix_run.main(["branch", "--issue", "pay-123", "--title", "Reset link"])
        self.assertIn("fix/PAY-123-reset-link", out.getvalue())

    def test_the_changelog_takes_the_key_away_and_no_other_word(self):
        self.git("commit", "-q", "--allow-empty", "-m", "feat: hash with (SHA-256) (PAY-123) (#57)")
        self.assertEqual(changelog.words_of("commit", self.root, None, ".garura/project/issues/_unfiled", None), "Hash with (SHA-256)")

    def test_lessons_of_old_numbers_and_new_keys_stand_together(self):
        known = {"E1": {"issues": ["PAY-10", 12]}, "E2": {"issue": "PAY-9"}}
        self.assertEqual(lessons.issues_of({"evidence": ["E1", "E2"]}, known), [12, "PAY-9", "PAY-10"])

    def test_the_plan_and_the_pull_request(self):
        self.assertEqual(tasks.parse_plan(PLAN)["issue"], "PAY-123")
        body = pr_body.build(PLAN, TODO, "PAY-123")
        self.assertEqual(body["title"], "Reset link (PAY-123)")
        self.assertTrue(body["body_text"].rstrip().endswith("\nIssue: PAY-123"))
        self.assertNotRegex(body["body_text"], r"(?i)closes|#\d")
        with self.assertRaises(pr_body.Refused):
            pr_body.build(PLAN, TODO, "PAY-12")

    def test_the_merge_closes_the_issue_the_pull_request_is_of(self):
        self.assertEqual([merge_run.issue_of(p, g) for p, g in ((pr(), None), (pr(body="Closes #9"), None), (pr(body="x", head="main"), "PAY-7"), (pr(body="x", head="main"), None))],
                         ["PAY-123", "PAY-123", "PAY-7", None])
        client = Client()
        self.assertEqual(merge_run.close_issue(client, "PAY-123", "abc", "main"), {"issue": "PAY-123", "closed_by": "merge-work"})
        self.assertEqual(merge_run.close_issue(client, "PAY-9", "abc", "main")["note"], "issue PAY-9 cannot be read")

    def test_the_client_finds_the_pull_requests_of_a_key_and_not_of_a_longer_one(self):
        rows = [{"number": n, "title": t, "headRefName": h, "body": "", "state": "OPEN"} for n, t, h in
                ((1, "Reset (PAY-12)", "x"), (2, "Other (PAY-123)", "x"), (3, "By branch", "fix/PAY-12-reset"), (4, "XPAY-12", "x"))]
        client = tracker.Tracker({"platform": "github"}, run=lambda argv: (0, json.dumps(rows), ""))
        self.assertEqual([p["number"] for p in client.find_prs(issue="PAY-12")], [3, 1])

    def test_view_work_shows_every_open_issue_in_order(self):
        for n in ("PAY-10", "PAY-9"):
            self.git("branch", "feature/%s-x" % n)
        self.git("branch", "fix/UTF-8-names")
        shown = view.render_all(view.all_issues(view.Repo(self.root), Client(issues=("PAY-10", "PAY-9"))))
        self.assertEqual(re.findall(r"(?m)^\| (\S+-\d+)", shown), ["PAY-9", "PAY-10"])

    def test_view_work_on_one_issue(self):
        self.on("feature/PAY-123-reset-link")
        self.write(".garura/project/issues/PAY-123/specs/plan.md", PLAN)
        self.write(".garura/project/issues/PAY-123/specs/todo.md", TODO)
        got = view.current(view.Repo(self.root), Client())
        self.assertEqual((got["issue"], got["facts"]["open_tasks"]), ("PAY-123", 1))
        self.assertIn("Issue PAY-123: Reset link", view.render_current(got))
        self.assertIn(" PAY-123, because", view.render_current(got))

    def test_a_typed_key_that_is_not_the_branchs(self):
        self.on("feature/PAY-123-reset-link")
        got = run_check.other_issue("build-work", "PAY-7", self.root)
        self.assertEqual((got["typed"], got["branch_issue"]), ("PAY-7", "PAY-123"))
        self.assertIn("You typed PAY-7, but this branch, feature/PAY-123-reset-link, holds the work of PAY-123.", got["plain"])
        self.assertIsNone(run_check.other_issue("build-work", "pay-123", self.root))

    def test_the_context_is_asked_for_the_issue(self):
        run = mock.Mock(dir=".garura/project/issues/PAY-123")
        self.assertEqual(gather.issue_of(run), "PAY-123")
        self.assertTrue(handoff.PART.match("cPAY-123-0123456789ab"))

    def test_the_planner_is_told_the_key_as_the_plan_must_hold_it(self):
        run = run_check.Run("shape-work", ".garura/project/issues/PAY-123")
        self.assertEqual(run.fill('issue #<issue>, "Issue: #<issue>", issues/<issue>'), 'issue PAY-123, "Issue: PAY-123", issues/PAY-123')
        run = run_check.Run("shape-work", ".garura/project/issues/12")
        self.assertEqual(run.fill('issue #<issue>, issues/<issue>'), "issue #12, issues/12")

    def test_notes_by_hand(self):
        kept = keep_note.keep(self.root, "PAY-123", notes=[("Decided", "an hour")])
        self.assertTrue(kept[0].startswith(".garura/project/issues/PAY-123/evidence/"), kept)
        with self.assertRaises(keep_note.Refused):
            keep_note.keep(self.root, "UTF-8", notes=[("Decided", "x")])
        self.assertIn("No notes are kept for PAY-5,", keep_note.missing_in(self.root, ".garura/project/issues/PAY-5"))

    def test_the_verdict_is_written_and_read(self):
        said = verdict.comment("PAY-123", {"overall": "pass", "lenses": []})
        self.assertTrue(said.startswith("## QA verdict for PAY-123: pass"))
        self.assertEqual(record_uat.verdict_in([{"body": said}])["overall"], "pass")
        self.assertEqual(view.qa_from_comments({"comments": [{"body": said}]}), "pass")
        folder = ".garura/project/issues/PAY-123"
        verdict.keep_overall(folder, said)
        self.assertEqual(record_uat.last_verdict(folder)["overall"], "pass")

    def test_learn_work_tells_an_issue_from_a_pull_request(self):
        ids = collect.issue_id.of(self.root)
        one = lambda subject, body="", parents="a": collect.named({"subject": subject, "body": body, "parents": parents.split()}, ids)  # noqa: E731
        self.assertEqual(one("fix: the link (PAY-123) (#57)"), (["PAY-123"], 57, None))
        self.assertEqual(one("fix: the link (#57)", "Issue: PAY-123"), (["PAY-123"], 57, None))
        self.assertEqual(one("fix: read UTF-8 names (#57)"), ([], 57, None))
        self.assertEqual(one("Merge pull request #57 from acme/fix/PAY-123-x", parents="a b"), (["PAY-123"], 57, None))
        self.assertTrue(collect.belongs(pr(), "PAY-123", ids))
        self.assertFalse(collect.belongs(pr(body="Issue: PAY-1", title="x", head="x"), "PAY-123", ids))

    def test_learn_work_collects_the_commits_of_a_key(self):
        self.write("a.py", "1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "fix: the link expires (PAY-123)")
        out, _ = collect.collect(self.root, Client(), issue="PAY-123")
        self.assertEqual((out["issues"], out["home"]), (["PAY-123"], "PAY-123"))
        self.assertTrue(any("the link expires" in e["text"] for e in out["evidence"]))
        self.assertNotIn("#PAY", json.dumps(out))

    def test_a_lesson_never_takes_the_projects_key_to_phoenix_context(self):
        self.assertIn("PAY-123", lessons.named_in("Seen in PAY-123.", []))
        self.assertEqual(lessons.named_in("Read a file as UTF-8.", []), [])


if __name__ == "__main__":
    unittest.main()
