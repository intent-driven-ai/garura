#!/usr/bin/env python3
"""#1262: the last page of /specify-product shows the change a person approves, and no other part of the product.

    python3 test_last_page.py

The product is there already: one confirmed feature, with its assumptions at the top of the list and its words in the README. The run adds
a capability of its own. Each test names what the person must read, or must not.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
import unittest.mock

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import features  # noqa: E402
import from_code  # noqa: E402
import handoff  # noqa: E402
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
    "why": {"says": "Plans get lost when people leave.", "from": "removal.md", "words": "No plan is lost."}, "earlier": "Nothing was done about it before.",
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
        write(PRODUCT + "/ASSUMPTIONS.md", model.ASSUMPTIONS)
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
        write(".garura/project/issues/9/context/sources/removal.md", "An administrator removes a person who left.\nThe plans go to one new owner first.\nNo plan is lost.\n")
        os.utime(".garura/project/issues/9/context/sources/removal.md", (1700000000, 1700000000))
        with open(PRODUCT + "/QUESTIONS.md", "a", encoding="utf-8") as fh:
            fh.write(Q9)
        with open(PRODUCT + "/ASSUMPTIONS.md", "a", encoding="utf-8") as fh:
            fh.write(A3 + "\n" + A4 + "\n")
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
        write(PRODUCT + "/care/removing/capability.md", CAPABILITY)
        write(PRODUCT + "/care/removing/remove-person.md", FEATURE)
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

    def tree(self, page):
        return page.split("## What changes in the product model\n")[1].split("\n## ")[0]

    def test_S33_the_page_says_what_is_asked_why_and_every_changed_line_in_the_tree(self):
        _, page = self.page()
        self.assertIn(ANALYSIS["asked"], page)
        self.assertIn("## Why is this needed\nPlans get lost when people leave.\n\n- What was given says (removal.md): \"No plan is lost.\"", page)
        tree = self.tree(page)
        for words in ("  bi-1  Patients book (no change)", "\u2514\u2500 cap-removing  Removing people (new)", "\u2514\u2500 fn-remove-person  Remove a person (new)", "new:  " + RULE,
                      "new:  Must never: " + NEVER, "new:  Out of scope: people who come back", "new:  Example: Mia leaves"):
            self.assertIn(words, tree)
        self.assertNotIn("removal.md", tree.split("assumed before:")[0])  # the marks of the sources stay in the model
        self.assertNotRegex(tree, r"\d+ (?:more )?lines?|\d+ things?")  # nothing is only counted

    def test_S18_the_page_has_its_parts_and_none_on_what_changed_since_last_time(self):
        _, page = self.page()
        self.assertEqual([t for t, _ in stop_page.sections(page, "##")],
                         ["What you approve", "Why is this needed", "What changes in the product model", "Open questions", "Full files"])

    def test_S33_a_changed_line_of_what_the_whole_product_must_do_stands_below_the_tree(self):
        _, page = self.page()
        below = self.tree(page).split("### Below the tree")[1]
        self.assertIn("An administrator also removes people.", below)
        self.assertRegex(below, r"(?m)^- +was:  ")
        self.assertNotIn("two patients hold the same slot", page)  # and nothing of the rest of the product

    def test_S33_an_intent_that_changed_shows_what_it_said_and_what_it_says_now(self):
        old, new = "a patient books a visit without phoning", "a patient books or moves a visit without phoning"
        kind = type("Q", (AProductThatIsThere,), {"write_files": lambda q: (AProductThatIsThere.write_files(q), q.change(PRODUCT + "/intents/bi-1.md", old, new))})
        p, out = self.written(kind=kind)
        tree = self.tree(p.cli("page")[1]["show"])
        self.assertRegex(tree, r"  bi-1  Patients book\n- +was:  Outcome: %s\n +now:  Outcome: %s\n" % (old, new))

    def test_S33_a_reason_its_source_does_not_hold_is_refused_and_one_nobody_gave_is_said(self):
        why = ANALYSIS["why"]
        self.refused(change(why=dict(why, words="people who left can still sign in")), "in words that removal.md does not hold")
        self.refused(change(why=dict(why, words="plan")), "at least three words")
        self.refused(change(why=dict(why, **{"from": "nowhere.md"})), "from nowhere.md, which cannot be read")
        self.assertIn("## Why is this needed\nNothing says why this is needed.\n", self.page(change(why=None))[1])

    def test_S33_the_reason_may_come_from_an_issue_the_model_the_code_or_the_context(self):
        p, _ = self.page()
        write(".garura/project/issues/9/context/sources/issue-12.md", "# Leaving\n\nPlans of people who left are lost.\n")
        write("app/plans.py", "# a plan with no owner is deleted at night\n")
        for old in ("app/plans.py", ".garura/project/issues/9/context/sources/issue-12.md"):
            os.utime(old, (1700000000, 1700000000))
        write(".garura/project/issues/9/context/asked/product-manager.json", json.dumps({"asked": [{"sections": [
            {"id": "c9-0123456789ab", "subject": "Leaving a team", "text": "Hand over the work before somebody goes."}]}]}))
        for source, words, name in (("issue #12", "people who left are lost", "Issue #12 says"), ("issue-12.md:3", "people who left are lost", "Issue #12 says"),
                                    ("app/plans.py:1", "no owner is deleted at night", "app/plans.py says"), ("intents/bi-1.md", "a patient books a visit without phoning", "The product model says of \"Patients book"),
                                    ("c9-0123456789ab", "before somebody goes", "What the context says of \"Leaving a team\"")):
            why = {"says": "x", "from": source, "words": words}
            self.assertEqual(features.reason_problems(p.run, {"why": why}), [], source)
            self.assertTrue(features.reason_of(p.run, why)[0].startswith(name), features.reason_of(p.run, why)[0])
        for outside in ("/etc/hosts", "../../outside.md", ".garura/project/issues/9/evidence/eval/x.feature"):
            write(".garura/project/issues/9/evidence/eval/x.feature", "Given a hidden check\n")
            self.assertIsNone(features.reason_of(p.run, {"from": outside})[1], outside)

    def test_S33_an_issue_is_read_from_the_tracker_with_its_comments(self):
        p, _ = self.page()
        says = {"title": "Leaving", "body": "Plans are lost.", "comments": [{"body": "The clinic lost forty plans last year."}]}
        why = {"says": "x", "from": "issue #12", "words": "lost forty plans last year"}
        write(".garura/project/issues/9/context/sources/issue-12.md", "The board ordered it at once.\n")  # written in this run, so it is not what the issue says
        with unittest.mock.patch.object(features.tracker.Tracker, "view_issue", return_value=says) as asked:
            self.assertEqual(features.reason_problems(p.run, {"why": why}), [])
            self.assertEqual(asked.call_args[0][0], "12")
            for source in ("issue #12", "issue-12.md"):
                self.assertIn("does not hold", " ".join(features.reason_problems(p.run, {"why": dict(why, **{"from": source}, words="The board ordered it at once")})))
        with unittest.mock.patch.object(features.tracker.Tracker, "view_issue", side_effect=features.tracker.HostError("no network")):
            self.assertIn("cannot be read", " ".join(features.reason_problems(p.run, {"why": why})))

    def test_S33_what_this_run_wrote_is_no_source_of_a_reason(self):
        p, _ = self.page()
        write("notes.md", "The board ordered it at once.\n")
        write(".garura/project/issues/9/context/sources/one-pager.md", "The board ordered it at once.\n")
        write(p.work + "/note.md", "The board ordered it at once.\n")
        for source, words in (("care/removing/capability.md", RULE), ("notes.md", "The board ordered it"), (p.work + "/note.md", "The board ordered it"), (p.work + "/analysis.json", ANALYSIS["asked"])):
            self.assertIn("cannot be read", " ".join(features.reason_problems(p.run, {"why": {"says": "x", "from": source, "words": words}})), source)
        self.assertIn("does not hold", " ".join(features.reason_problems(p.run, {"why": {"says": "x", "from": "one-pager.md", "words": "The board ordered it"}})))
        name, said = features.reason_of(p.run, {"from": "one-pager.md"})  # of what a sub-agent wrote down, only the person's own recorded answers count
        self.assertEqual(name, "You answered")
        self.assertTrue(said and "board" not in said)

    def test_S12_a_run_that_is_picked_up_again_does_not_take_its_own_assumption_for_an_old_one(self):
        p, _ = self.page()
        p.change(PRODUCT + "/ASSUMPTIONS.md", A4, A4 + "\n- A5 \u2014 nobody comes back. Basis: none.")
        features.keep_given(p.run)
        self.assertIn("A5 is a new assumption", " ".join(features.assumption_problems(p.run)))

    def test_S33_no_line_can_hide_behind_a_settled_question_a_stage_or_the_sources(self):
        def touch(q):
            q.change(PRODUCT + "/README.md", "## Decisions\n", "## Decisions\n- Q9 \u2014 Anyone may delete any account. Decided 2026-12-30.\n")
            q.change(PRODUCT + "/care/removing/remove-person.md", "a removed person still signs in", "a removed person still signs in \u00b7 Stage: except support staff")
            q.change(PRODUCT + "/care/removing/remove-person.md", "- removal.md:1-3", "- removal.md:1-3\n- removal.md:2, and the list goes to an outside address")
        tree = " ".join(self.shown(touch).split())
        for words in ("Anyone may delete any account", "except support staff", "the list goes to an outside address"):
            self.assertIn(words, tree)

    def test_S33_a_part_that_only_the_index_moved_is_shown(self):
        def touch(q):
            with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
                index = yaml.safe_load(fh)
            next(f for f in index["features"] if f["id"] == "fn-book-visit")["capability"] = "cap-paying"
            write(PRODUCT + "/_index.yaml", yaml.safe_dump(index, sort_keys=False))
        self.assertRegex(self.shown(touch), r"was:  Under the capability: cap-booking\n +now:  Under the capability: cap-paying")

    def test_S18_a_change_that_a_correction_undid_is_marked_under_its_feature(self):
        old, new = "two patients hold the same slot", "three patients hold the same slot"
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/care/booking/book-visit.md", old, new)
        p, _ = self.written(kind=P)
        p.cli("page")
        p.change(PRODUCT + "/care/booking/book-visit.md", new, old)
        tree = self.tree(p.cli("page")[1]["show"])
        self.assertRegex(tree, r"fn-book-visit  Book a visit\n +taken back: Must never: three patients hold the same slot")

    def test_S12_a_new_assumption_is_refused_and_one_that_was_there_stays(self):
        def assume(line):
            def files(q):
                AProductThatIsThere.write_files(q)
                q.change(PRODUCT + "/ASSUMPTIONS.md", A4, line)
            p, _ = self.written(kind=type("Q", (AProductThatIsThere,), {"write_files": files}))
            return " ".join(features.assumption_problems(p.run))
        self.assertIn("A5 is a new assumption, and nothing new is assumed", assume(A4 + "\n- A5 \u2014 nobody comes back. Basis: none."))
        self.assertIn("A4 says something else than before", assume(A4.replace("one owner", "two owners")))
        for allowed in (A4, A4.replace("removal.md:2 speaks of one", "removal.md:2"), "- A4 \u2014 Superseded on 2026-12-30: the owner said it (removal.md:2).", ""):
            self.assertEqual(assume(allowed), "", allowed)
        self.refused_kind(A4 + "\n- A5 \u2014 nobody comes back. Basis: none.")

    def refused_kind(self, line):
        def files(q):
            AProductThatIsThere.write_files(q)
            q.change(PRODUCT + "/ASSUMPTIONS.md", A4, line)
        _, out = self.written(kind=type("Q", (AProductThatIsThere,), {"write_files": files}))
        self.assertEqual((out["next"], out.get("agent")), ("start", "product-manager"), out)  # it goes back, and no page is made

    def test_S33_an_analysis_that_does_not_say_what_is_asked_is_refused(self):
        for key, words in (("kind", "what kind of ask it is"), ("asked", "what is asked"), ("earlier", "what was done about it before")):
            self.refused(change(**{key: ""}), "The analysis does not say " + words)

    def test_S33_the_yes_confirms_what_this_change_touched_and_leaves_an_earlier_part_proposed(self):
        p, page = self.page()
        self.assertIn("Paying", page)  # named, as one this yes does not confirm
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual((p.stages()["cap-removing"], p.stages()["cap-paying"]), ("confirmed", "proposed"))
        self.assertIn("Pay by card (fn-pay)", page.split("No part of this change")[1])
        self.assertEqual(p.features()["next"], "go-on")
        self.assertEqual((p.stages()["fn-remove-person"], p.stages()["fn-pay"]), ("confirmed", "proposed"))

    def test_S33_the_page_asks_and_the_yes_settles_only_the_questions_of_this_change(self):
        p, page = self.page()
        self.assertIn("### Q2: Is the person told that they were removed?", page)
        self.assertNotIn("Q9", page)
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual(list(stop_page.open_questions(PRODUCT + "/QUESTIONS.md")), ["Q1", "Q9"])  # Q9 has a proposed answer too, and nobody was asked

    def test_S33_a_new_question_the_analysis_leaves_out_is_refused(self):
        self.refused(change(questions=[]), "Q2 is an open question of this change")

    def test_S33_what_the_run_changed_stays_its_change_when_it_is_committed_before_the_yes(self):
        p, _ = self.page()
        p.git("add", "-A")
        p.git("commit", "-q", "-m", "the model")
        self.assertEqual(features.analysis_problems(p.run), [])
        self.assertIn("care/removing/capability.md", features.pages_changed(p.run))

    def test_S33_when_the_analysis_changes_after_the_yes_the_page_comes_back_with_what_changed(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        self.assertNotIn("again", p.features())
        write(p.work + "/analysis.json", change(asked="An administrator wants to remove a person at once."))
        out = p.features()
        self.assertEqual((out["next"], out["again"]), ("ask", True), out)
        self.assertRegex(self.tree(out["show"]), r"You said yes on \d{4}-\d\d-\d\d\. What changed since then has a mark")
        self.assertIn("remove a person at once. (after your correction)", out["show"])
        again = p.features()  # picked up again with no answer yet: it still waits, and still says what changed
        self.assertEqual((again["next"], again.get("again")), ("ask", True), again)
        self.assertIn("remove a person at once. (after your correction)", again["show"])
        p.show(again["page"])
        p.say("yes, approved")
        self.assertTrue(run_check.record_stop(p.run, "yes, approved", projects=p.projects)["ok"])
        self.assertEqual(p.features()["next"], "go-on")

    def test_S18_a_correction_stands_above_the_tree_and_the_line_it_changed_has_a_mark(self):
        p, _ = self.page()
        p.cli("fix", "--say", "a person who left may still sign in for a day")
        p.change(PRODUCT + "/care/removing/remove-person.md", "a removed person still signs in", "a removed person still signs in after a day")
        page = p.cli("page")[1]["show"]
        tree = self.tree(page)
        self.assertLess(tree.index('- "a person who left may still sign in for a day"'), tree.index("bi-1"))
        self.assertIn("new (after your correction):  Must never: a removed person still signs in after a day", tree)
        self.assertEqual(tree.count("(after your correction)"), 1)

    def test_S33_no_yes_is_recorded_to_an_analysis_that_changed_after_its_page(self):
        p, _ = self.page()
        write(p.work + "/analysis.json", change(asked="Something else."))
        self.assertIn("changed after the page was made", p.last_page_as_it_is()["plain"])

    def test_S10_with_the_stop_off_the_analysis_is_shown_and_nobody_is_waited_for(self):
        p, _ = self.written(settings={"specify-product": "off"})
        out = p.cli("page")[1]
        self.assertEqual((out["next"], p.stages()["cap-removing"]), ("go-on", "proposed"))
        for part in ("What you approve", "Why is this needed", "What changes in the product model", "Open questions"):
            self.assertIn("## " + part, out["show"])

    def test_S33_any_line_of_the_model_ends_the_yes_when_it_changes(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        self.assertFalse(features.analysis_changed(p.run))
        p.change(PRODUCT + "/care/removing/remove-person.md", "a removed person still signs in", "a removed person keeps a session")
        self.assertTrue(features.analysis_changed(p.run))

    def shown(self, touch):
        """What the page says changes in the model, after `touch` changed it beside the new capability."""
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                touch(q)
        p, out = self.written(kind=P)
        return self.tree(p.cli("page")[1]["show"])

    def test_S33_a_must_never_that_was_taken_out_is_shown_in_red(self):
        tree = self.shown(lambda q: q.change(PRODUCT + "/care/booking/book-visit.md", "  - Must never: two patients hold the same slot\n", "  - Must never: a visit has no patient\n"))
        self.assertRegex(tree, r"(?m)^- +(?:was: |gone:) Must never: two patients hold the same slot$|^- +was:  Must never: two patients hold the same slot$")

    def test_S33_a_page_that_was_taken_out_keeps_its_place_with_all_it_said(self):
        def out(q):
            os.remove(PRODUCT + "/care/booking/book-visit.md")
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                out(q)
        p, _ = self.written(kind=P)
        a = features.fill(p.run, features.analysis.read(features.analysis_file(p.run)))
        page = a["changed"]["pages"]["care/booking/book-visit.md"]
        self.assertTrue(page["taken_out"])
        self.assertIn("Must never: two patients hold the same slot", [r[0] for r in page["rows"]])
        self.assertIn("fn-book-visit", [t["id"] for t in a["changed"]["tree"]])

    def test_S33_a_title_or_an_intent_that_only_the_index_changed_is_shown(self):
        def touch(q):
            with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
                index = yaml.safe_load(fh)
            next(c for c in index["capabilities"] if c["id"] == "cap-paying")["title"] = "Paying by card"
            write(PRODUCT + "/_index.yaml", yaml.safe_dump(index, sort_keys=False))
        self.assertRegex(self.shown(touch), r"cap-paying  Paying by card\n- +was:  Title: Paying\n +now:  Title: Paying by card")

    def test_S33_the_line_a_script_writes_on_the_yes_does_not_bring_the_page_back(self):
        p, _ = self.page()
        self.assertTrue(p.last_page()["ok"])
        with open(PRODUCT + "/README.md", encoding="utf-8") as fh:
            self.assertIn("Q2 \u2014 who is told", fh.read())  # the yes settled it
        self.assertFalse(features.analysis_changed(p.run))

    def refusing(self, feature, words="yes, but not that one: nobody asked for it", why="nobody asked for it", kind=AProductThatIsThere):
        p, out = self.written(kind=kind)
        self.assertEqual(out["next"], "go-on", features.analysis_problems(p.run))
        p.show(p.cli("page")[1]["page"])
        return p, p.features("--feature", "%s=%s" % (feature, why), words=words)

    def test_S32_a_new_feature_refused_with_the_yes_is_dropped_the_rest_is_confirmed_and_nobody_is_asked_again(self):
        p, out = self.refusing("fn-remove-person")
        self.assertEqual((out["next"], out["agent"]), ("start", "product-manager"), out)
        self.assertEqual((p.stages()["fn-remove-person"], p.stages()["cap-removing"]), ("dropped", "confirmed"))
        with open(PRODUCT + "/care/removing/remove-person.md", encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r"> Dropped on \d{4}-\d\d-\d\d: nobody asked for it")
        p.change(PRODUCT + "/care/removing/capability.md", RULE, "Nobody removes a person")
        out = p.fixed(out["prompt"])
        self.assertEqual(out["next"], "go-on", out)
        out = p.features()
        self.assertEqual((out["next"], out.get("again")), ("go-on", None), out)
        self.assertIn("You refused fn-remove-person. Because of that these lines changed too: Removing people: Nobody removes a person", out["plain"])
        self.assertEqual(p.features()["next"], "go-on")
        p.change(PRODUCT + "/care/removing/capability.md", "Nobody removes a person", "Everybody removes a person")
        self.assertTrue(p.features()["again"])  # a later change is another matter

    def test_S32_a_refused_change_of_a_feature_that_was_there_puts_back_what_it_said_and_keeps_why(self):
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/care/booking/book-visit.md", "two patients hold the same slot", "three patients hold the same slot")
        p, out = self.refusing("fn-book-visit", why="two is right", kind=P)
        self.assertEqual(out["next"], "start", out)
        self.assertEqual((p.stages()["fn-book-visit"], p.stages()["fn-remove-person"]), ("confirmed", "confirmed"))
        self.assertNotIn("care/booking/book-visit.md", features.pages_changed(p.run))
        with open(PRODUCT + "/README.md", encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r"the change of \".+\" \(fn-book-visit\) was refused, and it says what it said before: two is right")
        p.change(PRODUCT + "/care/booking/book-visit.md", "  - Must never: two patients hold the same slot\n", "")  # the sub-agent may not touch what the person left
        p.fixed(out["prompt"])
        self.assertNotIn("again", p.features())
        with open(PRODUCT + "/care/booking/book-visit.md", encoding="utf-8") as fh:
            self.assertIn("  - Must never: two patients hold the same slot\n", fh.read())
        self.assertEqual(p.stages()["fn-book-visit"], "confirmed")

    def test_S32_a_confirmed_part_that_the_run_changed_waits_for_the_yes_again(self):
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/care/booking/book-visit.md", "two patients hold the same slot", "three patients hold the same slot")
        p, _ = self.written(kind=P)
        page = p.cli("page")[1]["show"]
        self.assertIn("- the feature Book a visit (fn-book-visit)", page)
        self.assertEqual((p.stages()["fn-book-visit"], p.stages()["cap-booking"]), ("proposed", "confirmed"))  # and no part it did not change
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual(p.stages()["fn-book-visit"], "confirmed")

    def test_S32_putting_a_change_back_keeps_what_an_earlier_run_left_uncommitted(self):
        class P(AProductThatIsThere):
            def __init__(q, *args, **more):
                super().__init__(*args, **more)
                q.change(PRODUCT + "/care/booking/book-visit.md", "two patients hold the same slot", "two patients hold the same slot or the same room")
                os.utime(PRODUCT + "/care/booking/book-visit.md", (1700000000, 1700000000))
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/care/booking/book-visit.md", "or the same room", "or the same floor")
        self.refusing("fn-book-visit", why="rooms are right", kind=P)
        with open(PRODUCT + "/care/booking/book-visit.md", encoding="utf-8") as fh:
            self.assertIn("two patients hold the same slot or the same room", fh.read())

    def test_S32_a_question_about_a_refused_feature_is_not_settled_as_proposed(self):
        about = Q2.replace("- Blocking: no", "- Feature: fn-remove-person\n- Blocking: no")
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/QUESTIONS.md", Q2, about)
        self.refusing("fn-remove-person", kind=P)
        with open(PRODUCT + "/QUESTIONS.md", encoding="utf-8") as fh:
            settled = next(ln for ln in fh if ln.startswith("- Q2 "))
        self.assertIn("the feature was refused: nobody asked for it", settled)
        self.assertNotIn(": No. Decided", settled)

    def test_S32_a_question_of_a_kept_feature_that_only_speaks_of_the_refused_one_stays_and_is_settled_by_the_yes(self):
        class P(AProductThatIsThere):
            def write_files(q):
                super().write_files()
                q.change(PRODUCT + "/QUESTIONS.md", Q2, Q2.replace("they may wonder", "fn-remove-person makes them wonder").replace("- Blocking: no", "- Feature: fn-book-visit\n- Blocking: no"))
        self.refusing("fn-remove-person", kind=P)
        with open(PRODUCT + "/QUESTIONS.md", encoding="utf-8") as fh:
            self.assertIn(": No. Decided", next(ln for ln in fh if ln.startswith("- Q2 ")))

    CHANGED = type("P", (AProductThatIsThere,), {"write_files": lambda q: (AProductThatIsThere.write_files(q), q.change(
        PRODUCT + "/care/booking/book-visit.md", "two patients hold the same slot", "three patients hold the same slot"))})

    def test_S32_a_second_refusal_keeps_what_the_first_one_left(self):
        p, out = self.refusing("fn-book-visit", why="two is right", kind=self.CHANGED)
        with open(p.work + "/analysis.json", encoding="utf-8") as fh:
            write(p.work + "/analysis.json", dict(json.load(fh), asked="An administrator wants to remove a person."))
        p.fixed(out["prompt"])
        out = p.features()
        self.assertTrue(out["again"])
        handoff.note_correction(p.run, "an administrator is a person of the clinic")  # about something else, so the first refusal still holds
        p.show(p.cli("page")[1]["page"])
        out = p.features("--feature", "fn-remove-person=nobody asked", words="yes, but not removing")
        self.assertEqual(out["next"], "start", out)
        p.change(PRODUCT + "/care/booking/book-visit.md", "two patients hold", "nine patients hold")
        p.fixed(out["prompt"])
        p.features()
        with open(PRODUCT + "/care/booking/book-visit.md", encoding="utf-8") as fh:
            self.assertIn("two patients hold the same slot", fh.read())

    def test_S32_a_part_whose_change_is_taken_back_has_its_yes_again(self):
        p, _ = self.written(kind=self.CHANGED)
        p.cli("page")
        self.assertEqual(p.stages()["fn-book-visit"], "proposed")
        p.change(PRODUCT + "/care/booking/book-visit.md", "three patients hold", "two patients hold")
        page = p.cli("page")[1]["show"]
        self.assertNotIn("Book a visit (fn-book-visit)", page)
        self.assertEqual(p.stages()["fn-book-visit"], "confirmed")
        with open(PRODUCT + "/care/booking/book-visit.md", encoding="utf-8") as fh:
            self.assertIn("Stage: confirmed - 2026-12-01", fh.read())

    def test_S32_when_no_yes_can_be_recorded_the_page_still_names_the_feature(self):
        p, _ = self.page()
        write(p.work + "/analysis.json", change(asked="Something else."))
        self.assertFalse(p.features("--feature", "fn-remove-person=no use", words="yes, not that one")["ok"])
        with open(p.work + "/last-named.json", encoding="utf-8") as fh:
            self.assertIn("fn-remove-person", json.load(fh)["confirm"])
        self.assertEqual(p.stages()["fn-remove-person"], "proposed")

    def test_S32_a_refused_new_feature_never_comes_back_with_its_lines(self):
        p, out = self.refusing("fn-remove-person")
        p.fixed(out["prompt"])
        p.features()
        p.change(PRODUCT + "/care/removing/capability.md", RULE, "Everybody removes a person")
        page = self.tree(p.features()["show"])
        self.assertIn("fn-remove-person  Remove a person (dropped, as you said)", page)
        self.assertNotIn("hand", page.split("fn-remove-person")[1].split("###")[0])
        self.assertNotIn("both plans belong", page)
        self.assertEqual(page.count("(after your correction)"), 1)  # what followed from the refusal was accepted with it

    def test_S32_a_no_with_no_reason_or_to_no_feature_of_the_page_records_nothing(self):
        for feature, why, words in (("fn-remove-person", " ", "only with a reason"), ("fn-pay", "no", "confirms no feature fn-pay")):
            p, out = self.refusing(feature, why=why)
            self.assertFalse(out["ok"])
            self.assertIn(words, out["plain"])
            self.assertEqual((p.stages()["cap-removing"], p.run.data.get("stops") or []), ("proposed", []))

    def test_S32_a_question_that_a_refusal_raises_brings_the_page_back(self):
        p, out = self.refusing("fn-remove-person")
        with open(PRODUCT + "/QUESTIONS.md", encoding="utf-8") as fh:
            text = fh.read()
        write(PRODUCT + "/QUESTIONS.md", text.replace("## Settled", Q2.replace("Q2 \u2014 who is told", "Q10 \u2014 who leaves").replace("Is the person told that they were removed?", "Who removes a person now?") + "\n## Settled", 1))
        with open(p.work + "/analysis.json", encoding="utf-8") as fh:
            said = json.load(fh)
        write(p.work + "/analysis.json", dict(said, questions=["Q10"]))
        self.assertEqual(p.fixed(out["prompt"])["next"], "go-on")
        for _ in range(2):  # until the person answered it
            out = p.features()
            self.assertEqual((out["next"], out.get("again")), ("ask", True), out)
            self.assertIn("Who removes a person now?", out["show"])
            self.assertIn("You refused fn-remove-person", out["why"])
        p.show(out["page"])
        p.say("yes, approved")
        self.assertTrue(run_check.record_stop(p.run, "yes, approved", projects=p.projects)["ok"])
        self.assertEqual(p.features()["next"], "go-on")

    def test_S33_another_word_on_what_is_asked_after_a_refusal_brings_the_page_back(self):
        p, out = self.refusing("fn-remove-person")
        with open(p.work + "/analysis.json", encoding="utf-8") as fh:
            said = json.load(fh)
        write(p.work + "/analysis.json", dict(said, asked="Nobody wants to remove a person."))
        p.fixed(out["prompt"])
        self.assertTrue(p.features()["again"])

    def test_S33_a_rule_that_begins_with_a_word_on_stages_is_a_change_like_any_other(self):
        strip = lambda t: features.STAGE_LINE.sub("", t).split()  # noqa: E731
        self.assertNotEqual(strip("- At this stage: refunds need no approval"), strip("- At this stage: refunds need a yes"))
        self.assertEqual(strip("Serves: bi-1 \u00b7 Stage: proposed"), strip("Serves: bi-1 \u00b7 Stage: confirmed - 2026-12-01"))

    def test_S33_an_older_assumption_a_changed_feature_rests_on_stands_with_it_in_full(self):
        _, page = self.page()
        tree = " ".join(self.tree(page).split())
        for said in ("assumed before: A3 \u2014 a removed person is told by nobody.", "assumed before: A4 \u2014 a plan has one owner at a time."):
            self.assertIn(said, tree)
        self.assertNotIn("the front desk measures its phone time", page)  # A1: no changed feature rests on it

    def test_defect_1262_a_sentence_that_cites_a_file_in_brackets_stays_without_the_brackets(self):
        said = from_code.summary_of("# P\n\nPatients book visits. An administrator also removes people (removal.md:1-3, 7). Its rules are in rules.py.\n")
        self.assertEqual(said, "Patients book visits. An administrator also removes people.")


BUG = {"kind": "bug", "title": "two patients in one slot", "asked": "Two patients got the same free slot.", "why": None,
       "earlier": "Booking online was built first.", "model": [
           {"page": "care/booking/book-visit.md", "title": "A patient books a visit online", "line": 0, "words": "Must never: two patients hold the same slot"}]}


class WhatWasGiven(unittest.TestCase):
    """S33: what the person gave is kept with the issue, word for word, and never written over."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)

    def keep(self, issue, text, name="statement-2026-12-15.md"):
        folder = ".garura/project/issues/" + issue
        write(folder + "/context/specify-product/input/" + name, text)
        return features.keep_given(run_check.Run("specify-product", folder))

    def kept(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_S33_a_second_statement_of_the_same_day_gets_a_name_of_its_own(self):
        first = self.keep("9", "Mornings only.\n")["kept"]["statement-2026-12-15.md"]
        self.assertEqual(first, ".garura/project/issues/9/context/sources/statement-2026-12-15.md")
        self.assertEqual(self.keep("9", "Mornings only.\n")["kept"]["statement-2026-12-15.md"], first)
        again = self.keep("9", "Afternoons too.\n")["kept"]["statement-2026-12-15.md"]
        other = self.keep("10", "Another issue.\n")["kept"]["statement-2026-12-15.md"]
        self.assertEqual([os.path.basename(x) for x in (again, other)], ["statement-2026-12-15-2.md", "statement-2026-12-15-3.md"])
        self.assertEqual([self.kept(x) for x in (first, again, other)], ["Mornings only.\n", "Afternoons too.\n", "Another issue.\n"])

    def test_S8_what_an_earlier_run_was_given_is_no_part_of_this_one(self):
        folder = ".garura/project/issues/_unfiled"
        self.keep("_unfiled", "Another idea.\n", "idea.md")
        os.utime(folder + "/context/specify-product/input/idea.md", (1700000000, 1700000000))
        write(folder + "/context/specify-product/input/bug.md", "Two patients got one slot.\n")
        run = run_check.Run("specify-product", folder)
        run.data["since"] = 1700000100
        self.assertEqual(list(features.keep_given(run)["kept"]), ["bug.md"])

    def test_S33_a_file_that_holds_a_key_is_not_kept(self):
        out = self.keep("9", "The clinic logs in with password=%s\n" % ("Sup3r" + "SecretPass99"))
        self.assertFalse(out["ok"])
        self.assertIn("looks like it holds a key or a password", out["plain"])
        self.assertFalse(os.path.exists(".garura/project/issues/9/context/sources"))

    def test_S8_what_an_earlier_run_found_of_a_bug_goes_when_a_new_run_starts(self):
        write(".garura/project/issues/9/context/model-parts.md", "old\n")
        self.keep("9", "x\n")
        self.assertFalse(os.path.exists(".garura/project/issues/9/context/model-parts.md"))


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

    def test_S8_a_bug_that_changed_any_other_file_of_the_model_is_refused(self):
        for name in ("QUESTIONS.md", "ASSUMPTIONS.md", "_index.yaml"):
            p, _ = self.written()
            with open(PRODUCT + "/" + name, "a", encoding="utf-8") as fh:
                fh.write("\n")
            self.assertIn("this run changed %s: put it back" % name, " ".join(features.analysis_problems(p.run)))

    def test_S8_a_bug_that_lists_changes_or_a_line_with_no_title_is_refused(self):
        p, _ = self.written(changes=[{"page": "x.md"}])
        self.assertIn("leave `changes` out", " ".join(features.analysis_problems(p.run)))
        p, _ = self.written(model=[dict(BUG["model"][0], title="")])
        self.assertIn("has its page in the model, the title of that page and its words", " ".join(features.analysis_problems(p.run)))

    def test_S8_S33_the_command_keeps_what_was_given_and_asks_whether_it_is_a_bug(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            skill = " ".join(fh.read().split())
        self.assertLess(skill.index("run_check.py start --command specify-product"), skill.index("features.py keep --issue-dir <I>"))
        self.assertRegex(skill, r"features\.py kind --issue-dir <I>` once\. At `stop` it is a bug \(S8\).*?Go to step 6, and reply with its `plain`")
        self.assertIn('--input "what the person gave"=<I>/context/sources', skill)  # the reviewer compares the model with it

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

    def test_S8_a_bug_the_model_does_not_speak_of_says_why(self):
        p, out = self.written(model=[], not_in_model="Nothing says what happens when two patients press at once.")
        self.assertEqual(out["next"], "go-on", out)
        with open(self.kind(p)["parts"], encoding="utf-8") as fh:
            self.assertIn("The product model does not speak of it: Nothing says what happens", fh.read())

    def test_S8_a_model_that_fails_its_check_already_does_not_hold_a_bug_up(self):
        p, _ = self.written()
        p.change(PRODUCT + "/care/booking/book-visit.md", "- Acceptance criteria:", "- Acceptance criteria (draft):")
        p.git("add", "-A")
        p.git("commit", "-q", "-m", "a page with a wrong label")
        os.utime(PRODUCT + "/care/booking/book-visit.md", (1700000000, 1700000000))
        import check_product_model as cpm
        import subprocess
        p.run.data["home_head"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        p.run.save()
        os.remove(p.work + "/before.zip")
        features.keep_before(p.run)  # the page was wrong before the run
        result = cpm.with_analysis(cpm.check(PRODUCT), p.issue)
        self.assertTrue(result["ok"], result)
        self.assertIn("[criteria]", " ".join(result["warnings"]))

    def test_S8_a_page_outside_the_product_is_no_page_of_the_model(self):
        p, _ = self.written(model=[{"page": "../../../../outside.md", "title": "x", "line": 1, "words": "a line of another file"}])
        write("outside.md", "a line of another file\n")
        self.assertIn("has its page in the model", " ".join(features.analysis_problems(p.run)))
        self.assertIn("has its page in the model", " ".join(features.analysis.bug_problems(
            {"model": [{"page": os.path.abspath("outside.md"), "title": "x", "line": 1, "words": "a line of another file"}]}, PRODUCT, [])))

    def test_S8_a_new_requirement_goes_on(self):
        p, _ = TheLastPage.written(self)
        self.assertEqual(self.kind(p)["next"], "go-on")


if __name__ == "__main__":
    assert COMMANDS and call and run_check
    unittest.main()
