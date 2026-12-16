#!/usr/bin/env python3
"""Tests for set_stage.py. Run: python3 test_set_stage.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_product_model as cpm  # noqa: E402
import yaml  # noqa: E402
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

    def test_S5_S32_there_is_no_way_to_confirm_every_proposed_part_at_once(self):
        """S5, S32: what the person did not name is never confirmed; the one yes that confirmed every proposed part is gone."""
        proc = subprocess.run([sys.executable, SCRIPT, self.base, "--stage", "confirmed", "--date", "2026-12-12", "--all-proposed"],
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12")
        self.assertEqual(code, 1, out)
        self.assertIn("name each part", out["error"])
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

    def last_page_named(self, *ids):
        issue = tempfile.mkdtemp(prefix="issue-")
        self.addCleanup(shutil.rmtree, issue, True)
        os.makedirs(os.path.join(issue, "context", "specify-product"))
        with open(os.path.join(issue, "context", "specify-product", "last-named.json"), "w") as fh:
            json.dump({"confirm": list(ids)}, fh)
        return issue

    def test_S5_the_yes_to_the_last_page_confirms_only_what_it_named_settles_each_proposed_answer_and_runs_the_check_only(self):
        """S5: --approve, after the person's yes to the last page: only the parts the page named, no agent, no review, only the check."""
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n## Q2 — reminders\n- Question: Is a reminder sent before a visit?\n- Proposed answer: yes, a day before\n"
                     "- Rests on: README.md, not asked for\n- Why it matters: patients forget\n- Example: a salon; a garage; a gym\n- Blocking: no\n")
        code, out = run(self.base, "--approve", "--date", "2026-12-15", "--issue-dir", self.last_page_named("bi-1", "cap-booking"))
        self.assertEqual((code, out["ok"], out["settled"], out["errors"]), (0, True, ["Q2"], []), out)
        self.assertEqual(out["changed"], ["bi-1", "cap-booking"])
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))  # S32: the feature was not named, so it waits
        self.assertEqual({e["id"]: e.get("stage") for k in ("intents", "capabilities", "features") for e in yaml.safe_load(self.page("_index.yaml"))[k]},
                         {"bi-1": "confirmed", "cap-booking": "confirmed - 2026-12-15", "fn-book-visit": "proposed"})
        self.assertNotIn("Stage", self.page("care/booking/capability.md"))  # a capability page keeps its words; its entry says the date
        questions = self.page("QUESTIONS.md")
        self.assertIn("## Q1 — fee", questions)  # no proposed answer: it stays open
        self.assertNotIn("## Q2", questions)
        self.assertIn("## Settled\n- Q2 — reminders: yes, a day before. Decided 2026-12-15", questions)
        self.assertIn("- Q2 — reminders: yes, a day before. Decided 2026-12-15", self.page("README.md").split("## Not asked for")[0])
        code, out = run(self.base, "--approve", "--issue-dir", self.last_page_named())  # from code: the last page names nothing new
        self.assertEqual((code, out["changed"], out["settled"]), (0, [], []), out)
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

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
        code, _ = run(self.base, "--stage", "confirmed", "--date", "12/12/2026", "--ids", "bi-1")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
