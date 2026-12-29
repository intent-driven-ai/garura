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
import features  # noqa: E402
import from_code  # noqa: E402
import stop_page  # noqa: E402
import test_check_product_model as model  # noqa: E402
import test_run_manifest as runs  # noqa: E402
from test_manifest_support import COMMANDS, RoleCase, call, run_check, write  # noqa: E402

PRODUCT = runs.PRODUCT
Q2 = """
## Q2 — who is told
- Question: Is the person told that they were removed?
- Proposed answer: No.
- Rests on: removal.md:1
- Why it matters: they may wonder
- Example: a clinic; a shop; a bank
- Blocking: no
"""
Q9 = Q2.replace("Q2 — who is told", "Q9 — opening hours").replace("Is the person told that they were removed?", "Is the clinic open on Sundays?")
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
    "questions": ["Q2"],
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
        index["features"].append({"id": "fn-pay", "title": "Pay by card", "capability": "cap-removing", "intents": ["bi-1"], "stage": "proposed",
                                  "page": "care/paying/pay.md"})  # an earlier run left it proposed, under the capability this run writes
        write(PRODUCT + "/care/paying/pay.md", model.FEATURE.replace("Book a visit", "Pay by card", 1))
        with open(PRODUCT + "/QUESTIONS.md", "a", encoding="utf-8") as fh:
            fh.write(Q9)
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
        with open(PRODUCT + "/QUESTIONS.md", "a", encoding="utf-8") as fh:
            fh.write(Q2)
        write(self.work + "/analysis.json", self.said)


    def last_page_as_it_is(self):
        """The person answers the page that was made before."""
        self.say("yes, approved")
        return run_check.record_stop(self.run, "yes, approved", projects=self.projects)


class TheLastPage(unittest.TestCase):
    def written(self, said=ANALYSIS, settings=None):
        kind = type("P", (AProductThatIsThere,), {"said": said})
        case = type("C", (RoleCase, unittest.TestCase), {"command": "specify-product", "project_class": kind, "absent": runs.SpecifyProductRun.absent, "picks": runs.PICKS})()
        p = case.project("light", settings=settings)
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
        self.assertIn("Pay by card (fn-pay)", page.split("No part of this change")[1])
        shown = p.features()
        self.assertNotIn("Pay by card", shown["show"])
        p.show(shown["page"])
        p.features(words="yes")  # a plain yes covers the features of this change
        self.assertEqual((p.stages()["fn-remove-person"], p.stages()["fn-pay"]), ("confirmed", "proposed"))

    def test_S33_the_page_asks_and_the_yes_settles_only_the_questions_of_this_change(self):
        p, page = self.page()
        self.assertIn("### Q2: Is the person told that they were removed?", page)
        self.assertNotIn("Q9", page)
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual(list(stop_page.open_questions(PRODUCT + "/QUESTIONS.md")), ["Q1", "Q9"])  # Q9 has a proposed answer too, and nobody was asked

    def test_S33_a_new_question_the_analysis_leaves_out_is_refused(self):
        self.refused(change(questions=[]), "Q2 is an open question of this change")

    def test_S33_a_new_criterion_or_rule_the_analysis_leaves_out_is_refused(self):
        less = dict(ANALYSIS["changes"][1], criteria=ANALYSIS["changes"][1]["criteria"][:1])
        self.refused(change(changes=[ANALYSIS["changes"][0], less]), "leaves out what care/removing/remove-person.md newly holds")
        self.refused(change(changes=[dict(ANALYSIS["changes"][0], rules=[], says="It is new."), ANALYSIS["changes"][1]]), "newly holds")

    def test_S33_what_the_run_changed_stays_its_change_when_it_is_committed_before_the_yes(self):
        p, _ = self.page()
        p.git("add", "-A")
        p.git("commit", "-q", "-m", "the model")
        self.assertEqual(features.analysis_problems(p.run), [])
        self.assertIn("care/removing/capability.md", features.pages_changed(p.run))

    def test_S33_numbered_rules_and_rules_on_two_lines_are_counted_whole(self):
        page = "# Capability: X\n\n## Rules\n\n1. A refund is paid\n   once.\n2) A fee is never paid back.\n- One more.\n\n## Actions\n- no rule\n"
        self.assertEqual(features.counted(page), ["A refund is paid once.", "A fee is never paid back.", "One more."])
        import analysis
        self.assertIn("a refund is paid once", analysis.whole_lines(page))
        self.assertNotIn("a refund is paid", analysis.whole_lines(page))
        self.assertTrue(analysis.turned_around("The clerk refunds the whole fee.", "- Must never charge twice. The clerk refunds\n  the whole fee.\n"))

    def test_S33_half_a_rule_is_no_quote(self):
        half = dict(ANALYSIS["changes"][0], rules=[RULE, "An administrator removes a person"])
        self.refused(change(changes=[half, ANALYSIS["changes"][1]]), "quotes a rule that care/removing/capability.md does not hold")

    def test_S33_when_the_analysis_changes_after_the_yes_the_page_comes_back_with_what_changed(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        self.assertNotIn("again", p.features())
        write(p.work + "/analysis.json", change(approve="An administrator can remove a person at once."))
        page = p.features()
        self.assertNotIn("again", page)  # the features the person has before them are answered first
        p.show(page["page"])
        out = p.features(words="yes")
        self.assertEqual((out["next"], out["again"]), ("ask", True), out)
        changed = out["show"].split("## What changed since last time\n")[1].split("\n## ")[0]
        self.assertRegex(changed, r"You said yes on \d{4}-\d\d-\d\d")
        for words in ("takes over that person's plans first", "remove a person at once"):
            self.assertIn(words, changed)
        again = p.features()  # picked up again with no answer yet: it still waits, and still says what changed
        self.assertEqual((again["next"], again.get("again")), ("ask", True), again)
        self.assertIn("remove a person at once", again["show"].split("## What changed since last time\n")[1].split("\n## ")[0])
        p.show(again["page"])
        p.say("yes, approved")
        self.assertTrue(run_check.record_stop(p.run, "yes, approved", projects=p.projects)["ok"])
        self.assertEqual(p.features()["next"], "go-on")

    def test_S33_after_the_yes_an_analysis_that_no_longer_says_what_the_model_holds_is_refused(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        p.change(PRODUCT + "/care/removing/capability.md", RULE, "An administrator removes nobody")
        self.assertIn("quotes a rule", " ".join(features.analysis_problems(p.run)))
        with open(PRODUCT + "/care/removing/capability.md", encoding="utf-8") as fh:
            self.assertIn("removes nobody", fh.read())

    def test_S33_no_yes_is_recorded_to_an_analysis_that_changed_after_its_page(self):
        p, _ = self.page()
        write(p.work + "/analysis.json", change(approve="Something else."))
        self.assertIn("changed after the page was made", p.last_page_as_it_is()["plain"])

    def test_S10_with_the_stop_off_the_analysis_is_shown_and_nobody_is_waited_for(self):
        p, _ = self.written(settings={"specify-product": "off"})
        out = p.cli("page")[1]
        self.assertEqual((out["next"], p.stages()["cap-removing"]), ("go-on", "proposed"))
        for part in stop_page.ANALYSED:
            self.assertIn("## " + part, out["show"])

    def test_S33_a_rule_that_begins_with_a_word_on_stages_is_a_change_like_any_other(self):
        strip = lambda t: features.STAGE_LINE.sub("", t).split()  # noqa: E731
        self.assertNotEqual(strip("- At this stage: refunds need no approval"), strip("- At this stage: refunds need a yes"))
        self.assertEqual(strip("Serves: bi-1 \u00b7 Stage: proposed"), strip("Serves: bi-1 \u00b7 Stage: confirmed - 2026-12-01"))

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
