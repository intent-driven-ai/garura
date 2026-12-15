#!/usr/bin/env python3
"""The depth of a run: the setting, what a person types, and the risky parts that are never light.

    python3 test_depth.py
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth  # noqa: E402

PAGE = """# Feature: %s

## Intent
%s

## Context
- Who: a person, who proves who they are with a one-time code
- Out of scope: paying

## Expectation
- What the person sees and enters: a list
- What the product keeps: %s
- What it sends: nothing
"""
PLAN = """# Plan
Issue: #9

## Task 1: Install the tools
**Covers:** setup

## Task 2: Show the open days
**Covers:** fn-days/criterion-1
**Files likely touched:** src/days.py

## Task 3: Keep a patient's number
**Covers:** fn-number/criterion-1
**Files likely touched:** src/number.py

## Task 4: Sign in with a password
**Covers:** fn-days/criterion-2
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        before = os.getcwd()
        self.addCleanup(os.chdir, before)
        os.chdir(self.root)
        self.issue = ".garura/project/issues/9"
        self.put(".garura/product/product/_index.yaml", "features:\n"
                 "  - {id: fn-days, stage: confirmed, page: days.md}\n"
                 "  - {id: fn-number, stage: confirmed - 2026-12-13, page: number.md}\n"
                 "  - {id: fn-old, stage: superseded, page: old.md}\n")
        self.put(".garura/product/product/days.md", PAGE % ("See the open days", "A person sees which days are open.", "the day"))
        self.put(".garura/product/product/number.md", PAGE % ("Leave a number", "A person leaves a way to reach them.", "their date of birth"))
        self.put(".garura/project/issues/9/specs/plan.md", PLAN)
        self.config("depth: light\n")

    def put(self, path, text):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def config(self, text):
        self.put(".garura/core/config.yaml", "platform: local\n" + text)

    def ask(self, command, *more):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = depth.main(["--command", command, "--issue-dir", self.issue] + list(more))
        return code, json.loads(out.getvalue())


class Level(Base):
    def test_the_person_wins_over_the_config_and_the_config_over_the_default(self):
        self.assertEqual(self.ask("merge-work")[1]["depth"], "light")
        out = self.ask("merge-work", "--depth", "deep")[1]
        self.assertEqual((out["depth"], out["from"]), ("deep", "what the person typed"))
        self.config("human:\n  merge-work: on\n")
        self.assertEqual(self.ask("merge-work")[1]["depth"], "standard")

    def test_the_level_kept_at_the_start_of_the_run_is_asked_for_again(self):
        self.put(self.issue + "/context/merge-work/run.json", '{"depth": "deep"}')
        self.assertEqual(self.ask("merge-work")[1]["depth"], "deep")

    def test_a_level_it_does_not_know_is_never_a_default(self):
        self.assertEqual(self.ask("merge-work", "--depth", "fast")[0], 2)
        self.config("depth: quick\n")
        self.assertEqual(self.ask("merge-work")[0], 2)


class Raised(Base):
    def test_ordinary_contact_details_do_not_raise_the_depth(self):
        """Nearly every product with customers holds a phone number; light must still save something there."""
        self.put(".garura/product/product/number.md", PAGE % ("Leave a number", "A person leaves a way to reach them.", "their phone number and email address"))
        self.assertEqual(self.ask("design-tech")[1]["parts"], {"fn-days": "light", "fn-number": "light"})

    def test_a_feature_that_keeps_personal_data_is_raised_and_its_word_is_named(self):
        self.config("depth: light\nchecks:\n  fresh-review: risky\n")
        out = self.ask("design-tech")[1]
        self.assertEqual(out["parts"], {"fn-days": "light", "fn-number": "standard"})
        self.assertEqual((out["highest"], out["does"]["rounds"]), ("standard", 1))
        self.assertIn('health or identity records ("date of birth")', out["raised"][0]["why"])
        self.assertTrue(depth.reads_only_risky(out))
        self.assertIn("fn-number", depth.say_only(out))
        self.assertNotIn("fn-days", depth.say_only(out))

    def test_with_nothing_risky_light_stays_light(self):
        self.put(".garura/product/product/number.md", PAGE % ("Leave a wish", "A person leaves a wish.", "the wish"))
        out = self.ask("shape-work")[1]
        self.assertEqual((out["highest"], out["does"]["rounds"], depth.reads_only_risky(out), out["raised"]), ("light", 0, False, []))

    def test_a_task_is_raised_by_its_own_words_or_by_its_feature(self):
        out = self.ask("build-work")[1]
        self.assertEqual(out["parts"], {"1": "light", "2": "light", "3": "standard", "4": "standard"})
        why = {r["part"]: r["why"] for r in out["raised"]}
        self.assertIn("its feature fn-number is risky", why["task 3"])
        self.assertIn("sign-in", why["task 4"])

    def test_a_risky_task_gets_more_reviewers_and_the_rest_of_the_change_does_not(self):
        out = self.ask("review-work")[1]
        self.assertEqual(out["does"]["checks.code-reviewers"], "one code reviewer on the five questions; for task 3, task 4, "
                         "the code, security and coverage reviewers at once")
        self.assertEqual((depth.risky_parts(out), depth.reviewed_at(out), depth.now(out, "checks.code-reviewers")), (["3", "4"], "light", "3"))
        self.assertEqual([depth.effort(out, "code-reviewer"), depth.effort(out, "security-auditor", True)], ["low", "medium"])
        os.remove(".garura/project/issues/9/specs/plan.md")  # nothing says what the change touches, so the whole of it is risky
        out = self.ask("review-work")[1]
        self.assertEqual((depth.risky_parts(out), depth.reviewed_at(out), depth.effort(out, "code-reviewer")), ([], "standard", "medium"))

    def test_a_defect_is_read_from_its_report_and_its_feature(self):
        self.assertEqual(self.ask("fix-work")[1]["highest"], "standard")  # no report yet: nothing says what it touches
        self.put(self.issue + "/context/fix-work/report.md", "The list shows last week.\n")
        self.assertEqual(self.ask("fix-work")[1]["highest"], "light")
        self.put(self.issue + "/context/fix-work/analysis.json", '{"feature": "fn-number"}')
        self.assertEqual(self.ask("fix-work")[1]["highest"], "standard")
        os.remove(self.issue + "/context/fix-work/analysis.json")
        self.put(self.issue + "/context/fix-work/report.md", "A card was charged twice.\n")
        self.assertIn("money", self.ask("fix-work")[1]["raised"][0]["why"])

    def test_each_kind_of_risk_has_its_word(self):
        for kind, words in {"sign-in": "a person signs in: sign-in page", "permissions": "a role", "secrets": "an API key",
                            "money": "a refund", "deletion": "delete the visit", "health or identity records": "the date of birth"}.items():
            self.assertEqual(depth.risk_of(words)[0], kind, words)
        self.assertIsNone(depth.risk_of("the author writes the list of open days"))

    def test_standard_and_deep_raise_nothing(self):
        for level, rounds in (("standard", 1), ("deep", 2)):
            out = self.ask("specify-product", "--depth", level)[1]
            self.assertEqual((out["raised"], out["highest"], out["does"]["rounds"]), ([], level, rounds))

    def test_every_reader_of_a_decision_gets_standard_when_nothing_was_decided(self):
        self.assertEqual(depth.value(None, "checks.hidden-tests", "fn-x"), "all")
        self.assertEqual(depth.value({"depth": "light", "highest": "light", "parts": {}}, "checks.test-writer", "fn-new"), "separate")
        self.assertEqual(depth.value({"depth": "light", "highest": "light", "parts": {}}, "checks.hidden-tests", "fn-new"), "off")
        with self.assertRaises(depth.BadDepth):
            depth.load("nowhere.json")


if __name__ == "__main__":
    unittest.main()
