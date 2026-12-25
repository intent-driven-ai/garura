#!/usr/bin/env python3
"""left_behind.py and ready_check.py need: what is committed before a review, and whether one is needed.

    python3 test_left_behind.py

Git is real, and the tracker is the local one; nothing reaches a host.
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
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import left_behind as lb  # noqa: E402
import ready_check  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402

PLAN = ("# Plan\nIssue: #9\n\n## Task 1: Book a visit\n**Covers:** fn-book/criterion-1\n**Files likely touched:** src/book.py, web/pages/\n\n"
        "## Task 2: Cancel a visit\n**Covers:** fn-book/criterion-2\n**Files likely touched:** src/cancel.py\n")
ISSUE = ".garura/project/issues/9"
BRANCH = "feature/9-book"


class Base(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.put("README.md", "clinic\n")
        self.put("notes/todo.txt", "call the bank\n")
        self.save("start")
        self.git("switch", "-q", "-c", BRANCH)
        self.put(ISSUE + "/specs/plan.md", PLAN)
        self.put("src/util.py", "x = 1\n")
        self.save("feat: book")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, check=True).stdout.strip()

    def put(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)

    def text(self, path):
        with open(os.path.join(self.root, path), encoding="utf-8") as fh:
            return fh.read()

    def save(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def run_it(self, do, *more):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = lb.main([do, "--issue-dir", ISSUE, "--repo", self.root] + (["--base", "main"] if do == "sort" else []) + list(more))
        return code, json.loads(out.getvalue())


class Sort(Base):
    def test_S17_nothing_uncommitted_is_nothing_to_say(self):
        code, out = self.run_it("sort")
        self.assertEqual((code, out["work"], out["unsure"], out["ask"]), (0, [], [], False))

    def test_S17_what_belongs_to_the_work_is_grouped_by_task_documents_plan_and_records(self):
        for path in ("src/book.py", "tests/test_book.py", "web/pages/day.tsx", "src/cancel.py", "src/util.py", ".garura/product/product/fn-book.md",
                     ".garura/product/arch/DESIGN.md", ".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/adr/001-x.md", ISSUE + "/specs/todo.md", ISSUE + "/evidence/build-work-1.md",
                     ISSUE + "/context/merge-work/plan.json", ISSUE + "/checkpoint/build-work.json"):
            self.put(path, "y = 2\n")
        code, out = self.run_it("sort")
        self.assertEqual((code, out["unsure"], out["secret"]), (0, [], []), out)
        groups = {(g["kind"], g["task"]): g["files"] for g in out["groups"]}
        self.assertEqual(groups, {
            ("documents", None): [".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/DESIGN.md", ".garura/product/arch/adr/001-x.md", ".garura/product/product/fn-book.md"],
            ("plan", None): [ISSUE + "/specs/todo.md"], ("code", "1"): ["src/book.py", "tests/test_book.py", "web/pages/day.tsx"],
            ("code", "2"): ["src/cancel.py"], ("code", None): ["src/util.py"], ("records", None): [ISSUE + "/evidence/build-work-1.md"]})

    def test_S17_a_file_nobody_can_place_gets_a_proposed_answer_and_what_it_rests_on(self):
        self.put("notes/todo.txt", "call the bank today\n")
        self.put("src/rooms.py", "r = 1\n")
        self.put("debug.log", "x\n")
        code, out = self.run_it("sort")
        self.assertEqual((code, out["ask"], out["work"]), (0, True, []))
        self.assertEqual({u["file"]: u["answer"] for u in out["unsure"]},
                         {"notes/todo.txt": "leave out", "src/rooms.py": "commit", "debug.log": "ignore"})
        self.assertTrue(all(u["rests_on"] for u in out["unsure"]))

    def test_S17_a_secret_stops_the_run_by_its_name_or_its_words_and_is_never_shown(self):
        key = "-----BEGIN " + "RSA PRIVATE KEY-----\nabc"
        for path, text in ((".env", "A=1\n"), ("config/.env.production", "A=1\n"), ("src/book.py", "T = 'gh" + "p_" + "a" * 36 + "'\n"), ("deploy.pem", key),
                           ("src/cancel.py", 'password = "correct-horse-battery"\n')):
            self.put(path, text)
            code, out = self.run_it("sort")
            self.assertEqual(code, 1, path)
            self.assertIn("%s looks like a secret" % path, out["plain"])
            self.assertNotIn("a" * 36, json.dumps(out))
            self.assertNotIn("correct-horse", json.dumps(out))
            os.remove(os.path.join(self.root, path))
        self.put(".env.example", "A=\n")
        self.put("src/book.py", "password = os.environ['DB_PASSWORD']\n")
        self.assertEqual(self.run_it("sort")[1]["secret"], [])

    def test_S17_more_secrets_are_found_and_an_example_file_is_no_alarm(self):
        key = "a1B2c3D4" * 4
        for path, text in (("src/book.py", 'DB_PASSWORD = "%s"\n' % key), ("prod.env", "PORT=1\n"), (".envrc", "use nix\n"), ("live.tfvars", "a = 1\n"),
                           ("src/pay.py", 'K = "sk_' + "live_" + key + '"\n'), (".aws/credentials", "x\n"), ("compose.yml", "  - DB_PASSWORD=%s\n" % key)):
            self.put(path, text)
            code, out = self.run_it("sort")
            self.assertEqual((code, [s["file"] for s in out["secret"]], out["unsure"]), (1, [path], []), path)
            self.assertNotIn(key, json.dumps(out))
            os.remove(os.path.join(self.root, path))
        self.put(".env.example", "DB_PASSWORD=\nAPI_KEY=your-key\n")
        self.put(".npmrc", "save-exact=true\n")
        self.assertEqual(self.run_it("sort")[1]["secret"], [])

    def test_S17_a_secret_that_is_deleted_may_land(self):
        self.put("prod.env", "PORT=1\n")
        self.save("oops")
        os.remove(os.path.join(self.root, "prod.env"))
        self.assertEqual(self.run_it("sort")[1]["secret"], [])

    def test_S17_sorting_again_after_the_answer_keeps_the_first_result_unless_there_is_something_new_to_ask(self):
        out = os.path.join(self.root, ISSUE, "context/merge-work/left.json")
        self.put("stranger.txt", "mine\n")
        self.put("other.txt", "mine\n")
        self.run_it("sort", "--out", out)
        os.utime(out, (1000, 1000))
        self.put(ISSUE + "/context/merge-work/files/answer.json", "{}")
        os.remove(os.path.join(self.root, "other.txt"))
        again = self.run_it("sort", "--out", out)[1]
        self.assertEqual((os.path.getmtime(out), again["answered"], [u["file"] for u in again["unsure"]]), (1000, True, ["stranger.txt"]))
        self.put("new.txt", "nobody was asked about it\n")
        again = self.run_it("sort", "--out", out)[1]
        self.assertGreater(os.path.getmtime(out), 1000)
        self.assertFalse(again["answered"])

    def test_S17_uncommitted_files_on_the_base_stop_the_run(self):
        self.git("switch", "-q", "main")
        self.put("src/book.py", "x = 2\n")
        code, out = self.run_it("sort")
        self.assertEqual(code, 1)
        self.assertIn("You are on main", out["plain"])


class Aside(Base):
    def leave(self):
        self.put("notes/todo.txt", "call the bank today\n")
        self.put("stranger.txt", "mine\n")
        self.git("add", "stranger.txt")
        os.remove(os.path.join(self.root, "README.md"))
        self.assertEqual(self.run_it("aside", "--unsure")[0], 0)

    def test_S17_what_is_left_out_cleans_the_tree_and_comes_back_as_it_was(self):
        self.leave()
        self.assertEqual(self.git("status", "--porcelain", "--", ".", ":!.garura"), "")
        self.assertEqual(self.run_it("check")[0], 0)
        self.assertEqual(self.run_it("back")[0], 0)
        self.assertEqual((self.text("notes/todo.txt"), self.text("stranger.txt")), ("call the bank today\n", "mine\n"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "README.md")))
        code, out = self.run_it("check")
        self.assertEqual((code, out["left"], out["kept"]), (0, [], ["README.md", "notes/todo.txt", "stranger.txt"]))
        self.put("other.txt", "x\n")
        self.assertIn("other.txt", self.run_it("check")[1]["plain"])

    def test_S17_a_file_the_merge_changed_too_is_never_written_over(self):
        self.leave()
        self.put("notes/todo.txt", "someone else's line\n")
        self.git("add", "notes/todo.txt")
        self.git("commit", "-q", "-m", "other")
        code, out = self.run_it("back")
        self.assertEqual((code, out["stayed"], self.text("notes/todo.txt")), (1, ["notes/todo.txt"], "someone else's line\n"))
        self.assertIn("Your copy is in", out["plain"])
        self.assertEqual(self.text(ISSUE + "/context/merge-work/aside/files/notes/todo.txt"), "call the bank today\n")

    def test_S17_what_the_person_changed_again_meanwhile_is_kept_and_both_places_are_named(self):
        self.leave()
        self.put("notes/todo.txt", "a newer thought\n")  # edited again, not committed
        self.put("README.md", "clinic, again\n")         # it was deleted, and is written anew
        code, out = self.run_it("back")
        self.assertEqual((code, out["back"], sorted(out["stayed"])), (1, ["stranger.txt"], ["README.md", "notes/todo.txt"]))
        self.assertEqual(self.text("notes/todo.txt"), "a newer thought\n")
        self.assertEqual(self.text("README.md"), "clinic, again\n")
        kept = ISSUE + "/context/merge-work/aside/files/notes/todo.txt"
        self.assertEqual(self.text(kept), "call the bank today\n")
        self.assertIn(kept, out["plain"])
        self.assertIn("notes/todo.txt", out["plain"])

    def test_S17_a_file_deleted_again_or_meanwhile_breaks_nothing(self):
        self.leave()
        for path in ("README.md", "notes/todo.txt"):
            os.remove(os.path.join(self.root, path))
        code, out = self.run_it("back")
        self.assertEqual((code, out["back"], out["stayed"]), (1, ["README.md", "stranger.txt"], ["notes/todo.txt"]), out)
        self.assertFalse(os.path.exists(os.path.join(self.root, "notes/todo.txt")))

    def test_S17_setting_a_file_aside_twice_loses_neither_copy(self):
        self.leave()
        self.put("notes/todo.txt", "a newer thought\n")
        self.assertIn("notes/todo.txt", self.run_it("sort")[1]["stayed"])  # the next run says it, too
        self.run_it("aside", "--files", "notes/todo.txt")
        folder = os.path.join(self.root, ISSUE, "context/merge-work/aside/files/notes")
        self.assertEqual(sorted(open(os.path.join(folder, n)).read() for n in os.listdir(folder)), ["a newer thought\n", "call the bank today\n"])
        out = self.run_it("back")[1]
        self.assertEqual((out["back"], out["stayed"], self.text("notes/todo.txt")), (["notes/todo.txt"], ["notes/todo.txt"], "a newer thought\n"))

    def test_S17_a_link_comes_back_as_a_link(self):
        os.symlink("README.md", os.path.join(self.root, "stranger-link"))
        self.run_it("aside", "--unsure")
        self.assertFalse(os.path.lexists(os.path.join(self.root, "stranger-link")))
        self.run_it("back")
        self.assertEqual(os.readlink(os.path.join(self.root, "stranger-link")), "README.md")

    def test_S17_a_run_that_broke_off_gives_the_files_back_when_the_next_one_starts(self):
        self.leave()
        out = self.run_it("sort")[1]
        self.assertEqual(sorted(out["put_back"]), ["README.md", "notes/todo.txt", "stranger.txt"])
        self.assertEqual(sorted(u["file"] for u in out["unsure"]), ["README.md", "notes/todo.txt", "stranger.txt"])


class CommitAndAsk(Base):
    """S17: the work is committed by script in its groups, and the question about the rest is written by script."""

    def sort_to_file(self):
        return self.run_it("sort", "--out", os.path.join(self.root, ISSUE, "context", "merge-work", "left.json"))

    def subjects(self):
        return self.git("log", "--format=%s", "main..HEAD").splitlines()

    def test_S17_each_group_is_one_commit_by_rule_and_only_its_files_are_staged(self):
        for path in ("src/book.py", "tests/test_book.py", "src/cancel.py", ".garura/product/arch/DESIGN.md", ISSUE + "/specs/todo.md"):
            self.put(path, "y = 2\n")
        self.put("notes/todo.txt", "call the bank today\n")
        self.sort_to_file()
        code, out = self.run_it("commit")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.subjects()[:4], ["feat: task 2, Cancel a visit (#9)", "feat: task 1, Book a visit (#9)",
                                               "docs(plan): the plan and the task list (#9)", "docs: the product model, the design and the changelog of the work (#9)"])
        self.assertIn("notes/todo.txt", self.git("status", "--porcelain"))  # nobody placed it, so it is not committed
        self.assertNotIn("Co-Authored-By", self.git("log", "-1", "--format=%B"))

    def test_S17_what_the_person_said_to_commit_or_ignore_is_done_and_a_secret_stops_it_all(self):
        self.put("src/book.py", "y = 2\n")
        self.put("notes/todo.txt", "call the bank today\n")
        self.put("debug.log", "x\n")
        self.sort_to_file()
        code, out = self.run_it("commit", "--files", "notes/todo.txt", "--ignore", "debug.log")
        self.assertEqual(code, 0, out)
        self.assertIn("chore: the files the person put into this work (#9)", self.subjects())
        self.assertIn("/debug.log", self.text(".gitignore"))
        self.assertEqual(self.git("status", "--porcelain", "--", ".", ":!%s/context" % ISSUE), "")  # the run's own folder is ignored in a project
        self.put("src/cancel.py", "T = 'gh" + "p_" + "a" * 36 + "'\n")
        self.sort_to_file()
        before = self.subjects()
        code, out = self.run_it("commit")
        self.assertEqual((code, out["ok"], self.subjects()), (1, False, before))
        self.assertNotIn("gh" + "p_", json.dumps(out))

    def test_S17_the_question_is_one_short_paragraph_a_file_that_stop_page_accepts(self):
        import stop_page
        self.put("notes/todo.txt", "call the bank today\n")
        self.put("debug.log", "x\n")
        self.sort_to_file()
        code, out = self.run_it("ask")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.root, out["draft"]), encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(stop_page.check_files(text, out["files"])["errors"], [])
        self.assertIn("I propose to leave it out", text)


class Need(Base):
    """S18: does this head still have to be reviewed?"""

    F = {"id": "F1", "severity": "Required", "file": "src/util.py", "line": 1, "what": "wrong", "sources": ["code-reviewer"]}

    def setUp(self):
        super().setUp()
        self.put(".garura/core/config.yaml", "platform: local\n")
        self.save("chore: config")
        self.client = tracker.Tracker({"platform": "local", "root": self.root})

    def ask(self):
        return ready_check.need(self.client, None, self.root, os.path.join(self.root, ISSUE))

    def open(self):
        self.client.open_pr(BRANCH, "main", "Book", "Closes #9")

    def verdict(self, value, *findings):
        self.client.comment_pr(9, "<!-- review-work:verdict %s -->\n## Review: %s\n%s" % (
            self.git("rev-parse", "HEAD"), value, rr.pack("findings", {"findings": list(findings)})))

    def test_S18_with_no_pull_request_or_no_verdict_it_needs_a_review(self):
        self.assertEqual((self.ask()["review"], self.ask()["pr"]), (True, None))
        self.open()
        self.assertTrue(self.ask()["review"])
        self.assertIn("Nobody has reviewed it yet", self.ask()["why"])

    def test_S18_an_approved_head_is_not_reviewed_again_and_a_later_commit_is(self):
        self.open()
        self.verdict("approved")
        out = self.ask()
        self.assertEqual((out["review"], out["changes"]), (False, False))
        self.assertIn("already approved this exact commit", out["why"])
        self.put(ISSUE + "/evidence/review-work-1.md", "run\n")
        self.save("docs(runs): review")
        self.assertFalse(self.ask()["review"])  # run records leave the verdict standing
        self.put("src/util.py", "x = 2\n")
        self.save("fix: x")
        self.assertTrue(self.ask()["review"])
        self.assertIn("out of date", self.ask()["why"])

    def test_S19_a_head_whose_review_asks_for_changes_is_not_reviewed_again_until_it_changes(self):
        self.open()
        self.verdict("changes requested", self.F)
        out = self.ask()
        self.assertEqual((out["review"], out["changes"], out["to_fix"]), (False, True, ["F1"]))
        self.client.comment_pr(9, rr.pack("accepted", {"pr": 9, "by": "the owner", "at": "2026-12-13T10:00:00Z", "why": "later", "until": None,
                                                       "findings": [self.F]}))
        out = self.ask()
        self.assertEqual((out["review"], out["changes"]), (False, False))
        self.assertIn("was accepted", out["why"])

    def test_S9_a_change_that_landed_already_needs_no_review(self):
        self.open()
        self.client.merge_pr(9, "squash")
        self.assertTrue(self.ask()["already_merged"])
        self.git("switch", "-q", "main")
        self.git("branch", "-D", BRANCH)
        self.assertEqual((self.ask()["already_merged"], self.ask()["review"]), (True, False))


class ApartTest(unittest.TestCase):
    def test_a_file_of_garura_is_never_committed_into_the_teams_repository(self):
        with tempfile.TemporaryDirectory() as home:
            folder, code = ".garura/project/issues/12", lb.where.Code("/copies/12/web-app")
            code.home, code.place = home, lb.where.Place(home, code, folder, "web-app", {"platform": "github"})
            os.makedirs(os.path.join(home, folder, "context/merge-work"))
            with open(os.path.join(home, folder, "context/merge-work/left.json"), "w", encoding="utf-8") as fh:
                json.dump({"ok": True, "branch": "fix/x", "groups": [{"kind": "code", "task": None, "files": [".claude/skills/fix-work/SKILL.md"]}]}, fh)
            with mock.patch.object(lb, "git") as git, mock.patch.object(lb.secret_check, "refusal", return_value=None), \
                    mock.patch.object(lb.where.garura_install, "read", return_value={".claude/skills/fix-work/SKILL.md"}):
                said = lb.commit_work(code, folder)
            self.assertIn("holds files of Garura", said["plain"])
            self.assertFalse(said["ok"] or git.called)


if __name__ == "__main__":
    unittest.main()
