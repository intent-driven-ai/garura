"""keep_note.py: work no command ran leaves notes where /learn-work reads them, and never touches the hidden eval (#1196)."""
import contextlib
import datetime
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keep_note  # noqa: E402
import stop_page  # noqa: E402

FOLDER = ".garura/project/issues/42"


class KeepNote(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def read(self, rel):
        with open(self.path(rel), encoding="utf-8") as fh:
            return fh.read()

    def write(self, rel, text):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = keep_note.main(["--root", self.root, *args])
        return code, json.loads(out.getvalue())

    def test_a_question_is_kept_in_the_form_the_commands_write_and_is_not_open(self):
        for n in (1, 2):
            code, out = self.run_it("--issue", "42", "--asked", 'Which "clinics"?', "--answered", "All of them: no\nexception.")
            self.assertEqual((code, out["written"]), (0, [FOLDER + "/context/grounding-questions.md"]))
        found = yaml.safe_load(self.read(out["written"][0]))
        self.assertEqual([(q["id"], q["question"], q["user_answer"]) for q in found],
                         [("Q%d" % n, 'Which "clinics"?', "All of them: no exception.") for n in (1, 2)])
        self.assertEqual(stop_page.open_questions(self.path(out["written"][0])), {})

    def test_the_other_notes_of_a_day_share_one_file_and_are_only_added_to(self):
        day = datetime.datetime(2026, 12, 24, 10, 30)
        first = keep_note.keep(self.root, "#42", notes=[("Decided", "one store"), ("Left open", "the export")], now=day)
        again = keep_note.keep(self.root, 42, notes=[("Corrected", "no Sundays")], now=day + datetime.timedelta(hours=2))
        self.assertEqual(first, again)
        self.assertEqual(first, [FOLDER + "/evidence/by-hand-20261224-1030.md"])
        self.assertTrue(self.read(first[0]).endswith("\n\n- Decided: one store\n- Left open: the export\n- Corrected: no Sundays\n"))
        self.assertNotEqual(keep_note.keep(self.root, 42, notes=[("Decided", "x")], now=day + datetime.timedelta(days=1)), first)

    def test_without_a_number_the_branch_says_the_issue_else_unfiled(self):
        self.assertIn("/_unfiled/", self.run_it("--decided", "x")[1]["written"][0])
        subprocess.run(["git", "init", "-q", "-b", "fix/42-flag", self.root], check=True)
        self.assertIn("/42/", self.run_it("--decided", "x")[1]["written"][0])

    def test_what_may_not_be_kept_is_refused_and_nothing_is_written(self):
        for args in ([], ["--asked", "Which?"], ["--decided", " "], ["--issue", "../9", "--decided", "x"],
                     ["--decided", "as evidence/eval/fn-book.feature says"], ["--decided", "the token = 'sk-ant-api03-Zk4mQ9vT2xLw8RbN5cHd7JfG1pYs'"]):
            with self.subTest(args=args):
                code, out = self.run_it(*args)
                self.assertEqual((code, out["ok"]), (1, False), out)
        self.assertFalse(os.path.exists(self.path(".garura")))

    def test_a_home_path_is_not_kept(self):
        out = self.run_it("--issue", "42", "--decided", "see %s/notes/a.md" % os.path.expanduser("~"))[1]
        self.assertIn("see ~/notes/a.md", self.read(out["written"][0]))

    def test_missing_notes_are_said_until_there_is_one_and_the_eval_and_the_plan_are_none(self):
        self.write(FOLDER + "/evidence/eval/fn-book.feature", "x")
        self.write(FOLDER + "/specs/plan.md", "x")
        self.write(FOLDER + "/context/grounding-questions.md", keep_note.QUESTIONS_HEAD)
        self.assertEqual(keep_note.missing_in(self.root, FOLDER),
                         "No notes are kept for #42, so why it was done this way is only in its commits.")
        for note in ("evidence/by-hand-20261224-1030.md", "evidence/build-work-20261224-1030.md", "evidence/approvals.md", "context/corrections/design-ux.md"):
            self.write(FOLDER + "/" + note, "x")
            self.assertIsNone(keep_note.missing_in(self.root, FOLDER), note)
            os.remove(self.path(FOLDER + "/" + note))
        self.run_it("--issue", "42", "--asked", "a?", "--answered", "b")
        self.assertIsNone(keep_note.missing_in(self.root, FOLDER))
        self.assertIsNone(keep_note.missing_in(self.root, ".garura/project/issues/_unfiled"))

    def test_no_role_that_works_apart_may_open_a_by_hand_note(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent_limits.yaml"), encoding="utf-8") as fh:
            limits = yaml.safe_load(fh)
        self.assertIn("<issues>/*/<evidence>/**", limits["kinds"]["run-records"]["paths"])
        for role, rule in limits["agents"].items():
            self.assertIn("run-records", rule["never"], role) if role not in ("lessons-analyst",) else None


if __name__ == "__main__":
    unittest.main()
