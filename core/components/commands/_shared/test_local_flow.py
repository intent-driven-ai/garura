#!/usr/bin/env python3
"""One piece of work from its issue to its recorded lesson, in a project with no tracker and no
git remote; one whose review asks for changes, settles and is accepted; and one whose findings fix-work
fixes on the pull request's branch before a second review approves; and merge-work from uncommitted files to a
clean base, with a review that approves and with one that asks for changes. Every step is the command's own script, run the way the command runs it, as a program
from the project's folder; gh and glab are replaced by programs that fail the test when called.

    python3 test_local_flow.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_manifest_support import ANALYSIS  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = os.path.dirname(HERE)
OPEN_PR = os.path.join(os.path.dirname(COMMANDS), "skills", "open-pr", "scripts", "open_pr.py")
PLAN = ("# Plan: Patients book visits\n\nSource spec: product/\nIssue: #1\n\n## Task 1: Book a visit\n"
        "**Covers:** fn-book-visit/criterion-1\n**Check:**\n- [ ] booked\n")


class LocalFlow(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.repo = os.path.join(self.root, "clinic")
        self.called = os.path.join(self.root, "called")
        bin_dir = os.path.join(self.root, "bin")
        os.makedirs(bin_dir)
        for name in ("gh", "glab"):
            path = os.path.join(bin_dir, name)
            with open(path, "w") as fh:
                fh.write('#!/bin/sh\necho "%s $*" >> "%s"\nexit 1\n' % (name, self.called))
            os.chmod(path, 0o755)
        self.env = dict(os.environ, PATH=bin_dir + os.pathsep + os.environ["PATH"])
        os.makedirs(self.repo)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")
        self.write(".garura/core/config.yaml", "platform: local\ntrackers:\n  work:\n    platform: local\n")
        self.commit("chore: start")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args), capture_output=True, text=True,
                              check=True).stdout.strip()

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def script(self, path, *args, want=0):
        done = subprocess.run([sys.executable, os.path.join(COMMANDS, path)] + list(args), cwd=self.repo,
                              env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, want, "%s\n%s\n%s" % (path, done.stdout, done.stderr))
        try:
            return json.loads(done.stdout.strip().splitlines()[-1])
        except ValueError:
            return done.stdout

    def test_a_fix_with_no_plan_and_no_task_list_is_reviewed(self):
        """#1155: /fix-work leaves neither, and /review-work goes on from the fix's commit and the reported defect."""
        self.git("switch", "-q", "-c", "fix/1-the-link-never-expires")
        self.write(".garura/project/issues/1/context/fix-work/report.md", "The link never expires.\n")
        self.write(".garura/project/issues/1/context/fix-work/analysis.json", json.dumps({"feature": {"id": "fn-reset", "criterion": "A link ends after an hour"}}))
        self.write(".gitignore", "context/\n")
        self.write("link.py", "HOURS = 1\n")
        self.commit("fix(link): a reset link ends after an hour\n\nThe age was never set, and nothing asked for it.\n\nIssue: #1")
        ready = self.script("review-work/scripts/precheck.py", "--todo", ".garura/project/issues/1/specs/todo.md")
        self.assertEqual((ready["ok"], ready["fix"], ready["ahead"]), (True, True, 1))
        body = os.path.join(self.root, "body.md")
        said = self.script("review-work/scripts/pr_body.py", "--issue", "1", "--merge-base", ready["merge_base"], "--plan", ".garura/project/issues/1/specs/plan.md",
                           "--todo", ".garura/project/issues/1/specs/todo.md", "--out", body)
        self.assertEqual((said["title"], said["criteria"], said["features"]), ("A reset link ends after an hour (#1)", [], ["fn-reset"]))
        with open(body) as fh:
            self.assertEqual(fh.read(), "## What this fixes\n\n- A reset link ends after an hour. The age was never set, and nothing asked for it.\n\n"
                                        "## What the product promises\n\n- `fn-reset`: A link ends after an hour\n\nCloses #1\n")
        out = os.path.join(self.root, "inputs")
        got = self.script("review-work/scripts/reviewer_inputs.py", "--merge-base", ready["merge_base"], "--out-dir", out, "--issue-dir", ".garura/project/issues/1")
        self.assertTrue(got["ok"])
        with open(os.path.join(out, "defect.md")) as fh:
            self.assertEqual(fh.read(), "The link never expires.\n")
        self.assertIn("Tasks: none, because a fix has no plan.", self.script("view-work/scripts/view.py", "current"))
        # work with a plan still needs its task list, and so does a branch that is no fix
        self.git("switch", "-q", "-c", "feature/2-a-map")
        self.assertIn("todo.md", self.script("review-work/scripts/precheck.py", "--todo", ".garura/project/issues/2/specs/todo.md", want=2)["error"])

    def test_a_fix_with_no_plan_is_as_deep_as_what_it_touches(self):
        self.write(".garura/project/issues/1/context/fix-work/report.md", "The list is not sorted.\n")
        sys.path.insert(0, HERE)
        import depth
        self.assertIsNone(depth.risks_of("review-work", ".garura/project/issues/1", self.repo)[depth.DEFECT])
        self.write(".garura/project/issues/1/context/fix-work/report.md", "Anyone can sign in with an old password.\n")
        self.assertTrue(depth.risks_of("review-work", ".garura/project/issues/1", self.repo)[depth.DEFECT])

    def test_from_the_issue_to_the_lesson(self):
        # shape-work: the issue, the branch, the plan's link
        made = self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main",
                           "--title", "Patients book visits", "--summary", "Patients book their own visits.")
        self.assertEqual((made["action"], made["issue"]["number"], made["remote"]), ("created", 1, False))
        branch = made["branch"]
        self.git("switch", "-q", "-c", branch, made["default_branch"])
        self.script("shape-work/scripts/resolve_issue.py", "mark-plan", "--issue", "1", "--branch", branch)
        self.write(".garura/project/issues/1/specs/plan.md", PLAN)
        self.write(".garura/project/issues/1/specs/todo.md", "- [x] Task 1: Book a visit\n")
        self.write("book.py", "print('booked')\n")
        self.commit("feat(book): book a visit (#1)")

        # review-work: the checks, the local pull request, the verdict
        ready = self.script("review-work/scripts/precheck.py")
        self.assertEqual((ready["base"], ready["base_ref"]), ("main", "main"))
        work = os.path.join(self.root, "work")
        os.makedirs(work)
        body, out = os.path.join(work, "body.md"), os.path.join(work, "pr.json")
        title = self.script("review-work/scripts/pr_body.py", "--issue", "1", "--out", body)["title"]
        pr = self.script(OPEN_PR, "open", "--title", title, "--base", "main", "--body-file", body, "--out", out)
        self.assertEqual((pr["action"], pr["number"], pr["on_target"], pr["pushed"]), ("opened", 1, True, False))
        self.assertIn("no git remote", pr["note"])
        verdict = os.path.join(work, "comment.md")
        with open(verdict, "w") as fh:
            fh.write("<!-- review-work:verdict %s -->\n\n## Review: approved\n" % ready["head"])
        self.assertTrue(self.script("review-work/scripts/merge_findings.py", "post", "--comment", verdict, "--head",
                                    ready["head"], "--pr", "1", "--status", os.path.join(work, "review.json"))["posted"])
        self.assertEqual(self.git("status", "--porcelain"), "")     # the tracker's files are not the work's
        self.assertIn("Next: /merge-work #1", self.script("view-work/scripts/view.py", "current"))

        # review-work's last step commits its run record after the verdict; the approval must stand (merge-work S11)
        record = os.path.join(self.repo, ".garura", "project", "issues", "1", "evidence", "review-work-20261213-0900.md")
        os.makedirs(os.path.dirname(record), exist_ok=True)
        with open(record, "w") as fh:
            fh.write("# review-work, issue 1: approved\n")
        self.commit("docs(runs): review-work run for #1")

        # merge-work: ready, merged, tidied, recorded
        merged = self.land()
        self.assertEqual((merged["ok"], merged["merge_id"]), (True, self.git("rev-parse", "main~1")))  # its rollback plan follows it
        self.assertIn("no git remote", merged["notes"][0])
        self.assertEqual(self.git("branch", "--format=%(refname:short)"), "main")
        read = self.script("_shared/tracker.py", "view-issue", "--number", "1", "--comments")["issue"]
        self.assertEqual(read["state"], "closed")
        self.assertIn(".garura/project/issues/1/specs/plan.md", read["body"])
        found = self.script("_shared/tracker.py", "find-prs", "--issue", "1")["prs"]
        self.assertEqual([(p["number"], p["state"], p["merge_id"]) for p in found], [(1, "merged", merged["merge_id"])])

        # validate-work posts on the issue; learn-work reads the merge and records the sign-off
        qa = os.path.join(work, "qa.md")
        with open(qa, "w") as fh:
            fh.write("## QA verdict for #1: pass\n")
        posted = self.script("validate-work/scripts/verdict.py", "post", "--comment", qa, "--issue", "1",
                             "--branch", "main", "--stop", "off")
        self.assertEqual((posted["posted"], posted["on"]), (True, "issue"))
        self.assertIn("Next: /learn-work #1", self.script("view-work/scripts/view.py", "current", "--issue", "1"))
        lessons = os.path.join(work, "lessons.json")
        self.script("learn-work/scripts/collect_lessons_input.py", "--issue", "1", "--out", lessons)
        with open(lessons) as fh:
            got = json.load(fh)
        self.assertEqual(len(got["problems"]), 1, got["problems"])  # the merge is read; only the questions and corrections were not kept
        self.assertIn("No short-term context was kept for #1", got["problems"][0])
        self.assertLessEqual({"commit", "task", "file"}, {e["kind"] for e in got["evidence"]})  # the verdicts are no fact a lesson may rest on
        uat = self.script("learn-work/scripts/record_uat.py", "--issue", "1", "--issue-dir",
                          ".garura/project/issues/1", "--words", "Signed off: I booked a visit", "--by", "Dev",
                          "--despite", "none")
        self.assertTrue(uat["posted"])

        # fix-work files its defect as the next local issue
        bug = self.script("fix-work/scripts/fix_run.py", "file-issue", "--title", "Booked twice", "--body", "Twice.")
        self.assertEqual((bug["issue"]["number"], bug["issue"]["type"]), (2, "Bug"))
        self.assertEqual(self.script("fix-work/scripts/fix_run.py", "read-issue", "--issue", "2")["issue"]["labels"], ["bug"])
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")


    def review(self, work, findings, scan, earlier=(), want=0, floor=()):
        """One light review by the command's own scripts; the code reviewer's answer is given."""
        def put(name, data):
            with open(os.path.join(work, name), "w") as fh:
                json.dump(data, fh)
            return os.path.join(work, name)
        issue, inputs = ".garura/project/issues/1", os.path.join(work, "inputs")
        base, head = self.git("merge-base", "main", "HEAD"), self.git("rev-parse", "HEAD")
        got = self.script("review-work/scripts/reviewer_inputs.py", "--merge-base", base, "--criteria", "fn-book-visit/criterion-1",
                          "--pr", "1", "--issue-dir", issue, "--out-dir", inputs, want=want)
        if want:
            return got
        quality = put("findings.json", {"findings": scan, "errors": []})
        self.script("review-work/scripts/reviewer_inputs.py", "--hints", quality, "--out-dir", inputs)
        comment = os.path.join(work, "comment.md")
        result = self.script(
            "review-work/scripts/merge_findings.py", "merge", "--code", put("code.json", {"findings": findings, "earlier": list(earlier)}),
            "--floor", put("floor.json", {"ok": not floor, "findings": list(floor)}), "--quality", quality, "--criteria", "fn-book-visit/criterion-1",
            "--inputs", os.path.join(inputs, "inputs.json"), "--issue", "1", "--head", head, "--reviewer-model", "a", "--builder-model", "b",
            "--depth-file", put("depth.json", {"depth": "light", "highest": "light", "parts": {}}), "--out", os.path.join(work, "review.json"),
            "--comment-out", comment)
        self.script("review-work/scripts/merge_findings.py", "post", "--comment", comment, "--head", head, "--pr", "1", "--status",
                    issue + "/checkpoint/review-work.json")
        return result

    def test_a_review_settles_and_a_person_accepts_what_is_left(self):
        """Two must-fix findings: one is fixed, one is accepted, and the work merges with it still owed."""
        self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main", "--title", "Patients book visits",
                    "--summary", "Patients book their own visits.")
        self.write(".gitignore", ".garura/project/issues/*/checkpoint/\n.garura/project/issues/*/context/\n")
        self.commit("chore: ignore")
        self.git("switch", "-q", "-c", "feature/1-book", "main")
        self.write(".garura/project/issues/1/specs/plan.md", PLAN)
        self.write(".garura/project/issues/1/specs/todo.md", "- [x] Task 1: Book a visit\n")
        self.write("book.py", "def book(day):\n    return day\n\n\ndef refund(x):\n    return x * 2\n")
        self.write("uv.lock", 'upload-time = "2026"\n')
        self.commit("feat(book): book a visit (#1)")
        work = os.path.join(self.root, "work")
        os.makedirs(work)
        body = os.path.join(work, "body.md")
        self.script("review-work/scripts/pr_body.py", "--issue", "1", "--out", body)
        self.script(OPEN_PR, "open", "--title", "Patients book visits", "--base", "main", "--body-file", body, "--out",
                    os.path.join(work, "pr.json"))

        wrong = [{"severity": "Required", "axis": "correctness", "file": "book.py", "line": 2, "what": "a past day is booked", "fix": "refuse it"},
                 {"severity": "Required", "axis": "correctness", "file": "book.py", "line": 6, "what": "the refund is paid twice", "fix": "pay once"}]
        scan = [{"standard_id": "SEC-06", "severity": "P1", "file": "book.py", "line": 4, "evidence": "upload"}]
        first = self.review(work, wrong, [dict(scan[0], line=40)])
        self.assertEqual((first["verdict"], first["must_fix"]), ("changes-requested", ["F1", "F2"]))
        self.assertIn("/review-work --accept", self.script("view-work/scripts/view.py", "current"))
        self.assertTrue(self.review(work, [], [], want=1)["nothing_new"])

        # one is fixed; the reviewer now also finds a point on lines that did not change
        self.write("book.py", "def book(day):\n    return day or None\n\n\ndef refund(x):\n    return x * 2\n" + "\n" * 30 + "NAME = 1\n")
        self.commit("fix(book): refuse a past day (#1)")
        second = self.review(work, [{"severity": "Required", "axis": "readability", "file": "tasks.py", "line": 1, "what": "two names for one thing"}],
                             [], [{"id": "F1", "fixed": True}, {"id": "F2", "fixed": False}])
        self.assertEqual((second["fixed"], second["must_fix"]), (["F1"], ["F2"]))
        self.assertEqual(second["counts"]["Optional"], 1)

        # merge-work names it; "approved" accepts nothing; naming it does, and the merge goes on
        issue = ".garura/project/issues/1"
        ready = self.script("merge-work/scripts/ready_check.py", "check", "--pr", "1", "--issue-dir", issue, want=1)
        self.assertEqual((ready["needs_acceptance"], [f["id"] for f in ready["must_fix"]]), (True, ["F2"]))
        self.assertFalse(self.script("merge-work/scripts/merge_run.py", "merge", "--pr", "1", "--issue", "1", want=1)["merged"])
        run = os.path.join(work, "run.json")
        for words, want in (("approved", 1), ("accept F2 because refunds are switched off until spring", 0)):
            with open(run, "w") as fh:
                json.dump({"stops": [{"answer": words}]}, fh)
            self.script("_shared/accept_findings.py", "--pr", "1", "--issue", "1", "--issue-dir", issue, "--from-stop", run,
                        "--out", os.path.join(work, "accept.json"), want=want)
        self.assertTrue(self.script("merge-work/scripts/ready_check.py", "check", "--pr", "1", "--issue-dir", issue)["ready"])
        seen = self.script("view-work/scripts/view.py", "current")
        self.assertIn("Next: /merge-work #1", seen)
        self.assertIn("F2, `book.py:6`: the refund is paid twice. Accepted by Dev", seen)
        self.assertTrue(self.land()["ok"])
        uat = self.script("learn-work/scripts/record_uat.py", "--issue", "1", "--issue-dir", issue, "--words",
                          "Signed off: I booked a visit", "--by", "Dev", "--despite", "none")
        self.assertIn("F2, `book.py:6`", uat["body"])
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")

    def land(self, issue=".garura/project/issues/1"):
        """merge-work's last steps: the ready check of this head, the person's yes, and the merge."""
        folder = issue + "/context/merge-work"
        self.script("merge-work/scripts/ready_check.py", "check", "--pr", "1", "--issue-dir", issue, "--out", folder + "/ready.json")
        self.write(folder + "/run.json", json.dumps({"stops": [{"answer": "yes, merge it", "on": "2026-12-13T10:00:00Z", "by": "Dev"}]}))
        return self.script("merge-work/scripts/merge_run.py", "merge", "--pr", "1", "--issue", "1", "--issue-dir", issue)

    def finished_but_uncommitted(self):
        """The task is built and ticked, its files are not committed, and a file of someone else lies beside them."""
        self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main", "--title", "Patients book visits",
                    "--summary", "Patients book their own visits.")
        self.write(".gitignore", ".garura/project/issues/*/checkpoint/\n.garura/project/issues/*/context/*/\n")
        self.commit("chore: ignore")
        self.git("switch", "-q", "-c", "feature/1-book", "main")
        self.write(".garura/project/issues/1/specs/plan.md", PLAN.replace("**Check:**", "**Files likely touched:** book.py\n**Check:**"))
        self.write(".garura/project/issues/1/specs/todo.md", "- [ ] Task 1: Book a visit\n")
        self.commit("chore(plan): tasks for #1")
        self.write(".garura/project/issues/1/specs/todo.md", "- [x] Task 1: Book a visit\n")
        self.write("book.py", "def book(day):\n    return day\n")
        self.write("test_book.py", "from book import book\n\n\ndef test_book():\n    assert book(1) == 1\n")
        self.write("wishes.txt", "a bigger desk\n")
        work = os.path.join(self.root, "work")
        os.makedirs(work)
        return ".garura/project/issues/1", work

    def land_up_to_the_review(self, issue, work, findings):
        """merge-work's steps 1 to 4: place and commit the files, review, and the ready check."""
        merge = "merge-work/scripts/"
        left = self.script(merge + "left_behind.py", "sort", "--issue-dir", issue)
        self.assertEqual([(u["file"], u["answer"]) for u in left["unsure"]], [("wishes.txt", "leave out")])
        self.assertEqual({g["kind"]: g["files"] for g in left["groups"]}, {"code": ["book.py", "test_book.py"], "plan": [".garura/project/issues/1/specs/todo.md"]})
        self.script(merge + "left_behind.py", "check", "--issue-dir", issue, want=1)
        self.script(merge + "left_behind.py", "aside", "--issue-dir", issue, "--files", "wishes.txt")
        for group in left["groups"]:
            self.git("add", "--", *group["files"])
            self.git("commit", "-qm", "feat(book): book a visit" if group["kind"] == "code" else "chore(plan): tick task 1")
        self.assertTrue(self.script(merge + "left_behind.py", "check", "--issue-dir", issue)["ok"])
        need = self.script(merge + "ready_check.py", "need", "--issue-dir", issue)
        self.assertEqual((need["review"], need["pr"]), (True, None))
        # what /review-work does: the checks, the pull request, the review and its record
        self.assertTrue(self.script("review-work/scripts/precheck.py")["ok"])
        body = os.path.join(work, "body.md")
        self.script("review-work/scripts/pr_body.py", "--issue", "1", "--out", body)
        self.script(OPEN_PR, "open", "--title", "Patients book visits", "--base", "main", "--body-file", body, "--out",
                    os.path.join(work, "pr.json"))
        result = self.review(work, findings, [])
        self.write(issue + "/evidence/review-work-20261213-0900.md", "# review-work\n")
        self.commit("docs(runs): review-work run for #1")
        return result, self.script(merge + "ready_check.py", "need", "--issue-dir", issue)

    def test_merge_work_takes_uncommitted_work_to_a_clean_base_with_one_yes(self):
        """The task's files are committed, a stranger's is left out, the review approves, one yes, merged and clean."""
        issue, work = self.finished_but_uncommitted()
        result, need = self.land_up_to_the_review(issue, work, [])
        self.assertEqual((result["verdict"], need["review"], need["changes"]), ("approve", False, False))
        self.assertIn("already approved this exact commit", need["why"])
        merge = "merge-work/scripts/"
        self.assertTrue(self.script(merge + "ready_check.py", "check", "--pr", "1", "--issue-dir", issue, "--out",
                                    issue + "/context/merge-work/ready.json")["ready"])
        plan = self.script(merge + "merge_run.py", "plan", "--pr", "1", "--issue-dir", issue)
        self.assertIn("No one audited its security apart", plan["nobody_checked"][0])
        self.assertIn("## How to roll it back", plan["rollback"]["page"])
        self.write(issue + "/context/merge-work/run.json", json.dumps({"evidence": "off", "stops": [
            {"answer": "yes, merge it", "on": "2026-12-13T10:00:00Z", "by": "the owner"}]}))
        merged = self.script(merge + "merge_run.py", "merge", "--pr", "1", "--issue", "1", "--issue-dir", issue)
        self.assertEqual((merged["ok"], merged["problems"]), (True, []))
        self.assertEqual(self.git("status", "--porcelain"), "")  # the stranger's file is still aside
        self.assertEqual(self.script(merge + "left_behind.py", "back", "--issue-dir", issue)["back"], ["wishes.txt"])
        after = self.script(merge + "left_behind.py", "check", "--issue-dir", issue)
        self.assertEqual((after["ok"], after["kept"]), (True, ["wishes.txt"]))
        self.assertEqual(self.git("status", "--porcelain"), "?? wishes.txt")
        self.assertEqual(self.git("branch", "--format=%(refname:short)"), "main")
        landed = self.git("ls-files").splitlines()
        for path in ("book.py", "test_book.py", issue + "/evidence/approvals.md", issue + "/evidence/rollback.md"):
            self.assertIn(path, landed)
        self.assertNotIn("wishes.txt", landed)
        with open(os.path.join(self.repo, issue, "evidence", "rollback.md"), encoding="utf-8") as fh:
            self.assertIn("git revert %s" % merged["merge_id"], fh.read())
        seen = self.script("view-work/scripts/view.py", "current", "--issue", "1")
        self.assertIn("Rollback plan: %s/evidence/rollback.md, and on the pull request." % issue, seen)
        self.assertIn("Next: /validate-work #1", seen)
        again = self.script(merge + "ready_check.py", "need", "--issue-dir", issue)  # a second run only tidies up
        self.assertEqual((again["already_merged"], again["review"]), (True, False))
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")

    def test_merge_work_stops_when_the_review_asks_for_changes(self):
        """Nothing lands, nothing is fixed, the next command is named, and the stranger's file is back."""
        issue, work = self.finished_but_uncommitted()
        before = self.git("rev-parse", "main")
        result, need = self.land_up_to_the_review(issue, work, [{"severity": "Required", "axis": "correctness", "file": "book.py", "line": 2,
                                                                 "what": "a past day is booked", "fix": "refuse it"}])
        self.assertEqual((result["verdict"], need["review"], need["changes"], need["to_fix"]), ("changes-requested", False, True, ["F1"]))
        head, merge = self.git("rev-parse", "HEAD"), "merge-work/scripts/"
        ready = self.script(merge + "ready_check.py", "check", "--pr", "1", "--issue-dir", issue, want=1)
        self.assertEqual((ready["ready"], [f["id"] for f in ready["must_fix"]]), (False, ["F1"]))
        refused = self.script(merge + "merge_run.py", "merge", "--pr", "1", "--issue", "1", "--issue-dir", issue, want=1)
        self.assertIn("F1 must be fixed or accepted by a person first", refused["plain"])
        self.script(merge + "left_behind.py", "back", "--issue-dir", issue)
        self.assertEqual((self.git("rev-parse", "main"), self.git("rev-parse", "HEAD")), (before, head))
        self.assertEqual(self.git("status", "--porcelain"), "?? wishes.txt")
        self.assertFalse(os.path.exists(os.path.join(self.repo, issue, "evidence", "rollback.md")))
        self.assertIn("/fix-work --finding F1", self.script("view-work/scripts/view.py", "current"))
        # once it is fixed, the head is a new one and is reviewed again
        self.write("book.py", "def book(day):\n    return day or None\n")
        self.git("add", "book.py")
        self.git("commit", "-qm", "fix(book): refuse a past day (F1, #1)")
        self.assertTrue(self.script(merge + "ready_check.py", "need", "--issue-dir", issue)["review"])
        self.assertIn("Next: /merge-work #1", self.script("view-work/scripts/view.py", "current"))

    def finding(self, fid, kind, subject, proofs, tests=(), scope=()):
        """One finding through fix-work's own scripts, on the branch under review, to its commit."""
        issue, fix = ".garura/project/issues/1", "fix-work/scripts/"
        w = issue + "/context/fix-work"
        took = self.script(fix + "findings.py", "take", "--finding", fid, "--issue-dir", issue)
        self.assertEqual((took["kind"], took["branch"]), (kind, "feature/1-book"))
        self.write(w + "/run.json", json.dumps({"command": "fix-work", "started": time.time() - 1, "sessions": [], "stops": [], "skips": []}))  # a run of its own
        if kind == "bar":
            self.write(w + "/stop-draft.md", "# Approve: the bar comes back\n\n## What you approve\nCoverage is 90 again.\n\n## What changed since last time\nFirst time.\n\n"
                       "## Assumptions that matter most\nNone.\n\n## Open questions\nNone.\n\n## Full files\n- [the promise](.garura/product/product/book.md)\n")
            self.script("_shared/stop_page.py", "--command", "fix-work", "--issue-dir", issue, "--draft", w + "/stop-draft.md")
            self.script("_shared/run_check.py", "stop", "--command", "fix-work", "--issue-dir", issue, "--answer", "yes, approved")
        proofs(w, fix)
        check = ["--restored", w + "/checks/restore.json"] if kind == "bar" else ["--analysis", w + "/analysis.json", "--tests-snapshot", w + "/snap.json"]
        self.script(fix + "check_scope.py", "check", "--start-head", took["start_head"], "--issue", "1", "--work", w, *check)
        if kind != "bar":
            self.script("_shared/floor_guard.py", "--start-head", took["start_head"], "--bar", "fixed")
        self.script(fix + "run_tests.py", "--cmd", "python3 -m unittest discover -s tests -t .", "--expect", "pass", "--log", w + "/checks/suite.log")
        self.write(issue + "/evidence/fix-work-20261213-10000%s.md" % fid[1:], "# fix-work, %s of pull request #1\n" % fid)
        self.commit("%s (%s, #1)" % (subject, fid))
        more = (["--tests"] + list(tests) if tests else []) + (["--scope"] + list(scope) if scope else [])
        self.script(fix + "fix_run.py", "check-commit", "--start-head", took["start_head"], "--issue", "1", "--finding", fid, *more)

    def test_fix_it_after_a_review_works_to_the_merge(self):
        """Wrong behaviour, a missing test and a lowered bar: fixed on the branch under review, approved, merged."""
        self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main", "--title", "Patients book visits",
                    "--summary", "Patients book their own visits.")
        self.write(".gitignore", "__pycache__/\n.garura/project/issues/*/checkpoint/\n.garura/project/issues/*/context/\n")
        self.write(".garura/product/product/_index.yaml", "features:\n  - {id: fn-book-visit, stage: confirmed, page: book.md}\n")
        self.write(".garura/product/product/book.md", "# Feature: Book\n\n- A refund is paid once\n- Must never: a past day is booked\n")
        self.write("setup.cfg", "[coverage:report]\nfail_under = 90\n")
        self.commit("chore: the project")
        self.git("switch", "-q", "-c", "feature/1-book", "main")
        self.write(".garura/project/issues/1/specs/plan.md", PLAN)
        self.write(".garura/project/issues/1/specs/todo.md", "- [x] Task 1: Book a visit\n")
        self.write("book.py", "def book(day):\n    if day < 0:\n        raise ValueError('a past day')\n    return day\n\n\ndef refund(x):\n    return x * 2\n")
        self.write("tests/__init__.py", "")
        head = "import unittest\nimport book\n\n\nclass T(unittest.TestCase):\n"
        self.write("tests/test_book.py", head + "    def test_book(self):\n        self.assertEqual(book.book(1), 1)\n")
        self.write("setup.cfg", "[coverage:report]\nfail_under = 50\n")
        self.commit("feat(book): book a visit (#1)")
        work = os.path.join(self.root, "work")
        os.makedirs(work)
        body = os.path.join(work, "body.md")
        self.script("review-work/scripts/pr_body.py", "--issue", "1", "--out", body)
        self.script(OPEN_PR, "open", "--title", "Patients book visits", "--base", "main", "--body-file", body, "--out",
                    os.path.join(work, "pr.json"))
        hits = self.script("_shared/floor_guard.py", "--base", self.git("merge-base", "main", "HEAD"), want=1)["findings"]
        first = self.review(work, [
            {"severity": "Required", "axis": "correctness", "file": "book.py", "line": 8, "what": "a refund is paid twice", "fix": "pay it once"},
            {"severity": "Required", "axis": "tests", "file": "tests/test_book.py", "line": 6, "criterion": "fn-book-visit/criterion-1",
             "what": "no test fails when a past day is booked"}], [], floor=hits)
        self.assertEqual((first["verdict"], first["must_fix"]), ("changes-requested", ["F1", "F2", "F3"]))
        self.assertIn("/fix-work --finding F1,F2,F3", self.script("view-work/scripts/view.py", "current"))

        picked = self.script("fix-work/scripts/findings.py", "pick", "--typed", "fix it")
        self.assertEqual([(f["id"], f["kind"]) for f in picked["findings"]], [("F1", "behaviour"), ("F2", "test"), ("F3", "bar")])
        self.assertTrue(picked["on_branch"])
        about = {"feature": {"id": "fn-book-visit"}, "sources": [{"part": "cause", "source": "book.py"}]}

        def analysed(w, fix, data, tests, builder=None):
            seven = {k: ANALYSIS[k] for k in ("title", "approve", "expectations", "context", "history", "approach", "blast_radius", "assumptions")}
            intent = {"changes": False, "which": "fn-book-visit", "page": "book.md", "words": data["feature"]["criterion"], "says": "It stays."}
            self.write(w + "/analysis.json", json.dumps(dict(about, **seven, intent=intent, **data)))
            self.script(fix + "check_analysis.py", "--analysis", w + "/analysis.json", "--parts", w + "/parts", "--report", w + "/report.md")
            self.script("_shared/analysis.py", "page", "--command", "fix-work", "--issue-dir", ".garura/project/issues/1")
            self.script("_shared/run_check.py", "stop", "--command", "fix-work", "--issue-dir", ".garura/project/issues/1", "--answer", "yes, approved")

        def behaviour(w, fix):
            analysed(w, fix, {
                "outcome": "fix", "summary": "Too much money goes back.", "scope": [{"file": "book.py", "change": "the amount goes back as it is"}],
                "reproduction": {"steps": ["ask for 5 back"], "command": "python3", "seen": "10", "expected": "5", "reproduced": True},
                "location": {"file": "book.py"}, "cause": {"what": "the amount is doubled", "why": "a factor nobody asked for stands in it"},
                "feature": {"id": "fn-book-visit", "criterion": "A refund is paid once"}},
                "## Steps to reproduce\n- Ask for 5 back.\n\n## Wrong result\n10\n\n## Right result\n5\n", "## Cause\nDoubled.\n\n## Scope\n- book.py\n")
            self.write("tests/test_refund.py", head + "    def test_once(self):\n        self.assertEqual(book.refund(5), 5)\n")
            run = ["--cmd", "python3 -m unittest tests.test_refund", "--log", w + "/checks/x.log"]
            self.script(fix + "run_tests.py", *run, "--expect", "fail")
            self.script(fix + "check_scope.py", "snapshot", "--files", "tests/test_refund.py", "--out", w + "/snap.json")
            self.write("book.py", "def book(day):\n    if day < 0:\n        raise ValueError('a past day')\n    return day\n\n\ndef refund(x):\n    return x\n")
            self.script(fix + "run_tests.py", *run, "--expect", "pass")

        def missing_test(w, fix):
            analysed(w, fix, {
                "outcome": "test", "summary": "Nothing holds the promise.", "scope": [],
                "guarded": {"file": "book.py", "line": 2, "from": "if day < 0:", "to": "if False:"},
                "feature": {"id": "fn-book-visit", "criterion": "Must never: a past day is booked"}},
                "## What to do\nBook yesterday.\n\n## Right result\nIt is refused.\n")
            self.write("tests/test_past.py", head + "    def test_past(self):\n        with self.assertRaises(ValueError):\n            book.book(-1)\n")
            proof = self.script(fix + "guard_check.py", "--analysis", w + "/analysis.json", "--cmd", "python3 -m unittest tests.test_past",
                                "--log-dir", w + "/checks", "--out", w + "/checks/guard.json")
            self.assertEqual((proof["green"], proof["broken"]), ("passed", "failed"))
            self.script(fix + "check_scope.py", "snapshot", "--files", "tests/test_past.py", "--out", w + "/snap.json")

        def lowered_bar(w, fix):
            self.assertTrue(self.script(fix + "restore_bar.py", "--finding", w + "/finding.json", "--out", w + "/checks/restore.json")["clean"])

        self.finding("F1", "behaviour", "fix(book): pay a refund once", behaviour, ["tests/test_refund.py"], ["book.py"])
        self.assertIn("/fix-work --finding F2,F3", self.script("view-work/scripts/view.py", "current"))
        self.assertIn("already fixed it", self.script("fix-work/scripts/findings.py", "pick", "--typed", "--finding F1", want=1)["plain"])
        self.finding("F2", "test", "fix(book): a test holds that no past day is booked", missing_test, ["tests/test_past.py"])
        self.finding("F3", "bar", "fix(book): the coverage bar stands at 90 again", lowered_bar, scope=["setup.cfg"])
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "HEAD"), "feature/1-book")
        self.assertIn("Next: /merge-work #1, because the findings of the last review are fixed", self.script("view-work/scripts/view.py", "current"))

        second = self.review(work, [], [], [{"id": "F1", "fixed": True}, {"id": "F2", "fixed": True}])
        self.assertEqual((second["verdict"], second["fixed"]), ("approve", ["F1", "F2", "F3"]))
        self.assertIn("Next: /merge-work #1", self.script("view-work/scripts/view.py", "current"))
        self.assertTrue(self.land()["ok"])
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")


if __name__ == "__main__":
    unittest.main()
