#!/usr/bin/env python3
"""task_step.py: one call before the first task and one between two tasks, with real git.

    python3 test_task_step.py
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
import task_step  # noqa: E402
from test_manifest_support import APPROVED, DELETES, Project, another_computer, call, says_what_changed, write

PLAN = """# The plan
Issue: #9

## Task 1: Install the tools
**Covers:** setup
**Check:**
- [ ] `true`
**Depends on:** none

## Task 2: Book a visit
**Covers:** fn-book/criterion-1
**Files likely touched:** src/book.py
**Depends on:** 1

## Task 3: Delete a visit
**Covers:** fn-book/criterion-2
**Depends on:** 2

## Checkpoint: booking works
- [ ] The tests pass
"""
TODO = "- [x] Task 1: Install the tools\n- [ ] Task 2: Book a visit\n- [ ] Task 3: Delete a visit\n- [ ] Checkpoint: booking works\n"


class Tasks(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.issue = ".garura/project/issues/9"
        self.write(".gitignore", ".garura/project/issues/*/checkpoint/\n.garura/project/issues/*/context/\n")
        self.write(".garura/project/issues/9/specs/plan.md", PLAN)
        self.write(".garura/project/issues/9/specs/todo.md", TODO)
        self.write("src/old.py", "x = 1\n")
        self.git("init", "-q", "-b", "feature/9-book")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: start")

    def write(self, path, text):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def git(self, *args):
        return subprocess.run(["git"] + list(args), check=True, capture_output=True, text=True).stdout.strip()

    def step(self, do, *more):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = task_step.main([do, "--issue-dir", self.issue] + list(more))
        return code, json.loads(out.getvalue())

    def settings(self, **values):
        self.write(self.issue + "/context/build-work/depth.json", {
            "command": "build-work", "depth": "standard", "highest": "standard", "parts": {},
            "settings": {k.replace("__", ".").replace("_", "-"): {"value": v, "now": v, "from": "you set it", "parts": {}} for k, v in values.items()}})

    def built(self, task="2", **green):
        for name, data in (("red", {"ok": True}), ("green", dict({"ok": True}, **green))):
            self.write("%s/context/build-work/task-%s/%s.json" % (self.issue, task, name), data)

    def finish(self, *more, task="2", message="feat(booking): book a visit\n\nMeets fn-book/criterion-1."):
        return self.step("finish", "--task", task, "--message", message, *more)

    def stands(self, out, words):
        """Nothing was ticked and nothing was committed."""
        self.assertIn(words, out["plain"])
        self.assertEqual(self.read(".garura/project/issues/9/specs/todo.md"), TODO)
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), "1")

    def test_S1_begin_gives_the_next_item_with_its_block_and_where_it_starts(self):
        code, out = self.step("begin")
        self.assertEqual((code, out["next"]["id"], out["start_head"]), (0, "2", self.git("rev-parse", "HEAD")), out)
        self.assertIn("## Task 2: Book a visit", out["section"])
        self.assertEqual((out["risk_words"], out["setup"]), ([], False))

    def test_S2_an_auto_run_begins_only_on_a_clean_tree_and_lists_the_order(self):
        self.write("src/other.py", "y = 2\n")
        code, out = self.step("begin", "--auto")
        self.assertEqual(code, 1)
        self.assertIn("src/other.py", out["plain"])
        os.remove("src/other.py")
        self.assertEqual([i["id"] for i in self.step("begin", "--auto")[1]["order"]], ["2", "3", "checkpoint-1"])

    def test_S5_one_call_ends_a_task_in_its_own_commit_and_begins_the_next(self):
        self.write("notes.txt", "somebody's, before the task\n")
        self.step("begin")
        self.write("src/book.py", "def book():\n    return True\n")
        os.remove("src/old.py")
        self.built()
        code, out = self.finish("--auto")
        self.assertEqual((code, out["guard"], out["next"]["id"]), (0, "clean", "3"), out)
        self.assertEqual(sorted(self.git("show", "--name-only", "--format=").splitlines()), [".garura/project/issues/9/specs/todo.md", "src/book.py", "src/old.py"])
        self.assertEqual(out["outside_plan"], ["src/old.py"])
        self.assertEqual(self.git("log", "-1", "--format=%B"), "feat(booking): book a visit\n\nMeets fn-book/criterion-1.\n\nIssue: #9")
        self.assertIn("- [x] Task 2", self.read(".garura/project/issues/9/specs/todo.md"))
        self.assertEqual(out["start_head"], self.git("rev-parse", "HEAD"))
        self.assertEqual(out["risk_words"], ["delete"])  # S9: the next task is asked about before its code

    def test_S1_without_auto_it_begins_nothing_and_says_how_many_are_left(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        code, out = self.finish()
        self.assertEqual((code, out["open_left"], "next" in out), (0, 2, False))

    def test_a_task_with_no_proof_is_not_ended(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.stands(self.finish()[1], "no failing test was seen")
        self.built(ok=False)
        self.stands(self.finish()[1], "do not pass")
        self.built()
        self.settings(checks__test_writer="same")
        self.stands(self.finish()[1], "changed after it was seen to fail")
        self.settings(checks__quality_bar="every-task")
        self.stands(self.finish()[1], "the full quality bar did not pass")

    def test_S6_the_guard_stops_a_weakened_bar_and_off_means_it_did_not_run(self):
        self.step("begin")
        self.write("src/book.py", "x = f()  # type: ignore\n")
        self.built()
        code, out = self.finish()
        self.assertEqual(code, 1)
        self.stands(out, "src/book.py:1")
        self.settings(checks__quality_guard="off")
        code, out = self.finish()
        self.assertEqual((code, out["guard"]), (0, "off"))
        self.assertTrue(os.path.exists(self.issue + "/context/build-work/task-2/floor.json"))  # the answer that stopped it stays

    def test_S5_a_secret_that_appears_during_a_task_is_never_committed_nor_shown(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        key = "a1B2c3D4" * 4
        for path, text in ((".env", "A=1\n"), ("config/prod.env", "A=1\n"), ("src/book.py", 'DB_PASSWORD = "%s"\n' % key)):
            self.write(path, text)
            code, out = self.finish("--made", "config/prod.env", ".env")
            self.assertEqual(code, 1, path)
            self.stands(out, "%s looks like a secret" % path)
            self.assertNotIn(key, json.dumps(out))
            self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
            self.write("src/book.py", "x = 1\n")
            if path != "src/book.py":
                os.remove(path)

    def test_S5_a_new_file_the_plan_does_not_name_is_committed_only_when_the_task_made_it(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.write("tests/test_book.py", "def test_book(): pass\n")  # a test of a file the plan names is the task's
        self.write("shopping list.txt", "milk\n")
        self.write("src/rooms.py", "r = 1\n")
        self.built()
        code, out = self.finish()
        self.stands(out, "shopping list.txt")
        self.assertEqual((code, out["unplanned"]), (1, ["shopping list.txt", "src/rooms.py"]))
        code, out = self.finish("--made", "src/rooms.py", "--leave", "shopping list.txt")
        self.assertEqual((code, out["outside_plan"], [x["path"] for x in out["left_out"]]), (0, ["src/rooms.py", "tests/test_book.py"], ["shopping list.txt"]), out)
        self.assertEqual(sorted(self.git("show", "--name-only", "--format=").splitlines()),
                         [".garura/project/issues/9/specs/todo.md", "src/book.py", "src/rooms.py", "tests/test_book.py"])
        self.assertIn("shopping list.txt", self.git("status", "--porcelain"))

    def test_S8_a_task_begun_again_after_a_stop_still_owns_its_half_done_files(self):
        self.write("notes.txt", "somebody's, before the task\n")
        self.step("begin")
        self.write("src/book.py", "half = 1\n")
        self.assertTrue(self.step("begin")[1]["resumed"])  # /build-work again, after the stop
        self.git("commit", "-q", "--allow-empty", "-m", "docs(runs): an approval")  # and once more, with a commit in between
        self.step("begin")
        self.write("src/book.py", "whole = 1\n")
        self.built()
        code, out = self.finish()
        self.assertEqual((code, out["committed"]["files"], [x["path"] for x in out["left_out"]]),
                         (0, ["src/book.py", ".garura/project/issues/9/specs/todo.md"], ["notes.txt"]), out)
        self.assertFalse(self.step("begin")[1].get("resumed"))  # the next task begins on its own

    def test_S8_a_finished_task_that_is_opened_again_starts_anew(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        self.finish()
        self.write(".garura/project/issues/9/specs/todo.md", TODO)
        self.git("commit", "-qam", "chore: open it again")
        self.write("stranger.txt", "mine\n")
        out = self.step("begin")[1]
        self.assertFalse(out["resumed"])
        self.assertIn("stranger.txt", out["dirty_at_start"])

    def test_S5_a_task_with_nothing_but_its_tick_to_commit_does_not_end(self):
        self.write("src/book.py", "x = 1\n")  # there before the task, so it is not the task's
        self.step("begin")
        self.built()
        code, out = self.finish()
        self.assertEqual(code, 1)
        self.stands(out, "nothing to commit but its tick")
        self.assertIn("src/book.py", out["plain"])

    def test_S5_only_the_task_that_was_begun_can_end(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built("3")
        self.stands(self.finish("--not-risky", "no data", task="3")[1], "task 3 was never begun")

    def test_S5_a_moved_file_leaves_its_old_place_and_any_letter_can_be_in_a_name(self):
        self.write("src/caf\u00e9.py", "c = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: more")
        self.step("begin")
        self.git("mv", "src/old.py", "src/book.py")
        self.write("src/caf\u00e9.py", "c = 2\n")
        self.built()
        code, out = self.finish()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.git("-c", "core.quotePath=false", "show", "--no-renames", "--name-status", "--format=").splitlines(),
                         ["M\t.garura/project/issues/9/specs/todo.md", "A\tsrc/book.py", "M\tsrc/caf\u00e9.py", "D\tsrc/old.py"])
        self.assertEqual(self.git("status", "--porcelain", "--", "src"), "")

    def test_S10_a_checkpoint_ends_only_after_its_checks_passed_on_the_work_as_it_is(self):
        self.write(".garura/project/issues/9/specs/todo.md", TODO.replace("[ ] Task", "[x] Task"))
        self.git("commit", "-qam", "chore: ticks")
        self.step("begin")
        work = self.issue + "/context/build-work/"

        def end():
            return self.finish(task="checkpoint-1", message="chore(tasks): checkpoint 1 passes")
        for name, data, words in (("bar.json", None, "bar.json"), ("bar.json", {"ok": False}, "bar.json"), ("bar.json", {"ok": True}, "outside-checks.json"),
                                  ("outside-checks.json", {"ok": False}, "outside-checks.json")):
            if data:
                self.write(work + name, data)
            code, out = end()
            self.assertEqual(code, 1, words)
            self.assertIn(words, out["plain"])
        self.write(work + "outside-checks.json", {"ok": True})
        os.utime(work + "bar.json", (1000, 1000))  # it passed before the last task was committed
        self.assertIn("older than", end()[1]["plain"])
        self.write(work + "bar.json", {"ok": True})
        self.assertEqual(end()[0], 0)

    def test_a_file_that_held_changes_before_the_task_stops_it(self):
        self.write("src/old.py", "x = 2\n")
        self.step("begin")
        self.write("src/old.py", "x = 3\n")
        self.built()
        self.stands(self.finish()[1], "src/old.py held changes before the task")

    def test_S17_a_risky_task_does_not_end_without_the_yes_or_the_reason_its_words_do_not_mean_it(self):
        self.write(".garura/project/issues/9/specs/todo.md", TODO.replace("[ ] Task 2", "[x] Task 2"))
        self.git("commit", "-qam", "chore: tick")
        todo, count = self.read(".garura/project/issues/9/specs/todo.md"), self.git("rev-list", "--count", "HEAD")
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built("3")
        code, out = self.finish(task="3")
        self.assertEqual((code, self.read(".garura/project/issues/9/specs/todo.md"), self.git("rev-list", "--count", "HEAD")), (1, todo, count))
        self.assertIn('task 3 names "delete", and no one said yes to its approach', out["plain"])
        code, out = self.finish("--not-risky", "it removes a button, and no data", "--made", "src/book.py", task="3")
        self.assertEqual((code, out["not_risky"]), (0, "it removes a button, and no data"), out)

    def test_S17_with_the_yes_on_record_or_the_check_off_the_task_ends(self):
        p = risky_task(self)
        write(p.place_of("2") + "/answer.json", {"words": "yes, go"})
        self.assertFalse(finish_task(p)["ok"], "a yes that does not say what it was given for let the task end")
        os.remove(p.place_of("2") + "/answer.json")
        self.assertTrue(p.approve("2")["ok"])
        out = finish_task(p)
        self.assertTrue(out["ok"], out)
        os.chdir(self.root)
        self.settings(checks__doubt_check="off")
        self.write(".garura/project/issues/9/specs/todo.md", TODO.replace("[ ] Task 2", "[x] Task 2"))
        self.git("commit", "-qam", "chore: tick")
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built("3")
        self.assertEqual(self.finish("--made", "src/book.py", task="3")[0], 0)

    def test_S17_the_next_task_says_what_a_revert_of_its_files_would_leave_behind(self):
        self.write(".garura/project/issues/9/specs/plan.md", PLAN.replace("src/book.py", "src/book.py, db/migrations/2_visits.sql"))
        self.assertEqual(len(self.step("begin")[1]["revert_flags"]), 1)
        self.assertIn("a data migration (db/migrations/2_visits.sql)", self.step("begin")[1]["revert_flags"][0])
        self.write(".garura/project/issues/9/specs/plan.md", PLAN)
        self.assertEqual(self.step("begin")[1]["revert_flags"], [])

    def test_a_message_that_is_not_conventional_or_holds_a_trailer_is_refused(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        for message in ("Booked a visit", "", "feat: book\n\nCo-Authored-By: someone"):
            self.stands(self.finish(message=message)[1], "conventional subject")

    def test_a_commit_git_refuses_takes_the_tick_back(self):
        self.step("begin")
        self.write("src/book.py", "x = 1\n")
        self.built()
        self.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 1\n")
        os.chmod(".git/hooks/pre-commit", 0o755)
        self.stands(self.finish()[1], "git refused the commit")
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_S12_a_set_up_task_and_a_checkpoint_need_no_test_result(self):
        self.write(".garura/project/issues/9/specs/todo.md", TODO.replace("[x] Task 1", "[ ] Task 1"))
        self.git("commit", "-qam", "chore: open")
        self.step("begin")
        self.write("tool.cfg", "a = 1\n")
        self.assertEqual(self.finish("--made", "tool.cfg", task="1", message="chore: install the tools")[0], 0)
        self.write(".garura/project/issues/9/specs/todo.md", TODO.replace("[ ] Task", "[x] Task"))
        self.git("commit", "-qam", "chore: ticks")
        self.assertEqual(self.step("begin")[1]["next"]["kind"], "checkpoint")
        for name in ("bar.json", "outside-checks.json"):
            self.write(self.issue + "/context/build-work/" + name, {"ok": True})
        code, out = self.finish("--auto", task="checkpoint-1", message="chore(tasks): checkpoint 1 passes")
        self.assertEqual((code, out["all_done"], out["plain"]), (0, True, "Every item is done."))
        self.assertEqual(self.git("show", "--name-only", "--format="), ".garura/project/issues/9/specs/todo.md")


def risky_task(case, level="standard", config="evidence: off\n"):
    """A run of /build-work whose next task, 2, deletes something."""
    p = Project("build-work", level=level, config=config)
    case.addCleanup(p.close)
    p.make_risky().start()
    return p


def finish_task(p):
    """What the script answers when task 2 is built and its tests pass."""
    write("src/book.py", "x = 2\n")
    for name in ("red", "green"):
        write("%s/%s.json" % (p.place_of("2"), name), {"ok": True, "tests_unchanged": True})
    return call(task_step.main, ["finish", "--issue-dir", p.issue, "--task", "2", "--message", "feat(booking): delete a visit"])[1]


class TheYesToARiskyTask(unittest.TestCase):
    """S17: a yes lets a task end only while what was approved is word for word the same, on the computer where it was given."""

    def refused(self, p):
        """The task did not end: nothing is ticked and nothing is committed. Returns the words."""
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        out = finish_task(p)
        self.assertFalse(out["ok"], "the task ended on a yes that no longer counts")
        self.assertEqual(subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout, head)
        with open(p.issue + "/specs/todo.md", encoding="utf-8") as fh:
            self.assertIn("- [ ] Task 2", fh.read())
        return out["plain"]

    def test_S17_an_approach_that_changed_after_the_yes_ends_no_task_until_they_say_yes_again(self):
        """fn-doubt-risky-approach never-4"""
        for level in ("standard", "light"):  # with the check on, and off
            with self.subTest(level=level):
                p = risky_task(self, level)
                p.approach(task="2")
                if level == "standard":
                    p.ask_doubt("2")
                    p.answer_doubt("2")
                p.show_page("2")
                p.say_yes("2")
                p.approach(DELETES, "2")
                plain = self.refused(p)
                self.assertTrue(says_what_changed(plain, "row stays", "deleted for good"), plain)
                if level == "standard":
                    p.ask_doubt("2")
                    p.answer_doubt("2")
                p.show_page("2")
                self.assertTrue(p.say_yes("2")["ok"])
                out = finish_task(p)
                self.assertTrue(out["ok"], out)
                p.close()

    def test_S17_any_other_change_of_what_was_approved_ends_no_task_either(self):
        """fn-doubt-risky-approach never-4: the contract, the task, a feature page it covers, what cannot be undone."""
        p = risky_task(self)
        self.assertTrue(p.approve("2")["ok"])
        plan, page = p.issue + "/specs/plan.md", ".garura/product/product/fn-book.md"
        for what, path, old, new, then, now in (
                ("the contract", p.place_of("2") + "/approach.md", "is never removed", "is removed after a year", "never removed", "after a year"),
                ("the task", plan, "One visit at a time.", "Every visit at once.", "One visit", "Every visit"),
                ("the feature page", page, "the free times", "the taken times", "free times", "taken times"),
                ("what cannot be undone", plan, "src/book.py, tests", "src/book.py, db/migrations/2_visits.sql, tests", "", "2_visits.sql")):
            with self.subTest(changed=what):
                p.change(path, old, new)
                try:
                    plain = self.refused(p)
                finally:
                    p.change(path, new, old)
                self.assertTrue(says_what_changed(plain, then, now), plain)
        self.assertTrue(finish_task(p)["ok"], "all of it is again what they approved")

    def test_S17_a_yes_given_on_another_computer_ends_no_task_and_the_person_is_asked_here(self):
        """fn-doubt-risky-approach never-3"""
        p = risky_task(self)
        with another_computer():
            self.assertTrue(p.approve("2")["ok"])
        self.refused(p)
        if p.ask_doubt("2")["ok"]:  # a new look may be asked for here, and need not be: the approach is the same
            p.answer_doubt("2")
        p.show_page("2")
        p.say_yes("2")
        out = finish_task(p)
        self.assertTrue(out["ok"], out)


    def test_S17_the_yes_to_one_task_ends_no_other_and_none_of_build_work_counts_in_fix_work(self):
        """fn-doubt-risky-approach never-3"""
        p = risky_task(self)
        plan, todo = p.issue + "/specs/plan.md", p.issue + "/specs/todo.md"
        with open(plan, encoding="utf-8") as fh:
            text = fh.read()
        block = text[text.index("## Task 2"):]
        write(plan, text.rstrip() + "\n\n" + block.replace("Task 2", "Task 3").replace("**Depends on:** 1", "**Depends on:** 2"))
        with open(todo, encoding="utf-8") as fh:
            write(todo, fh.read().rstrip() + "\n- [ ] Task 3: Delete a visit\n")
        p.commit("chore: a third task", p.began)
        p.again("--new")
        self.assertTrue(p.approve("2")["ok"])
        self.assertTrue(finish_task(p)["ok"])
        shutil.copy(p.place_of("2") + "/answer.json", "the-yes.json")
        self.assertNotIn(APPROVED, p.again())
        p.approach(task="3")
        write("src/book.py", "x = 3\n")
        for name in ("red", "green"):
            write("%s/%s.json" % (p.place_of("3"), name), {"ok": True, "tests_unchanged": True})
        argv = ["finish", "--issue-dir", p.issue, "--task", "3", "--message", "feat(booking): delete a visit"]
        out = call(task_step.main, argv)[1]
        self.assertFalse(out["ok"])
        self.assertIn("no one said yes to its approach", out["plain"])
        shutil.copy("the-yes.json", p.place_of("3") + "/answer.json")  # nor when its file is laid beside the other
        self.assertIn("no one said yes to its approach", call(task_step.main, argv)[1]["plain"])
        fix = p.issue + "/context/fix-work"
        write(fix + "/report.md", "A deleted visit comes back.\n")
        shutil.copy("the-yes.json", fix + "/answer.json")
        self.assertIsNone(task_step.doubt.yes_of(fix))

    def test_S17_the_same_words_on_other_lines_are_the_same_approach(self):
        p = risky_task(self)
        self.assertTrue(p.approve("2")["ok"])
        p.change(p.place_of("2") + "/approach.md", "off the queue in the\nsame", "off the\nqueue in the same")
        self.assertTrue(finish_task(p)["ok"])


class SeveralRepositories(unittest.TestCase):
    def test_S20_a_task_that_waits_names_the_repository_it_waits_for(self):
        """S20; the whole of it, with two sessions, is in _shared/test_code_apart.py."""
        with tempfile.TemporaryDirectory() as d:
            plan, todo = os.path.join(d, "plan.md"), os.path.join(d, "todo.md")
            with open(plan, "w", encoding="utf-8") as fh:
                fh.write("# Plan: x\n\n## Task 1: a\n\n**Depends on:** none\n**Repository:** api\n\n## Task 2: b\n\n**Depends on:** 1\n**Repository:** web-app\n")
            with open(todo, "w", encoding="utf-8") as fh:
                fh.write("- [ ] Task 1: a\n- [ ] Task 2: b\n")
            found = task_step.next_task.cmd_next({"todo": todo, "plan": plan, "repository": "web-app"})
            self.assertEqual((found["next"], found["waits_on_repository"]), (None, {"1": "api"}))
            self.assertEqual(task_step.next_task.cmd_next({"todo": todo, "plan": plan, "repository": "api"})["open_left"], 1)


if __name__ == "__main__":
    unittest.main()
