#!/usr/bin/env python3
"""Tests for the fix-work scripts, and for the parts of the command a script cannot run.

    python3 test_fix_work.py

Each test names the scenario of reference/ice.md it checks (S1 ... S13). The tracker is always a
fake: no test reaches gh or glab. The floor guard's own cases live in _shared/test_floor_guard.py.
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMAND = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import check_analysis  # noqa: E402
import floor_guard  # noqa: E402
import check_scope  # noqa: E402
import fix_common  # noqa: E402
import fix_run  # noqa: E402
import run_tests  # noqa: E402
from test_manifest_support import (ANALYSIS, APPROVED, DELETES, REPORT as DELETED, Project, another_computer,
                                   call, says_what_changed, write as put)

CODE = '''def total(basket, codes):
    taken = 0
    for code in codes:
        taken += basket["discounts"][code]
    return basket["sum"] - taken
'''
OLD_TEST = '''import unittest
from src.discounts import total


class TotalTest(unittest.TestCase):
    def test_one_code(self):
        self.assertEqual(total({"sum": 50, "discounts": {"SAVE5": 5}}, ["SAVE5"]), 45)


if __name__ == "__main__":
    unittest.main()
'''
NEW_TEST = '''import unittest
from src.discounts import total


class TwiceTest(unittest.TestCase):
    def test_code_entered_twice_comes_off_once(self):
        self.assertEqual(total({"sum": 50, "discounts": {"SAVE5": 5}}, ["SAVE5", "SAVE5"]), 45)


if __name__ == "__main__":
    unittest.main()
'''
FIXED_CODE = '''def total(basket, codes):
    taken = 0
    for code in set(codes):
        taken += basket["discounts"][code]
    return basket["sum"] - taken
'''
INDEX = """features:
  - {id: fn-apply-code, capability: cap-checkout, intents: [bi-1], stage: confirmed, page: checkout/apply-code.md}
  - {id: fn-old-fee, capability: cap-checkout, intents: [bi-1], stage: superseded, page: checkout/old-fee.md}
"""
PAGE = """# Feature: Apply a discount code

## Expectation
- Acceptance criteria:
  - Given a basket of 50.00 when a shopper enters SAVE5 then the total is 45.00
  - Must never: a code comes off the total more than once
"""
REPORT = "When I typed the code SAVE5 two times at checkout my total dropped to forty instead of forty five."


def sh(repo, *cmd):
    return subprocess.run(list(cmd), cwd=repo, capture_output=True, text=True, check=True).stdout


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = fn(*a, **k)
    return code, json.loads(out.getvalue().strip().splitlines()[-1])


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Repo(unittest.TestCase):
    """A small shop project in git, with a product model, one defect and one old test."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        write(self.repo, "src/__init__.py", "")
        write(self.repo, "src/discounts.py", CODE)
        write(self.repo, "tests/__init__.py", "")
        write(self.repo, "tests/test_discounts.py", OLD_TEST)
        write(self.repo, ".garura/product/product/_index.yaml", INDEX)
        write(self.repo, ".garura/product/product/checkout/apply-code.md", PAGE)
        write(self.repo, ".garura/product/arch/CONSTRAINTS.md", "# Constraints\n")
        write(self.repo, ".garura/project/issues/_unfiled/specs/todo.md", "# Tasks\n\n- [ ] Task 1: Build checkout\n- [ ] Task 2: Fix the double discount (#12)\n")
        sh(self.repo, "git", "init", "-q", "-b", "main")
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "start")
        self.start = sh(self.repo, "git", "rev-parse", "HEAD").strip()
        self.work = os.path.join(self.repo, ".garura/project/issues/12/context/fix-work")
        write(self.work, "report.md", REPORT)

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def commit(self, message, *files):
        sh(self.repo, "git", "add", *files)
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", message)

    # -- the analysis -------------------------------------------------------------------------
    def analysis(self, **change):
        a = {
            "outcome": "fix",
            "summary": "A discount code given twice is taken off twice.",
            "reproduction": {"steps": ["Put 50.00 in the basket", "Enter SAVE5", "Enter SAVE5 again"],
                             "command": "python3 -c 'from src.discounts import total; print(total(...))'",
                             "seen": "the shopper pays 40", "expected": "the shopper pays 45", "reproduced": True},
            "location": {"layer": "server", "file": "src/discounts.py", "lines": "1-5", "symbol": "total"},
            "reduced": "total with the same code listed two times",
            "cause": {"what": "total walks the list of codes and adds each entry's amount to what it takes off",
                      "why": "nothing makes the list unique, so a repeated entry adds its amount a second time"},
            "feature": {"id": "fn-apply-code", "page": "checkout/apply-code.md",
                        "criterion": "Must never: a code comes off the total more than once"},
            "new_need": None,
            "scope": [{"file": "src/discounts.py", "change": "each code is counted once"}],
            "stop": None,
            "found_on_the_way": [],
            "sources": [{"part": "cause", "source": "src/discounts.py:1-5"}],
            "title": "a discount code counts once", "approve": "A discount code entered twice comes off once.",
            "expectations": [{"id": "E1", "says": "SAVE5 entered twice on a basket of 50 takes 45."}],
            "context": {"today": "Each entry of a code comes off.", "sources": [{"source": "the feature page", "gave": "a code comes off once"}]},
            "history": {"says": "The total was written so.", "introduced": {"commit": self.start, "issue": "3", "why": "no test entered a code twice"},
                        "must_hold": ["two different codes both count"], "looked": [{"source": "commit " + self.start[:8], "gave": "the first total"}]},
            "intent": {"changes": False, "which": "fn-apply-code", "page": "checkout/apply-code.md", "words": "a code comes off the total more than once", "says": "It stays."},
            "approach": {"should": "A code comes off once.", "gap": "Nothing makes the list unique.", "says": "Each code is counted once.", "rests_on": []},
            "blast_radius": {"reaches": "Nothing else adds codes.", "tests": [{"test": "tests/test_discounts.py", "do": "run"}], "missed": "it enters each code once"},
            "assumptions": [],
        }
        a.update(change)
        write(self.work, "analysis.json", json.dumps(a))
        return a

    def check_analysis(self):
        return quiet(check_analysis.main, [
            "--analysis", os.path.join(self.work, "analysis.json"), "--parts", os.path.join(self.work, "parts"),
            "--report", os.path.join(self.work, "report.md"), "--product", os.path.join(self.repo, ".garura/product/product"),
            "--repo", self.repo])


class AnalysisTest(Repo):
    def test_s8_a_full_analysis_passes(self):
        """S8: steps, location, cause, feature and criterion, and scope are all named."""
        self.analysis()
        code, out = self.check_analysis()
        self.assertEqual(code, 0, out)

    def test_s8_missing_steps_location_and_scope_fail(self):
        """S8: an analysis with no steps, no location and no scope is refused."""
        self.analysis(reproduction={"steps": [], "command": "", "seen": "", "expected": "", "reproduced": True},
                      location={}, scope=[])
        code, out = self.check_analysis()
        self.assertEqual(code, 1)
        text = " ".join(out["errors"])
        for needle in ("reproduction steps", "No location", "scope is empty"):
            self.assertIn(needle, text)

    def test_s8_a_cause_that_repeats_the_report_is_a_symptom(self):
        """S8: the cause is the skill's own words, not the report's."""
        self.analysis(cause={"what": "typed the code SAVE5 two times at checkout my total dropped",
                             "why": "the loop has no check"})
        code, out = self.check_analysis()
        self.assertEqual(code, 1)
        self.assertIn("not the symptom", " ".join(out["errors"]))

    def test_s8_the_feature_must_be_live_and_the_criterion_on_its_page(self):
        """S8: a superseded feature, or a criterion its page does not hold, is refused."""
        self.analysis(feature={"id": "fn-old-fee", "criterion": "x"})
        self.assertIn("not a live feature", " ".join(self.check_analysis()[1]["errors"]))
        self.analysis(feature={"id": "fn-apply-code", "criterion": "Must never: the basket is empty"})
        self.assertIn("not a line of the page", " ".join(self.check_analysis()[1]["errors"]))

    def test_s5_the_scope_never_names_a_test_the_model_or_the_design(self):
        """S5: the scope holds no test, nothing under the product model or the design, not the quality bar."""
        self.analysis(scope=[{"file": "tests/test_discounts.py", "change": "x"},
                             {"file": ".garura/product/product/checkout/apply-code.md", "change": "x"},
                             {"file": ".garura/product/arch/CONSTRAINTS.md", "change": "x"}])
        text = " ".join(self.check_analysis()[1]["errors"])
        self.assertIn("names the test", text)
        self.assertIn("never changes the product model", text)

    def test_s2_the_test_writers_part_never_names_the_cause_or_scope(self):
        """S2: whatever the analysis says in a part of the test writer's, it names no scope file and holds no cause."""
        a = self.analysis()
        steps = dict(a["reproduction"], steps=["Look at src/discounts.py."])
        self.analysis(reproduction=steps)
        self.assertIn("names src/discounts.py", " ".join(self.check_analysis()[1]["errors"]))
        self.analysis(expectations=[{"id": "E1", "says": "The bill is right: " + a["cause"]["what"]}])
        self.assertIn("repeats the cause", " ".join(self.check_analysis()[1]["errors"]))
        self.analysis()
        self.assertEqual(self.check_analysis()[0], 0)
        with open(os.path.join(self.work, "parts/tests.md"), encoding="utf-8") as fh:
            part = fh.read()
        for words in ("the shopper pays 40.", "e1: save5 entered twice", "two different codes both count", "rewrite none of them"):
            self.assertIn(words, part.lower())
        for words in ("src/discounts.py", a["cause"]["why"], a["history"]["introduced"]["commit"], "no test entered a code twice"):
            self.assertNotIn(words, part)

    def test_defect_1286_the_name_of_a_script_inside_the_name_of_its_test_is_not_the_script(self):
        a = {"scope": [{"file": "src/discounts.py"}], "cause": {}}
        for text, named in (("- tests/test_discounts.py: it expects 40.", False), ("- tests/discounts.pyc and my-discounts.py", False),
                            ("- src/discounts.py: it adds up", True), ("- look at `discounts.py`.", True), ("(discounts.py)", True), ("lib/discounts.py", True)):
            errors = []
            check_analysis.check_parts(a, text, "", errors)
            self.assertEqual(bool(errors), named, text)

    def test_s2_the_builders_part_never_names_a_test(self):
        """S2: whatever the analysis says in a part of the builder's, it names no test, and no expectation reaches it."""
        self.analysis(scope=[{"file": "src/discounts.py", "change": "make tests/test_discounts.py pass"}])
        self.assertIn("names a test", " ".join(self.check_analysis()[1]["errors"]))
        a = self.analysis()
        self.assertEqual(self.check_analysis()[0], 0)
        with open(os.path.join(self.work, "parts/builder.md"), encoding="utf-8") as fh:
            part = fh.read()
        self.assertIn(a["cause"]["why"], part)
        self.assertIn("two different codes both count", part)
        for words in ("test_discounts", a["expectations"][0]["says"], a["history"]["introduced"]["commit"]):
            self.assertNotIn(words, part)

    def test_s4_a_new_need_has_its_words_the_features_read_and_no_scope(self):
        """S4: a report no feature covers is a new need; nothing is fixed."""
        self.analysis(outcome="new_need", new_need="Pay one bill with two cards.",
                      features_read=["fn-apply-code"], scope=[])
        code, out = self.check_analysis()
        self.assertEqual(code, 0, out)
        self.analysis(outcome="new_need", new_need="Pay with two cards.", features_read=["fn-apply-code"],
                      scope=[{"file": "src/discounts.py", "change": "x"}])
        self.assertIn("scope stays empty", " ".join(self.check_analysis()[1]["errors"]))

    def test_s4_nothing_is_a_new_need_without_a_product_model(self):
        """S4: with no product model, a report cannot be called a new need."""
        shutil.rmtree(os.path.join(self.repo, ".garura/product/product"))
        self.analysis(outcome="new_need", new_need="x", features_read=["none"], scope=[])
        self.assertIn("no product model", " ".join(self.check_analysis()[1]["errors"]))

    def test_s8_a_project_with_no_model_says_so(self):
        """S8: with no product model, a fix names no feature and says the model is absent."""
        shutil.rmtree(os.path.join(self.repo, ".garura/product/product"))
        self.analysis(feature=None, intent=None)
        self.assertEqual(self.check_analysis()[0], 0)

    def test_s8_a_fix_names_a_feature_only_when_the_analyst_had_to_look(self):
        """S8: the report said what the right result is, so nobody opened the product model."""
        self.analysis(feature=None, intent=None, blast_radius=None, context=None)
        code, out = self.check_analysis()
        self.assertEqual(code, 0, out)

    def test_s3_cannot_reproduce_says_what_was_tried_and_asks(self):
        """S3: a defect that cannot be reproduced stops with what was tried and a question."""
        self.analysis(outcome="cannot_reproduce", scope=[], stop={"reason": "", "question": ""})
        text = " ".join(self.check_analysis()[1]["errors"])
        self.assertIn("question for the person", text)
        self.assertIn("what was tried", text)
        self.analysis(outcome="cannot_reproduce", scope=[], tried=["timing", "state"],
                      stop={"reason": "it passed 50 times", "question": "On which browser did you see it?"})
        self.assertEqual(self.check_analysis()[0], 0)

    def test_s9_a_decision_or_a_design_change_stops_and_asks(self):
        """S9: needs_decision and needs_design carry a reason and a question, and fix nothing."""
        for outcome in ("needs_decision", "needs_design"):
            self.analysis(outcome=outcome, scope=[], stop={"reason": "the page says two things",
                                                          "question": "Which rule wins?"})
            self.assertEqual(self.check_analysis()[0], 0, outcome)
            self.analysis(outcome=outcome, scope=[{"file": "src/discounts.py", "change": "x"}],
                          stop={"reason": "r", "question": "q"})
            self.assertEqual(self.check_analysis()[0], 1, outcome)


class RiskyFixTest(Repo):
    """S21: a fix that touches something risky needs the person's yes to its approach, while the check is on."""

    def setUp(self):
        super().setUp()
        write(self.repo, ".garura/core/config.yaml", "platform: local\n")
        self.analysis()

    def answer(self, report=REPORT, level="standard"):
        write(self.work, "report.md", report)
        write(self.repo, ".garura/core/config.yaml", "platform: local\ndepth: %s\n" % level)
        return quiet(check_analysis.main, [
            "--analysis", os.path.join(self.work, "analysis.json"), "--parts", os.path.join(self.work, "parts"), "--report",
            os.path.join(self.work, "report.md"), "--product", os.path.join(self.repo, ".garura/product/product"), "--repo", self.repo, "--issue-dir",
            ".garura/project/issues/12", "--out", os.path.join(self.work, "checks/analysis.json")])[1]

    def scope(self, *more):
        return quiet(check_scope.main, ["check", "--analysis", os.path.join(self.work, "analysis.json"), "--start-head", self.start, "--issue",
                                        "12", "--repo", self.repo, "--work", ".garura/project/issues/12/context/fix-work"] + list(more))[1]

    def test_S21_the_analysis_names_the_risky_words_and_what_a_revert_leaves(self):
        out = self.answer()
        self.assertEqual((out["risky"], out["risk_words"], out["revert_flags"]), (False, [], []))
        out = self.answer(REPORT + " Then the payment was refunded.")
        self.assertEqual((out["risky"], out["risk_words"]), (True, ["payment", "refunded"]))
        write(self.repo, "db/migrations/1_x.sql", "x\n")
        self.analysis(scope=[{"file": "src/discounts.py", "change": "once"}, {"file": "db/migrations/1_x.sql", "change": "a column"}])
        self.assertIn("a data migration (db/migrations/1_x.sql)", self.answer()["revert_flags"][0])

    def test_S21_the_scope_check_stops_a_risky_fix_nobody_said_yes_to(self):
        self.answer(REPORT + " Then the payment was refunded.")
        sh(self.repo, "git", "add", ".garura/core")
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "config")
        self.start = sh(self.repo, "git", "rev-parse", "HEAD").strip()
        write(self.repo, "src/discounts.py", FIXED_CODE)
        self.assertIn("no one said yes to its approach", " ".join(self.scope()["problems"]))
        clear = " ".join(self.scope("--not-risky", "it only counts the code once")["problems"])
        self.assertNotIn("approach", clear)
        self.assertIn("No one said yes to the analysis of this fix", clear)  # every fix waits for that yes (S16)
        with open(os.path.join(self.repo, ".garura/core/config.yaml"), "a", encoding="utf-8") as fh:
            fh.write("human:\n  fix-work: off\n")  # an older config; no setting skips this yes
        self.assertIn("No one said yes to the analysis of this fix", " ".join(self.scope("--not-risky", "it only counts the code once")["problems"]))
        os.remove(os.path.join(self.work, "risk.json"))
        self.assertIn("no one said yes", " ".join(self.scope()["problems"]))
        write(self.work, "answer.json", '{"words": "yes, go"}')
        self.assertFalse(self.scope()["ok"], "a yes that does not say what it was given for let the fix pass")
        p = risky_fix(self)
        self.assertIn("no one said yes to its approach", " ".join(check_fix(p)["problems"]))
        self.assertTrue(p.approve()["ok"])
        self.assertEqual(check_fix(p)["problems"], [])


def risky_fix(case, level="standard", config="evidence: off\n"):
    """A run of /fix-work whose defect names a deletion, analysed, and fixed in the one file of its scope."""
    p = Project("fix-work", level=level, config=config)
    case.addCleanup(p.close)
    p.make_risky().start()
    put("src/book.py", "x = 2\n")
    return p


def check_fix(p):
    """What the scope check answers for the fix as it is."""
    return call(check_scope.main, ["check", "--analysis", p.work + "/analysis.json", "--start-head", sh(".", "git", "rev-parse", "HEAD").strip(),
                                   "--issue", "9", "--work", p.work])[1]


class TheYesToARiskyFix(unittest.TestCase):
    """S21: a yes lets a fix pass only while what was approved is word for word the same, for the same defect and on the
    computer where it was given."""

    def refused(self, p):
        out = check_fix(p)
        self.assertFalse(out["ok"], "the fix passed on a yes that does not count")
        said = [x for x in out["problems"] if re.search(r"\byes\b", x)]
        self.assertTrue(said, "nothing says that the person's yes is missing: %s" % out["problems"])
        return " ".join(said)

    def test_S21_a_run_started_again_says_when_they_approved_it_and_asks_nothing_again(self):
        """fn-doubt-risky-fix criterion-4"""
        for before, config, more in (("broke off", "evidence: summary\n", []), ("closed", "evidence: summary\n", []),
                                     ("broke off", "evidence: summary\n", ["--new"]), ("broke off", "evidence: off\n", [])):
            with self.subTest(before=before, evidence=config.split()[1], more=more):
                p = risky_fix(self, config=config)
                self.assertTrue(p.approve()["ok"])
                if before == "closed":
                    p.run.data["closed"] = p.began + 79000
                    p.run.save()
                put(p.work + "/report.md", DELETED)  # the command copies the issue again before each start
                self.assertRegex(p.again(*more), APPROVED + r"[^.\"]*\d")
                self.assertEqual(check_fix(p)["problems"], [])
                p.close()

    def test_S21_what_changed_after_the_yes_stops_the_fix_and_says_what_is_different(self):
        """fn-doubt-risky-fix never-4: the approach, its contract, the scope with what cannot be undone, the feature page."""
        page = ".garura/product/product/fn-book.md"
        for level in ("standard", "light"):  # with the check on, and off
            p = risky_fix(self, level)
            if level == "light":
                self.assertIn("No one said yes to the analysis", " ".join(check_fix(p)["problems"]))  # the check is off, and the fix waits all the same
            p.approach()
            if level == "standard":
                p.ask_doubt()
                p.answer_doubt()
            p.show_page()
            p.say_yes()
            for what, path, old, new, then, now in (
                    ("the approach", p.work + "/approach.md", "its row stays", "its row is deleted for good", "row stays", "deleted for good"),
                    ("the contract", p.work + "/approach.md", "is never removed", "is removed after a year", "never removed", "after a year"),
                    ("the scope", p.work + "/analysis.json", '"scope": [', '"scope": [{"file": "db/migrations/2_visits.sql", "change": "the rows go"}, ', "", "2_visits.sql"),
                    ("the feature page", page, "the free times", "the taken times", "free times", "taken times")):
                with self.subTest(level=level, changed=what):
                    p.change(path, old, new)
                    try:
                        plain = self.refused(p)
                    finally:
                        p.change(path, new, old)
                    self.assertTrue(says_what_changed(plain, then, now), plain)
            self.assertEqual(check_fix(p)["problems"], [], "all of it is again what they approved")
            p.close()

    def test_S21_the_yes_to_one_defect_is_none_to_another_defect_or_finding_of_the_issue(self):
        """fn-doubt-risky-fix never-3"""
        other = dict(ANALYSIS, summary="A bill of a deleted visit is sent.", cause={"what": "the bill is made first", "why": "nothing looks at the visit"},
                     scope=[{"file": "src/book.py", "change": "no bill is made for a deleted visit"}])
        finding = "# %s (Required), from the review of pull request #4\n\n%s\n"
        for first, then in ((DELETED, "The bill of a deleted visit is sent.\n"),
                            (finding % ("F1", "A deleted visit comes back."), finding % ("F2", "The bill of a deleted visit is sent."))):
            with self.subTest(then=then):
                p = risky_fix(self, config="evidence: summary\n")
                p.report(first)
                self.assertTrue(p.approve()["ok"])
                p.report(then)  # the command writes it before it starts the run; the analysis is still the old one
                self.assertNotIn(APPROVED, p.again())
                p.report(then, other)
                self.refused(p)
                p.close()

    def test_S21_a_yes_given_on_another_computer_does_not_count_here(self):
        """fn-doubt-risky-fix never-3"""
        p = risky_fix(self, config="evidence: summary\n")
        with another_computer():
            self.assertTrue(p.approve()["ok"])
        self.assertNotIn(APPROVED, p.again())
        self.refused(p)
        if p.ask_doubt()["ok"]:  # a new look may be asked for here, and need not be: the approach is the same
            p.answer_doubt()
        p.show_page()
        p.say_yes()
        self.assertEqual(check_fix(p)["problems"], [])


class ProveItTest(Repo):
    def run_tests(self, cmd, expect, says=None):
        args = ["--cmd", cmd, "--expect", expect, "--repo", self.repo,
                "--log", os.path.join(self.work, "checks/x.log")]
        if says:
            args += ["--says", says]
        return quiet(run_tests.main, args)

    def test_s1_the_defects_test_fails_on_the_code_as_it_is(self):
        """S1: the new test fails before any fix, and the check calls that a red."""
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        code, out = self.run_tests("python3 -m unittest tests.test_twice", "fail")
        self.assertEqual((code, out["result"]), (0, "failed"), out)

    def test_s1_a_test_that_passes_today_does_not_show_the_defect(self):
        """S1: a test that passes on today's code is no proof."""
        code, out = self.run_tests("python3 -m unittest tests.test_discounts", "fail")
        self.assertEqual((code, out["result"]), (1, "passed"))
        self.assertIn("does not show the defect", out["note"])

    def test_s1_an_import_error_is_not_a_red(self):
        """S1: a test that stops on an import error did not test the defect."""
        write(self.repo, "tests/test_broken.py", "from src.nothing import total\n")
        code, out = self.run_tests("python3 -m unittest tests.test_broken", "fail")
        self.assertEqual((code, out["result"]), (1, "did_not_run"), out)

    def test_s2_the_check_result_holds_no_line_of_the_test(self):
        """S2: the JSON the builder sees holds the verdict and plain words, never the test's output."""
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        _, out = self.run_tests("python3 -m unittest tests.test_twice", "fail", says="the shopper pays 40, not 45")
        text = json.dumps(out)
        self.assertNotIn("test_code_entered_twice", text)
        self.assertNotIn("assertEqual", text)
        self.assertEqual(out["plain"], "the shopper pays 40, not 45")

    def test_s6_after_the_fix_the_test_and_the_suite_pass(self):
        """S6: the defect's test passes, then the full suite passes."""
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        write(self.repo, "src/discounts.py", FIXED_CODE)
        self.assertEqual(self.run_tests("python3 -m unittest tests.test_twice", "pass")[0], 0)
        self.assertEqual(self.run_tests("python3 -m unittest discover -s tests -t .", "pass")[0], 0)

    def test_s6_where_the_design_says_so_the_picked_files_run_apart(self):
        """S6 (#1187): with a scope file whose files run apart, they run apart while the (fake) machine has room; a real
        failure fails the run; with the design's no, --cmd runs in one call and the answer says why."""
        import ramp_tests
        saved = ramp_tests.load_now, ramp_tests.free_now, ramp_tests.STEP
        ramp_tests.load_now, ramp_tests.free_now, ramp_tests.STEP = (lambda: 0.1), (lambda: 90), 0.05
        self.addCleanup(lambda: setattr(ramp_tests, "load_now", saved[0]) or setattr(ramp_tests, "free_now", saved[1])
                        or setattr(ramp_tests, "STEP", saved[2]))
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        scope = os.path.join(self.work, "checks/test-scope.json")
        write(self.work, "checks/test-scope.json", json.dumps({"ok": True, "apart": True, "base_command": "python3 -m unittest",
                                                               "files": ["tests/test_twice.py", "tests/test_discounts.py"]}))
        code, out = quiet(run_tests.main, ["--cmd", "unused", "--expect", "pass", "--repo", self.repo, "--scope-file", scope,
                                           "--log", os.path.join(self.work, "checks/x.log")])
        self.assertEqual((code, out["result"], out["run"]["apart"], out["run"]["files"]), (1, "failed", True, 2), out)
        write(self.repo, "src/discounts.py", FIXED_CODE)
        code, out = quiet(run_tests.main, ["--cmd", "unused", "--expect", "pass", "--repo", self.repo, "--scope-file", scope,
                                           "--log", os.path.join(self.work, "checks/x.log")])
        self.assertEqual((code, out["result"], out["run"]["fails_only_beside_others"]), (0, "passed", 0), out)
        write(self.work, "checks/test-scope.json", json.dumps({"ok": True, "apart": False, "files": [],
                                                               "apart_why": "the design says they share one database"}))
        code, out = quiet(run_tests.main, ["--cmd", "python3 -m unittest tests.test_twice", "--expect", "pass", "--repo", self.repo,
                                           "--scope-file", scope, "--log", os.path.join(self.work, "checks/x.log")])
        self.assertEqual((code, out["run"]), (0, {"apart": False, "why": "the design says they share one database"}), out)

    def test_s6_zero_tests_is_not_a_pass(self):
        """S6: a suite that ran no test did not pass."""
        os.makedirs(os.path.join(self.repo, "empty"))
        code, out = self.run_tests("python3 -m unittest discover -s empty", "pass")
        self.assertEqual((code, out["result"]), (1, "did_not_run"), out)


class ScopeTest(Repo):
    def snapshot(self, *files):
        out = os.path.join(self.work, "tests-snapshot.json")
        quiet(check_scope.main, ["snapshot", "--files", *files, "--repo", self.repo, "--out", out])
        return out

    def setUp(self):
        super().setUp()
        patch = unittest.mock.patch.object(check_scope, "waits_for_yes", return_value=None)  # the yes has tests of its own (S16, S21)
        patch.start()
        self.addCleanup(patch.stop)

    def scope(self, *extra):
        return quiet(check_scope.main, ["check", "--analysis", os.path.join(self.work, "analysis.json"), "--work", ".garura/project/issues/12/context/fix-work",
                                        "--start-head", self.start, "--issue", "12", "--repo", self.repo, *extra])

    def test_S16_the_check_never_runs_without_the_place_of_the_yes(self):
        self.analysis()
        code, out = quiet(check_scope.main, ["check", "--analysis", os.path.join(self.work, "analysis.json"), "--start-head", self.start, "--issue", "12", "--repo", self.repo])
        self.assertEqual((code, "needs --work" in out["error"]), (2, True), out)

    def test_s5_a_fix_inside_its_scope_passes(self):
        """S5: the scope file and the new test changed, and the ticked todo line; nothing else."""
        self.analysis()
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        snap = self.snapshot("tests/test_twice.py")
        write(self.repo, "src/discounts.py", FIXED_CODE)
        quiet(fix_run.main, ["tick", "--issue", "12", "--todo", os.path.join(self.repo, ".garura/project/issues/_unfiled/specs/todo.md")])
        code, out = self.scope("--tests-snapshot", snap)
        self.assertEqual(code, 0, out)

    def test_s5_a_file_outside_the_scope_fails(self):
        """S5: a change to a file the analysis did not name is refused."""
        self.analysis()
        write(self.repo, "src/discounts.py", FIXED_CODE)
        write(self.repo, "src/other.py", "x = 1\n")
        code, out = self.scope()
        self.assertEqual(code, 1)
        self.assertIn("src/other.py", " ".join(out["problems"]))

    def test_s7_a_secret_in_the_fix_stops_it_before_the_commit(self):
        self.analysis()
        write(self.repo, "src/discounts.py", FIXED_CODE + 'API_KEY = "%s"\n' % ("a1B2c3D4" * 4))
        code, out = self.scope()
        self.assertEqual(code, 1)
        self.assertIn("src/discounts.py looks like a secret", " ".join(out["problems"]))
        self.assertNotIn("a1B2c3D4", json.dumps(out))

    def test_S23_an_existing_test_is_rewritten_only_when_the_analysis_says_so(self):
        for text, ok in ((OLD_TEST.replace("import total\n", "import total, x\n").replace("\n\nif __name__", "\n    def test_more(self):\n        self.assertTrue(True)\n\n\nif __name__"), True),
                         (OLD_TEST.replace("45)", "44)"), False), (OLD_TEST.replace('        self.assertEqual', '        pass  # self.assertEqual'), False)):
            write(self.repo, "tests/test_discounts.py", text)
            snap = os.path.join(self.work, "snap.json")
            self.assertEqual(quiet(check_scope.main, ["snapshot", "--files", "tests/test_discounts.py", "--repo", self.repo, "--out", snap])[0], 0)
            for named in (False, True):
                a = self.analysis()
                if named:
                    self.analysis(blast_radius=dict(a["blast_radius"], tests=[{"test": "tests/test_discounts.py::test_one_code", "do": "rewrite", "why": "it is wrong"}]))
                out = quiet(check_scope.main, ["check", "--analysis", os.path.join(self.work, "analysis.json"), "--start-head", self.start, "--issue", "12", "--repo", self.repo,
                                               "--work", ".garura/project/issues/12/context/fix-work", "--tests-snapshot", snap])[1]
                said = "tests/test_discounts.py::test_one_code was there already and is rewritten, and the analysis you read does not say so" in " ".join(out["problems"])
                self.assertEqual(said, not ok and not named, out)

    def test_S23_leave_to_rewrite_one_test_is_none_for_its_neighbour(self):
        two = OLD_TEST.replace("\n\nif __name__", "\n    def test_none(self):\n        self.assertEqual(total({\"sum\": 50, \"discounts\": {}}, []), 50)\n\n\nif __name__")
        write(self.repo, "tests/test_discounts.py", two)
        self.commit("two tests", "tests/test_discounts.py")
        start = sh(self.repo, "git", "rev-parse", "HEAD").strip()
        says = lambda text: (write(self.repo, "tests/test_discounts.py", text), check_scope.rewrites(self.repo, start, "tests/test_discounts.py", {"test_one_code"}))[1]  # noqa: E731
        self.assertEqual(says(two.replace("45)", "44)")), [])
        self.assertEqual(says(two.replace("[]), 50)", "[]), 51)")), ["test_none"])
        self.assertEqual(says(two.replace("test_none(self):\n", "test_none(self):\n        return\n")), ["test_none"])  # it only gained a line, and checks nothing
        self.assertEqual(says(two.replace("class TotalTest", "class OtherTest")), ["a line outside its tests"])

    def test_S23_every_expectation_the_person_read_has_its_test(self):
        self.analysis()
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        freeze = lambda *shows: quiet(check_scope.main, ["snapshot", "--files", "tests/test_twice.py", "--repo", self.repo, "--out", os.path.join(self.work, "snap.json"),  # noqa: E731
                                                         "--analysis", os.path.join(self.work, "analysis.json")] + [a for s in shows for a in ("--shows", s)])[1]
        self.assertIn("no test is named for E1", freeze()["plain"])
        self.assertIn("is in none of the files", freeze("E1=test_gone")["plain"])
        self.assertTrue(freeze("E1=tests/test_twice.py::test_code_entered_twice_comes_off_once")["ok"])

    def test_S23_the_analysis_never_says_that_a_test_is_rewritten_that_is_not_there(self):
        a = self.analysis()
        self.analysis(blast_radius=dict(a["blast_radius"], tests=[{"test": "tests/test_gone.py", "do": "rewrite", "why": "x"}]))
        self.assertIn("there is no such test", " ".join(self.check_analysis()[1]["errors"]))

    def test_s5_the_model_and_the_design_never_change(self):
        """S5: the product model, the design and the quality bar are refused even when named in the scope."""
        self.analysis(scope=[{"file": ".garura/product/product/checkout/apply-code.md", "change": "x"}])
        write(self.repo, ".garura/product/product/checkout/apply-code.md", PAGE + "\nmore\n")
        write(self.repo, ".garura/product/arch/DESIGN.md", "# Design\n")
        code, out = self.scope()
        self.assertEqual(code, 1)
        self.assertEqual(len(out["problems"]), 2, out)

    def test_s2_the_builder_never_changes_the_test(self):
        """S2: a test changed after it was shown to fail is refused."""
        self.analysis()
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        snap = self.snapshot("tests/test_twice.py")
        write(self.repo, "tests/test_twice.py", NEW_TEST.replace("45)", "40)"))
        code, out = self.scope("--tests-snapshot", snap)
        self.assertEqual(code, 1)
        self.assertIn("changed after it was shown to fail", " ".join(out["problems"]))

    def test_s5_the_test_writer_writes_only_tests(self):
        """S5: a file the test writer reports that is not a test is refused."""
        self.analysis()
        write(self.repo, "src/helper.py", "x = 1\n")
        snap = self.snapshot("src/helper.py")
        self.assertIn("not a test file", " ".join(self.scope("--tests-snapshot", snap)[1]["problems"]))

    def test_s5_todo_may_change_only_by_a_tick(self):
        """S5: the task list (specs/todo.md) may only gain a tick."""
        self.analysis()
        write(self.repo, ".garura/project/issues/_unfiled/specs/todo.md", "# Tasks\n\n- [ ] Task 1: Build checkout, rewritten\n- [ ] Task 2: Fix the double discount (#12)\n")
        self.assertIn(".garura/project/issues/_unfiled/specs/todo.md", " ".join(self.scope()[1]["problems"]))

    def test_s3_s4_s9_a_stopped_run_changes_nothing(self):
        """S3, S4, S9: a run that stops changes nothing outside its issue folder."""
        write(self.work, "analysis.json", "{}")
        args = ["check", "--none", "--start-head", self.start, "--issue", "12", "--repo", self.repo]
        self.assertEqual(quiet(check_scope.main, args)[0], 0)
        write(self.repo, "src/discounts.py", FIXED_CODE)
        self.assertEqual(quiet(check_scope.main, args)[0], 1)


class FloorTest(Repo):
    """fix-work runs the shared floor guard with the bar fixed (S6)."""

    def floor(self):
        return quiet(floor_guard.main, ["--start-head", self.start, "--repo", self.repo, "--bar", "fixed"])

    def kinds(self):
        return sorted({v["kind"] for v in self.floor()[1]["findings"]})

    def test_s6_a_clean_fix_passes_the_floor(self):
        """S6: the fix and a new test with real assertions are clean."""
        write(self.repo, "src/discounts.py", FIXED_CODE)
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        code, out = self.floor()
        self.assertEqual(code, 0, out)

    def test_s6_the_quality_bar_never_changes(self):
        """S6: CONSTRAINTS.md changed is a violation."""
        write(self.repo, ".garura/product/arch/CONSTRAINTS.md", "# Constraints\n\nnothing\n")
        self.assertEqual(self.kinds(), ["bar"])

    def test_s6_the_command_runs_the_shared_guard(self):
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("_shared/floor_guard.py --start-head <start_head> --bar fixed", fh.read())
        self.assertFalse(os.path.exists(os.path.join(HERE, "check_floor.py")), "no copy of the guard here")


class FakeTracker:
    def __init__(self, issues=()):
        self.issues = {i["number"]: i for i in issues}
        self.created = []

    def view_issue(self, number):
        return self.issues.get(int(number))

    def create_issue(self, title, body, kind=None, labels=()):
        self.created.append({"title": title, "body": body, "kind": kind, "labels": list(labels)})
        return {"number": 40, "title": title, "state": "open", "body": body, "type": kind}


class RunTest(Repo):
    def test_s10_the_issue_comes_from_what_was_typed_then_the_branch(self):
        """S10: #12 typed, else the branch's number, else _unfiled."""
        self.assertEqual(quiet(fix_run.main, ["issue", "--typed", "#12 the total", "--repo", self.repo])[1]["issue"], "12")
        self.assertEqual(quiet(fix_run.main, ["issue", "--typed", "the total is wrong", "--repo", self.repo])[1]["issue"], "_unfiled")
        sh(self.repo, "git", "checkout", "-qb", "feature/34-checkout")
        self.assertEqual(quiet(fix_run.main, ["issue", "--repo", self.repo])[1]["issue"], "34")

    def test_s10_a_typed_issue_is_read_through_the_tracker(self):
        t = FakeTracker([{"number": 12, "title": "Discount taken twice", "state": "open", "body": "b"}])
        code, out = quiet(fix_run.main, ["read-issue", "--issue", "12"], client=t)
        self.assertEqual((code, out["issue"]["title"]), (0, "Discount taken twice"))
        code, out = quiet(fix_run.main, ["read-issue", "--issue", "99"], client=t)
        self.assertEqual((code, out["ok"]), (1, False))

    def test_s10_no_issue_files_one_bug(self):
        """S10: with no issue, exactly one issue of type Bug with the label bug is filed."""
        t = FakeTracker()
        code, out = quiet(fix_run.main, ["file-issue", "--title", "Discount taken twice",
                                         "--body", "I entered SAVE5 twice and paid 40."], client=t)
        self.assertEqual((code, out["issue"]["number"]), (0, 40))
        self.assertEqual(t.created, [{"title": "Discount taken twice", "body": "I entered SAVE5 twice and paid 40.",
                                      "kind": "Bug", "labels": ["bug"]}])

    def test_s10_the_branch_is_fix_n_slug(self):
        """S10: the work happens on fix/<n>-<slug>."""
        out = quiet(fix_run.main, ["branch", "--issue", "12", "--title", "Discount code taken off twice, at checkout!"])[1]
        self.assertEqual(out["branch"], "fix/12-discount-code-taken-off-twice")

    def test_s11_tries_and_the_stop_come_from_the_config(self):
        """S11: fix-work.tries bounds the builder's rounds; 3 when the config says nothing. The stop is always on."""
        cfg = os.path.join(self.repo, "config.yaml")
        write(self.repo, "config.yaml", "human:\n  build-work: on\n  fix-work: off\n\nfix-work:\n  tries: 2\n")
        out = quiet(fix_run.main, ["settings", "--config", cfg])[1]
        self.assertEqual((out["tries"], out["human"]), (2, "on"))  # no setting turns the yes to a fix off
        out = quiet(fix_run.main, ["settings", "--config", os.path.join(self.repo, "none.yaml")])[1]
        self.assertEqual((out["tries"], out["human"]), (3, "on"))

    def test_s13_the_status_is_written_and_kept(self):
        """S13: every step writes the status file, and earlier keys stay."""
        issue_dir = os.path.join(self.repo, ".garura/project/issues/12")
        quiet(fix_run.main, ["status", "--issue-dir", issue_dir, "--step", "understand", "--set", "start_head=abc"])
        quiet(fix_run.main, ["status", "--issue-dir", issue_dir, "--step", "stopped", "--set", "why=cannot_reproduce"])
        with open(os.path.join(issue_dir, "checkpoint/fix-work.json")) as fh:
            data = json.load(fh)
        self.assertEqual((data["step"], data["start_head"], data["why"]), ("stopped", "abc", "cannot_reproduce"))

    def test_s7_the_task_that_names_the_issue_is_ticked(self):
        """S7: the specs/todo.md line naming #12 is ticked; #1 and #120 are not."""
        todo = os.path.join(self.repo, ".garura/project/issues/_unfiled/specs/todo.md")
        lines = "- [ ] Task 1: a (#1)\n- [ ] Task 2: b (#12)\n- [ ] Task 3: c (#120)\n- [ ] owed: d (#12)\n"
        write(self.repo, ".garura/project/issues/_unfiled/specs/todo.md", lines)
        out = quiet(fix_run.main, ["tick", "--issue", "12", "--todo", todo])[1]
        self.assertEqual(out["ticked"], [2])  # a note naming #12 is never built, so never ticked
        with open(todo) as fh:
            self.assertEqual(fh.read(), lines.replace("- [ ] Task 2:", "- [x] Task 2:"))
        self.assertEqual(quiet(fix_run.main, ["tick", "--issue", "99", "--todo", todo])[1]["ticked"], [])

    def test_s7_one_commit_holds_the_test_and_the_fix(self):
        """S7: one fix commit naming the issue, with the test and the fix, nothing left behind."""
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        write(self.repo, "src/discounts.py", FIXED_CODE)
        self.commit("fix(checkout): take each discount code off once (#12)", "tests/test_twice.py", "src/discounts.py")
        args = ["check-commit", "--start-head", self.start, "--issue", "12", "--tests", "tests/test_twice.py",
                "--scope", "src/discounts.py", "--repo", self.repo]
        code, out = quiet(fix_run.main, args)
        self.assertEqual(code, 0, out)

    def test_s10_branch_cut_makes_the_branch_here_and_never_reuses_one(self):
        """S10: the command cuts fix/<n>-<slug> through the script, with no skill; an existing name is refused."""
        args = ["branch", "--issue", "12", "--title", "Discount code taken off twice", "--cut", "--repo", self.repo]
        code, out = quiet(fix_run.main, args)
        self.assertEqual((code, out["branch"], out.get("cut")), (0, "fix/12-discount-code-taken-off-twice", True), out)
        self.assertEqual(sh(self.repo, "git", "rev-parse", "--abbrev-ref", "HEAD").strip(), out["branch"])
        sh(self.repo, "git", "switch", "-q", "main")
        code, out = quiet(fix_run.main, args)
        self.assertEqual(code, 1)
        self.assertIn("never reused", out["plain"])

    def test_s7_the_commit_holds_the_named_files_the_cause_and_the_issue_and_no_trailer(self):
        """S7: one commit through the script: the subject, the cause from the analysis, the issue, no attribution."""
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        write(self.repo, "src/discounts.py", FIXED_CODE)
        write(self.repo, "notes.txt", "not part of the fix\n")
        write(self.work, "analysis.json", json.dumps(self.analysis()))
        code, out = quiet(fix_run.main, ["commit", "--issue", "12", "--subject", "fix(checkout): take each code off once",
                                         "--analysis", os.path.join(self.work, "analysis.json"), "--body", "Show the bug first.",
                                         "--files", "tests/test_twice.py", "src/discounts.py", "--repo", self.repo])
        self.assertEqual(code, 0, out)
        self.assertIn("notes.txt", out["still_changed"])
        message = sh(self.repo, "git", "log", "-1", "--format=%B")
        self.assertIn("Issue: #12", message)
        self.assertIn("Show the bug first.", message)
        self.assertNotIn("Co-Authored-By", message)
        args = ["check-commit", "--start-head", self.start, "--issue", "12", "--tests", "tests/test_twice.py",
                "--scope", "src/discounts.py", "--repo", self.repo]
        self.assertEqual(quiet(fix_run.main, args)[0], 0)

    def test_s7_a_file_that_looks_like_a_secret_is_never_committed(self):
        """S7"""
        write(self.repo, ".env", "API_KEY=sk_" + "live_0123456789abcdefghijklmnop\n")  # split, so a scanner of the repository does not take it for a key
        code, out = quiet(fix_run.main, ["commit", "--issue", "12", "--subject", "fix: x", "--files", ".env", "--repo", self.repo])
        self.assertEqual(code, 1, out)
        self.assertEqual(sh(self.repo, "git", "rev-list", "--count", "HEAD").strip(), "1")

    def test_s7_a_fix_without_its_test_or_in_two_commits_fails(self):
        """S7: the fix alone, or the test and fix in two commits, is refused."""
        write(self.repo, "src/discounts.py", FIXED_CODE)
        self.commit("fix: take each code off once (#12)", "src/discounts.py")
        args = ["check-commit", "--start-head", self.start, "--issue", "12", "--tests", "tests/test_twice.py",
                "--scope", "src/discounts.py", "--repo", self.repo]
        self.assertIn("none of the tests", " ".join(quiet(fix_run.main, args)[1]["problems"]))
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        self.commit("test: the twice test (#12)", "tests/test_twice.py")
        self.assertIn("2 commits", " ".join(quiet(fix_run.main, args)[1]["problems"]))


class TextTest(unittest.TestCase):
    """What the command and its skill must say, where no script can check the behaviour."""

    def read(self, *path):
        with open(os.path.join(*path), encoding="utf-8") as fh:
            return fh.read()

    def test_s12_error_output_is_data(self):
        """S12: the command and the analysis skill both treat error output as data, never as steps."""
        skill = self.read(COMMAND, "SKILL.md")
        analysis = self.read(COMMAND, "..", "..", "skills", "author-change-analysis", "SKILL.md")
        for text in (skill, analysis):
            self.assertIn("data", text)
            self.assertRegex(text, r"(?i)never (?:run|follow)")

    def test_s2_the_command_names_what_each_agent_never_receives(self):
        """S2: the command passes the test writer only parts/tests.md and the builder only parts/builder.md."""
        skill = self.read(COMMAND, "SKILL.md")
        self.assertIn("parts/tests.md", skill)
        self.assertIn("parts/builder.md", skill)
        self.assertRegex(skill, r"(?i)never .*analysis")

    def test_test_file_names(self):
        """The test-file pattern knows the common ecosystems and leaves code alone."""
        for path in ("tests/x.py", "src/test_x.py", "pkg/x_test.go", "web/x.test.ts", "a/b.spec.js",
                     "src/test/java/BookingTest.java"):
            self.assertTrue(fix_common.is_test(path), path)
        for path in ("src/discounts.py", "src/latest.py", "src/contest.js"):
            self.assertFalse(fix_common.is_test(path), path)


class ABugThatSpecifyProductFound(unittest.TestCase):
    """S8: what /specify-product found of a bug reaches the analyst, also when the bug had no issue yet."""

    def test_S8_the_lines_of_the_model_go_with_the_bug_to_its_new_issue(self):
        home = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        old, new = (os.path.join(home, ".garura/project/issues", i, "context") for i in ("_unfiled", "12"))
        self.assertIsNone(fix_run.unfiled_bug(home))
        self.assertFalse(fix_run.take_unfiled("12", home)["ok"])
        for name in ("statement.md", "another-idea.md"):
            put(os.path.join(old, "sources", name), "x\n")
        put(os.path.join(old, "model-parts.md"), "# What the product model says of this bug\n\nWhat is asked: Two patients got one slot.\n\nWhat the person gave:\n"
            "- .garura/project/issues/_unfiled/context/sources/statement.md\n\n## A patient books\n\nx.md:1\n\n> - a/sources/another-idea.md\n")
        self.assertEqual(fix_run.unfiled_bug(home), "Two patients got one slot.")  # the command compares it with the bug it files
        self.assertEqual(fix_run.take_unfiled("12", home)["moved"], ["model-parts.md", "sources/statement.md"])
        self.assertEqual(sorted(os.listdir(new + "/sources")), ["statement.md"])
        self.assertEqual(os.listdir(old + "/sources"), ["another-idea.md"])  # what was given for something else stays
        self.assertIsNone(fix_run.unfiled_bug(home))

    def test_S8_the_command_hands_the_lines_to_the_analyst(self):
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("`<I>/context/model-parts.md` when it is there", " ".join(fh.read().split()))
        with open(os.path.join(COMMAND, "..", "_shared", "agent_limits.yaml"), encoding="utf-8") as fh:
            analyst = fh.read().split("\n  defect-analyst:")[1].split("\n  test-engineer:")[0]
        self.assertIn('"<issues>/*/<context>/model-parts.md"', analyst)


if __name__ == "__main__":
    unittest.main()
