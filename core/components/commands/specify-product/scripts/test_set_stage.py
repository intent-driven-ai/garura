#!/usr/bin/env python3
"""Tests for set_stage.py. Run: python3 test_set_stage.py"""
import json
import os
import shutil
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_product_model as cpm  # noqa: E402
from test_check_product_model import valid_model  # noqa: E402

SCRIPT = os.path.join(HERE, "set_stage.py")


def run(*args):
    proc = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


class SetStage(unittest.TestCase):
    def setUp(self):
        self.base = valid_model()

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def page(self, rel):
        with open(os.path.join(self.base, rel)) as fh:
            return fh.read()

    def test_S5_confirm_all_proposed_keeps_the_model_clean(self):
        """S5: a confirm with no corrections sets the stage on each page and in the index; the check passes."""
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--all-proposed")
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(out["changed"]), ["bi-1", "fn-book-visit"])
        self.assertIn("**Stage:** confirmed - 2026-12-12", self.page("intents/bi-1.md"))
        self.assertIn("Stage: confirmed - 2026-12-12", self.page("care/booking/book-visit.md"))
        self.assertEqual(cpm.check(self.base)["errors"], [])

    def test_S5_a_plain_yes_confirms_everything_settles_each_proposed_answer_and_runs_the_check_only(self):
        """S5: --approve, after the person's yes to the last page: no agent, no review, only the check."""
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n## Q2 — reminders\n- Question: Is a reminder sent before a visit?\n- Proposed answer: yes, a day before\n"
                     "- Rests on: README.md, not asked for\n- Why it matters: patients forget\n- Example: a salon; a garage; a gym\n- Blocking: no\n")
        code, out = run(self.base, "--approve", "--date", "2026-12-15")
        self.assertEqual((code, out["ok"], out["settled"], out["errors"]), (0, True, ["Q2"], []), out)
        self.assertEqual(sorted(out["changed"]), ["bi-1", "fn-book-visit"])
        questions = self.page("QUESTIONS.md")
        self.assertIn("## Q1 — fee", questions)  # no proposed answer: it stays open
        self.assertNotIn("## Q2", questions)
        self.assertIn("## Settled\n- Q2 — reminders: yes, a day before. Decided 2026-12-15", questions)
        self.assertIn("- Q2 — reminders: yes, a day before. Decided 2026-12-15", self.page("README.md").split("## Not asked for")[0])
        code, out = run(self.base, "--approve")  # nothing proposed is left: no refusal
        self.assertEqual((code, out["changed"], out["settled"]), (0, [], []), out)

    def test_confirm_named_ids_only(self):
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1")
        self.assertEqual(code, 0)
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

    def test_unknown_id_changes_nothing(self):
        before = self.page("intents/bi-1.md")
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1", "bi-9")
        self.assertEqual(code, 1)
        self.assertEqual(self.page("intents/bi-1.md"), before)

    def test_a_confirmed_part_is_not_confirmed_again(self):
        run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1")
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-13", "--ids", "bi-1")
        self.assertEqual(code, 1)

    def test_dropped_needs_why_and_leaves_one_line(self):
        code, _ = run(self.base, "--stage", "dropped", "--date", "2026-12-12", "--ids", "fn-book-visit")
        self.assertEqual(code, 1)
        code, _ = run(self.base, "--stage", "dropped", "--date", "2026-12-12", "--ids", "fn-book-visit",
                      "--why", "the owner does not want it")
        self.assertEqual(code, 0)
        self.assertIn("> Dropped on 2026-12-12: the owner does not want it", self.page("care/booking/book-visit.md"))

    def test_bad_date(self):
        code, _ = run(self.base, "--stage", "confirmed", "--date", "12/12/2026", "--all-proposed")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
