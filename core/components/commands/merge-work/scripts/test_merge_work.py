#!/usr/bin/env python3
"""Tests for merge-work's scripts: ready_check.py and merge_run.py.

    python3 test_merge_work.py

Git is real: each test builds a bare remote, a clone and an issue branch in a temporary folder.
The host is a fake that merges on that remote the way a host would; no test reaches gh or glab.
Each test names the scenario of reference/ice.md it checks (S1 ... S9).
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
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMAND = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import merge_run  # noqa: E402
import ready_check  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402

os.environ.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                  GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
BRANCH = "feature/12-book-visits"


def sh(cwd, *cmd):
    return subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def commit(repo, rel, text, message):
    write(repo, rel, text)
    sh(repo, "git", "add", rel)
    sh(repo, "git", "commit", "-qm", message)
    return sh(repo, "git", "rev-parse", "HEAD")


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = fn(*a, **k)
    return code, json.loads(out.getvalue().strip().splitlines()[-1])


class FakeHost:
    """A code host and tracker in memory, merging for real on the bare remote."""

    def __init__(self, origin, scratch):
        self.origin, self.scratch = origin, scratch
        self.state, self.merge_id, self.review, self.mergeable = "open", None, "none", "yes"
        self.comments, self.checks = [], "pass"
        self.issues = {12: {"number": 12, "title": "Book visits", "state": "open", "body": ""}}
        self.merges, self.closed = [], []
        self.fail = None             # "before": refuse without merging; "after": merge, then error
        self.hide_merge_id = 0       # reads that still show no merge id after the merge
        self.closes_issue = False    # the host closes the issue from "Closes #12"
        self.merged_head = None      # a merged pull request keeps the head it was merged at
        self.fork = False
        self.review_note = None

    def head_sha(self):
        code = subprocess.run(["git", "-C", self.origin, "rev-parse", "refs/heads/%s" % BRANCH],
                              capture_output=True, text=True)
        return code.stdout.strip() if code.returncode == 0 else None

    def view_pr(self, ref=None):
        merge_id = self.merge_id
        if self.state == "merged" and self.hide_merge_id > 0:
            self.hide_merge_id -= 1
            merge_id = None
        return {"number": 7, "title": "Book visits", "body": "Patients book visits.\n\nCloses #12",
                "url": "https://host/acme/clinic/pull/7", "state": self.state, "draft": False,
                "head": BRANCH, "base": "main", "head_sha": self.merged_head or self.head_sha(), "mergeable": self.mergeable,
                "fork": self.fork, "review": self.review, "review_note": self.review_note, "merge_id": merge_id, "comments": list(self.comments)}

    def pr_checks(self, number):
        return {"state": self.checks, "checks": [{"name": "test", "state": self.checks}]}

    def merge_pr(self, number, style="squash", sha=None):
        self.merges.append((number, style, sha))
        if self.fail == "before":
            raise tracker.HostError("merge-pr failed: HTTP 502")
        if sha and sha != self.head_sha():
            raise tracker.HostError("merge-pr failed: head moved")
        self.merged_head = self.head_sha()
        sh(self.scratch, "git", "fetch", "-q", "origin")
        sh(self.scratch, "git", "checkout", "-q", "-B", "main", "origin/main")
        if style == "merge":
            sh(self.scratch, "git", "merge", "-q", "--no-ff", "-m", "Merge #7", "origin/%s" % BRANCH)
        elif style == "rebase":
            sh(self.scratch, "git", "checkout", "-q", "-B", "landing", "origin/%s" % BRANCH)
            sh(self.scratch, "git", "rebase", "-q", "main")
            sh(self.scratch, "git", "branch", "-qf", "main", "landing")
            sh(self.scratch, "git", "checkout", "-q", "main")
        else:
            sh(self.scratch, "git", "merge", "--squash", "origin/%s" % BRANCH)
            sh(self.scratch, "git", "commit", "-qm", "Book visits (#7)")
        sh(self.scratch, "git", "push", "-q", "origin", "main")
        self.merge_id = sh(self.scratch, "git", "rev-parse", "HEAD")
        self.state = "merged"
        if self.closes_issue:
            self.issues[12]["state"] = "closed"
        if self.fail == "after":
            raise tracker.HostError("merge-pr failed: timeout reading the answer")

    def comment_pr(self, number, body):
        self.comments.append({"author": "garura", "at": "t", "body": body})

    def view_issue(self, number):
        return self.issues.get(int(number))

    def close_issue(self, number, comment=None, reason="completed"):
        self.closed.append((int(number), comment))
        self.issues[int(number)]["state"] = "closed"

    def approve(self, sha=None, value="approved"):
        self.comments.append({"author": "garura", "at": "t",
                              "body": "<!-- review-work:verdict %s -->\n\n## Review: %s\n\nText."
                                      % (sha or self.head_sha(), value)})


class Repo(unittest.TestCase):
    """main with one commit; the issue's branch with one task, ticked, pushed."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.origin = os.path.join(self.root, "origin.git")
        self.repo = os.path.join(self.root, "work")
        scratch = os.path.join(self.root, "host")
        sh(self.root, "git", "init", "-q", "--bare", "-b", "main", self.origin)
        sh(self.root, "git", "clone", "-q", self.origin, self.repo)
        sh(self.repo, "git", "checkout", "-q", "-b", "main")
        commit(self.repo, "README.md", "clinic\n", "start")
        commit(self.repo, ".garura/core/config.yaml", "tracker:\n  platform: github\ngithub:\n  owner: acme\n  name: clinic\n", "settings")
        sh(self.repo, "git", "push", "-q", "-u", "origin", "main")
        sh(self.repo, "git", "checkout", "-q", "-b", BRANCH)
        commit(self.repo, "src/book.py", "def book():\n    return 1\n", "feat: book (#12)")
        commit(self.repo, ".garura/project/issues/12/specs/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n", "chore: tick")
        sh(self.repo, "git", "push", "-q", "-u", "origin", BRANCH)
        sh(self.root, "git", "clone", "-q", self.origin, scratch)
        self.host = FakeHost(self.origin, scratch)
        self.pushes = []
        real = ready_check.git

        def recording(repo, *args):
            if args and args[0] == "push":
                self.pushes.append(args)
            return real(repo, *args)
        self._patches = [(ready_check, "git", real), (ready_check, "SLEEP", ready_check.SLEEP),
                         (merge_run, "SLEEP", merge_run.SLEEP)]
        ready_check.git = recording
        ready_check.SLEEP = merge_run.SLEEP = lambda s: None

    def tearDown(self):
        for module, name, value in self._patches:
            setattr(module, name, value)
        shutil.rmtree(self.root, ignore_errors=True)

    def check(self):
        return ready_check.check(self.host, BRANCH, self.repo)

    def kinds(self):
        return sorted({b["kind"] for b in self.check()["blockers"]})

    def checked(self):
        """What the last ready check found, on a change that is approved unless a test left a verdict of its own."""
        if self.host.state == "open" and not self.host.comments:
            self.host.approve()
        return self.check()

    def merge(self, style="squash", issue=None):
        return merge_run.merge(self.host, BRANCH, style, issue, self.repo, checked=self.checked(), yes=True)

    def keep_check(self, issue=".garura/project/issues/12", name="ready.json", yes="yes, merge it"):
        """What the command leaves in its working folder before the merge: the check, and the person's yes."""
        write(self.repo, issue + "/context/merge-work/" + name, json.dumps(self.checked()))
        path = os.path.join(self.repo, issue, "context/merge-work/run.json")
        if not os.path.exists(path):
            write(self.repo, issue + "/context/merge-work/run.json", json.dumps({"evidence": "off", "stops": [
                {"answer": yes, "on": "2026-12-13T10:00:00Z", "by": "the owner"}] if yes else []}))

    def assert_never_forced(self):
        for args in self.pushes:
            self.assertFalse(any(a in ("--force", "-f", "--force-with-lease") or a.startswith("+") for a in args), args)


class ReadyTest(Repo):
    def test_S1_an_approving_verdict_on_the_head_with_passing_checks_is_ready(self):
        self.host.approve()
        result = self.check()
        self.assertTrue(result["ready"], result)
        self.assertTrue(result["verdict"]["fresh"])

    def test_S1_no_approving_verdict_stops_before_merging(self):
        """S1: no verdict and no person's approval is a blocker; nothing is merged."""
        self.assertEqual(self.kinds(), ["approval"])
        self.host.comments.append({"author": "qa", "at": "t", "body": "## QA verdict for #12: pass"})
        self.assertEqual(self.kinds(), ["approval"])
        self.assertEqual(self.host.merges, [])

    def test_S1_a_person_approval_counts(self):
        self.host.review = "approved"
        self.assertTrue(self.check()["ready"])

    def test_S1_failing_or_running_checks_stop_before_merging(self):
        """S1: failing checks, or checks still running, are blockers."""
        self.host.approve()
        self.host.checks = "fail"
        self.assertEqual(self.kinds(), ["checks"])
        self.host.checks = "pending"
        self.assertEqual(self.kinds(), ["checks"])
        self.host.checks = "none"
        result = self.check()
        self.assertTrue(result["ready"])
        self.assertIn("no checks", " ".join(result["notes"]))

    def test_S1_a_changes_requested_verdict_stops_even_with_an_approval(self):
        """S1: the newest verdict asks for changes: a blocker, whoever else approved."""
        self.host.review = "approved"
        self.host.approve(value="changes requested")
        self.assertEqual(self.kinds(), ["verdict"])
        self.host.review, self.host.comments = "changes_requested", []
        self.host.approve()
        self.assertEqual(self.kinds(), ["verdict"])

    def test_S1_a_conflict_an_open_task_or_an_unpushed_commit_stops(self):
        self.host.approve()
        self.host.mergeable = "no"
        self.assertEqual(self.kinds(), ["conflicts"])
        self.host.mergeable = "yes"
        commit(self.repo, ".garura/project/issues/12/specs/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n- [ ] Task 2: Cancel a visit\n", "chore: plan")
        self.assertEqual(self.kinds(), ["pushed", "tasks"])  # the host head, and so the verdict, did not move

    def test_S1_a_verdict_on_an_older_commit_is_out_of_date(self):
        old = self.host.head_sha()
        self.host.approve(old)
        commit(self.repo, "src/book.py", "def book():\n    return 2\n", "fix: book")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        result = self.check()
        self.assertEqual([b["kind"] for b in result["blockers"]], ["approval"])
        self.assertIn("out of date", result["blockers"][0]["plain"])

    def test_S11_run_records_after_the_verdict_keep_the_approval(self):
        """S11: review-work commits its run record after the verdict; only run records came after it."""
        self.host.approve(self.host.head_sha())
        commit(self.repo, ".garura/project/issues/7/evidence/review-work-20261213-0900.md", "run\n", "docs(runs): review-work")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        result = self.check()
        self.assertTrue(result["ready"], result)
        # a commit that changes a run record and the code too is not a run record
        with open(os.path.join(self.repo, ".garura/project/issues/7/evidence/review-work-20261213-0900.md"), "a") as fh:
            fh.write("more\n")
        commit(self.repo, "src/book.py", "def book():\n    return 3\n", "fix: book")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.assertEqual([b["kind"] for b in self.check()["blockers"]], ["approval"])

    def test_S2_a_branch_behind_its_base_is_updated_and_waits_for_checks(self):
        """S2: the base moved on; the base is merged in (no rebase), pushed, and the checks are awaited."""
        self.host.approve()
        sh(self.host.scratch, "git", "fetch", "-q", "origin")
        sh(self.host.scratch, "git", "checkout", "-q", "-B", "main", "origin/main")
        commit(self.host.scratch, "docs.md", "x\n", "docs")
        sh(self.host.scratch, "git", "push", "-q", "origin", "main")
        result = self.check()
        self.assertTrue(result["behind"])
        self.assertFalse(result["ready"])
        updated = ready_check.update(self.host, BRANCH, self.repo)
        self.assertTrue(updated["updated"], updated)
        self.assertEqual(updated["head_sha"], self.host.head_sha())
        states = ["pending", "pending", "pass"]
        self.host.pr_checks = lambda n: {"state": states.pop(0), "checks": []}
        self.assertEqual(ready_check.wait(self.host, BRANCH, timeout=300, interval=10)["state"], "pass")
        self.host.pr_checks = lambda n: {"state": "pass", "checks": []}
        result = self.check()
        self.assertTrue(result["ready"], result)  # only a merge of the base came after the verdict
        self.assert_never_forced()

    def test_S2_an_update_that_conflicts_pushes_nothing(self):
        sh(self.host.scratch, "git", "fetch", "-q", "origin")
        sh(self.host.scratch, "git", "checkout", "-q", "-B", "main", "origin/main")
        commit(self.host.scratch, "src/book.py", "def book():\n    return 3\n", "other")
        sh(self.host.scratch, "git", "push", "-q", "origin", "main")
        before = self.host.head_sha()
        result = ready_check.update(self.host, BRANCH, self.repo)
        self.assertTrue(result["conflict"])
        self.assertEqual(self.host.head_sha(), before)
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")

    def test_S1_S7_a_branch_not_pushed_is_pushed_by_script_and_never_with_force(self):
        commit(self.repo, "src/book.py", "def book():\n    return 2\n", "feat: two (#12)")
        self.assertIn("pushed", self.kinds())
        code, out = quiet(ready_check.main, ["push", "--pr", BRANCH, "--repo", self.repo], client=self.host)
        self.assertEqual((code, out["pushed"]), (0, True), out)
        self.assertEqual(self.host.head_sha(), sh(self.repo, "git", "rev-parse", "HEAD"))
        self.assert_never_forced()

    def test_S1_the_command_line_exits_1_when_not_ready_and_2_when_it_cannot_run(self):
        code, out = quiet(ready_check.main, ["check", "--pr", BRANCH, "--repo", self.repo], client=self.host)
        self.assertEqual((code, out["ready"]), (1, False))
        none = FakeHost(self.origin, self.host.scratch)
        none.view_pr = lambda ref=None: None
        code, _ = quiet(ready_check.main, ["check", "--pr", BRANCH, "--repo", self.repo], client=none)
        self.assertEqual(code, 2)


class AcceptedTest(Repo):
    """S14: the review asked for changes, and a person may go on by accepting each finding by name."""

    F = [{"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong", "sources": ["code-reviewer"]},
         {"id": "F2", "severity": "Required", "file": "b.py", "line": 4, "what": "the key is logged", "sources": ["code-reviewer"]},
         {"id": "F3", "severity": "Optional", "file": "b.py", "line": 9, "what": "a longer name", "sources": ["code-reviewer"]}]

    def setUp(self):
        super().setUp()
        self.review()

    def review(self, value="changes requested"):
        self.host.comments.append({"at": "t", "body": "<!-- review-work:verdict %s -->\n## Review: %s\n%s" % (
            self.host.head_sha(), value, rr.pack("findings", {"findings": self.F}))})

    def accept(self, *ids, until=None):
        self.host.comments.append({"at": "t", "body": rr.pack("accepted", {
            "pr": 7, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "it ships next week", "until": until,
            "findings": [f for f in self.F if f["id"] in ids]})})

    def test_S14_the_findings_a_person_may_accept_are_named(self):
        result = self.check()
        self.assertEqual((result["ready"], result["needs_acceptance"], result["go_on"]), (False, True, True))
        self.assertEqual([f["id"] for f in result["must_fix"]], ["F1", "F2"])
        self.assertIn("F1, F2 must be fixed or accepted", result["blockers"][0]["plain"])

    def test_S14_every_finding_accepted_is_ready_and_stays_owed(self):
        self.accept("F1")
        self.assertEqual([f["id"] for f in self.check()["must_fix"]], ["F2"])
        self.accept("F2")
        result = self.check()
        self.assertTrue(result["ready"], result)
        self.assertEqual(len(result["owed"]), 2)
        self.assertIn("F1, `a.py:3`: the total is wrong. Accepted by the owner", result["owed"][0])

    def test_S14_a_quality_guard_that_was_off_is_owed_and_blocks_nothing(self):
        self.host.approve()
        settings = {"checks": {"quality-guard": "off"}}
        r = ready_check.check(self.host, BRANCH, self.repo, settings=settings)
        self.assertIn(rr.GUARD_OFF, r["owed"])

    def test_S14_a_failing_check_or_a_conflict_is_never_accepted_away(self):
        self.accept("F1", "F2")
        self.host.checks = "fail"
        self.assertEqual(self.kinds(), ["checks"])
        self.host.checks, self.host.mergeable = "pass", "no"
        self.assertEqual(self.kinds(), ["conflicts"])
        self.host.comments.pop()
        self.assertFalse(self.check()["go_on"])

    def test_S14_an_acceptance_past_its_end_date_blocks_again(self):
        self.accept("F1", "F2", until="2020-01-01")
        self.assertEqual([f["id"] for f in self.check()["must_fix"]], ["F1", "F2"])

    def test_S14_with_the_stop_off_no_one_can_accept_here(self):
        result = ready_check.check(self.host, BRANCH, self.repo, stop_on=False)
        self.assertEqual((result["needs_acceptance"], result["go_on"]), (False, False))

    def test_S14_nothing_merges_over_a_finding_no_one_accepted(self):
        out = self.merge()
        self.assertEqual((out["ok"], out["merged"], self.host.merges), (False, False, []))
        self.assertIn("F1, F2", out["plain"])
        self.accept("F1", "F2")
        self.assertTrue(self.merge()["merged"])

    def test_S14_a_review_of_an_older_commit_needs_a_new_review(self):
        commit(self.repo, "src/book.py", "def book():\n    return 2\n", "fix: book")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        result = self.check()
        self.assertFalse(result["go_on"])
        self.assertIn("approval", [b["kind"] for b in result["blockers"]])


class WhoCountsTest(AcceptedTest):
    """S1, S14: a verdict or an acceptance counts only with its mark, its commit and someone who may write."""

    def say(self, body, **who):
        self.host.comments.append(dict({"author": "someone", "at": "t", "body": body}, **who))

    def stands(self):
        result = self.check()
        self.assertFalse(result["ready"])
        self.assertEqual([f["id"] for f in result["must_fix"]], ["F1", "F2"])
        return result

    def test_S1_a_comment_that_only_says_verdict_approved_approves_nothing(self):
        for words in ("Verdict: approved", "My verdict: approve, at commit %s" % self.host.head_sha(), "## Review: approved",
                      "> <!-- review-work:verdict %s -->\n> ok\n\n## Review: approved" % self.host.head_sha()):
            self.say(words)
            self.stands()
        self.host.comments = self.host.comments[1:]  # and with no review at all it does not approve either
        self.assertEqual(self.kinds(), ["approval"])
        self.assertTrue(ready_check.need(self.host, BRANCH, self.repo)["review"])

    def test_S1_a_marked_verdict_from_someone_who_may_not_write_does_not_count_and_is_named(self):
        marked = "<!-- review-work:verdict %s -->\n\n## Review: approved\n" % self.host.head_sha()
        self.say(marked, author="stranger", member=False)
        self.assertIn("stranger may not write to this repository", " ".join(self.stands()["notes"]))
        self.say(marked, author="somebody", member=None)
        self.assertIn("cannot tell whether somebody may write", " ".join(self.stands()["notes"]))
        self.assertFalse(self.merge()["merged"])
        self.say(marked, author="lead", member=True)
        self.assertTrue(self.check()["ready"])

    def test_S14_an_acceptance_from_someone_who_may_not_write_or_only_from_a_file_of_the_branch_accepts_nothing(self):
        self.accept("F1", "F2")
        self.host.comments[-1]["member"] = False
        self.stands()
        body = self.host.comments.pop()["body"]
        issue = os.path.join(self.repo, ".garura/project/issues/12")
        write(issue, "review/accepted.md", body)  # a file comes with the branch, whoever wrote the branch
        result = ready_check.check(self.host, BRANCH, self.repo, issue_dir=issue)
        self.assertEqual([f["id"] for f in result["must_fix"]], ["F1", "F2"])
        self.assertTrue(ready_check.need(self.host, BRANCH, self.repo, issue)["changes"])

    def test_S1_a_verdict_with_no_commit_is_never_about_the_head(self):
        self.assertFalse(ready_check.verdict_is_fresh(self.repo, None, self.host.head_sha())[0])

    def test_S1_an_approval_on_the_host_that_is_not_for_the_head_says_why(self):
        self.host.comments, self.host.review_note = [], "lead approved commit aaa111, which is not the last one"
        self.assertIn("lead approved commit aaa111", " ".join(b["plain"] for b in self.check()["blockers"]))


class MergeGuardTest(Repo):
    """S4: the merge itself refuses what was not checked, whatever the command did before it."""

    issue = ".garura/project/issues/12"

    def cli(self, *more):
        code, out = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--repo", self.repo, "--config", os.path.join(self.root, "config.yaml")]
                          + (list(more) or ["--issue-dir", self.issue]), client=self.host)
        return code, out

    def refused(self, words, *more):
        code, out = self.cli(*more)
        self.assertEqual((code, out.get("merged"), self.host.merges), (1, False, []), out)
        self.assertIn(words, out["plain"])
        self.assertIsNotNone(self.host.head_sha())

    def test_S4_no_check_a_check_that_found_it_not_ready_and_a_check_of_an_older_head_merge_nothing(self):
        self.refused("no ready check", "--pr", BRANCH)
        self.refused("no ready check")
        self.host.checks = "fail"
        self.keep_check()
        self.refused("not ready")
        self.host.checks = "pass"
        self.keep_check()
        commit(self.repo, "src/book.py", "def book():\n    return 'unseen'\n", "fix: pushed after the check")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.refused("after the check")

    def test_S4_a_push_between_the_reading_and_the_merge_does_not_land(self):
        checked = self.checked()
        real = self.host.merge_pr

        def pushed_first(*a, **k):
            commit(self.repo, "src/book.py", "def book():\n    return 'unseen'\n", "fix: pushed meanwhile")
            sh(self.repo, "git", "push", "-q", "origin", BRANCH)
            return real(*a, **k)
        self.host.merge_pr = pushed_first
        out = merge_run.merge(self.host, BRANCH, "squash", None, self.repo, checked=checked, yes=True)
        self.assertEqual((out["merged"], self.host.state), (False, "open"))
        self.assertEqual(self.host.merges[0][2], checked["head_sha"])

    def test_S3_no_yes_on_record_merges_nothing_while_the_stop_is_on(self):
        self.keep_check(yes=None)
        self.refused("has not said yes")
        write(self.root, "config.yaml", "platform: github\nhuman:\n  merge-work: off\n")
        self.assertEqual(self.cli()[0], 0)

    def test_S3_a_yes_to_another_page_or_to_older_work_is_no_yes(self):
        self.keep_check()
        run = os.path.join(self.repo, self.issue, "context/merge-work/run.json")
        write(self.repo, self.issue + "/context/merge-work/stop.md", "# a newer page\n")
        with open(run) as fh:
            data = json.load(fh)
        data["stops"][0]["page"] = "the digest of an older page"
        write(self.repo, self.issue + "/context/merge-work/run.json", json.dumps(data))
        self.refused("has not said yes")
        del data["stops"][0]["page"]
        write(self.repo, self.issue + "/context/merge-work/run.json", json.dumps(data))
        commit(self.repo, "src/book.py", "def book():\n    return 2\n", "fix: more work")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        self.host.approve()
        later = os.path.join(self.repo, self.issue, "context/merge-work/ready-after.json")
        self.keep_check(name="ready-after.json")
        os.utime(later, (os.path.getmtime(later) + 5,) * 2)
        self.refused("after the person's yes")


class KeepsTheBranchTest(Repo):
    """S6, S9: nothing that did not land is ever deleted with the branch."""

    def test_S9_a_rerun_keeps_a_branch_that_got_commits_after_the_merge(self):
        self.host.merge_pr(7, "squash")
        commit(self.repo, "src/later.py", "x = 1\n", "feat: after the merge")
        here = sh(self.repo, "git", "rev-parse", BRANCH)
        out = self.merge()
        self.assertFalse(out["ok"])
        self.assertEqual((out["local_deleted"], out["remote_deleted"]), (False, True))
        self.assertIn("commits made after the merge", " ".join(out["problems"]))
        self.assertEqual(sh(self.repo, "git", "rev-parse", BRANCH), here)

    def test_S9_a_remote_branch_someone_pushed_to_after_the_merge_is_kept(self):
        self.host.merge_pr(7, "squash")
        sh(self.host.scratch, "git", "checkout", "-q", "-B", "other", "origin/%s" % BRANCH)
        theirs = commit(self.host.scratch, "src/later.py", "x = 1\n", "feat: theirs")
        sh(self.host.scratch, "git", "push", "-q", "origin", "other:%s" % BRANCH)
        out = self.merge()
        self.assertEqual((out["ok"], out["local_deleted"], out["remote_deleted"]), (False, True, False))
        self.assertEqual(self.host.head_sha(), theirs)

    def test_S6_a_branch_that_is_behind_the_merged_head_is_deleted(self):
        head = self.host.head_sha()
        self.host.merge_pr(7, "squash")
        sh(self.repo, "git", "reset", "-q", "--hard", head + "~1")
        out = self.merge()
        self.assertTrue(out["ok"], out)
        self.assertEqual(sh(self.repo, "git", "branch", "--list", BRANCH), "")

    def test_S6_a_remote_that_does_not_answer_is_never_read_as_a_deleted_branch(self):
        self.host.merge_pr(7, "squash")
        real = ready_check.git
        ready_check.git = lambda repo, *a: (128, "", "no route to host") if a[0] == "ls-remote" else real(repo, *a)
        out = self.merge()
        self.assertEqual((out["ok"], out["remote_deleted"]), (False, False))

    def test_S6_a_fork_leaves_the_remote_branch_of_the_same_name_alone(self):
        self.host.fork = True
        theirs = self.host.head_sha()
        out = self.merge()
        self.assertTrue(out["ok"], out)
        self.assertEqual((out["remote_deleted"], self.host.head_sha()), (None, theirs))
        with self.assertRaises(ready_check.CannotRun):  # and the base is never pushed onto that branch
            self.host.state = "open"
            ready_check.update(self.host, BRANCH, self.repo)
        self.assertEqual(self.host.head_sha(), theirs)

    def test_S6_the_base_and_the_default_branch_are_never_deleted(self):
        tip = sh(self.repo, "git", "rev-parse", "main")
        for base in ("main", "release"):
            out = merge_run.delete_branch(self.repo, "main", tip, base)
            self.assertEqual((out["local_deleted"], out["remote_deleted"]), (None, None))
        self.assertEqual(sh(self.origin, "git", "rev-parse", "main"), tip)


class MergeTest(Repo):
    def test_S3_the_plan_shows_what_lands_and_the_rollback(self):
        """S3: the person sees the commits, the files and the revert command before the merge."""
        plan = merge_run.plan(self.host, BRANCH, "squash", self.repo)
        self.assertEqual(len(plan["commits"]), 2)
        self.assertIn("src/book.py", " ".join(plan["files"]))
        self.assertEqual(plan["rollback"]["command"], "git revert <merge commit>")
        self.assertEqual(merge_run.rollback("merge", "abc"), "git revert -m 1 abc")
        self.assertEqual(merge_run.rollback("rebase", "abc", "000"), "git revert --no-edit 000..abc")
        self.assertEqual(self.host.merges, [])

    def test_S3_the_merge_waits_for_the_person_when_the_stop_is_on(self):
        """S3: human.merge-work is on unless the project turns it off, and the command waits for a yes."""
        self.assertEqual(tracker.human_stop(tracker.read_config("/nonexistent"), "merge-work"), "on")
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        self.assertIn("human.merge-work", skill)
        self.assertRegex(skill, r"(?i)wait for (?:their|an) explicit yes")

    def test_S4_S6_a_merge_lands_and_tidies_up(self):
        """S4: the project's style and the checked head; S6: base pulled, branch gone, issue closed."""
        self.host.approve()
        head = self.host.head_sha()
        out = self.merge()
        self.assertTrue(out["ok"], out)
        self.assertEqual(self.host.merges, [(7, "squash", head)])
        self.assertEqual(out["merge_id"], sh(self.repo, "git", "rev-parse", "HEAD"))
        self.assertEqual(sh(self.repo, "git", "rev-parse", "--abbrev-ref", "HEAD"), "main")
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD"), sh(self.repo, "git", "rev-parse", "origin/main"))
        self.assertTrue(out["local_deleted"] and out["remote_deleted"])
        self.assertEqual(sh(self.repo, "git", "branch", "--list", BRANCH), "")
        self.assertIsNone(self.host.head_sha())
        self.assertEqual((out["issue"], out["closed_by"]), (12, "merge-work"))
        self.assertEqual(out["rollback"], "git revert %s" % out["merge_id"])
        self.assert_never_forced()

    def test_S8_the_yes_is_written_on_the_base_at_every_evidence_and_pushed_alone_at_off(self):
        issue = ".garura/project/issues/12"
        for evidence in ("off", "summary"):
            with self.subTest(evidence=evidence):
                self.tearDown()
                self.setUp()
                self.host.approve()
                write(self.repo, ".git/info/exclude", issue + "/context/\n")
                write(self.repo, issue + "/context/merge-work/run.json", json.dumps({"evidence": evidence, "stops": [
                    {"answer": "yes, merge it", "on": "2026-12-13T10:00:00Z", "by": "the owner"}]}))
                self.keep_check(issue)
                code, r = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--issue", "12", "--issue-dir", issue, "--repo", self.repo,
                                                 "--config", os.path.join(self.repo, ".garura/core/config.yaml")], client=self.host)
                self.assertEqual((code, r["problems"]), (0, []), r)
                with open(os.path.join(self.repo, issue, "evidence", "approvals.md")) as fh:
                    self.assertIn('/merge-work, the owner: "yes, merge it"', fh.read())
                if evidence == "summary":  # the run record is committed next, and takes the approval with it
                    write(self.repo, issue + "/evidence/merge-work-1.md", "# Run\n")
                    quiet(merge_run.main, ["record", "--issue-dir", issue, "--record", issue + "/evidence/merge-work-1.md", "--issue", "12",
                                           "--repo", self.repo])
                self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")
                self.assertIn("approvals.md", sh(self.repo, "git", "show", "--name-only", "--format=", "origin/main"))
                self.assert_never_forced()

    def test_S6_an_issue_the_host_closed_is_left_alone(self):
        self.host.closes_issue = True
        out = self.merge()
        self.assertEqual(out["closed_by"], "host")
        self.assertEqual(self.host.closed, [])

    def test_S5_a_host_error_after_the_merge_is_recovered_by_reading_the_state(self):
        """S5: the host merged but answered with an error; the run reads the state and goes on."""
        self.host.fail = "after"
        self.host.hide_merge_id = 2
        out = self.merge()
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["recovered"])
        self.assertIn("timeout", out["host_error"])
        self.assertEqual(out["merge_id"], self.host.merge_id)  # the real id, read again until it was there
        self.assertEqual(len(self.host.merges), 1)

    def test_S5_a_host_error_without_a_merge_stops_and_deletes_nothing(self):
        self.host.fail = "before"
        out = self.merge()
        self.assertFalse(out["ok"])
        self.assertFalse(out["merged"])
        self.assertIn("HTTP 502", out["plain"])
        self.assertEqual(sh(self.repo, "git", "rev-parse", "--abbrev-ref", "HEAD"), BRANCH)
        self.assertIsNotNone(self.host.head_sha())

    def test_S5_a_merge_id_the_host_never_gives_is_never_recorded_empty(self):
        self.host.hide_merge_id = 99
        out = self.merge()
        self.assertFalse(out["ok"])
        self.assertIsNone(out["merge_id"])
        self.assertIn("no merge commit id", " ".join(out["problems"]))

    def test_S6_where_commits_name_no_issue_the_home_keeps_which_commit_it_landed_as(self):
        with unittest.mock.patch.object(merge_run.where, "landed_here") as kept:
            out = merge_run.merge(self.host, BRANCH, "squash", None, self.repo, ".garura/project/issues/12", checked=self.checked(), yes=True)
        kept.assert_called_once_with(self.repo, ".garura/project/issues/12", 12, out["merge_id"])

    def test_S9_an_already_merged_pull_request_is_not_merged_again(self):
        """S9: a re-run after the merge does no second merge and finishes the tidy-up."""
        self.host.merge_pr(7, "squash")
        self.host.merges = []
        out = self.merge()
        self.assertTrue(out["already_merged"])
        self.assertEqual(self.host.merges, [])
        self.assertTrue(out["ok"], out)
        self.assertEqual(sh(self.repo, "git", "branch", "--list", BRANCH), "")

    def test_S6_a_base_held_by_another_worktree_is_pulled_there(self):
        """The base is checked out in the main folder; the merge runs in the issue's worktree."""
        sh(self.repo, "git", "checkout", "-q", "main")
        tree = os.path.join(self.root, "tree")
        sh(self.repo, "git", "worktree", "add", "-q", tree, BRANCH)
        out = merge_run.merge(self.host, BRANCH, "squash", None, tree, yes=True,
                              checked=self.checked() and ready_check.check(self.host, BRANCH, tree))
        self.assertTrue(out["ok"], out)
        self.assertEqual(os.path.realpath(out["worktree"]), os.path.realpath(self.repo))
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD"), out["merge_id"])
        self.assertEqual(sh(tree, "git", "rev-parse", "HEAD"), out["merge_id"])

    def test_S4_the_style_comes_from_the_config(self):
        write(self.root, "config.yaml", "platform: github\nmerge-work:\n  style: merge\n")
        self.keep_check()
        code, out = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--repo", self.repo, "--issue-dir", ".garura/project/issues/12",
                                           "--config", os.path.join(self.root, "config.yaml")], client=self.host)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.host.merges[0][1], "merge")
        self.assertTrue(out["rollback"].startswith("git revert -m 1 "))


class RollbackPlan(Repo):
    """S16: the plan is on the page before the merge, and kept with the real merge commit after it."""

    issue = ".garura/project/issues/12"

    def setUp(self):
        super().setUp()
        commit(self.repo, "db/migrations/0002_rooms.sql", "ALTER TABLE visits ADD room text;\n", "feat: rooms (#12)")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        write(self.repo, ".git/info/exclude", self.issue + "/context/\n")
        self.host.approve()

    def run_it(self, do, style="squash"):
        write(self.root, "config.yaml", "platform: github\nmerge-work:\n  style: %s\n" % style)
        more = ["--issue", "12"] if do == "merge" else []
        if do == "merge" and self.host.state == "open":
            self.keep_check(self.issue)
        code, out = quiet(merge_run.main, [do, "--pr", BRANCH, "--issue-dir", self.issue, "--repo", self.repo, "--config",
                                           os.path.join(self.root, "config.yaml")] + more, client=self.host)
        self.assertEqual((code, out.get("problems", [])), (0, []), out)
        return out

    def text(self, path):
        with open(os.path.join(self.repo, path), encoding="utf-8") as fh:
            return fh.read()

    def test_S16_the_page_names_the_signs_the_command_the_migration_and_the_whole_plan(self):
        back = self.run_it("plan")["rollback"]
        self.assertIn("`git revert <merge commit>` on `main`, as its own pull request", back["page"])
        self.assertIn("a data migration (`db/migrations/0002_rooms.sql`): not known: decide before you merge", back["page"])
        self.assertIn("How long it takes: not measured.", back["page"])
        self.assertIn("not a release", back["page"])
        self.assertTrue(2 <= len(back["signs"]) <= 4)
        self.assertIn("filled in after the merge", self.text(back["file"]))

    def page_text(self):
        plan = self.run_it("plan")
        write(self.repo, self.issue + "/context/merge-work/plan.json", json.dumps(plan))
        self.keep_check(self.issue)
        code, out = quiet(merge_run.main, ["page", "--issue-dir", self.issue, "--repo", self.repo])
        self.assertEqual(code, 0, out)
        return self.text(out["draft"])

    def test_S3_S13_S16_the_page_is_written_by_script_and_passes_the_check(self):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
        import stop_page
        text = self.page_text()
        judged = stop_page.check(text, {}, self.repo)
        self.assertEqual(judged["errors"], [], text)
        self.assertIn("## How to roll it back", text)
        self.assertLess(text.index("## How to roll it back"), text.index("## Open questions"))
        self.assertIn("The verdict: the reviewers approve it.", text)

    def test_defect_an_open_question_stands_on_the_merge_page_in_full(self):
        import stop_page
        import handoff
        path = os.path.join(self.repo, self.issue, "context", "grounding-questions.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(handoff.entry_of({"q": "Q1", "decides": "product", "question": "Is a late move counted like a late cancellation?", "propose": "No, a late move is free",
                                       "matters": "A patient could move a visit late and then cancel it in time.", "example": "A clinic counts both; an airline counts each change."},
                                      "merge-work", "tech-lead", "the brief, which speaks of cancelling only"))
        before = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, before)
        text = self.page_text()
        for part in ("Is a late move counted like a late cancellation?", "No, a late move is free", "the brief, which speaks of cancelling only",
                     "A patient could move a visit late and then cancel it in time.", "A clinic counts both; an airline counts each change."):
            self.assertIn(part.rstrip("."), text)
        self.assertNotIn("Also open", text)
        self.assertEqual(stop_page.check(text, stop_page.open_questions(path), self.repo)["errors"], [])

    def test_S13_an_issue_with_no_notes_is_said_on_the_page_and_stops_nothing(self):
        import stop_page
        shutil.rmtree(os.path.join(self.repo, self.issue, "evidence"), ignore_errors=True)
        text = self.page_text()
        self.assertIn("No notes are kept for #12, so why it was done this way is only in its commits.", text)
        self.assertEqual(stop_page.check(text, {}, self.repo)["errors"], [])
        write(self.repo, self.issue + "/evidence/by-hand-20261224-1030.md", "- Decided: rooms are text\n")
        self.assertNotIn("No notes are kept", self.page_text())

    def test_S14_with_must_fix_findings_the_page_says_so_first_and_what_to_type(self):
        self.host.comments = []
        plan = self.run_it("plan")
        write(self.repo, self.issue + "/context/merge-work/plan.json", json.dumps(plan))
        write(self.repo, self.issue + "/context/merge-work/ready.json", json.dumps({"go_on": True, "needs_acceptance": True,
              "verdict": {"value": "changes_requested"}, "must_fix": [{"id": "F1", "severity": "Required", "what": "a full day still gives a slot",
                                                                       "needs_end_date": False}], "owed": []}))
        code, out = quiet(merge_run.main, ["page", "--issue-dir", self.issue, "--repo", self.repo])
        text = self.text(out["draft"])
        self.assertLess(text.index("The review asked for changes"), text.index("After your yes"))
        self.assertIn('type "accept F1 because <why>"', text)
        self.assertIn("`/fix-work --finding F1`", text)

    def test_defect_code_in_a_finding_or_an_owed_item_is_no_link_on_the_merge_page(self):
        import stop_page
        from test_manifest_support import as_written
        what = "a name nobody checked is run.\n\nhandlers[name](request) is called for it, seen in src/book.py"  # a finding may name a file, too
        owed = "F2: handlers[name](request) still takes any name"
        block = "this runs:\n```python\nx = 1\n\n## Full files\ntable[row](cell)\n```"
        self.host.comments = []
        write(self.repo, self.issue + "/context/merge-work/plan.json", json.dumps(self.run_it("plan")))
        write(self.repo, self.issue + "/context/merge-work/ready.json", json.dumps({"go_on": True, "needs_acceptance": True,
              "verdict": {"value": "changes_requested"}, "must_fix": [{"id": "F1", "severity": "Required", "what": what,
                                                                       "needs_end_date": False},
                                                                      {"id": "F3", "severity": "Required", "what": block, "needs_end_date": False}], "owed": [owed]}))
        code, out = quiet(merge_run.main, ["page", "--issue-dir", self.issue, "--repo", self.repo])
        self.assertEqual(code, 0, out)
        text = self.text(out["draft"])
        self.assertEqual(stop_page.check(text, {}, self.repo)["errors"], [], text)
        as_written(self, text, what, owed)
        self.assertIn("\n".join("  " + line if line else "" for line in block.split("\n")) + "\n\n", text)  # a code block is closed, and no word of it changed
        self.assertLess(text.index("What the reviewers found"), text.index("src/book.py"))
        self.assertIn('type "accept F1, F3 because', text.split("## What the reviewers found")[0])  # how to accept it stands first

    def test_S16_after_the_merge_the_plan_is_kept_with_a_command_that_really_takes_the_change_back(self):
        for style in ("squash", "merge", "rebase"):
            with self.subTest(style=style):
                self.tearDown()
                self.setUp()
                before = sh(self.repo, "git", "rev-parse", "origin/main^{tree}")
                out = self.run_it("merge", style)
                kept = self.text(out["rollback_plan"])
                self.assertIn(out["rollback"], kept)
                self.assertIn("as `%s`" % out["merge_id"], kept)
                self.assertNotIn("<merge commit>", kept)
                self.assertIn("db/migrations/0002_rooms.sql", kept)
                # it is committed on the base and pushed, with no run record and no yes to take it along
                self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")
                self.assertIn("evidence/rollback.md", sh(self.repo, "git", "show", "--name-only", "--format=", "origin/main"))
                said = [c["body"] for c in self.host.comments if "merge-work:rollback" in c["body"]]
                self.assertEqual(len(said), 1)
                self.assertIn(kept.strip(), said[0])
                sh(self.repo, *out["rollback"].replace("git revert", "git revert --no-edit").split())
                sh(self.repo, "git", "rm", "-rq", self.issue)
                self.assertEqual(sh(self.repo, "git", "write-tree"), before)
                self.assert_never_forced()

    def test_S16_a_rerun_keeps_the_plan_and_its_command_and_comments_once(self):
        for style in ("squash", "merge", "rebase"):
            with self.subTest(style=style):
                self.tearDown()
                self.setUp()
                write(self.repo, self.issue + "/context/merge-work/plan.json", json.dumps(self.run_it("plan", style)))
                first = self.run_it("merge", style)
                kept = self.text(first["rollback_plan"])
                again = self.run_it("merge", style)
                self.assertTrue(again["already_merged"])
                at = [sh(self.repo, "git", "rev-parse", re.split(r"\.\.| ", o["rollback"])[-2 if style == "rebase" else -1]) for o in (first, again)]
                self.assertEqual(at[0], at[1])
                for part in ("db/migrations/0002_rooms.sql", "as `%s`" % first["merge_id"]):
                    self.assertIn(part, self.text(again["rollback_plan"]))
                self.assertIn("## How", kept)
                self.assertEqual(len([c for c in self.host.comments if "merge-work:rollback" in c["body"]]), 1)
                self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")

    def test_S16_a_pull_request_that_takes_no_comment_is_named_and_the_file_is_there(self):
        def refuse(number, body):
            raise tracker.HostError("comment-pr failed: HTTP 502")
        self.host.comment_pr = refuse
        out = merge_run.merge(self.host, BRANCH, "squash", "12", self.repo, self.issue, checked=self.checked(), yes=True)
        self.assertIn("the pull request did not take it", " ".join(out["problems"]))
        self.assertTrue(out["merged"])
        self.assertIn(out["merge_id"], self.text(out["rollback_plan"]))


class LocalTest(unittest.TestCase):
    """S10: no tracker and no git remote, with the real client and real git."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        sh(self.repo, "git", "init", "-q", "-b", "main")
        commit(self.repo, "README.md", "clinic\n", "start")
        self.client = tracker.Tracker(tracker.read_config(os.path.join(self.repo, ".garura/core/config.yaml")))
        for n in range(12):
            self.client.create_issue("Book visits" if n == 11 else "Other work %d" % n, "Patients book visits.")
        sh(self.repo, "git", "checkout", "-q", "-b", BRANCH)
        commit(self.repo, "src/book.py", "def book():\n    return 1\n", "feat: book (#12)")
        commit(self.repo, ".garura/project/issues/12/specs/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n", "chore: tick")
        self.client.open_pr(BRANCH, "main", "Book visits (#12)", "Patients book visits.\n\nCloses #12")
        self.approve()

    def approve(self):
        self.client.comment_pr(12, "<!-- review-work:verdict %s -->\n\n## Review: approved\n"
                               % sh(self.repo, "git", "rev-parse", BRANCH))

    def merge(self, style="squash"):
        pr = self.client.view_pr(BRANCH)
        checked = ready_check.check(self.client, BRANCH, self.repo) if pr["state"] == "open" else None
        return merge_run.merge(self.client, BRANCH, style, None, self.repo, checked=checked, yes=True)

    def origin(self):
        """Add a remote that holds main and the branch."""
        origin = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, origin, ignore_errors=True)
        sh(origin, "git", "init", "-q", "--bare", "-b", "main")
        sh(self.repo, "git", "remote", "add", "origin", origin)
        sh(self.repo, "git", "push", "-q", "origin", "main", BRANCH)
        return origin

    def test_S10_a_ready_pull_request_merges_here_and_names_the_skipped_steps(self):
        ready = ready_check.check(self.client, BRANCH, self.repo)
        self.assertTrue(ready["ready"], ready)
        self.assertIn("none configured", " ".join(ready["notes"]))
        self.assertEqual(len(merge_run.plan(self.client, BRANCH, "squash", self.repo)["commits"]), 2)
        out = self.merge("squash")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["notes"], [ready_check.NO_REMOTE])
        self.assertEqual(sh(self.repo, "git", "rev-parse", "main"), out["merge_id"])
        self.assertEqual(sh(self.repo, "git", "branch", "--show-current"), "main")
        self.assertEqual(sh(self.repo, "git", "branch", "--list", BRANCH), "")
        self.assertEqual((out["issue"], self.client.view_issue(12)["state"]), (12, "closed"))
        rec = ".garura/project/issues/12/evidence/merge-work-20261212-1030.md"
        write(self.repo, rec, "# merge-work run\n")
        saved = merge_run.record(self.repo, rec, "12")
        self.assertEqual((saved["ok"], saved["committed"], saved["pushed"]), (True, True, False))
        self.assertIn("no git remote", saved["plain"])
        self.assertTrue(self.merge("squash")["already_merged"])

    def test_S16_a_local_merge_keeps_its_plan_with_no_remote_step_and_says_when_nothing_is_flagged(self):
        issue = ".garura/project/issues/12"
        page = merge_run.plan(self.client, BRANCH, "squash", self.repo)["rollback"]["page"]
        self.assertIn("The revert undoes all of it", page)
        self.assertNotIn("pull request", page)
        with open(os.path.join(self.repo, ".git/info/exclude"), "a") as fh:
            fh.write(issue + "/context/\n")
        write(self.repo, issue + "/context/merge-work/ready.json", json.dumps(ready_check.check(self.client, BRANCH, self.repo)))
        write(self.repo, issue + "/context/merge-work/run.json", json.dumps({"stops": [{"answer": "yes, merge", "on": "t", "by": "me"}]}))
        code, out = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--issue-dir", issue, "--repo", self.repo, "--config",
                                           os.path.join(self.repo, "none.yaml")], client=self.client)
        self.assertEqual((code, out["problems"]), (0, []), out)
        with open(os.path.join(self.repo, issue, "evidence", "rollback.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("`git revert %s`" % out["merge_id"], text)
        self.assertIn("Nothing was found.", text)
        self.assertNotIn("git push", text)
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")
        self.assertIn("## How", self.client.view_pr(12)["comments"][-1]["body"])

    def test_S10_rebase_lands_as_a_merge_commit_and_says_why(self):
        self.assertIn("does not rebase", merge_run.plan(self.client, BRANCH, "rebase", self.repo)["notes"][0])
        out = self.merge("rebase")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rollback"], "git revert -m 1 %s" % out["merge_id"])
        self.assertIn("does not rebase", out["notes"][0])

    def test_S10_a_branch_behind_its_base_is_updated_with_no_push(self):
        sh(self.repo, "git", "checkout", "-q", "main")
        commit(self.repo, "docs.md", "x\n", "docs")
        sh(self.repo, "git", "checkout", "-q", BRANCH)
        self.assertTrue(ready_check.check(self.client, BRANCH, self.repo)["behind"])
        updated = ready_check.update(self.client, BRANCH, self.repo)
        self.assertTrue(updated["updated"])
        self.assertIn("not pushed", updated["plain"])
        self.assertTrue(ready_check.check(self.client, BRANCH, self.repo)["ready"])

    def test_S10_the_local_platform_with_a_remote_pushes_the_base_before_the_branch_goes(self):
        self.client = tracker.Tracker({"platform": "local", "root": self.repo})
        origin = self.origin()
        out = self.merge("squash")
        self.assertTrue(out["ok"], out)
        self.assertEqual(sh(origin, "git", "rev-parse", "main"), out["merge_id"])
        self.assertEqual(sh(origin, "git", "branch", "--list", BRANCH), "")

    def test_S10_a_refused_push_of_the_base_keeps_the_remote_branch(self):
        self.client = tracker.Tracker({"platform": "local", "root": self.repo})
        origin = self.origin()
        other = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, other, ignore_errors=True)
        sh(other, "git", "clone", "-q", origin, "c")
        commit(os.path.join(other, "c"), "x.md", "x\n", "someone else")
        sh(os.path.join(other, "c"), "git", "push", "-q", "origin", "main")
        out = self.merge("squash")
        self.assertTrue(out["merged"])
        self.assertIn("push was refused", " ".join(out["problems"]))
        self.assertIn(BRANCH, sh(origin, "git", "branch", "--list", BRANCH))


class ApartTest(unittest.TestCase):
    """S21: the code is in a repository of its own (the whole run is in _shared/test_code_apart.py)."""

    def test_S21_the_issue_stays_open_until_every_repository_it_needs_has_landed(self):
        code = merge_run.where.Code("/copies/12/web-app")
        code.home, code.place = "/home", merge_run.where.Place("/home", code, ".garura/project/issues/12", "web-app", {"platform": "github"})
        with mock.patch.object(merge_run.where, "waits", return_value=["web-app", "api"]):
            others = merge_run.other_repositories(code)
        self.assertEqual(merge_run.stays_open(code, others), "#12 stays open: its work in api has not landed yet.")
        with mock.patch.object(merge_run.where, "waits", return_value=["web-app"]):
            self.assertIsNone(merge_run.stays_open(code, merge_run.other_repositories(code)))
        self.assertEqual(merge_run.other_repositories("/one/folder"), [])

    def test_S21_the_merge_itself_closes_nothing_while_another_repository_waits(self):
        code = merge_run.where.Code("/copies/12/web-app")
        code.home, code.place = "/home", merge_run.where.Place("/home", code, ".garura/project/issues/12", "web-app", {"platform": "github"})
        pr = {"number": 7, "state": "merged", "head": "feature/12-x", "base": "main", "title": "x", "head_sha": "a" * 40, "merge_id": "b" * 40, "body": ""}
        client = mock.Mock(**{"view_pr.return_value": pr}, spec=["view_pr", "close_issue", "view_issue"])
        for waits, closes in ((["api"], False), ([], True)):
            client.reset_mock()
            client.view_issue.return_value = {"state": "open"}
            with mock.patch.object(ready_check, "git", return_value=(0, "origin", "")), mock.patch.object(merge_run.where, "waits", return_value=waits), \
                    mock.patch.object(merge_run.where, "record", return_value={"branch": "feature/12-x"}), mock.patch.object(merge_run, "how_of", return_value={}):
                out = merge_run.merge(client, "7", "squash", "12", code)
            self.assertEqual((client.close_issue.called, bool(out["stays_open"])), (closes, not closes))


class RecordTest(Repo):
    def test_S8_the_status_and_the_run_record(self):
        """S8: the status is written and kept; the run record is committed on the base and pushed."""
        issue_dir = os.path.join(self.repo, ".garura/project/issues/12")
        merge_run.status(issue_dir, "ready", ["pr=7"])
        merge_run.status(issue_dir, "merged", ["merge_id=abc"])
        with open(os.path.join(issue_dir, "checkpoint/merge-work.json")) as fh:
            data = json.load(fh)
        self.assertEqual((data["step"], data["pr"], data["merge_id"]), ("merged", "7", "abc"))
        self.merge()
        rec = ".garura/project/issues/12/evidence/merge-work-20261212-1030.md"
        write(self.repo, rec, "# merge-work run\n")
        out = merge_run.record(self.repo, rec, "12")
        self.assertTrue(out["committed"] and out["pushed"], out)
        self.assertEqual(sh(self.repo, "git", "log", "-1", "--format=%s"), "docs(runs): merge-work run for #12")
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD"), sh(self.origin, "git", "rev-parse", "main"))
        self.assertNotIn("checkpoint/merge-work.json", sh(self.repo, "git", "show", "--name-only", "--format=", "HEAD"))
        self.assert_never_forced()

    def test_S17_a_record_that_holds_a_secret_is_not_committed(self):
        self.merge()
        rec = ".garura/project/issues/12/evidence/merge-work-20261212-1030.md"
        write(self.repo, rec, 'They typed: DB_PASSWORD = "%s"\n' % ("a1B2c3D4" * 4))
        before = sh(self.repo, "git", "rev-parse", "HEAD")
        out = merge_run.record(self.repo, rec, "12")
        self.assertEqual((out["ok"], out["committed"], sh(self.repo, "git", "rev-parse", "HEAD")), (False, False, before))
        self.assertIn("looks like a secret", out["plain"])

    def test_S7_no_step_ever_force_pushes(self):
        """S7: the scripts hold no force flag at all, and no push in a full run carried one."""
        for name in ("ready_check.py", "merge_run.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotRegex(text, r'"--force|"-f"|force-with-lease')
        self.host.approve()
        self.merge()
        self.assertTrue(self.pushes)
        self.assert_never_forced()


if __name__ == "__main__":
    unittest.main()
