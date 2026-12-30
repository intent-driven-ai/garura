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
    "kind": "new requirement", "title": "removing a person",
    "asked": "An administrator wants to remove a person who left, and hand that person's plans to somebody else first.",
    "why": "People who left can still sign in.", "earlier": "Nothing was done about it before.",
    "changes": [
        {"page": "care/removing/capability.md", "title": "Removing people", "said": [], "now": [RULE]},
        {"page": "care/removing/remove-person.md", "title": "An administrator removes a person", "said": [], "now": [
            "Given a person with two plans, when they are removed, then both plans belong to the new owner", "Must never: " + NEVER]}],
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
        write(".garura/project/issues/9/context/sources/removal.md", "An administrator removes a person who left.\nThe plans go to one new owner first.\nNo plan is lost.\n")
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
    def written(self, said=ANALYSIS, settings=None, kind=AProductThatIsThere):
        kind = type("P", (kind,), {"said": said})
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

    def test_defect_1262_S33_the_page_says_what_is_asked_and_what_changes_in_the_model(self):
        _, page = self.page()
        for words in (ANALYSIS["asked"], "- Why: " + ANALYSIS["why"], "- Done before: Nothing was done", RULE, "both plans belong to the new owner", NEVER):
            self.assertIn(words, page)
        self.assertIn("## Changes to capabilities\n**Removing people** (new)\n- It says: " + RULE, page)
        self.assertIn("## Changes to features\n**An administrator removes a person** (new)", page)
        self.assertNotIn("removal.md", page.split("## Open questions")[0])  # the marks of the sources stay in the model

    def test_S18_the_page_has_only_the_parts_with_something_in_them(self):
        _, page = self.page()
        self.assertEqual([t for t, _ in stop_page.sections(page, "##")],
                         ["What you approve", "Changes to capabilities", "Changes to features", "What else changed", "Open questions", "Full files"])

    def test_S33_a_script_counts_the_changed_lines_the_page_does_not_quote(self):
        _, page = self.page()
        self.assertRegex(page.split("## Changes to features")[1].split("\n## ")[0], r"- \d+ more lines of its page changed\.")
        self.assertIn("[An administrator removes a person](%s/care/removing/remove-person.md)" % PRODUCT, page.replace("Remove a person]", "An administrator removes a person]"))

    def test_S33_an_intent_that_changed_shows_what_it_said_and_what_it_says_now(self):
        old, new = "a patient books a visit without phoning", "a patient books or moves a visit without phoning"
        kind = type("Q", (AProductThatIsThere,), {"write_files": lambda q: (AProductThatIsThere.write_files(q), q.change(PRODUCT + "/intents/bi-1.md", old, new))})
        intent = {"page": "intents/bi-1.md", "title": "A patient books and moves a visit without phoning"}
        p, out = self.written(change(changes=[dict(intent, now=["x"])] + ANALYSIS["changes"]), kind=kind)
        self.assertIn("does not say what the business intent intents/bi-1.md said before", " ".join(features.analysis_problems(p.run)))
        with open(PRODUCT + "/intents/bi-1.md", encoding="utf-8") as fh:
            now = next(ln for ln in fh if new in ln).split(":**")[-1].strip()
        write(p.work + "/analysis.json", change(changes=[dict(intent, said=[now.replace(new, old)], now=[now])] + ANALYSIS["changes"]))
        self.assertEqual(features.analysis_problems(p.run), [])
        import analysis
        part = dict(analysis.page_parts(analysis.read(p.work + "/analysis.json")))["Changes to business intents"]
        self.assertIn("- It said: ", part)
        self.assertIn(old, part.split("- Now it says: ")[0])
        self.assertIn(new, part.split("- Now it says: ")[1])

    def test_defect_1262_the_page_says_nothing_of_the_rest_of_the_product(self):
        _, page = self.page()
        self.assertNotIn("Patients of a physiotherapy clinic book their own visits", page)  # README's first paragraph
        self.assertNotIn("two patients hold the same slot", page)

    def test_defect_1262_the_page_counts_what_was_assumed_in_this_change_alone(self):
        _, page = self.page()
        self.assertIn("2 things were assumed, each marked as an assumption in the product model", page)
        self.assertNotIn("the front desk measures its phone time", page)

    def test_defect_1262_a_page_that_leaves_out_what_this_run_changed_is_refused(self):
        self.refused(change(changes=ANALYSIS["changes"][:1]), "This run changed care/removing/remove-person.md, and the page to approve does not name it")

    def test_defect_1262_a_page_that_names_what_this_run_did_not_change_is_refused(self):
        self.refused(change(changes=ANALYSIS["changes"] + [{"page": "care/booking/book-visit.md", "title": "x", "now": ["Must never: two patients hold the same slot"]}]),
                     "names care/booking/book-visit.md as changed, and this run did not change it")

    def test_defect_1262_a_line_the_model_does_not_hold_is_refused(self):
        wrong = [dict(ANALYSIS["changes"][0], now=["An administrator removes a person at any time"]), ANALYSIS["changes"][1]]
        self.refused(change(changes=wrong), "quotes a line that care/removing/capability.md does not hold")
        self.refused(change(changes=[dict(ANALYSIS["changes"][0], said=[RULE]), ANALYSIS["changes"][1]]), "quotes a line that care/removing/capability.md did not hold")

    def test_S33_an_analysis_that_does_not_say_what_is_asked_or_why_is_refused(self):
        for key, words in (("kind", "what kind of ask it is"), ("asked", "what is asked"), ("why", "why it is needed"), ("earlier", "what was done about it before")):
            self.refused(change(**{key: ""}), "The analysis does not say " + words)

    def test_S33_a_quote_that_leaves_out_must_never_says_the_opposite_and_is_refused(self):
        turned = dict(ANALYSIS["changes"][1], now=["a removed person still signs in"])
        self.refused(change(changes=[ANALYSIS["changes"][0], turned]), "without its \"Must never\"")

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

    def test_S33_a_page_that_is_named_and_not_quoted_is_refused(self):
        self.refused(change(changes=[ANALYSIS["changes"][0], dict(ANALYSIS["changes"][1], now=[])]), "names care/removing/remove-person.md and quotes nothing of it")

    def test_S33_what_the_run_changed_stays_its_change_when_it_is_committed_before_the_yes(self):
        p, _ = self.page()
        p.git("add", "-A")
        p.git("commit", "-q", "-m", "the model")
        self.assertEqual(features.analysis_problems(p.run), [])
        self.assertIn("care/removing/capability.md", features.pages_changed(p.run))

    def test_S33_numbered_rules_and_rules_on_two_lines_are_counted_whole(self):
        page = "# Capability: X\n\n## Rules\n\n1. A refund is paid\n   once.\n2) A fee is never paid back.\n- One more.\n\n## Actions\n- no rule\n"
        self.assertEqual(features.counted(page), ["1. A refund is paid once.", "2) A fee is never paid back.", "- One more.", "- no rule"])
        import analysis
        self.assertIn("a refund is paid once", analysis.whole_lines(page))
        self.assertNotIn("a refund is paid", analysis.whole_lines(page))
        self.assertTrue(analysis.turned_around("The clerk refunds the whole fee.", "- Must never charge twice. The clerk refunds\n  the whole fee.\n"))

    def test_S33_half_a_rule_is_no_quote(self):
        half = dict(ANALYSIS["changes"][0], now=[RULE, "An administrator removes a person"])
        self.refused(change(changes=[half, ANALYSIS["changes"][1]]), "quotes a line that care/removing/capability.md does not hold")

    def test_S33_when_the_analysis_changes_after_the_yes_the_page_comes_back_with_what_changed(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        self.assertNotIn("again", p.features())
        write(p.work + "/analysis.json", change(asked="An administrator wants to remove a person at once."))
        page = p.features()
        self.assertNotIn("again", page)  # the features the person has before them are answered first
        p.show(page["page"])
        out = p.features(words="yes")
        self.assertEqual((out["next"], out["again"]), ("ask", True), out)
        changed = out["show"].split("## What changed since last time\n")[1].split("\n## ")[0]
        self.assertRegex(changed, r"You said yes on \d{4}-\d\d-\d\d")
        for words in ("hand that person's plans to somebody else first", "remove a person at once"):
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
        self.assertIn("quotes a line", " ".join(features.analysis_problems(p.run)))
        with open(PRODUCT + "/care/removing/capability.md", encoding="utf-8") as fh:
            self.assertIn("removes nobody", fh.read())

    def test_S33_no_yes_is_recorded_to_an_analysis_that_changed_after_its_page(self):
        p, _ = self.page()
        write(p.work + "/analysis.json", change(asked="Something else."))
        self.assertIn("changed after the page was made", p.last_page_as_it_is()["plain"])

    def test_S10_with_the_stop_off_the_analysis_is_shown_and_nobody_is_waited_for(self):
        p, _ = self.written(settings={"specify-product": "off"})
        out = p.cli("page")[1]
        self.assertEqual((out["next"], p.stages()["cap-removing"]), ("go-on", "proposed"))
        for part in ("What you approve", "Changes to features", "Open questions"):
            self.assertIn("## " + part, out["show"])

    def test_S33_a_line_the_page_only_counts_ends_the_yes_when_it_changes(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        self.assertFalse(features.analysis_changed(p.run))
        p.change(PRODUCT + "/care/removing/remove-person.md", "a removed person still signs in", "a removed person keeps a session")
        self.assertTrue(features.analysis_changed(p.run))

    def test_S33_a_feature_the_person_drops_does_not_bring_the_page_back(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        p.show(p.features()["page"])
        out = p.features("--feature", "F1=no, nobody leaves us", words="no")
        self.assertEqual(p.stages()["fn-remove-person"], "dropped", out)
        self.assertFalse(features.analysis_changed(p.run))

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


BUG = {"kind": "bug", "title": "two patients in one slot", "asked": "Two patients got the same free slot.", "why": "One of them comes for nothing.",
       "earlier": "Booking online was built first.", "model": [
           {"page": "care/booking/book-visit.md", "title": "A patient books a visit online", "line": 0, "words": "Must never: two patients hold the same slot"}]}


class ABug(unittest.TestCase):
    """S8: a bug changes nothing in the product model, and /fix-work starts from the lines it breaks."""

    def written(self, touch=False, **more):
        class P(AProductThatIsThere):
            def write_files(p):
                write(".garura/project/issues/9/context/sources/removal.md", "An administrator removes a person who left.\n")  # a question of the model rests on it
                with open(PRODUCT + "/care/booking/book-visit.md", encoding="utf-8") as fh:
                    at = next(n for n, line in enumerate(fh, 1) if "two patients hold the same slot" in line)
                said = json.loads(json.dumps(dict(BUG, **more)))
                for m in said.get("model") or []:
                    m["line"] = m["line"] or at
                write(p.work + "/analysis.json", said)
                if touch:
                    p.change(PRODUCT + "/care/booking/book-visit.md", "two patients hold the same slot", "two patients share a slot")
        case = type("C", (RoleCase, unittest.TestCase), {"command": "specify-product", "project_class": P, "absent": runs.SpecifyProductRun.absent, "picks": runs.PICKS})()
        p = case.project("light")
        self.addCleanup(case.doCleanups)
        p.collect(p.started)
        return p, p.write_it(p.choices()[1]["prompt"])

    def kind(self, p):
        return call(features.main, ["kind", "--issue-dir", p.issue, "--manifest", p.run.manifest_file])[1]

    def test_S8_a_bug_stops_with_the_lines_it_breaks_kept_for_fix_work(self):
        p, out = self.written()
        self.assertEqual(out["next"], "go-on", out)
        out = self.kind(p)
        self.assertEqual((out["next"], out["parts"]), ("stop", ".garura/project/issues/9/context/model-parts.md"))
        self.assertIn("This is a bug: Two patients got the same free slot.", out["plain"])
        self.assertIn("/fix-work #9", out["plain"])
        with open(out["parts"], encoding="utf-8") as fh:
            kept = fh.read()
        self.assertRegex(kept, r"book-visit\.md:\d+\n\n> Must never: two patients hold the same slot")

    def test_S8_a_bug_that_changed_the_product_model_is_refused(self):
        p, out = self.written(touch=True)
        self.assertEqual(out["next"], "start", out)
        self.assertIn("this run changed care/booking/book-visit.md: put it back", " ".join(features.analysis_problems(p.run)))

    def test_S8_a_bug_that_names_no_line_or_a_wrong_one_is_refused(self):
        p, _ = self.written(model=[])
        self.assertIn("does not name the lines of the product model", " ".join(features.analysis_problems(p.run)))
        p, _ = self.written(model=[dict(BUG["model"][0], words="patients queue")])
        self.assertIn("does not hold these words at line", " ".join(features.analysis_problems(p.run)))

    def test_S8_a_run_that_found_a_bug_closes_with_no_review_no_page_and_no_yes(self):
        p, _ = self.written()
        self.kind(p)
        write(p.issue + "/evidence/specify-product-20261215-1200.md", "# The run\n")
        out = p.check()[1]
        self.assertTrue(out["ok"], out)

    def test_S8_a_new_requirement_goes_on(self):
        p, _ = TheLastPage.written(self)
        self.assertEqual(self.kind(p)["next"], "go-on")


if __name__ == "__main__":
    assert COMMANDS and call and run_check
    unittest.main()
