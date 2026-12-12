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
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import view  # noqa: E402

TODO = """# Todo

## Task 1: Store the opening hours
**Acceptance criteria:**
- [x] hours are stored
**Check:**
- [x] Tests pass: make test

## Task 2: Book a visit
**Acceptance criteria:**
- [ ] a visit is booked
**Check:**
- [ ] Tests pass: make test

## Checkpoint: after tasks 1-2
- [ ] The tests pass and the build is clean
"""
PLAN = """# Plan: bookings

Source spec: product/
Issue: #%s
Features: fn-book

## Task list
- [x] Task 1: Store the opening hours
- [ ] Task 2: Book a visit
- [ ] Checkpoint: after tasks 1-2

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


class Fake:
    """Stands in for gh. `issues` maps number to (title, state); `prs` maps branch to a raw PR."""

    def __init__(self, issues=None, prs=None, down=False):
        self.issues, self.prs, self.down, self.calls = issues or {}, prs or {}, down, []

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
            title, state = self.issues[n]
            return 0, json.dumps({"number": n, "title": title, "state": state.upper(), "body": "",
                                  "url": "u", "labels": []}), ""
        if argv[:3] == ["gh", "pr", "view"]:
            pr = self.prs.get(argv[3])
            return (0, json.dumps(pr), "") if pr else (1, "", "no pull requests found")
        return 1, "", "unexpected call %s" % argv


def raw_pr(n, state="OPEN", decision="", comments=(), head="abc123"):
    return {"number": n, "title": "t", "body": "", "url": "https://x/pull/%d" % n, "state": state,
            "isDraft": False, "mergeable": "MERGEABLE", "reviewDecision": decision, "headRefName": "b",
            "headRefOid": head, "baseRefName": "main", "mergeCommit": None,
            "comments": [{"author": {"login": "bot"}, "body": b, "createdAt": "t"} for b in comments]}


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
        self.write("tasks/plan.md", PLAN % issue)
        self.write("tasks/todo.md", TODO)
        for name, text in runs:
            self.write(".garura/project/issues/%d/runs/%s" % (issue, name), text)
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
            (self.facts(), "review-work"),
            (self.facts(pr=pr("open")), "review-work"),
            (self.facts(pr=pr("open", "stale")), "review-work"),
            (self.facts(pr=pr("open", "changes_requested")), "fix-work"),
            (self.facts(pr=pr("open", "approved")), "merge-work"),
            (self.facts(pr=pr("merged")), "validate-work"),
            (self.facts(pr=pr("merged"), validate="fail"), "fix-work"),
            (self.facts(pr=pr("merged"), validate="pass"), "learn-work"),
            (self.facts(pr=pr("merged"), validate="pass", learned=True), None),
            (self.facts(pr=pr("closed")), "review-work"),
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
    def test_tasks_from_checklist_lines(self):
        items = view.parse_tasks("- [x] Task 1: A\n- [ ] 2 B\n- [ ] Checkpoint 1: tests\n")
        self.assertEqual([(i["kind"], i["id"], i["done"]) for i in items],
                         [("task", "1", True), ("task", "2", False), ("checkpoint", None, False)])

    def test_tasks_from_the_plan_task_list_when_todo_has_blocks(self):
        items = view.parse_tasks(TODO, PLAN % 4)
        self.assertEqual([i["done"] for i in items], [True, False, False])

    def test_tasks_from_blocks_alone(self):
        items = view.parse_tasks(TODO, "")
        self.assertEqual([(i["kind"], i["done"]) for i in items],
                         [("task", True), ("task", False), ("checkpoint", False)])

    def test_open_questions(self):
        qs = view.open_questions(QUESTIONS, PLAN % 4)
        self.assertEqual(qs, ["How many clinics at launch?",
                              "How long is a slot? Proposed: 30 minutes, from the clinic page."])

    def test_latest_run_of_each_command(self):
        runs = view.latest_runs(["build-work-20261201-1000.md", "build-work-20261202-0900.md",
                                 "review-work-20261202-1100.md", "notes.md"])
        self.assertEqual(runs, {"build-work": "20261202-0900", "review-work": "20261202-1100"})
        self.assertEqual(view.last_run(runs)["command"], "review-work")


class TestCurrent(Base):
    def test_current_issue_shows_tasks_checkpoints_runs_questions_and_pr(self):
        """S5 — tasks done and open, checkpoints, the last run of each command, open questions, the PR."""
        self.branch_with_plan(42, runs=[("build-work-20261210-0900.md", "x"),
                                        ("shape-work-20261209-0800.md", "x")])
        self.write(".garura/project/issues/42/context/grounding-questions.md", QUESTIONS)
        self.write(".garura/project/issues/42/status/build-work.json", '{"step": 3}')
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

    def test_all_with_nothing_open_says_so(self):
        """S4 — empty state says so plainly."""
        code, out = self.run_view(Fake(), "all")
        self.assertEqual(code, 0)
        self.assertIn("No open issue has a branch or a plan", out)


class TestWritesNothing(Base):
    def test_no_file_no_git_change_no_tracker_write(self):
        """S1 — the view writes nothing: the tree, the git state and the tracker are as they were."""
        self.branch_with_plan(42, runs=[("build-work-20261210-0900.md", "x")])
        self.write(".garura/project/issues/42/status/build-work.json", '{"step": "done"}')
        before = tree_fingerprint(self.root)
        fake = Fake({42: ("Book a visit", "open")}, {"feature/42-bookings": raw_pr(9)})
        self.run_view(fake, "current")
        self.run_view(fake, "all")
        self.run_view(fake, "current", "--json")
        self.assertEqual(tree_fingerprint(self.root), before)
        tracker_calls = [c for c in fake.calls if c[0] == "gh"]
        self.assertTrue(tracker_calls)
        self.assertTrue(all(c[1:3] in (("issue", "view"), ("pr", "view")) for c in tracker_calls), tracker_calls)
        git_verbs = {c[1] for c in fake.calls if c[0] == "git"}
        self.assertTrue(git_verbs <= {"branch", "show", "ls-tree", "for-each-ref"}, git_verbs)


if __name__ == "__main__":
    unittest.main()
