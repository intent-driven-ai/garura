#!/usr/bin/env python3
"""Tests for hand_out.py and check_work.py: one session for a group, and nothing lands unchecked.

    python3 test_hand_out.py
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_work  # noqa: E402
import copies  # noqa: E402
import hand_out  # noqa: E402
import test_work_list as base  # noqa: E402

NOTES = """# clinic

## Checks

- `test -f a.txt`
- `grep -q ready state.txt`

## Standing yeses

- 2026-12-24: "push without asking, but ask me before every merge"

## How work lands here
"""


class Hands(base.Project):
    def setUp(self):
        super().setUp()
        self.write("a.txt", "one\n")
        self.git("add", ".")
        self.git("commit", "-qm", "start")
        self.agreed = os.path.join(self.dir.name, "agreed.md")
        with open(self.agreed, "w", encoding="utf-8") as fh:
            fh.write("A patient may cancel until the evening before.")
        self.sessions, self.asked = [], []
        self.client = base.Client(others={"17": base.issue(17, "Cancel a visit", "Patients call the desk."), "19": base.issue(19, "Show the address"),
                                          "20": base.issue(20, state="closed")})

    def notes(self, text=NOTES):
        os.makedirs(os.path.dirname(self.base), exist_ok=True)
        with open(self.base + ".md", "w", encoding="utf-8") as fh:
            fh.write(text)

    def fake(self, argv, cwd):
        self.asked.append(argv)
        return (0, json.dumps(self.sessions), "") if "agents" in argv else (0, "  claude attach ab12  open it\n", "")

    def call(self, *issues, files=("src/",), more=()):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = hand_out.main(["--project", self.root, "--issues", *map(str, issues), "--words", "Book a visit", "--agreed", self.agreed,
                                  "--files", *files, *more], run=self.fake, client=self.client)
        said = json.loads(out.getvalue())
        self.assertEqual(code == 0, said["ok"])
        return said

    def started(self):
        return [a for a in self.asked if "--bg" in a]

    def branch(self, name, **files):
        """A worktree with a branch of its own, as a worker leaves it."""
        tree = os.path.join(self.dir.name, name.replace("/", "-"))
        self.git("worktree", "add", "-q", tree, "-b", name)
        for path, text in files.items():
            with open(os.path.join(tree, path.replace("_", ".")), "w", encoding="utf-8") as fh:
                fh.write(text)
        subprocess.run(["git", "-C", tree, "add", "."], check=True)
        subprocess.run(["git", "-C", tree, "commit", "-qm", "work", "--allow-empty"], check=True)
        return tree


class HandingOut(Hands):
    """S17: one group, one session, with a brief; and nothing starts that must not."""

    def test_a_group_gets_one_session_named_by_its_issues_and_a_whole_brief(self):
        self.notes()
        said = self.call(17, 19)
        self.assertEqual((said["name"], said["session"], len(self.started())), ("#17 #19: Book a visit", "ab12", 1))
        brief = self.started()[0][-1]
        for words in ("#17 (Cancel a visit) and #19 (Show the address)", "Patients call the desk.", "until the evening before", "`feature/17-book-a-visit`",
                      "First, show your design", "`grep -q ready state.txt`", "push without asking", "Never merge", "needs input:"):
            self.assertIn(words, brief)
        self.assertNotRegex(brief, r"\{\w+\}")

    def test_with_no_notes_the_brief_still_holds_the_whole_way_of_working(self):
        self.call(17)
        brief = self.started()[0][-1]
        for words in ("First, show your design", "Find how this project is tested", "Do not push it", "One commit for each issue"):
            self.assertIn(words, brief)

    def test_a_small_fix_needs_no_design(self):
        self.call(17, more=["--small"])
        self.assertNotIn("show your design", self.started()[0][-1])
        self.assertIn("needs no design first", self.started()[0][-1])

    def test_an_issue_that_has_a_session_is_not_started_again(self):
        self.sessions = [{"sessionId": "x", "cwd": self.root + "/.claude/worktrees/a", "name": "#12 #19 Something"}]
        self.assertEqual(self.call(17, 19)["plain"], '#19 is already at work in the session "#12 #19 Something".')
        self.assertEqual(self.started(), [])

    def test_a_session_of_another_project_does_not_count(self):
        self.sessions = [{"sessionId": "x", "cwd": self.root + "-two", "name": "#17"}]
        self.assertTrue(self.call(17)["ok"])

    def test_sessions_that_cannot_be_listed_start_nothing(self):
        self.fake = lambda argv, cwd: (1, "", "no")
        self.assertIn("could not be listed", self.call(17)["plain"])

    def test_files_that_running_work_changes_hold_it_back_committed_or_not(self):
        tree = self.branch("feature/12-x", a_txt="two\n")
        said = self.call(17, files=["a.txt"])
        self.assertIn("#17 changes the same files as the branch feature/12-x", said["plain"])
        with open(os.path.join(tree, "new.py"), "w", encoding="utf-8") as fh:
            fh.write("x")
        self.assertFalse(self.call(17, files=["new.py"])["ok"])
        self.assertTrue(self.call(17, files=["other/"])["ok"])

    def test_more_than_three_and_a_closed_or_missing_issue_are_refused(self):
        for issues, words in (((1, 2, 3, 4), "at most 3"), ((20,), "is closed"), ((99,), "was not found in GitHub")):
            self.assertIn(words, self.call(*issues)["plain"])
        self.assertEqual(self.started(), [])

    def test_a_group_the_person_named_starts_whole_and_its_brief_says_their_words(self):
        """S25."""
        self.client.others.update({str(n): base.issue(n, "Work %d" % n) for n in (31, 32, 33, 34)})
        self.assertIn("at most 3", self.call(31, 32, 33, 34)["plain"])
        with contextlib.redirect_stdout(io.StringIO()):
            hand_out.wl.main(["--project", self.root, "start"])
            hand_out.wl.main(["--project", self.root, "group", "--issues", "31", "32", "33", "34", "35", "--title", "work across repositories"])
        self.assertEqual(self.call(31, 32, 33, 34)["name"], "#31 #32 #33 #34: Book a visit")
        self.assertIn('The person made these one piece of work, in their words: "work across repositories". A patient may cancel', self.started()[0][-1])
        self.assertIn("at most 3", self.call(17, 31, 32, 33)["plain"])

    def test_a_name_that_is_a_sentence_is_refused(self):
        self.assertIn("at most 7 words", self.call(17, more=["--words", "one two three four five six seven eight"])["plain"])
        self.assertEqual(self.started(), [])

    def test_a_dry_run_writes_the_brief_and_starts_nothing(self):
        self.fake = lambda argv, cwd: self.fail("a brief alone asks for no session")
        said = self.call(17, more=["--dry-run"])
        self.assertTrue(os.path.exists(said["brief"]))
        self.assertEqual(self.started(), [])
        self.assertFalse(said["brief"].startswith(self.root))


class Copies(Hands):
    """What starts a session, and makes, finds and clears a copy of the code, stands in copies.py alone."""

    def test_no_other_script_makes_a_copy_or_a_session(self):
        for name in ("hand_out.py", "check_work.py", "work_list.py"):
            text = open(os.path.join(HERE, name), encoding="utf-8").read()
            self.assertNotRegex(text, r"\"worktree\"|\"claude\"|mkdtemp", name)

    def test_a_project_nobody_trusted_yet_is_said_with_the_command_that_puts_it_right(self):
        """The words are what Claude Code 2.1.358 answered in a repository nobody had trusted."""
        self.fake = lambda argv, cwd: (0, "[]", "") if "agents" in argv else (1, "", "Workspace not trusted. Run `claude` in %s once and accept the trust prompt, then retry." % cwd)
        self.assertEqual(self.call(17)["plain"], "Claude Code has not been trusted in %s, so no session was opened. Run `cd %s && claude` once, accept the question, "
                         "type /exit, and say start again." % (self.root, self.root))

    def test_a_worker_is_cleared_and_one_with_unsaved_work_is_kept_with_the_reason(self):
        for answer, ok in (((0, "removed ab12", ""), True), ((0, "kept ab12 — its worktree has uncommitted changes", ""), False), ((1, "", "no such session"), False)):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = copies.main(["clear", "--session", "ab12", "--project", self.root], run=lambda argv, cwd: answer)
            self.assertEqual((code == 0, json.loads(out.getvalue())["ok"]), (ok, ok))
        self.assertIn("no such session", out.getvalue())


    def test_landed_commits_no_remote_holds_do_not_keep_the_copy_and_others_do(self):
        tree = self.branch("feature/17-x", state_txt="ready\n")
        commit = subprocess.run(["git", "-C", tree, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

        def fake(argv, cwd):
            self.asked.append(argv)
            return (0, "removed", "") if "--discard-unpushed" in argv else (0, "kept ab12 — 1 unpushed commits: claude rm ab12 --discard-unpushed %s@w1" % commit, "")
        with self.assertRaises(copies.Kept):
            copies.clear("ab12", self.root, fake)
        self.git("merge", "-q", "--squash", "feature/17-x")
        self.git("commit", "-qm", "squashed")
        with open(os.path.join(tree, "left.txt"), "w", encoding="utf-8") as fh:
            fh.write("x")
        with self.assertRaises(copies.Kept):
            copies.clear("ab12", self.root, fake)
        self.assertFalse([a for a in self.asked if "--discard-unpushed" in a])
        os.remove(os.path.join(tree, "left.txt"))
        self.assertIn("its copy is gone", copies.clear("ab12", self.root, fake))


class Checking(Hands):
    """S18, S19: the checks run here, as the work would land, and a change after them counts."""

    def check(self, do, issue=17, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_work.main([do, "--project", self.root, "--issue", str(issue), *sum((["--" + k, v] for k, v in kw.items()), [])])
        said = json.loads(out.getvalue())
        self.assertEqual(code == 0, said["ok"])
        return said

    def test_work_that_passes_may_land_until_it_changes(self):
        self.notes()
        tree = self.branch("feature/17-x", state_txt="ready\n")
        self.assertIn("has not passed its check: run it first", self.check("stands")["plain"])
        self.assertEqual(self.check("run")["plain"], "#17 passed 2 checks on the newest main.")
        self.assertEqual(self.check("stands")["plain"], "#17 is checked and waits for your word to land.")
        subprocess.run(["git", "-C", tree, "commit", "-qm", "more", "--allow-empty"], check=True)
        self.assertIn("it changed after it was checked", self.check("stands")["plain"])

    def test_every_failure_is_named_and_an_older_pass_no_longer_counts(self):
        self.notes()
        tree = self.branch("feature/17-x", state_txt="ready\n")
        self.check("run")
        with open(os.path.join(tree, "state.txt"), "w", encoding="utf-8") as fh:
            fh.write("broken\n")
        subprocess.run(["git", "-C", tree, "commit", "-qam", "break"], check=True)
        said = self.check("run")
        self.assertEqual([f["check"] for f in said["failed"]], ["grep -q ready state.txt"])
        self.assertIn("is not ready to land", said["plain"])
        self.assertFalse(self.check("stands")["ok"])

    def test_it_is_checked_on_the_newest_base_and_not_as_the_worker_had_it(self):
        self.notes()
        self.branch("feature/17-x", state_txt="ready\n")
        self.git("rm", "-q", "a.txt")
        self.git("commit", "-qm", "the base moved")
        self.assertEqual([f["check"] for f in self.check("run")["failed"]], ["test -f a.txt"])

    def test_a_conflict_uncommitted_work_and_no_checks_are_refused_in_words(self):
        self.branch("feature/17-x", a_txt="mine\n")
        self.assertIn("The notes name no checks", self.check("run")["plain"])
        self.notes()
        self.write("a.txt", "theirs\n")
        self.git("commit", "-qam", "theirs")
        self.assertIn("without a conflict", self.check("run")["plain"])
        tree = self.branch("feature/19-y")
        with open(os.path.join(tree, "left.txt"), "w", encoding="utf-8") as fh:
            fh.write("x")
        self.assertIn("nobody committed", self.check("run", 19)["plain"])

    def test_what_a_test_run_left_behind_does_not_count_as_unfinished(self):
        self.notes()
        tree = self.branch("feature/17-x", state_txt="ready\n")
        os.makedirs(os.path.join(tree, "tests", "__pycache__"))
        with open(os.path.join(tree, "tests", "__pycache__", "a.pyc"), "w", encoding="utf-8") as fh:
            fh.write("x")
        self.assertTrue(self.check("run")["ok"])

    def test_nothing_of_the_check_stays_behind(self):
        self.notes()
        self.branch("feature/17-x", state_txt="ready\n")
        before = subprocess.run(["git", "-C", self.root, "worktree", "list"], capture_output=True, text=True).stdout
        head = subprocess.run(["git", "-C", self.root, "rev-parse", "main", "feature/17-x"], capture_output=True, text=True).stdout
        self.check("run")
        self.assertEqual(subprocess.run(["git", "-C", self.root, "worktree", "list"], capture_output=True, text=True).stdout, before)
        self.assertEqual(subprocess.run(["git", "-C", self.root, "rev-parse", "main", "feature/17-x"], capture_output=True, text=True).stdout, head)


if __name__ == "__main__":
    unittest.main()
