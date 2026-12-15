#!/usr/bin/env python3
"""Tests for check_ux_design.py. Run: python3 test_check_ux_design.py

Each test names the scenario of reference/ice.md it checks (S1 to S9, S11 and S12).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_ux_design as cux  # noqa: E402

INDEX = """intents: [{id: bi-1, title: Book a visit, stage: confirmed, page: intents/bi-1.md}]
features:
  - id: fn-book-visit
    capability: cap-booking
    intents: [bi-1]
    stage: confirmed
    page: clinic/booking/book-visit.md
  - {id: fn-cancel-visit, capability: cap-booking, intents: [bi-1], stage: confirmed, page: clinic/booking/cancel-visit.md}
  - {id: fn-pay-fee, capability: cap-booking, intents: [bi-1], stage: superseded, replaced_by: bi-1, page: clinic/booking/pay-fee.md}
"""

BOOK = """# Feature: Book a visit

## Expectation
- What the person sees and enters: a list of free times
- When it is refused:
  - the time is taken: "That time has just gone - pick another"
  - the patient already holds a visit that day: "You already have a visit that day"
- Rules: one visit a day (brief.md:9)
"""

CANCEL = """# Feature: Cancel a visit

## Expectation
- When it is refused: less than a day before the visit: “It is too late to cancel online — call the clinic”
"""

CAPABILITY = """# Capability: Booking

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Book a visit | patient | a time | the visit | the time is taken: "That time has just gone; pick another."; the patient already holds a visit that day: "You already have a visit that day" |
| Book for a caller | front desk | a time | the visit | the time is taken: as in Book a visit |
"""

STATES_OK = """#### Empty
No free times this week. The page says "No free times this week" and offers next week.
#### Loading
Three grey rows stand where the times will be.
#### Error
- The time is taken: "That time has just gone - pick another" (book-visit.md:6)
- The patient already holds a visit: "You already have a visit that day." (book-visit.md:7)
#### Success
The visit shows with its date and time.
"""

FLOOR_OK = """## Accessibility
- Keyboard path: Tab reaches each time, Enter books it.
- Focus order: the week, the times, the book button.
- Labels: each time is a button named by its date and hour.
- Contrast: text 4.5:1, controls 3:1.
- Motion: no animation; with reduced motion nothing moves.
"""

BOOK_FLOW = "# Flow: Book a visit\n\nFeatures: fn-book-visit\nWho: the patient\nEntry: the home page\n\n" \
            "## Screens\n\n### Screen 1: Pick a time\nShows: free times.\n\n" + STATES_OK + "\n" + FLOOR_OK

CANCEL_FLOW = """# Flow: Cancel a visit

Features: `fn-cancel-visit`
Who: the patient

## Screens

### Screen 1: My visits
#### Empty
"You have no visits." and a link to book one.
#### Loading
Two grey rows.
#### Error
- Too late: "It is too late to cancel online - call the clinic"
#### Success
The visit is gone and the page says "Visit cancelled".

""" + FLOOR_OK

SYSTEM = """# Design system

## Follows
Nothing found in the repository: no styles, tokens or components.
## Layout grid
One column on a phone, twelve columns from 1024 px.
## Type scale
14, 16, 20, 28 px.
## Color roles
surface, text, primary, danger.
## Spacing
4 px steps.
## Components used
Button, List, Dialog.
"""

QUESTIONS_OK = """# Questions

## Q1: Does a patient see other patients' booked times?
- Proposed answer: no, only free times.
- Rests on: the product rule "store nothing about health" (README.md:20).
- Why it matters: showing booked times would show who visits.
- Example: a clinic, a salon, a garage.
"""


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


NAMED = """- When it is refused:
  - Book a visit > the time is taken
  - Book a visit > the patient already holds a visit that day
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.product = os.path.join(self.tmp, ".garura", "product", "product")
        self.ux = os.path.join(self.tmp, ".garura", "product", "ux")
        write(self.product, "_index.yaml", INDEX)
        write(self.product, "clinic/booking/book-visit.md", BOOK)
        write(self.product, "clinic/booking/cancel-visit.md", CANCEL)
        write(self.product, "clinic/booking/pay-fee.md", "> Superseded.\n")
        write(self.ux, "flows/book-visit.md", BOOK_FLOW)
        write(self.ux, "flows/cancel-visit.md", CANCEL_FLOW)
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM)
        write(self.ux, "QUESTIONS.md", QUESTIONS_OK)
        self.hashes = os.path.join(self.tmp, "checkpoint", "design-ux.product-hashes.json")
        os.makedirs(os.path.dirname(self.hashes))
        with open(self.hashes, "w") as fh:
            json.dump(cux.hashes(self.product), fh)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_check(self, **kw):
        return cux.check(self.product, self.ux, kw.get("hashes", self.hashes), kw.get("record"))

    def assertFound(self, result, *words):
        text = "\n".join(result["errors"])
        for w in words:
            self.assertIn(w, text)
        self.assertFalse(result["ok"])


class TestPasses(Base):
    def test_a_complete_design_passes(self):
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])
        self.assertEqual(r["live_features"], 2)
        self.assertEqual(r["flows"], 2)


class TestS1Flows(Base):
    def test_S1_a_live_feature_with_no_flow_fails(self):
        os.remove(os.path.join(self.ux, "flows/cancel-visit.md"))
        self.assertFound(self.run_check(), "fn-cancel-visit has no flow page", "(S1)")

    def test_S1_a_superseded_feature_needs_no_flow_and_may_not_be_named(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace("Features: fn-book-visit", "Features: fn-book-visit, fn-pay-fee"))
        self.assertFound(self.run_check(), "fn-pay-fee, which is superseded or dropped")

    def test_S1_a_flow_naming_an_unknown_feature_fails(self):
        write(self.ux, "flows/extra.md", BOOK_FLOW.replace("fn-book-visit", "fn-made-up"))
        self.assertFound(self.run_check(), "fn-made-up, which is not in .garura/product/product/_index.yaml")

    def test_S1_the_index_reads_without_yaml(self):
        feats = cux.parse_index_fallback(INDEX)
        self.assertEqual([f["id"] for f in feats], ["fn-book-visit", "fn-cancel-visit", "fn-pay-fee"])
        self.assertEqual(feats[2]["stage"], "superseded")
        self.assertEqual(feats[0]["page"], "clinic/booking/book-visit.md")


class TestS2Refusals(Base):
    def test_S2_a_refusal_message_missing_from_every_error_state_fails(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace('"You already have a visit that day."', '"Not allowed"'))
        self.assertFound(self.run_check(), "You already have a visit that day", "(S2)")

    def test_S2_curly_quotes_and_dashes_match_their_plain_form(self):
        self.assertTrue(self.run_check()["ok"])

    def test_S2_a_message_in_a_flow_that_does_not_name_the_feature_does_not_count(self):
        write(self.ux, "flows/cancel-visit.md", CANCEL_FLOW.replace("It is too late to cancel online - call the clinic", "Too late"))
        extra = STATES_OK.replace("#### Error\n", '#### Error\n- "It is too late to cancel online - call the clinic"\n')
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace(STATES_OK, extra))
        self.assertFound(self.run_check(), "It is too late to cancel online")

    def test_S2_a_refusal_with_no_quoted_message_is_a_warning(self):
        write(self.product, "clinic/booking/cancel-visit.md", "- When it is refused: when the clinic is shut\n")
        write(self.ux, "flows/cancel-visit.md", CANCEL_FLOW)
        with open(self.hashes, "w") as fh:
            json.dump(cux.hashes(self.product), fh)
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])
        self.assertTrue(any("names no Actions row and gives no message" in w for w in r["warnings"]))

    def test_S2_wrapped_lines_join_their_item(self):
        items = cux.actions_table.refusal_items(
            '- When it is refused:\n  - the time is taken:\n    "Gone"\n  - closed: "Shut"\n- Rules: x\n')
        self.assertEqual([cux.quoted(i) for i in items], [["Gone"], ["Shut"]])


class TestS2NamedRows(Base):
    """S2 with an Actions table: the flow names the row, and the message stays in the table."""

    def setUp(self):
        super().setUp()
        book = BOOK.split("- When it is refused")[0] + NAMED
        write(self.product, "_index.yaml", INDEX + "capabilities:\n  - {id: cap-booking, page: clinic/booking/capability.md}\n")
        write(self.product, "clinic/booking/capability.md", CAPABILITY)
        write(self.product, "clinic/booking/book-visit.md", book)
        self.flow = BOOK_FLOW.replace('- The time is taken: "That time has just gone - pick another" (book-visit.md:6)',
                                      "- Book a visit > the time is taken: beside the times, which are read again") \
            .replace('- The patient already holds a visit: "You already have a visit that day." (book-visit.md:7)',
                     "- Book a visit > the patient already holds a visit that day")
        write(self.ux, "flows/book-visit.md", self.flow)
        with open(self.hashes, "w") as fh:
            json.dump(cux.hashes(self.product), fh)

    def test_S2_a_flow_that_names_each_row_passes(self):
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])

    def test_S2_a_flow_that_copies_the_message_fails(self):
        write(self.ux, "flows/book-visit.md", self.flow.replace(
            "- Book a visit > the time is taken: beside the times", '- "That time has just gone; pick another."'))
        self.assertFound(self.run_check(), "copies the message of a refusal",
                         '"Book a visit > the time is taken" is in no Error or Empty state')

    def test_S2_a_row_the_actions_table_does_not_hold_fails(self):
        write(self.ux, "flows/book-visit.md", self.flow.replace("holds a visit that day", "is blocked"))
        self.assertFound(self.run_check(), "names no refusal of an Actions table")

    def test_S2_a_row_that_points_to_another_counts_as_the_same_refusal(self):
        write(self.ux, "flows/book-visit.md", self.flow.replace("Book a visit > the time is taken",
                                                                "Book for a caller > the time is taken"))
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])


class TestS3NoSurface(Base):
    def test_S3_no_surface_page_alone_passes(self):
        shutil.rmtree(self.ux)
        write(self.ux, "NO-SURFACE.md", "# No human-facing surface\n\nThe product is a library (.garura/product/product/README.md:3).\n")
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])
        self.assertTrue(r["no_surface"])

    def test_S3_no_surface_page_with_flows_fails(self):
        write(self.ux, "NO-SURFACE.md", "# No surface\n\nAn API only.\n")
        self.assertFound(self.run_check(), "NO-SURFACE.md says there is no surface", "(S3)")


class TestS4ProductUnchanged(Base):
    def test_S4_a_changed_product_file_fails(self):
        write(self.product, "clinic/booking/book-visit.md", BOOK + "\nedited\n")
        self.assertFound(self.run_check(), "book-visit.md was changed during the run", "(S4)")

    def test_S4_an_added_or_removed_product_file_fails(self):
        write(self.product, "QUESTIONS.md", "# Q\n")
        os.remove(os.path.join(self.product, "clinic/booking/pay-fee.md"))
        self.assertFound(self.run_check(), "QUESTIONS.md was added", "pay-fee.md was removed")

    def test_S4_without_a_hash_list_git_is_asked(self):
        subprocess.run(["git", "init", "-q", self.tmp], check=True)
        cwd = os.getcwd()
        os.chdir(self.tmp)
        try:
            r = cux.check(".garura/product/product", ".garura/product/ux")
        finally:
            os.chdir(cwd)
        self.assertFound(r, ".garura/product/product has an uncommitted change")


class TestS5Floor(Base):
    def test_S5_a_missing_floor_item_fails(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace("- Motion: no animation; with reduced motion nothing moves.\n", ""))
        self.assertFound(self.run_check(), "does not state the motion", "(S5)")

    def test_S5_a_flow_with_no_accessibility_section_fails(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.split("## Accessibility")[0])
        self.assertFound(self.run_check(), "no '## Accessibility' section")


class TestS6Questions(Base):
    def test_S6_a_question_with_no_proposed_answer_fails(self):
        write(self.ux, "QUESTIONS.md", QUESTIONS_OK.replace("- Proposed answer: no, only free times.\n", ""))
        self.assertFound(self.run_check(), "has no proposed answer", "(S6)")

    def test_S6_a_question_that_rests_on_nothing_fails(self):
        write(self.ux, "QUESTIONS.md", QUESTIONS_OK.replace("- Rests on:", "- Basis"))
        self.assertFound(self.run_check(), "does not say what its answer rests on")


class TestS7States(Base):
    def test_S7_a_missing_state_fails(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace("#### Loading\nThree grey rows stand where the times will be.\n", ""))
        self.assertFound(self.run_check(), "has no Loading state", "(S7)")

    def test_S7_a_blank_state_fails(self):
        write(self.ux, "flows/book-visit.md", BOOK_FLOW.replace("The visit shows with its date and time.\n", ""))
        self.assertFound(self.run_check(), "has a blank Success state")

    def test_S7_an_error_state_with_no_message_fails(self):
        write(self.ux, "flows/cancel-visit.md", CANCEL_FLOW.replace('- Too late: "It is too late to cancel online - call the clinic"', "- Something went wrong."))
        self.assertFound(self.run_check(), "no quoted message")

    def test_S7_an_error_state_that_does_not_apply_passes(self):
        flow = BOOK_FLOW + "\n### Screen 2: Done\n#### Empty\nDoes not apply: nothing is listed.\n#### Loading\nDoes not apply.\n" \
                           "#### Error\nDoes not apply: nothing is sent.\n#### Success\nThe booking shows.\n"
        write(self.ux, "flows/book-visit.md", flow.replace(FLOOR_OK, "") + FLOOR_OK)
        self.assertTrue(self.run_check()["ok"])

    def test_S7_a_flow_with_no_screen_fails(self):
        write(self.ux, "flows/book-visit.md", "# Flow\n\nFeatures: fn-book-visit\n\n" + FLOOR_OK)
        self.assertFound(self.run_check(), "no screen")


class TestS8RunRecord(Base):
    RECORD = "# design-ux run\n\nStop: human.design-ux on, the person said yes.\n\n## Read\n.garura/product/product/\n## Did\nflows\n" \
             "## Decided\none flow each\n## Left open\nQ1\n"

    def test_S8_a_full_run_record_passes(self):
        write(self.tmp, "evidence/design-ux.md", self.RECORD)
        r = self.run_check(record=os.path.join(self.tmp, "evidence/design-ux.md"))
        self.assertTrue(r["ok"], r["errors"])

    def test_S8_a_run_record_with_no_stop_setting_or_left_open_fails(self):
        write(self.tmp, "evidence/design-ux.md", self.RECORD.replace("human.design-ux on", "yes").replace("## Left open\nQ1\n", ""))
        self.assertFound(self.run_check(record=os.path.join(self.tmp, "evidence/design-ux.md")),
                         "how the stop human.design-ux was set", "no '## Left open' section")


class TestS9DesignSystem(Base):
    def test_S9_a_missing_design_system_part_fails(self):
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM.replace("## Follows\nNothing found in the repository: no styles, tokens or components.\n", ""))
        self.assertFound(self.run_check(), "no '## Follows' section", "(S9)")

    def test_S9_no_design_system_page_fails(self):
        os.remove(os.path.join(self.ux, "DESIGN-SYSTEM.md"))
        self.assertFound(self.run_check(), "DESIGN-SYSTEM.md does not exist")


class TestS11Size(Base):
    def test_S11_a_long_flow_warns_and_a_much_longer_one_fails(self):
        """S11: warned over 400 words, refused over 500."""
        size = len(BOOK_FLOW.split())
        write(self.ux, "flows/book-visit.md", BOOK_FLOW + "\n" + "word " * (430 - size))
        r = self.run_check()
        self.assertTrue(r["ok"], r["errors"])
        self.assertIn("flows/book-visit.md is 430 words", "\n".join(r["warnings"]))
        write(self.ux, "flows/book-visit.md", BOOK_FLOW + "\n" + "word " * (501 - size))
        self.assertFound(self.run_check(), "flows/book-visit.md is 501 words")

    def test_S11_a_settled_question_is_one_line(self):
        long = QUESTIONS_OK + "- Answer (person, 2026-12-13): no, only free times.\n"
        write(self.ux, "QUESTIONS.md", long + "- " + "word " * 30)
        self.assertFound(self.run_check(), "a settled question is at most 40")
        write(self.ux, "QUESTIONS.md", "# Questions\n\n## Settled\n- Q1: booked times of others: never shown (person, 2026-12-13)\n")
        self.assertTrue(self.run_check()["ok"])

    def test_S11_a_state_left_to_the_design_system_must_be_there(self):
        flow = BOOK_FLOW.replace("Three grey rows stand where the times will be.", "As the design system.")
        write(self.ux, "flows/book-visit.md", flow)
        self.assertFound(self.run_check(), "leaves its Loading state to the design system")
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM + "## Shared states\n- Loading: grey rows in the shape of the content.\n")
        self.assertTrue(self.run_check()["ok"])


class TestS12Light(Base):
    def decided(self, **parts):
        return {"depth": "light", "highest": "light", "parts": parts}

    SCREENS = ("# Screens\n\n| Screen | Who | Shows | The person can | Features |\n|---|---|---|---|---|\n"
               "| Pick a time | patient | free times of a day | book one | fn-book-visit |\n"
               "| Your visits | patient | the visits to come | cancel one | fn-cancel-visit |\n\n"
               "### Pick a time\n```\n| 10:15 [[ Book ]] |\n```\nEmpty: the next free day. Refused: above the times.\n\n"
               "### Your visits\n```\n| Tue 10:15 [[ Cancel ]] |\n```\nEmpty: a link to book. Refused: beside the visit.\n")

    def test_S12_the_light_depth_needs_one_page_of_screens_and_no_flow(self):
        shutil.rmtree(self.ux)
        write(self.product, "clinic/booking/cancel-visit.md", "- What the person sees and enters: the visit\n" + CANCEL)
        with open(self.hashes, "w") as fh:
            json.dump(cux.hashes(self.product), fh)
        light = self.decided(**{"fn-book-visit": "light", "fn-cancel-visit": "light"})
        self.assertFound(cux.check(self.product, self.ux, self.hashes, None, light), "SCREENS.md does not exist")
        write(self.ux, "SCREENS.md", self.SCREENS.replace("cancel one | fn-cancel-visit", " | fn-other"))
        self.assertFound(cux.check(self.product, self.ux, self.hashes, None, light),
                         "no screen names the live feature fn-cancel-visit", "the screen 'Your visits' leaves a cell blank")
        write(self.ux, "SCREENS.md", self.SCREENS)
        r = cux.check(self.product, self.ux, self.hashes, None, light)
        self.assertTrue(r["ok"], r["errors"])
        self.assertTrue(r["no_flows"])

    def test_S12_a_light_feature_with_no_screen_notes_fails_and_a_raised_one_needs_its_flow(self):
        os.remove(os.path.join(self.ux, "flows/book-visit.md"))
        r = cux.check(self.product, self.ux, self.hashes, None,
                      self.decided(**{"fn-book-visit": "standard", "fn-cancel-visit": "light"}))
        self.assertFound(r, "fn-cancel-visit: screen-flows is off for it, and its page does not say what the person sees",
                         "live feature fn-book-visit has no flow page")


class TestCommandLine(Base):
    def test_snapshot_then_check_from_the_command_line(self):
        script = os.path.join(HERE, "check_ux_design.py")
        out = os.path.join(self.tmp, "h.json")
        snap = subprocess.run([sys.executable, script, "snapshot", "--product", self.product, "--out", out],
                              capture_output=True, text=True)
        self.assertEqual(snap.returncode, 0, snap.stderr)
        ok = subprocess.run([sys.executable, script, "check", "--product", self.product, "--ux", self.ux,
                             "--hashes", out], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stdout)
        self.assertTrue(json.loads(ok.stdout)["ok"])
        bad = subprocess.run([sys.executable, script, "check", "--product", self.product], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)


if __name__ == "__main__":
    unittest.main()
