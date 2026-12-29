#!/usr/bin/env python3
"""#1262: the last page of /specify-product shows the change a person approves, and no other part of the product.

    python3 test_last_page.py

The product is there already: one confirmed feature, with its assumptions at the top of the list and its words in the README. The run adds
a capability of its own. Each test names what the person must read, or must not.
"""
import json
import os
import sys
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import from_code  # noqa: E402
import test_check_product_model as model  # noqa: E402
import test_run_manifest as runs  # noqa: E402
from test_manifest_support import COMMANDS, RoleCase, call, run_check, write  # noqa: E402

PRODUCT = runs.PRODUCT
RULE = "An administrator removes a person only after somebody else owns that person's plans"
NEVER = "a plan is left with no owner"
CAPABILITY = """# Capability: Removing people

For an administrator to remove a person. Serves bi-1.

## Rules

- %s (removal.md:2).

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Remove a person | administrator | the person, the new owner | the person is gone | no new owner: "Choose who takes over the plans" |
""" % RULE
FEATURE = """# Feature: Remove a person

Serves: bi-1   ·   Stage: proposed

## Intent
An administrator removes a person who left, and nothing that person made is lost.

## Context
- Who: an administrator
- Depends on: A3, A4
- Read first: bi-1
- Out of scope: people who come back

## Expectation
- What the person sees and enters: the person to remove and the new owner of the plans
- When it is refused: Remove a person > no new owner
- What the product keeps: the plan, with its new owner
- What it sends: nothing
- Acceptance criteria:
  - Given a person with two plans, when they are removed, then both plans belong to the new owner
  - Must never: %s
  - Must never: a removed person still signs in
- Example: Mia leaves; Ravi takes over her two plans

## Sources
- removal.md:1-3
""" % NEVER
A3 = "- A3 \u2014 a removed person is told by nobody. Basis: removal.md:1 names no message."
A4 = "- A4 \u2014 a plan has one owner at a time. Basis: removal.md:2 speaks of one."
ANALYSIS = {
    "title": "removing a person",
    "approve": "An administrator can remove a person who left, and somebody else takes over that person's plans first.",
    "changes": [
        {"page": "care/removing/capability.md", "title": "Removing people", "rules": [RULE]},
        {"page": "care/removing/remove-person.md", "title": "Remove a person", "criteria": [
            "Given a person with two plans, when they are removed, then both plans belong to the new owner",
            "Must never: " + NEVER, "Must never: a removed person still signs in"]}],
    "expectations": [{"id": "E1", "says": "Removing a person with two plans leaves both with the new owner."}],
    "context": {"today": "Nobody can remove a person today.", "sources": [{"source": "removal.md:1-3", "gave": "who removes, and what happens to the plans"}]},
    "history": {"says": "Nobody asked for it before.", "not_found": "The history holds no work on people.", "looked": []},
    "intent": {"changes": False, "which": "bi-1", "page": "intents/bi-1.md", "words": "a patient books a visit without phoning",
               "says": "It stays as it is."},
    "approach": {"should": "An administrator removes a person and names a new owner.", "gap": "Nothing removes a person.",
                 "says": "One capability with one feature is added.", "rests_on": [{"what": "one owner for each plan", "assumption": 2}]},
    "blast_radius": {"reaches": "The list of people loses a name.", "tests": [], "no_tests": "Nothing tests people today."},
    "assumptions": [{"number": "A3", "says": "A removed person is told by nobody.", "from": "made up"},
                    {"number": "A4", "says": "A plan has one owner at a time.", "from": "source", "rests_on": "removal.md:2"}],
    "questions": [],
}


def change(**more):
    """The analysis of this change, with something in it said otherwise."""
    return dict(json.loads(json.dumps(ANALYSIS)), **more)


class AProductThatIsThere(runs.ProductProject):
    """Everything of the clinic's bookings is confirmed and committed before this run, and one feature an earlier run left proposed."""
    said = ANALYSIS

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        runs.ProductProject.write_files(self)
        with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
            index = yaml.safe_load(fh)
        for kind in ("intents", "capabilities", "features"):
            for e in index[kind]:
                e["stage"] = "confirmed"
        index["capabilities"].append({"id": "cap-paying", "title": "Paying", "domain": "dom-care", "intents": ["bi-1"], "stage": "proposed",
                                      "page": "care/paying/capability.md"})
        write(PRODUCT + "/care/paying/capability.md", "# Capability: Paying\n\nFor patients to pay. Serves bi-1.\n\n| Action | Who | Gives | Gets back | Refused when (and the message) |\n"
                                                      "|---|---|---|---|---|\n| Pay | patient | a card | a receipt | none |\n")
        write(PRODUCT + "/_index.yaml", yaml.safe_dump(index, sort_keys=False))
        for page in ("intents/bi-1.md", "care/booking/book-visit.md"):
            self.change(PRODUCT + "/" + page, "proposed", "confirmed - 2026-12-01")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the product as it is")
        for folder, _, names in os.walk(PRODUCT):
            for name in names:
                os.utime(os.path.join(folder, name), (1700000000, 1700000000))

    def write_files(self):
        with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
            index = yaml.safe_load(fh)
        index["capabilities"].append({"id": "cap-removing", "title": "Removing people", "domain": "dom-care", "intents": ["bi-1"], "stage": "proposed",
                                      "page": "care/removing/capability.md"})
        index["features"].append({"id": "fn-remove-person", "title": "Remove a person", "capability": "cap-removing", "intents": ["bi-1"], "stage": "proposed",
                                  "page": "care/removing/remove-person.md"})
        write(PRODUCT + "/_index.yaml", yaml.safe_dump(index, sort_keys=False))
        write(PRODUCT + "/sources/removal.md", "An administrator removes a person who left.\nThe plans go to one new owner first.\nNo plan is lost.\n")
        write(PRODUCT + "/care/removing/capability.md", CAPABILITY)
        write(PRODUCT + "/care/removing/remove-person.md", FEATURE)
        with open(PRODUCT + "/ASSUMPTIONS.md", "a", encoding="utf-8") as fh:
            fh.write(A3 + "\n" + A4 + "\n")
        self.change(PRODUCT + "/README.md", "taking the calls for it.", "taking the calls for it. An administrator also removes people (removal.md:1-3).")
        write(self.work + "/analysis.json", self.said)


class TheLastPage(unittest.TestCase):
    def written(self, said=ANALYSIS):
        kind = type("P", (AProductThatIsThere,), {"said": said})
        case = type("C", (RoleCase, unittest.TestCase), {"command": "specify-product", "project_class": kind, "absent": runs.SpecifyProductRun.absent, "picks": runs.PICKS})()
        p = case.project("light")
        self.addCleanup(case.doCleanups)
        p.collect(p.started)
        return p, p.write_it(p.choices()[1]["prompt"])

    def page(self, said=ANALYSIS):
        p, out = self.written(said)
        self.assertEqual(out["next"], "go-on", out)
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        return p, out["show"]

    def refused(self, said, words):
        _, out = self.written(said)
        self.assertEqual((out["next"], out.get("agent")), ("start", "product-manager"), out)
        with open(".garura/project/issues/9/context/specify-product/check.json", encoding="utf-8") as fh:
            self.assertIn(words, " ".join(json.load(fh)["errors"]))

    def test_defect_1262_the_page_shows_the_rules_and_the_criteria_of_the_change(self):
        _, page = self.page()
        for words in (ANALYSIS["approve"], RULE, "both plans belong to the new owner", NEVER, "Removing people", "Remove a person"):
            self.assertIn(words, page)

    def test_defect_1262_the_page_says_nothing_of_the_rest_of_the_product(self):
        _, page = self.page()
        self.assertNotIn("Patients of a physiotherapy clinic book their own visits", page)  # README's first paragraph
        self.assertNotIn("two patients hold the same slot", page)

    def test_defect_1262_the_assumptions_are_those_of_the_change_and_all_of_them(self):
        _, page = self.page()
        self.assertIn("A removed person is told by nobody", page)
        self.assertIn("A plan has one owner at a time", page)
        for old in ("the front desk measures its phone time", "a code sent by email proves"):
            self.assertNotIn(old, page)

    def test_defect_1262_a_page_that_leaves_out_what_this_run_changed_is_refused(self):
        self.refused(change(changes=ANALYSIS["changes"][:1]), "This run changed care/removing/remove-person.md, and the page to approve does not name it")

    def test_defect_1262_a_page_that_names_what_this_run_did_not_change_is_refused(self):
        self.refused(change(changes=ANALYSIS["changes"] + [{"page": "care/booking/book-visit.md", "criteria": ["Must never: two patients hold the same slot"]}]),
                     "names care/booking/book-visit.md as changed, and this run did not change it")

    def test_defect_1262_a_rule_the_model_does_not_hold_is_refused(self):
        wrong = [dict(ANALYSIS["changes"][0], rules=["An administrator removes a person at any time"]), ANALYSIS["changes"][1]]
        self.refused(change(changes=wrong), "quotes a rule that care/removing/capability.md does not hold")

    def test_S33_a_quote_that_leaves_out_must_never_says_the_opposite_and_is_refused(self):
        turned = dict(ANALYSIS["changes"][1], criteria=["a removed person still signs in"])
        self.refused(change(changes=[ANALYSIS["changes"][0], turned]), "without its \"Must never\"")

    def test_defect_1262_a_new_assumption_of_the_changed_pages_that_the_analysis_leaves_out_is_refused(self):
        only = dict(ANALYSIS["approach"], rests_on=[])
        self.refused(change(assumptions=ANALYSIS["assumptions"][:1], approach=only), "A4")

    def test_S33_the_yes_confirms_what_this_change_touched_and_leaves_an_earlier_part_proposed(self):
        p, page = self.page()
        self.assertIn("Paying", page)  # named, as one this yes does not confirm
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual((p.stages()["cap-removing"], p.stages()["cap-paying"]), ("confirmed", "proposed"))

    def test_S33_the_page_asks_and_the_yes_settles_only_the_questions_of_this_change(self):
        p, page = self.page()
        self.assertNotIn("### Q1", page)
        self.assertTrue(p.last_page()["ok"])
        with open(PRODUCT + "/QUESTIONS.md", encoding="utf-8") as fh:
            self.assertNotIn("## Settled", fh.read())

    def test_defect_1262_a_features_page_shows_each_assumption_in_full(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        page = p.features()["show"]
        self.assertIn("a removed person is told by nobody", page)
        self.assertIn("a plan has one owner at a time", page)

    def test_defect_1262_a_sentence_that_cites_a_file_in_brackets_stays_without_the_brackets(self):
        said = from_code.summary_of("# P\n\nPatients book visits. An administrator also removes people (removal.md:1-3, 7). Its rules are in rules.py.\n")
        self.assertEqual(said, "Patients book visits. An administrator also removes people.")


if __name__ == "__main__":
    assert COMMANDS and call and run_check
    unittest.main()
