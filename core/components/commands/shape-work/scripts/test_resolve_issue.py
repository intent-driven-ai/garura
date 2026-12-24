#!/usr/bin/env python3
"""Tests for resolve_issue.py. The tracker is always a fake: no test reaches gh or glab.

    python3 test_resolve_issue.py

Each test names the scenario of reference/ice.md it checks (S1, S2, S10).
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
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import resolve_issue as ri  # noqa: E402
import tracker  # noqa: E402


class FakeTracker:
    """A tracker in memory that records every call."""

    def __init__(self, issues=(), can_edit_body=True):
        self.issues = {i["number"]: dict(i, body=i.get("body", "")) for i in issues}
        self.calls = []
        self.can_edit_body = can_edit_body

    def view_issue(self, number, comments=False):
        self.calls.append(("view-issue", number))
        return self.issues.get(int(number))

    def find_issues(self, query):
        self.calls.append(("find-issues", query))
        return [i for i in self.issues.values() if i["state"] == "open"]

    def create_issue(self, title, body):
        self.calls.append(("create-issue", title))
        number = max(self.issues or [0]) + 1
        self.issues[number] = {"number": number, "title": title, "state": "open", "body": body, "url": None}
        return self.issues[number]

    def edit_issue_body(self, number, body):
        if not self.can_edit_body:
            raise tracker.Unsupported("edit-issue-body")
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
        self.assertIn("specs/plan.md", body)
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
        self.assertEqual(link, "[.garura/project/issues/12/specs/plan.md](https://github.com/acme/clinic/blob/feature/12-t/.garura/project/issues/12/specs/plan.md)"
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
        self.assertIn("/-/blob/feature/12-t/.garura/project/issues/12/specs/plan.md", link)
        self.assertEqual(ri.mark_plan(t, 12, link)["action"], "comment")


class TestCommitDocs(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("README.md", "start\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "start")
        self.git("checkout", "-qb", "feature/7-the-work")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True,
                              check=True).stdout

    def write(self, rel, text="x\n"):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def test_S16_the_models_and_designs_files_are_committed_as_one_commit(self):
        for rel in (".garura/product/product/_index.yaml", ".garura/product/product/a/b.md", ".garura/product/arch/DESIGN.md", ".garura/product/ux/flow.md",
                    ".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/adr/001-choice.md"):
            self.write(rel)
        before = self.git("rev-list", "--count", "HEAD").strip()
        result = ri.commit_docs(self.root, 7)
        self.assertEqual(result["action"], "committed", result)
        self.assertEqual(len(result["files"]), 6)
        self.assertEqual(int(self.git("rev-list", "--count", "HEAD")), int(before) + 1)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("log", "-1", "--format=%s").strip(),
                         "docs: the product model and the design for #7")
        self.assertNotIn("Co-Authored", self.git("log", "-1", "--format=%B"))

    def test_S16_the_earlier_commands_run_records_and_questions_go_in_the_same_commit(self):
        """specify-product runs before any issue exists, so its record sits under _unfiled."""
        for rel in (".garura/product/product/a.md", ".garura/project/issues/_unfiled/evidence/specify-product-20261213-0900.md",
                    ".garura/project/issues/_unfiled/context/grounding-questions.md", ".garura/project/issues/_unfiled/context/corrections/specify-product.md"):
            self.write(rel)
        result = ri.commit_docs(self.root, 7)
        self.assertEqual(result["action"], "committed", result)
        self.assertEqual(len(result["files"]), 4)
        self.write(".garura/project/issues/_unfiled/context/other.md")   # not a record: stops
        self.assertEqual(ri.commit_docs(self.root, 7)["action"], "stop")

    def test_S16_a_persons_corrections_outlive_the_worktree_they_were_said_in(self):
        import shutil
        import tempfile
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        tree, rel = os.path.join(folder, "wt"), ".garura/project/issues/7/context/corrections/design-ux.md"
        self.git("worktree", "add", "-q", "-b", "feature/7-again", tree)
        os.makedirs(os.path.dirname(os.path.join(tree, rel)))
        with open(os.path.join(tree, rel), "w", encoding="utf-8") as fh:
            fh.write('- 2026-12-20 10:00, on the last page: "Bigger buttons."\n')
        self.assertEqual(ri.commit_docs(tree, 7)["files"], [rel])
        self.git("worktree", "remove", tree)  # git refuses this while anything is uncommitted
        self.assertIn("Bigger buttons.", self.git("show", "feature/7-again:" + rel))

    def test_S16_a_changed_tracked_file_and_a_deleted_one_are_committed_too(self):
        self.write(".garura/product/product/a.md")
        self.write(".garura/product/arch/old.md")
        self.git("add", "-A")
        self.git("commit", "-qm", "earlier")
        self.write(".garura/product/product/a.md", "changed\n")
        os.remove(os.path.join(self.root, ".garura/product/arch", "old.md"))
        result = ri.commit_docs(self.root, 7)
        self.assertEqual(result["action"], "committed", result)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_S16_any_other_uncommitted_file_stops_and_is_named_and_nothing_is_committed(self):
        self.write(".garura/product/product/a.md")
        self.write("src/app.py")
        before = self.git("rev-parse", "HEAD")
        result = ri.commit_docs(self.root, 7)
        self.assertFalse(result["ok"])
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["others"], ["src/app.py"])
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertIn(".garura/", self.git("status", "--porcelain"))

    def test_S16_a_file_git_ignores_is_not_in_the_way(self):
        self.write(".gitignore", ".garura/project/issues/*/checkpoint/\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "ignore")
        self.write(".garura/project/issues/7/checkpoint/shape-work.json", "{}")
        self.write(".garura/product/product/a.md")
        self.assertEqual(ri.commit_docs(self.root, 7)["action"], "committed")

    def test_S16_a_document_that_holds_a_secret_is_not_committed(self):
        self.write(".garura/product/arch/DESIGN.md", 'The database: `DB_PASSWORD = "%s"`\n' % ("a1B2c3D4" * 4))
        before = self.git("rev-parse", "HEAD")
        result = ri.commit_docs(self.root, 7)
        self.assertEqual((result["ok"], self.git("rev-parse", "HEAD")), (False, before))
        self.assertIn(".garura/product/arch/DESIGN.md looks like a secret", result["reason"])
        self.assertNotIn("a1B2c3D4", json.dumps(result))

    def test_S16_a_clean_tree_commits_nothing(self):
        before = self.git("rev-parse", "HEAD")
        self.assertEqual(ri.commit_docs(self.root, 7), {"ok": True, "action": "none"})
        self.assertEqual(self.git("rev-parse", "HEAD"), before)

    def test_S16_never_commits_on_the_default_branch(self):
        self.git("checkout", "-q", "main")
        self.write(".garura/product/product/a.md")
        result = ri.commit_docs(self.root, 7)
        self.assertFalse(result["ok"])
        self.assertIn(".garura/", self.git("status", "--porcelain"))

    def test_S16_the_command_line_prints_json_and_exits_1_on_a_stop(self):
        self.write("src/app.py")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ri.main(["x", "commit-docs", "--issue", "7", "--root", self.root])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue())["action"], "stop")


class TestSwitch(unittest.TestCase):
    """S2: a script, never a skill, puts the work on its branch."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        subprocess.run(["git", "init", "-q", "-b", "main", self.root], check=True)
        subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", "init"], check=True)

    def branch(self):
        return subprocess.run(["git", "-C", self.root, "branch", "--show-current"], capture_output=True, text=True).stdout.strip()

    def test_S2_the_branch_is_cut_from_the_default_branch_and_found_again_later(self):
        subprocess.run(["git", "-C", self.root, "switch", "-q", "-c", "other"], check=True)
        cut = ri.switch(self.root, "feature/12-book-visits", default_branch="main", pull=False)
        self.assertEqual((cut["ok"], cut["action"], self.branch()), (True, "cut", "feature/12-book-visits"))
        subprocess.run(["git", "-C", self.root, "switch", "-q", "main"], check=True)
        self.assertEqual(ri.switch(self.root, "feature/12-book-visits", default_branch="main", pull=False)["action"], "switched")
        self.assertEqual(ri.switch(self.root, "feature/12-book-visits", on_branch=True)["action"], "stayed")

    def test_S2_a_name_outside_the_rules_cuts_nothing(self):
        out = ri.switch(self.root, "Feature/12 book", default_branch="main", pull=False)
        self.assertEqual((out["ok"], self.branch()), (False, "main"))

    def test_S14_with_no_remote_the_pull_is_skipped(self):
        self.assertFalse(ri.switch(self.root, "feature/3-x", default_branch="main", pull=False)["pulled"])

    def test_S1_with_no_title_the_title_and_summary_come_from_the_products_own_words(self):
        os.makedirs(os.path.join(self.root, ".garura/product/product"))
        with open(os.path.join(self.root, ".garura/product/product/README.md"), "w", encoding="utf-8") as fh:
            fh.write("# Clinic bookings\n\nPatients book and cancel their own visits.\nNobody phones.\n\n## Intents\n- bi-1\n")
        self.assertEqual(ri.from_product(self.root), ("Clinic bookings", "Patients book and cancel their own visits. Nobody phones."))

    def test_S1_S23_with_several_products_the_title_comes_from_the_one_the_work_is_on(self):
        for name, head in (("clinic", "# Clinic bookings\n\nPatients book visits.\n"), ("pharmacy", "# Pharmacy\n\nOrders.\n")):
            os.makedirs(os.path.join(self.root, ".garura/product/product", name))
            with open(os.path.join(self.root, ".garura/product/product", name, "README.md"), "w", encoding="utf-8") as fh:
                fh.write(head)
        self.assertEqual(ri.from_product(self.root, "pharmacy"), ("Pharmacy", "Orders."))
        self.assertEqual(ri.from_product(self.root), (None, None))  # none named: no product's words are taken


class TestCommandLine(unittest.TestCase):
    """The real client is the shared tracker client; its own cases live in _shared/test_tracker.py."""

    def test_S1_the_cli_uses_the_injected_tracker(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ri.main(["x", "resolve", "--issue", "12", "--config", "/nonexistent"], client=FakeTracker(OPEN))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["issue"]["number"], 12)

    def test_S14_with_no_remote_the_issue_is_a_local_file_and_the_answer_says_there_is_nothing_to_pull(self):
        """S14: the real client in a repository with no remote: one local issue, found again, marked."""
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        subprocess.run(["git", "init", "-q", "-b", "trunk", root], check=True)
        subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q",
                        "--allow-empty", "-m", "init"], check=True)
        config = os.path.join(root, ".garura/core/config.yaml")

        def call(*args):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ri.main(["x"] + list(args) + ["--config", config])
            return code, json.loads(out.getvalue())
        code, made = call("resolve", "--title", "Patients book visits", "--summary", "Patients book online.")
        self.assertEqual((code, made["action"], made["issue"]["number"]), (0, "created", 1))
        self.assertEqual((made["remote"], made["default_branch"]), (False, "trunk"))
        self.assertTrue(os.path.isfile(os.path.join(root, ".garura/project/issues/1/specs/issue.md")))
        code, again = call("resolve", "--title", "Patients book visits", "--summary", "x")
        self.assertEqual((again["action"], again["issue"]["number"]), ("found", 1))
        code, _ = call("mark-plan", "--issue", "1", "--branch", made["branch"])
        code, read = call("resolve", "--issue", "1")
        self.assertIn("`.garura/project/issues/1/specs/plan.md` on the branch `feature/1-patients-book-visits`", read["issue"]["body"])


if __name__ == "__main__":
    unittest.main()
