#!/usr/bin/env python3
"""Tests of view.py: the current view, the all view, the fixed next-command table, the empty state,
and that nothing is written.

git runs for real in a scratch repository; the tracker is never reached: a fake runner answers
the gh calls and records each one.
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import view  # noqa: E402

TODO = """# Tasks

- [x] Task 1: Store the opening hours
- [ ] Task 2: Book a visit
- [ ] Checkpoint: after tasks 1-2
"""
PLAN = """# Plan: bookings

Source spec: .garura/product/product/
Issue: #%s
Features: fn-book

## Task 1: Store the opening hours
**Delivers:** the hours are stored.
**Depends on:** none

## Task 2: Book a visit
**Delivers:** a visit is booked.
**Depends on:** 1

## Checkpoint: after tasks 1-2
- [ ] The tests pass and the build is clean

## Open questions
- How long is a slot? Proposed: 30 minutes, from the clinic page.
"""
QUESTIONS = """- id: Q-scale-1
  question: "How many clinics at launch?"
  user_decision: null
  user_answer: null
- id: Q-scope-2
  question: "Are refunds in?"
  user_decision: out_of_scope
  user_answer: "No"
"""


def git(root, *args):
    subprocess.run(["git", "-C", root] + list(args), check=True, capture_output=True, text=True)


class TestWhoSaidIt(unittest.TestCase):
    def test_a_qa_verdict_counts_only_from_someone_who_may_write(self):
        pr = {"comments": [{"member": False, "body": "## QA verdict for #42: pass\n**Not checked:** x"}]}
        self.assertEqual((view.qa_from_comments(pr), view.qa_left_out(pr)), (None, None))


class Fake:
    """Stands in for gh. `issues` maps number to (title, state[, comments]); `prs` maps a branch to
    a raw PR; `merged` lists raw PRs the tracker finds for an issue whose branch is gone."""

    def __init__(self, issues=None, prs=None, down=False, merged=()):
        self.issues, self.prs, self.down, self.calls = issues or {}, prs or {}, down, []
        self.merged = list(merged)

    def issue(self, n):
        title, state = self.issues[n][:2]
        comments = self.issues[n][2] if len(self.issues[n]) > 2 else []
        return {"number": n, "title": title, "state": state.upper(), "body": "", "url": "u", "labels": [],
                "comments": [{"author": {"login": "qa"}, "body": b, "createdAt": "t", "authorAssociation": "MEMBER"} for b in comments]}

    def __call__(self, argv):
        if argv[0] == "git":
            done = subprocess.run(argv, capture_output=True, text=True)
            self.calls.append(("git", argv[3] if len(argv) > 3 else ""))
            return done.returncode, done.stdout, done.stderr
        self.calls.append(tuple(argv[:3]))
        if self.down:
            return 1, "", "gh: could not connect"
        if argv[:3] == ["gh", "issue", "view"]:
            n = int(argv[3])
            if n not in self.issues:
                return 1, "", "not found"
            return 0, json.dumps(self.issue(n)), ""
        if argv[:3] == ["gh", "issue", "list"]:
            return 0, json.dumps([self.issue(n) for n in sorted(self.issues, reverse=True)
                                  if self.issues[n][1] == "open"]), ""
        if argv[:3] == ["gh", "pr", "view"]:
            pr = self.prs.get(argv[3]) or next((p for p in self.merged if str(p["number"]) == argv[3]), None)
            return (0, json.dumps(pr), "") if pr else (1, "", "no pull requests found")
        if argv[:3] == ["gh", "pr", "list"]:
            return 0, json.dumps(self.merged), ""
        return 1, "", "unexpected call %s" % argv


def raw_pr(n, state="OPEN", decision="", comments=(), head="abc123"):
    return {"number": n, "title": "t", "body": "", "url": "https://x/pull/%d" % n, "state": state,
            "isDraft": False, "mergeable": "MERGEABLE", "reviewDecision": decision, "headRefName": "b",
            "headRefOid": head, "baseRefName": "main", "mergeCommit": None,
            "comments": [{"author": {"login": "bot"}, "body": b, "createdAt": "t", "authorAssociation": "MEMBER"} for b in comments]}


def tree_fingerprint(root):
    h = hashlib.sha256()
    for base, dirs, files in sorted(os.walk(root)):
        dirs.sort()
        for f in sorted(files):
            path = os.path.join(base, f)
            h.update(path.encode())
            with open(path, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "Tester")
        self.write(".garura/core/config.yaml", "platform: github\n")
        self.write("README.md", "x\n")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "init")

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def branch_with_plan(self, issue, slug="bookings", runs=(), commit=True):
        git(self.root, "checkout", "-q", "-b", "feature/%d-%s" % (issue, slug))
        self.write(".garura/project/issues/%d/specs/plan.md" % issue, PLAN % issue)
        self.write(".garura/project/issues/%d/specs/todo.md" % issue, TODO)
        for name, text in runs:
            self.write(".garura/project/issues/%d/evidence/%s" % (issue, name), text)
        if commit:
            git(self.root, "add", ".")
            git(self.root, "commit", "-q", "-m", "plan for #%d" % issue)

    def run_view(self, fake, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = view.main(list(args) + ["--repo", self.root], run=fake)
        return code, buf.getvalue()


class TestNextTable(unittest.TestCase):
    """S2 — the next command comes from the fixed table, top row first."""

    def facts(self, **kw):
        f = {"has_plan": True, "open_tasks": 0, "pr": None, "validate": None, "learned": False}
        f.update(kw)
        return f

    def test_each_row_of_the_table(self):
        pr = lambda state, review="none": {"number": 7, "state": state, "review": review, "url": "u"}
        cases = [
            (self.facts(has_plan=False), "shape-work"),
            (self.facts(open_tasks=2), "build-work"),
            (self.facts(), "merge-work"),
            (self.facts(pr=pr("open")), "merge-work"),
            (self.facts(pr=pr("open", "stale")), "merge-work"),
            (self.facts(pr=pr("open", "changes_requested")), "fix-work"),
            (self.facts(pr=pr("open", "fixed")), "merge-work"),
            (self.facts(pr=pr("open", "approved")), "merge-work"),
            (self.facts(pr=pr("merged"), validate="skipped"), "learn-work"),
            (self.facts(pr=pr("open", "accepted")), "merge-work"),
            (self.facts(pr=pr("merged")), "validate-work"),
            (self.facts(pr=pr("merged"), validate="fail"), "fix-work"),
            (self.facts(pr=pr("merged"), validate="pass"), "learn-work"),
            (self.facts(pr=pr("merged"), validate="pass", learned=True), None),
            (self.facts(pr=pr("closed")), "merge-work"),
        ]
        for facts, want in cases:
            self.assertEqual(view.next_command(facts)[0], want, facts)

    def test_open_tasks_win_over_a_pull_request(self):
        f = self.facts(open_tasks=1, pr={"number": 1, "state": "open", "review": "approved", "url": "u"})
        self.assertEqual(view.next_command(f)[0], "build-work")

    def test_review_state_reads_the_verdict_comment_and_its_commit(self):
        approved = "<!-- review-work:verdict abc123 -->\n\n## Review: approved\n"
        pr = {"state": "open", "review": "none", "head_sha": "abc123", "comments": [{"body": approved}]}
        self.assertEqual(view.review_state(pr), "approved")
        pr["head_sha"] = "def456"
        self.assertEqual(view.review_state(pr), "stale")
        pr["comments"].append({"body": "<!-- review-work:verdict def456 -->\n## Review: changes requested"})
        self.assertEqual(view.review_state(pr), "changes_requested")


class TestParsing(unittest.TestCase):
    def test_tasks_from_the_checklist_joined_with_the_plan(self):
        items, mismatches = view.parse_tasks(TODO, PLAN % 4)
        self.assertEqual([(i["kind"], i["id"], i["done"]) for i in items],
                         [("task", "1", True), ("task", "2", False), ("checkpoint", "checkpoint-1", False)])
        self.assertEqual(mismatches, [])

    def test_the_plan_blocks_are_never_read_as_ticks(self):
        """Only <specs>/todo.md says what is done; the boxes in a plan block are what to check."""
        items, _ = view.parse_tasks(TODO.replace("- [x]", "- [ ]"), (PLAN % 4).replace("- [ ]", "- [x]"))
        self.assertEqual([i["done"] for i in items], [False, False, False])

    def test_a_disagreement_is_named(self):
        items, mismatches = view.parse_tasks(TODO + "- [ ] Task 3: Cancel a visit\n", PLAN % 4)
        self.assertEqual(mismatches, ["Task 3 is in todo.md but has no block in plan.md"])

    def test_open_questions(self):
        qs = view.open_questions(QUESTIONS, PLAN % 4)
        self.assertEqual(qs, ["How many clinics at launch?",
                              "How long is a slot? Proposed: 30 minutes, from the clinic page."])

    def test_latest_run_of_each_command(self):
        runs = view.latest_runs(["build-work-20261201-1000.md", "build-work-20261202-0900.md",
                                 "review-work-20261202-1100.md", "notes.md"])
        self.assertEqual(runs, {"build-work": "20261202-0900", "review-work": "20261202-1100"})
        self.assertEqual(view.last_run(runs)["command"], "review-work")


class TestOwed(Base):
    """S8 — what a person accepted in the review is owed, and the work can go on."""

    F = {"id": "F1", "severity": "Required", "file": "a.py", "line": 3, "what": "the total is wrong"}

    def test_accepted_findings_are_owed_and_the_next_command_is_merge_work(self):
        rr = view.rr
        self.branch_with_plan(42)
        self.write(".garura/project/issues/42/specs/todo.md", TODO.replace("[ ]", "[x]"))
        git(self.root, "commit", "-qam", "done")
        head = lambda: subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        review = "<!-- review-work:verdict %s -->\n## Review: changes requested\n%s" % (
            head(), rr.pack("findings", {"findings": [self.F]}))
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": raw_pr(9, comments=[review], head=head())})
        _, out = self.run_view(fake, "current")
        self.assertIn("Next: /fix-work #42", out)
        self.assertIn("/review-work --accept", out)
        entry = {"pr": 9, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "it ships", "until": None, "findings": [self.F]}
        self.write(".garura/project/issues/42/review/accepted.md", "# Accepted\n\n%s\n" % rr.pack("accepted", entry))
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "docs(runs): F1 accepted")
        fake.prs["feature/42-bookings"] = raw_pr(9, comments=[review], head=head())
        _, out = self.run_view(fake, "current")
        self.assertIn("Next: /merge-work #42, because a person accepted every finding", out)
        self.assertIn("Owed (accepted in the review, not fixed):\n  - F1, `a.py:3`: the total is wrong. Accepted by the owner on "
                      "2026-12-13, because it ships.", out)


class TestFixed(Base):
    """S2 — after fix-work, the next command is a review again; with one finding left, it is named."""

    def test_the_findings_fixed_since_the_verdict(self):
        rr = view.rr
        self.branch_with_plan(42)
        self.write(".garura/project/issues/42/specs/todo.md", TODO.replace("[ ]", "[x]"))
        git(self.root, "commit", "-qam", "done")
        seen = subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        review = "<!-- review-work:verdict %s -->\n## Review: changes requested\n%s" % (
            seen, rr.pack("findings", {"findings": [TestOwed.F, dict(TestOwed.F, id="F2")]}))
        # the host still holds the commit that was reviewed: fix-work commits here and review-work pushes
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": raw_pr(9, comments=[review], head=seen)})
        self.assertIn("/fix-work --finding F1,F2", self.run_view(fake, "current")[1])
        git(self.root, "commit", "-q", "--allow-empty", "-m", "fix(book): right total (F1, #42)")
        _, out = self.run_view(fake, "current")
        self.assertIn("Next: /fix-work #42", out)
        self.assertIn("/fix-work --finding F2,", out)
        git(self.root, "commit", "-q", "--allow-empty", "-m", "fix(book): right total (F2, #42)")
        _, out = self.run_view(fake, "current")
        self.assertIn("Next: /merge-work #42, because the findings of the last review are fixed", out)
        self.assertIn("fixed since; not reviewed again yet", out)


class TestCurrent(Base):
    def test_current_issue_shows_tasks_checkpoints_runs_questions_and_pr(self):
        """S5 — tasks done and open, checkpoints, the last run of each command, open questions, the PR."""
        self.branch_with_plan(42, runs=[("build-work-20261210-0900.md", "x"),
                                        ("shape-work-20261209-0800.md", "x")])
        self.write(".garura/project/issues/42/context/grounding-questions.md", QUESTIONS)
        self.write(".garura/project/issues/42/checkpoint/build-work.json", '{"step": 3}')
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": raw_pr(9)})
        code, out = self.run_view(fake, "current")
        self.assertEqual(code, 0)
        self.assertIn("Issue #42: Book a visit", out)
        self.assertIn("Next: /build-work #42", out)
        self.assertIn("Tasks: 1 done, 1 open.", out)
        self.assertIn("[x] Task 1: Store the opening hours", out)
        self.assertIn("[ ] Checkpoint: after tasks 1-2", out)
        self.assertIn("build-work  20261210-0900 (status: step 3)", out)
        self.assertIn("shape-work  20261209-0800", out)
        self.assertIn("How many clinics at launch?", out)
        self.assertNotIn("Are refunds in?", out)
        self.assertIn("Pull request: #9, open, no review yet.", out)

    def test_S5_a_run_that_kept_no_record_says_so_and_the_approvals_are_shown(self):
        """S5, S8: evidence off leaves a status and the approvals; a guard that is off is owed."""
        self.branch_with_plan(42, runs=[("approvals.md", '# Approvals: #42\n\n- 2026-12-13T10:00:00Z, /shape-work, the owner: "yes, go"\n')])
        self.write(".garura/core/config.yaml", "platform: github\nchecks:\n  quality-guard: off\n")
        self.write(".garura/project/issues/42/checkpoint/shape-work.json",
                   '{"step": "started", "evidence": "off", "updated": "2026-12-13T09:58:01"}')
        _, out = self.run_view(Fake({42: ("Book a visit", "open")}), "current")
        self.assertIn("shape-work  not kept, started 2026-12-13 09:58: evidence is off, so it has no run record", out)
        self.assertNotIn("none yet.\n\nOpen", out)
        self.assertIn('Approved:\n  - the owner approved at /shape-work on 2026-12-13: "yes, go"', out)
        self.assertIn("Not checked, and owed:\n  - The quality guard was off", out)

    def test_S9_once_the_work_is_merged_the_view_says_where_its_rollback_plan_is(self):
        self.branch_with_plan(42)
        merged = raw_pr(9, state="MERGED")
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": merged})
        self.assertNotIn("Rollback plan", self.run_view(fake, "current")[1])
        self.write(".garura/project/issues/42/evidence/rollback.md", "# Rollback plan: Book a visit\n")
        self.assertIn("Rollback plan: .garura/project/issues/42/evidence/rollback.md, and on the pull request.", self.run_view(fake, "current")[1])

    def test_S11_work_that_has_begun_with_no_note_is_said_here_and_from_another_branch(self):
        fake, line = Fake({42: ("Book a visit", "open")}), "No notes are kept for #42"
        git(self.root, "checkout", "-q", "-b", "feature/42-bookings")
        self.assertNotIn(line, self.run_view(fake, "current")[1])  # nothing has begun
        self.write("book.py", "x\n")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "feat: by hand")
        self.assertIn(line, self.run_view(fake, "current")[1])
        self.write(".garura/project/issues/42/evidence/by-hand-20261224-1030.md", "- Decided: x\n")
        self.assertNotIn(line, self.run_view(fake, "current")[1])
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "notes")
        git(self.root, "checkout", "-q", "main")
        self.assertNotIn(line, self.run_view(fake, "current", "--issue", "42")[1])

    def test_a_typed_issue_on_another_branch_is_read_from_that_branch(self):
        self.branch_with_plan(42)
        git(self.root, "checkout", "-q", "main")
        fake = Fake({42: ("Book a visit", "open")})
        code, out = self.run_view(fake, "current", "--issue", "42")
        self.assertIn("Tasks: 1 done, 1 open.", out)

    def test_empty_state_says_so(self):
        """S4 — on a branch with no issue and no plan, the view says so in plain words."""
        code, out = self.run_view(Fake(), "current")
        self.assertEqual(code, 0)
        self.assertIn("There is no current issue", out)
        self.assertIn("/view-work all", out)

    def test_tracker_down_is_named_and_the_files_still_print(self):
        """S7 — a tracker that cannot be reached is named; the view prints from the files."""
        self.branch_with_plan(42)
        fake = Fake(down=True)
        code, out = self.run_view(fake, "current")
        self.assertEqual(code, 0)
        self.assertIn("Tasks: 1 done, 1 open.", out)
        self.assertIn("(title not read)", out)

    def test_same_files_print_the_same_view(self):
        """S6 — no model builds the view: the same inputs print the same text."""
        self.branch_with_plan(42)
        fake = Fake({42: ("Book a visit", "open")})
        self.assertEqual(self.run_view(fake, "current")[1], self.run_view(fake, "current")[1])


class TestMergedWork(Base):
    def test_a_merged_branch_that_is_gone_still_finds_its_pull_request(self):
        """S5 — after merge-work deletes the branch, the issue's merged pull request is found."""
        self.branch_with_plan(42)
        git(self.root, "checkout", "-q", "main")
        git(self.root, "merge", "-q", "--no-ff", "-m", "Merge #42", "feature/42-bookings")
        git(self.root, "branch", "-D", "feature/42-bookings")
        merged = dict(raw_pr(9, state="MERGED"), headRefName="feature/42-bookings", body="Closes #42")
        code, out = self.run_view(Fake({42: ("Book a visit", "open")}, merged=[merged]), "current", "--issue", "42")
        self.assertIn("Pull request: #9, merged", out)
        self.assertIn("Next: /build-work #42", out)  # one task is still open in the merged list

    def test_a_qa_verdict_on_the_issue_is_read(self):
        """S5 — validate-work posts on the issue when no pull request is open; the view reads it there."""
        self.branch_with_plan(42)
        self.write(".garura/project/issues/42/specs/todo.md", TODO.replace("- [ ]", "- [x]"))
        git(self.root, "commit", "-qam", "ticked")
        merged = dict(raw_pr(9, state="MERGED"), headRefName="feature/42-bookings", body="Closes #42")
        fake = Fake({42: ("Book a visit", "open", ["## QA verdict for #42: pass\n"])}, merged=[merged])
        code, out = self.run_view(fake, "current", "--issue", "42")
        self.assertIn("QA verdict: pass.", out)
        self.assertNotIn("not checked", out)
        self.assertIn("Next: /learn-work #42", out)
        short = "## QA verdict for #42: pass, for what was checked\n\n**Checked:** security.\n**Not checked:** the promised behaviour.\n"
        _, out = self.run_view(Fake({42: ("Book a visit", "open", [short])}, merged=[merged]), "current", "--issue", "42")
        self.assertIn("for what was checked; not checked: the promised behaviour.", out)
        # a yes given at /learn-work and a record of a run say nothing of whether it finished; the mark does, also of a run kept with another issue
        self.write(".garura/project/issues/42/evidence/approvals.md",
                   "# Approvals: #42\n\n- 2026-12-13T16:01:13Z, /learn-work, the owner: \"yes\"\n")
        self.write(".garura/project/issues/42/evidence/learn-work-20261213-1600.md", "# /learn-work, #42\n")
        _, out = self.run_view(Fake({42: ("Book a visit", "open", [short])}, merged=[merged]), "current", "--issue", "42")
        self.assertIn("Next: /learn-work #42", out)
        git(self.root, "checkout", "-q", "feature/42-bookings")  # the mark counts on the issue's branch too
        self.write(".garura/project/issues/42/evidence/learned.json", "{}\n")
        git(self.root, "add", ".garura/project/issues/42/evidence/learned.json")
        git(self.root, "commit", "-qm", "the mark")
        git(self.root, "checkout", "-q", "main")
        self.assertFalse(os.path.exists(os.path.join(self.root, ".garura/project/issues/42/evidence/learned.json")))
        _, out = self.run_view(Fake({42: ("Book a visit", "open", [short])}, merged=[merged]), "current", "--issue", "42")
        self.assertIn("Next: nothing", out)


class TestAll(Base):
    def test_all_lists_every_open_issue_with_a_branch_or_plan(self):
        """S3 — number, title, open tasks, last command run and next command, closed issues left out."""
        self.branch_with_plan(42, runs=[("build-work-20261210-0900.md", "x")])
        git(self.root, "checkout", "-q", "main")
        self.branch_with_plan(43, slug="refunds")
        git(self.root, "checkout", "-q", "main")
        git(self.root, "branch", "fix/44-typo")
        git(self.root, "branch", "feature/45-done")
        fake = Fake({42: ("Book a visit", "open"), 43: ("Refunds", "open"), 44: ("Typo", "open"),
                     45: ("Done", "closed")},
                    {"feature/43-refunds": raw_pr(11, decision="APPROVED")})
        code, out = self.run_view(fake, "all")
        self.assertEqual(code, 0)
        self.assertIn("| #42 | Book a visit | 1 | build-work (20261210-0900) | /build-work |", out)
        self.assertIn("| #43 | Refunds | 1 | none | /build-work |", out)
        self.assertIn("| #44 | Typo | no plan | none | /shape-work |", out)
        self.assertNotIn("#45", out)

    def test_all_with_the_tracker_down_prints_from_the_files(self):
        """S7 — the open-issue list cannot be read: every branch is shown, with the note."""
        self.branch_with_plan(42)
        git(self.root, "checkout", "-q", "main")
        code, out = self.run_view(Fake(down=True), "all")
        self.assertEqual(code, 0)
        self.assertIn("| #42 | (title not read) | 1 |", out)
        self.assertIn("The tracker could not be reached", out)

    def test_S10_a_product_named_shows_only_the_issues_of_that_product_and_the_current_view_names_it(self):
        """S10 — /view-work argus lists the open issues kept for that product; an issue's view says its product."""
        self.branch_with_plan(42)
        self.write(".garura/project/issues/42/checkpoint/product.json", '{"product": "argus"}')
        git(self.root, "checkout", "-q", "main")
        self.branch_with_plan(43, slug="refunds")
        self.write(".garura/project/issues/43/checkpoint/product.json", '{"product": "garura"}')
        fake = Fake({42: ("Book a visit", "open"), 43: ("Refunds", "open")})
        code, out = self.run_view(fake, "all", "--product", "argus")
        self.assertEqual(code, 0)
        self.assertIn("| #42 | Book a visit |", out)
        self.assertNotIn("#43", out)
        code, out = self.run_view(fake, "current", "--issue", "43")
        self.assertIn("Product: garura", out)
        code, out = self.run_view(Fake({42: ("Book a visit", "open")}), "all", "--product", "shop")
        self.assertIn("No open issue of the product shop", out)

    def test_all_with_nothing_open_says_so(self):
        """S4 — empty state says so plainly."""
        code, out = self.run_view(Fake(), "all")
        self.assertEqual(code, 0)
        self.assertIn("No open issue has a branch or a plan", out)


class TestWritesNothing(Base):
    def test_no_file_no_git_change_no_tracker_write(self):
        """S1 — the view writes nothing: the tree, the git state and the tracker are as they were."""
        self.branch_with_plan(42, runs=[("build-work-20261210-0900.md", "x")])
        self.write(".garura/project/issues/42/checkpoint/build-work.json", '{"step": "done"}')
        before = tree_fingerprint(self.root)
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": raw_pr(9)})
        self.run_view(fake, "current")
        self.run_view(fake, "all")
        self.run_view(fake, "current", "--json")
        self.assertEqual(tree_fingerprint(self.root), before)
        tracker_calls = [c for c in fake.calls if c[0] == "gh"]
        self.assertTrue(tracker_calls)
        self.assertTrue(all(c[1:3] in (("issue", "view"), ("issue", "list"), ("pr", "view"), ("pr", "list"))
                            for c in tracker_calls), tracker_calls)
        git_verbs = {c[1] for c in fake.calls if c[0] == "git"}
        # the last three only read, as they are called here: symbolic-ref with one name asks for it and sets nothing
        self.assertTrue(git_verbs <= {"branch", "show", "ls-tree", "for-each-ref", "rev-parse", "rev-list", "symbolic-ref"}, git_verbs)


class SeveralRepositories(unittest.TestCase):
    def test_S12_each_repository_of_the_issue_has_its_line(self):
        parts = {"api": {"branch": "feature/x", "landed": {"merge": "1"}, "request": {"number": 4}}, "web-app": {}}
        with mock.patch.object(view.where, "parts", return_value=parts), mock.patch.object(view.tasklist, "of_place", return_value=("", "- [ ] Task 2: b\n")):
            self.assertEqual(view.code_lines(".", "x"), ["api: on feature/x, request number 4, 1 of its tasks open, landed", "web-app: not started, 1 of its tasks open, not landed yet"])


if __name__ == "__main__":
    unittest.main()
