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
                "head": BRANCH, "base": "main", "head_sha": self.head_sha(), "mergeable": self.mergeable,
                "review": self.review, "merge_id": merge_id, "comments": list(self.comments)}

    def pr_checks(self, number):
        return {"state": self.checks, "checks": [{"name": "test", "state": self.checks}]}

    def merge_pr(self, number, style="squash", sha=None):
        self.merges.append((number, style, sha))
        if self.fail == "before":
            raise tracker.HostError("merge-pr failed: HTTP 502")
        if sha and sha != self.head_sha():
            raise tracker.HostError("merge-pr failed: head moved")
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
        sh(self.repo, "git", "push", "-q", "-u", "origin", "main")
        sh(self.repo, "git", "checkout", "-q", "-b", BRANCH)
        commit(self.repo, "src/book.py", "def book():\n    return 1\n", "feat: book (#12)")
        commit(self.repo, "tasks/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n", "chore: tick")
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

    def merge(self, style="squash", issue=None):
        return merge_run.merge(self.host, BRANCH, style, issue, self.repo)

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
        commit(self.repo, "tasks/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n- [ ] Task 2: Cancel a visit\n", "chore: plan")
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
        commit(self.repo, ".garura/project/issues/7/runs/review-work-20261213-0900.md", "run\n", "docs(runs): review-work")
        sh(self.repo, "git", "push", "-q", "origin", BRANCH)
        result = self.check()
        self.assertTrue(result["ready"], result)
        # a commit that changes a run record and the code too is not a run record
        with open(os.path.join(self.repo, ".garura/project/issues/7/runs/review-work-20261213-0900.md"), "a") as fh:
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
                code, r = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--issue", "12", "--issue-dir", issue, "--repo", self.repo,
                                                 "--config", os.path.join(self.repo, ".garura/core/config.yaml")], client=self.host)
                self.assertEqual((code, r["problems"]), (0, []), r)
                with open(os.path.join(self.repo, issue, "runs", "approvals.md")) as fh:
                    self.assertIn('/merge-work, the owner: "yes, merge it"', fh.read())
                if evidence == "summary":  # the run record is committed next, and takes the approval with it
                    write(self.repo, issue + "/runs/merge-work-1.md", "# Run\n")
                    quiet(merge_run.main, ["record", "--issue-dir", issue, "--record", issue + "/runs/merge-work-1.md", "--issue", "12",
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
        out = merge_run.merge(self.host, BRANCH, "squash", None, tree)
        self.assertTrue(out["ok"], out)
        self.assertEqual(os.path.realpath(out["worktree"]), os.path.realpath(self.repo))
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD"), out["merge_id"])
        self.assertEqual(sh(tree, "git", "rev-parse", "HEAD"), out["merge_id"])

    def test_S4_the_style_comes_from_the_config(self):
        write(self.root, "config.yaml", "platform: github\nmerge-work:\n  style: merge\n")
        code, out = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--repo", self.repo,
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
        self.assertLessEqual(len(back["page"].split()), 130)
        self.assertTrue(2 <= len(back["signs"]) <= 4)
        self.assertIn("filled in after the merge", self.text(back["file"]))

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
                self.assertIn("runs/rollback.md", sh(self.repo, "git", "show", "--name-only", "--format=", "origin/main"))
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
        out = merge_run.merge(self.host, BRANCH, "squash", "12", self.repo, self.issue)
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
        commit(self.repo, "tasks/todo.md", "# Tasks\n\n- [x] Task 1: Book a visit\n", "chore: tick")
        self.client.open_pr(BRANCH, "main", "Book visits (#12)", "Patients book visits.\n\nCloses #12")
        self.approve()

    def approve(self):
        self.client.comment_pr(12, "<!-- review-work:verdict %s -->\n\n## Review: approved\n"
                               % sh(self.repo, "git", "rev-parse", BRANCH))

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
        out = merge_run.merge(self.client, BRANCH, "squash", None, self.repo)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["notes"], [ready_check.NO_REMOTE])
        self.assertEqual(sh(self.repo, "git", "rev-parse", "main"), out["merge_id"])
        self.assertEqual(sh(self.repo, "git", "branch", "--show-current"), "main")
        self.assertEqual(sh(self.repo, "git", "branch", "--list", BRANCH), "")
        self.assertEqual((out["issue"], self.client.view_issue(12)["state"]), (12, "closed"))
        rec = ".garura/project/issues/12/runs/merge-work-20261212-1030.md"
        write(self.repo, rec, "# merge-work run\n")
        saved = merge_run.record(self.repo, rec, "12")
        self.assertEqual((saved["ok"], saved["committed"], saved["pushed"]), (True, True, False))
        self.assertIn("no git remote", saved["plain"])
        self.assertTrue(merge_run.merge(self.client, BRANCH, "squash", None, self.repo)["already_merged"])

    def test_S16_a_local_merge_keeps_its_plan_with_no_remote_step_and_says_when_nothing_is_flagged(self):
        issue = ".garura/project/issues/12"
        page = merge_run.plan(self.client, BRANCH, "squash", self.repo)["rollback"]["page"]
        self.assertIn("The revert undoes all of it", page)
        self.assertNotIn("pull request", page)
        with open(os.path.join(self.repo, ".git/info/exclude"), "a") as fh:
            fh.write(issue + "/context/\n")
        code, out = quiet(merge_run.main, ["merge", "--pr", BRANCH, "--issue-dir", issue, "--repo", self.repo, "--config",
                                           os.path.join(self.repo, "none.yaml")], client=self.client)
        self.assertEqual((code, out["problems"]), (0, []), out)
        with open(os.path.join(self.repo, issue, "runs", "rollback.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("`git revert %s`" % out["merge_id"], text)
        self.assertIn("Nothing was found.", text)
        self.assertNotIn("git push", text)
        self.assertEqual(sh(self.repo, "git", "status", "--porcelain"), "")
        self.assertIn("## How", self.client.view_pr(12)["comments"][-1]["body"])

    def test_S10_rebase_lands_as_a_merge_commit_and_says_why(self):
        self.assertIn("does not rebase", merge_run.plan(self.client, BRANCH, "rebase", self.repo)["notes"][0])
        out = merge_run.merge(self.client, BRANCH, "rebase", None, self.repo)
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
        out = merge_run.merge(self.client, BRANCH, "squash", None, self.repo)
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
        out = merge_run.merge(self.client, BRANCH, "squash", None, self.repo)
        self.assertTrue(out["merged"])
        self.assertIn("push was refused", " ".join(out["problems"]))
        self.assertIn(BRANCH, sh(origin, "git", "branch", "--list", BRANCH))


class RecordTest(Repo):
    def test_S8_the_status_and_the_run_record(self):
        """S8: the status is written and kept; the run record is committed on the base and pushed."""
        issue_dir = os.path.join(self.repo, ".garura/project/issues/12")
        merge_run.status(issue_dir, "ready", ["pr=7"])
        merge_run.status(issue_dir, "merged", ["merge_id=abc"])
        with open(os.path.join(issue_dir, "status/merge-work.json")) as fh:
            data = json.load(fh)
        self.assertEqual((data["step"], data["pr"], data["merge_id"]), ("merged", "7", "abc"))
        self.merge()
        rec = ".garura/project/issues/12/runs/merge-work-20261212-1030.md"
        write(self.repo, rec, "# merge-work run\n")
        out = merge_run.record(self.repo, rec, "12")
        self.assertTrue(out["committed"] and out["pushed"], out)
        self.assertEqual(sh(self.repo, "git", "log", "-1", "--format=%s"), "docs(runs): merge-work run for #12")
        self.assertEqual(sh(self.repo, "git", "rev-parse", "HEAD"), sh(self.origin, "git", "rev-parse", "main"))
        self.assertNotIn("status/merge-work.json", sh(self.repo, "git", "show", "--name-only", "--format=", "HEAD"))
        self.assert_never_forced()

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
