#!/usr/bin/env python3
"""One piece of work from its issue to its recorded lesson, in a project with no tracker and no
git remote; and one whose review asks for changes, settles and is accepted. Every step is the command's own script, run the way the command runs it, as a program
from the project's folder; gh and glab are replaced by programs that fail the test when called.

    python3 test_local_flow.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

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

    def test_from_the_issue_to_the_lesson(self):
        # shape-work: the issue, the branch, the plan's link
        made = self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main",
                           "--title", "Patients book visits", "--summary", "Patients book their own visits.")
        self.assertEqual((made["action"], made["issue"]["number"], made["remote"]), ("created", 1, False))
        branch = made["branch"]
        self.git("switch", "-q", "-c", branch, made["default_branch"])
        self.script("shape-work/scripts/resolve_issue.py", "mark-plan", "--issue", "1", "--branch", branch)
        self.write("tasks/plan.md", PLAN)
        self.write("tasks/todo.md", "- [x] Task 1: Book a visit\n")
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
        record = os.path.join(self.repo, ".garura", "project", "issues", "1", "runs", "review-work-20261213-0900.md")
        os.makedirs(os.path.dirname(record), exist_ok=True)
        with open(record, "w") as fh:
            fh.write("# review-work, issue 1: approved\n")
        self.commit("docs(runs): review-work run for #1")

        # merge-work: ready, merged, tidied, recorded
        self.assertTrue(self.script("merge-work/scripts/ready_check.py", "check", "--pr", "1")["ready"])
        merged = self.script("merge-work/scripts/merge_run.py", "merge", "--pr", "1", "--issue", "1")
        self.assertEqual((merged["ok"], merged["merge_id"]), (True, self.git("rev-parse", "main")))
        self.assertIn("no git remote", merged["notes"][0])
        self.assertEqual(self.git("branch", "--format=%(refname:short)"), "main")
        read = self.script("_shared/tracker.py", "view-issue", "--number", "1", "--comments")["issue"]
        self.assertEqual(read["state"], "closed")
        self.assertIn("tasks/plan.md", read["body"])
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
        self.assertEqual(got["problems"], [])
        self.assertLessEqual({"commit", "task", "review", "qa"}, {e["kind"] for e in got["evidence"]})
        uat = self.script("learn-work/scripts/record_uat.py", "--issue", "1", "--issue-dir",
                          ".garura/project/issues/1", "--words", "Signed off: I booked a visit", "--by", "Dev",
                          "--despite", "none")
        self.assertTrue(uat["posted"])

        # fix-work files its defect as the next local issue
        bug = self.script("fix-work/scripts/fix_run.py", "file-issue", "--title", "Booked twice", "--body", "Twice.")
        self.assertEqual((bug["issue"]["number"], bug["issue"]["type"]), (2, "Bug"))
        self.assertEqual(self.script("fix-work/scripts/fix_run.py", "read-issue", "--issue", "2")["issue"]["labels"], ["bug"])
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")


    def review(self, work, findings, scan, earlier=(), want=0):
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
            "--floor", put("floor.json", {"ok": True, "findings": []}), "--quality", quality, "--criteria", "fn-book-visit/criterion-1",
            "--inputs", os.path.join(inputs, "inputs.json"), "--issue", "1", "--head", head, "--reviewer-model", "a", "--builder-model", "b",
            "--depth-file", put("depth.json", {"depth": "light", "highest": "light", "parts": {}}), "--out", os.path.join(work, "review.json"),
            "--comment-out", comment)
        self.script("review-work/scripts/merge_findings.py", "post", "--comment", comment, "--head", head, "--pr", "1", "--status",
                    issue + "/status/review-work.json")
        return result

    def test_a_review_settles_and_a_person_accepts_what_is_left(self):
        """Two must-fix findings: one is fixed, one is accepted, and the work merges with it still owed."""
        self.script("shape-work/scripts/resolve_issue.py", "resolve", "--branch", "main", "--title", "Patients book visits",
                    "--summary", "Patients book their own visits.")
        self.write(".gitignore", ".garura/project/issues/*/status/\n.garura/project/issues/*/context/\n")
        self.commit("chore: ignore")
        self.git("switch", "-q", "-c", "feature/1-book", "main")
        self.write("tasks/plan.md", PLAN)
        self.write("tasks/todo.md", "- [x] Task 1: Book a visit\n")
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
        self.assertTrue(self.script("merge-work/scripts/merge_run.py", "merge", "--pr", "1", "--issue", "1")["ok"])
        uat = self.script("learn-work/scripts/record_uat.py", "--issue", "1", "--issue-dir", issue, "--words",
                          "Signed off: I booked a visit", "--by", "Dev", "--despite", "none")
        self.assertIn("F2, `book.py:6`", uat["body"])
        self.assertFalse(os.path.exists(self.called), "a command called gh or glab")


if __name__ == "__main__":
    unittest.main()
