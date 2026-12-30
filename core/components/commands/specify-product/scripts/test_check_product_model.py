#!/usr/bin/env python3
"""Tests for check_product_model.py. Run: python3 test_check_product_model.py

Each check has a passing case (the valid model below) and a failing case (the valid model with
one thing broken). The scenario ids of the command's reference/ice.md are named in the tests that
check them.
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
import check_product_model as cpm  # noqa: E402

SCRIPT = os.path.join(HERE, "check_product_model.py")

BRIEF = """# What we want
I run a small clinic with four physiotherapists.
Patients book by phone today and the front desk is swamped.
We want patients to book their own visits online.
A first visit is 45 minutes.
A patient may cancel free of charge up to 24 hours before; later, we charge a fee.
We must not store anything about a patient's health.
"""

INTENT = """# Patients book their own visits

**Outcome:** a patient books a visit without phoning (brief.md:4)
**Why:** the front desk is swamped by calls (brief.md:3)
**Asked by:** the clinic owner
**Proof it is met:**
- the front desk spends under an hour a day on the phone (A1)
**Must not:** make a patient create a password (A2)
**Stage:** proposed
**Source:** brief.md:3-4
"""

FEATURE = """# Feature: Book a visit

Serves: bi-1   ·   Stage: proposed

## Intent
A patient books a free slot with a physiotherapist, and never a slot that is taken.

## Context
- Who: a patient, who proves who they are with a code sent to their email (A2)
- Depends on: A1, A2
- Read first: bi-1, the booking capability rules
- Out of scope: paying online

## Expectation
- What the person sees and enters: a physiotherapist, a day and a start time; a first visit is 45 minutes (brief.md:5)
- When it is refused: Book a visit > the time is taken
- What the product keeps: the appointment: patient, physiotherapist, start, visit type
- What it sends: a confirmation to the patient
- Acceptance criteria:
  - Given a free slot, when the patient books it, then the slot is theirs
  - Must never: two patients hold the same slot
  - Must never: a patient books without the emailed code
- Example: the patient books a first visit with the physiotherapist on Monday at nine

## Sources
- brief.md:4-5
"""

CAPABILITY = """# Capability: Booking

For patients to book visits. Serves bi-1.

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Book a visit | patient | physiotherapist, start, visit type | the appointment | the time is taken: "That time has just gone" |
"""

README = """# Clinic booking

Patients of a physiotherapy clinic book their own visits, so the front desk stops taking the calls for it.

## Intents
- bi-1: patients book their own visits; proof: under an hour a day on the phone (A1)

## Tree
- booking / book-visit

## Who uses it
- the patient, with a code sent to their email (A2)

## Rules for the whole product
- Store nothing about a patient's health (brief.md:7)

## Decisions
- none yet

## Not asked for, may be needed
- reminders before a visit

## Open questions
- see QUESTIONS.md (Q1)
"""

ASSUMPTIONS = """# Assumptions
- A1 — the front desk measures its phone time. Basis: brief.md:3 names the calls.
- A2 — a code sent by email proves who the patient is. Basis: no source names sign-in.
"""

QUESTIONS = """# Questions

## Q1 — fee
- Question: How large is the late cancellation fee?
- Proposed answer: none: no source backs a number
- Why it matters: the patient must not be surprised by it
- Example: a clinic charges a fixed sum; a salon charges half the price; a gym charges nothing
- Blocking: no
"""

INDEX = {
    "intents": [{"id": "bi-1", "title": "Patients book", "stage": "proposed", "page": "intents/bi-1.md"}],
    "domains": [{"id": "dom-care", "intents": ["bi-1"], "page": "care/domain.md"}],
    "capabilities": [{"id": "cap-booking", "domain": "dom-care", "intents": ["bi-1"],
                      "page": "care/booking/capability.md"}],
    "features": [{"id": "fn-book-visit", "capability": "cap-booking", "intents": ["bi-1"], "stage": "proposed",
                  "page": "care/booking/book-visit.md"}],
}


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def valid_model():
    """A whole, valid product model in a new temp folder."""
    base = tempfile.mkdtemp(prefix="product-")
    files = {
        "sources/brief.md": BRIEF,
        "intents/bi-1.md": INTENT,
        "care/domain.md": "# Domain: Care\n\nThe clinic's job of seeing patients. Source: brief.md:2\n",
        "care/booking/capability.md": CAPABILITY,
        "care/booking/book-visit.md": FEATURE,
        "README.md": README,
        "DATA.md": "# Data\n\n## Appointment\n- patient, physiotherapist, start, visit type\n- booked -> cancelled\n",
        "ASSUMPTIONS.md": ASSUMPTIONS,
        "QUESTIONS.md": QUESTIONS,
    }
    for rel, text in files.items():
        write(base, rel, text)
    write(base, "_index.yaml", json.dumps(INDEX))
    return base


def index_of(base):
    with open(os.path.join(base, "_index.yaml")) as fh:
        return json.load(fh)


def set_index(base, idx):
    write(base, "_index.yaml", json.dumps(idx))


def replace(base, rel, old, new):
    path = os.path.join(base, rel)
    with open(path) as fh:
        text = fh.read()
    assert old in text, (rel, old)
    write(base, rel, text.replace(old, new))


def ids(findings):
    return {f.split("]")[0] + "]" for f in findings}


class Base(unittest.TestCase):
    def setUp(self):
        self.base = valid_model()

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def errors(self):
        return cpm.check(self.base)["errors"]

    def assertFails(self, check_id):
        found = self.errors()
        self.assertIn(check_id, ids(found), found)

    def assertWarns(self, check_id):
        self.assertIn(check_id, ids(cpm.check(self.base)["warnings"]))


class ValidModel(Base):
    def test_S1_a_brief_written_as_intents_features_data_and_actions_passes(self):
        """S1: the whole shape, every line traced or tagged, has no error and no warning."""
        result = cpm.check(self.base)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["warnings"], [])

    def test_command_line_exits_0_then_1(self):
        proc = subprocess.run([sys.executable, SCRIPT, self.base], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(json.loads(proc.stdout)["ok"])
        os.remove(os.path.join(self.base, "DATA.md"))
        proc = subprocess.run([sys.executable, SCRIPT, self.base], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 1)


class IndexAndFiles(Base):
    def test_missing_index(self):
        os.remove(os.path.join(self.base, "_index.yaml"))
        self.assertFails("[index]")

    def test_unreadable_index(self):
        write(self.base, "_index.yaml", "intents: [unclosed\n")
        self.assertFails("[index]")

    def test_page_that_does_not_exist(self):
        idx = index_of(self.base)
        idx["domains"][0]["page"] = "care/nowhere.md"
        set_index(self.base, idx)
        self.assertFails("[index]")

    def test_unknown_stage(self):
        idx = index_of(self.base)
        idx["features"][0]["stage"] = "active"
        set_index(self.base, idx)
        self.assertFails("[index]")

    def test_S1_sources_kept(self):
        shutil.rmtree(os.path.join(self.base, "sources"))
        self.assertFails("[sources]")

    def test_S1_data_md_is_required(self):
        os.remove(os.path.join(self.base, "DATA.md"))
        self.assertFails("[files]")

    def test_readme_is_required(self):
        os.remove(os.path.join(self.base, "README.md"))
        self.assertFails("[files]")

    def test_readme_keeps_not_asked_for(self):
        replace(self.base, "README.md", "## Not asked for, may be needed", "## Extras")
        self.assertFails("[readme]")

    def test_a_readme_with_no_summary_fails_readme(self):
        """S18: the last page says what the person approves in README's summary, so README must open with one."""
        replace(self.base, "README.md", "Patients of a physiotherapy clinic book their own visits, so the front desk stops taking the calls for it.\n\n", "")
        self.assertIn("[readme] README.md has no summary under its title: one paragraph that says what the product does and for whom", self.errors())


class WhatThePersonGave(Base):
    """S33: what the person gave stays with the issue, and the model cites it there."""

    def setUp(self):
        super().setUp()
        self.addCleanup(os.chdir, os.getcwd())
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        os.chdir(self.root)

    def keep(self, issue, text):
        folder = os.path.join(".garura/project/issues", issue, "context/sources")
        os.makedirs(folder)
        with open(os.path.join(folder, "brief.md"), "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_S33_a_source_kept_with_an_issue_is_found_and_the_model_needs_no_copy(self):
        shutil.rmtree(os.path.join(self.base, "sources"))
        self.assertFails("[sources]")
        self.keep("12", BRIEF)
        self.assertEqual([e for e in self.errors() if e.startswith(("[sources]", "[citation]"))], [])

    def test_S33_two_sources_with_one_name_and_other_words_are_refused(self):
        self.keep("12", BRIEF)
        self.assertEqual([e for e in self.errors() if e.startswith("[sources]")], [])
        self.keep("13", "something else\n")
        self.assertFails("[sources]")


class Served(Base):
    def test_intent_served_by_no_live_feature(self):
        idx = index_of(self.base)
        idx["features"][0]["stage"] = "dropped"
        set_index(self.base, idx)
        self.assertFails("[served]")


class Supersede(Base):
    """S4: a stated decision supersedes the old parts and leaves no live page stating the old rule."""

    def supersede_feature(self, stub):
        idx = index_of(self.base)
        idx["features"][0].update(stage="superseded", replaced_by="fn-book-visit-2", old_words=["charge a fee"])
        idx["features"].append({"id": "fn-book-visit-2", "capability": "cap-booking", "intents": ["bi-1"],
                                "stage": "proposed", "page": "care/booking/book-visit-2.md"})
        set_index(self.base, idx)
        write(self.base, "care/booking/book-visit-2.md", FEATURE)
        write(self.base, "care/booking/book-visit.md", stub)

    def test_S4_a_stub_passes(self):
        self.supersede_feature("# Feature: Book a visit\n\n> Superseded on 2026-12-12 by fn-book-visit-2 "
                               "(change.md:5): the fee went, because the owner decided so.\n")
        write(self.base, "sources/change.md", "a\nb\nc\nd\nwe have decided not to charge a fee\n")
        self.assertEqual(self.errors(), [])

    def test_S4_superseded_without_replaced_by(self):
        idx = index_of(self.base)
        idx["capabilities"][0].update(stage="superseded")
        set_index(self.base, idx)
        self.assertFails("[superseded]")

    def test_S4_superseded_page_must_say_so(self):
        self.supersede_feature("# Feature: Book a visit\n\nGone.\n")
        self.assertFails("[superseded]")

    def test_S4_superseded_page_must_be_a_stub(self):
        self.supersede_feature("# Feature: Book a visit\n\n> Superseded.\n" + "\nline" * 6)
        self.assertFails("[superseded]")

    def test_S4_old_rule_still_stated_on_a_live_page(self):
        self.supersede_feature("# Feature\n\n> Superseded on 2026-12-12 by fn-book-visit-2.\n")
        replace(self.base, "care/booking/book-visit-2.md", "- Example:",
                "- Rules: late cancels charge a fee (brief.md:6)\n- Example:")
        self.assertFails("[old-rule]")

    def test_S4_a_replaced_assumption_cited_as_if_it_stands_fails_also_in_the_decisions(self):
        with open(os.path.join(self.base, "ASSUMPTIONS.md"), "a") as fh:
            fh.write("\n- A93 — Superseded on 2026-12-13 (change.md:6): the late fee is 30 euros.\n")
        replace(self.base, "README.md", "- none yet", "- 2026-12-12: the late fee is 30 euros (A93)")
        self.assertFails("[old-rule]")
        replace(self.base, "README.md", "the late fee is 30 euros (A93)", "replaced on 2026-12-13: the late fee is 30 euros (A93)")
        self.assertNotIn("[old-rule]", ids(self.errors()))

    def test_S4_old_rule_named_in_readme_decisions_is_allowed(self):
        self.supersede_feature("# Feature\n\n> Superseded on 2026-12-12 by fn-book-visit-2.\n")
        replace(self.base, "README.md", "- none yet", "- 2026-12-12: we will not charge a fee (brief.md:6)")
        self.assertNotIn("[old-rule]", ids(self.errors()))

    def test_S4_live_feature_serving_only_a_replaced_intent(self):
        idx = index_of(self.base)
        idx["intents"][0].update(stage="superseded", replaced_by="bi-2")
        set_index(self.base, idx)
        write(self.base, "intents/bi-1.md", "# Patients book\n\n> Superseded on 2026-12-12 by bi-2.\n")
        self.assertFails("[serves-replaced]")


class Stage(Base):
    def test_S5_page_and_index_agree_after_confirm(self):
        """S5: a confirm sets the stage on the page and in the index, and the check holds them together."""
        replace(self.base, "intents/bi-1.md", "**Stage:** proposed", "**Stage:** confirmed - 2026-12-12")
        replace(self.base, "care/booking/book-visit.md", "Stage: proposed", "Stage: confirmed - 2026-12-12")
        idx = index_of(self.base)
        idx["intents"][0]["stage"] = "confirmed"
        idx["features"][0]["stage"] = "confirmed"
        set_index(self.base, idx)
        self.assertEqual(self.errors(), [])
        self.assertEqual(cpm.check(self.base)["warnings"], [])

    def test_index_stage_with_a_date_is_read_by_its_word(self):
        replace(self.base, "care/booking/book-visit.md", "Stage: proposed", "Stage: confirmed - 2026-12-12")
        idx = index_of(self.base)
        idx["features"][0]["stage"] = "confirmed - 2026-12-12"
        set_index(self.base, idx)
        self.assertEqual(self.errors(), [])

    def test_S5_page_confirmed_but_index_not(self):
        replace(self.base, "care/booking/book-visit.md", "Stage: proposed", "Stage: confirmed - 2026-12-12")
        self.assertFails("[stage]")


LONG_LABELS = {
    "fn-book-an-appointment": "Acceptance criteria (every time named is inside working hours and clear of time off, unless the line says otherwise):",
    "fn-move-an-appointment": "Acceptance criteria (every time named is inside working hours and clear of time off):",
}


class Criteria(Base):
    def test_S13_a_long_label_is_an_error_naming_the_page_and_the_label(self):
        """The shared reader misses criteria under a longer label; the check names the page and label."""
        for fid, label in LONG_LABELS.items():
            base = valid_model()
            try:
                replace(base, "care/booking/book-visit.md", "Acceptance criteria:", label)
                found = cpm.check(base)["errors"]
                hits = [f for f in found if f.startswith("[criteria]")]
                self.assertEqual(len(hits), 1, found)
                self.assertIn("care/booking/book-visit.md", hits[0], fid)
                self.assertIn(label, hits[0])
            finally:
                shutil.rmtree(base, ignore_errors=True)

    def test_S13_a_page_with_no_label_is_an_error(self):
        replace(self.base, "care/booking/book-visit.md", "- Acceptance criteria:\n", "")
        self.assertFails("[criteria]")

    def test_the_exact_label_passes(self):
        self.assertNotIn("[criteria]", ids(self.errors()))

    def test_same_rule_as_shape_work_criteria(self):
        """The two readers give the same criteria on the valid page and on each long-label page."""
        path = os.path.join(HERE, "..", "..", "shape-work", "scripts")
        sys.path.insert(0, path)
        try:
            import check_task_plan as ctp
        finally:
            sys.path.remove(path)
        pages = [FEATURE] + [FEATURE.replace("Acceptance criteria:", l) for l in LONG_LABELS.values()]
        for page in pages:
            self.assertEqual(cpm.read_criteria(page)[0], ctp.page_lines(page)[0])


class Parts(Base):
    def test_intent_missing_a_part(self):
        replace(self.base, "intents/bi-1.md", "**Why:**", "**Reason:**")
        self.assertFails("[intent-parts]")

    def test_feature_missing_expectation(self):
        replace(self.base, "care/booking/book-visit.md", "## Expectation", "## What it does")
        self.assertFails("[feature-parts]")

    def test_feature_missing_refusals(self):
        replace(self.base, "care/booking/book-visit.md", "When it is refused", "Otherwise")
        self.assertFails("[feature-parts]")

    def test_feature_missing_must_never(self):
        replace(self.base, "care/booking/book-visit.md", "Must never", "Should not")
        self.assertFails("[feature-parts]")

    def test_done_means_filler(self):
        replace(self.base, "care/booking/book-visit.md", "## Sources", "Done means: all criteria pass\n\n## Sources")
        self.assertFails("[feature-parts]")

    def test_S1_capability_without_actions_table(self):
        replace(self.base, "care/booking/capability.md", "| Action |", "| Step |")
        self.assertFails("[actions]")


class Technology(Base):
    def test_S6_a_page_naming_a_technology_fails(self):
        """S6: the model never names a technology."""
        for word in ("a Postgres table", "a REST API", "a Stripe charge", "an endpoint"):
            self.tearDown()
            self.setUp()
            replace(self.base, "care/booking/book-visit.md", "What it sends: a confirmation",
                    "What it sends: %s" % word)
            self.assertFails("[technology]")

    def test_S6_readme_and_assumptions_may_name_one(self):
        replace(self.base, "ASSUMPTIONS.md", "proves who", "(not a database table) proves who")
        self.assertNotIn("[technology]", ids(self.errors()))


class TraceOrLabel(Base):
    """S1: every rule, number and limit cites a real source line or carries an assumption tag."""

    def test_S1_citation_past_the_end_of_the_source(self):
        replace(self.base, "care/booking/book-visit.md", "- brief.md:4-5", "- brief.md:4-50")
        self.assertFails("[citation]")

    def test_S1_citation_of_a_source_that_is_not_kept(self):
        replace(self.base, "care/booking/book-visit.md", "- brief.md:4-5", "- notes.md:2")
        self.assertFails("[citation]")

    def test_S1_undefined_assumption_tag(self):
        replace(self.base, "care/booking/book-visit.md", "Depends on: A1, A2", "Depends on: A1, A2, A9")
        self.assertFails("[assumption]")

    def test_S1_undefined_question_tag(self):
        replace(self.base, "README.md", "(Q1)", "(Q1, Q4)")
        self.assertFails("[question]")

    def test_S1_settled_question_named_in_prose_counts(self):
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n- Q2 and Q3 were settled on 2026-12-12 and became A1 and A2.\n")
        replace(self.base, "README.md", "(Q1)", "(Q1, Q3)")
        self.assertEqual(self.errors(), [])

    def test_S1_untraced_number_warns(self):
        replace(self.base, "care/booking/book-visit.md", "What it sends: a confirmation",
                "What it sends: a confirmation within 15 minutes")
        self.assertWarns("[number]")

    def test_S1_number_from_a_source_or_a_date_passes(self):
        replace(self.base, "care/booking/capability.md", "For patients", "Kept 24 hours, set 2026-12-12. For patients")
        self.assertNotIn("[number]", ids(cpm.check(self.base)["warnings"]))

    def test_repeated_sentence_warns(self):
        line = "\nA patient must always see the clinic's phone number on every screen\n"
        for rel in ("care/domain.md", "care/booking/capability.md", "care/booking/book-visit.md", "intents/bi-1.md"):
            with open(os.path.join(self.base, rel), "a") as fh:
                fh.write(line)
        self.assertWarns("[repeated]")


class RuleChange(Base):
    """An assumption that cites a source and limits or reshapes it may be changing a stated rule."""

    def test_S12_an_assumption_that_puts_a_time_limit_on_a_sourced_rule_warns(self):
        with open(os.path.join(self.base, "ASSUMPTIONS.md"), "a") as fh:
            fh.write("- A3 \u2014 the fee stops applying after 12 months (brief.md:5). Basis: tidiness.\n")
        self.assertWarns("[rule-change]")

    def test_S12_an_assumption_that_adds_an_exception_warns(self):
        with open(os.path.join(self.base, "ASSUMPTIONS.md"), "a") as fh:
            fh.write("- A3 \u2014 free cancelling, except for a first visit (brief.md:5). Basis: guess.\n")
        self.assertWarns("[rule-change]")

    def test_S12_an_assumption_with_no_source_line_does_not_warn(self):
        with open(os.path.join(self.base, "ASSUMPTIONS.md"), "a") as fh:
            fh.write("- A3 \u2014 a code expires after ten minutes. Basis: no source names it.\n")
        self.assertNotIn("[rule-change]", ids(cpm.check(self.base)["warnings"]))

    def test_S12_the_valid_model_has_no_such_warning(self):
        self.assertNotIn("[rule-change]", ids(cpm.check(self.base)["warnings"]))


class Questions(Base):
    def test_S7_proposal_with_what_it_rests_on_passes(self):
        """S7: a proposed answer names what it rests on; a question with no backing has no proposal."""
        replace(self.base, "QUESTIONS.md", "- Proposed answer: none: no source backs a number",
                "- Proposed answer: no fee at all\n- Rests on: brief.md:6")
        self.assertEqual(self.errors(), [])

    def test_an_open_question_below_settled_is_a_warning_and_no_error(self):
        """#1160: an open question below '## Settled' is still read; the check names where it stands, as a warning."""
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n## Settled\n- Q5 — the clinic's name: not shown. Decided 2026-12-16\n"
                     "## Q6 — reminders\n- Question: Is a reminder sent?\n- Proposed answer: yes\n- Rests on: brief.md:6\n")
        found = cpm.check(self.base)
        self.assertEqual(found["errors"], [])
        self.assertIn("[question-place] QUESTIONS.md: Q6 is open and stands below '## Settled'; move it above, where open questions "
                      "stand. It is still asked and settled where it is.", found["warnings"])
        self.assertNotIn("Q1 is open", " ".join(found["warnings"]))

    def test_S7_proposal_with_nothing_behind_it_fails(self):
        replace(self.base, "QUESTIONS.md", "- Proposed answer: none: no source backs a number",
                "- Proposed answer: 20 euros")
        self.assertFails("[unbacked]")


class Refusals(Base):
    """S15: each refusal has exactly one message, in the Actions table, and pages name its row."""

    def cell(self, text):
        replace(self.base, "care/booking/capability.md", 'the time is taken: "That time has just gone"', text)

    def page(self, text):
        replace(self.base, "care/booking/book-visit.md", "Book a visit > the time is taken", text)

    def test_S15_a_refusal_with_no_message_or_with_two_fails(self):
        self.cell("the time is taken: say it is gone")
        self.assertFails("[refusal]")

    def test_S15_two_messages_for_one_refusal_fail(self):
        self.cell('the time is taken: "Gone" or "Taken"')
        self.assertFails("[refusal]")

    def test_S15_a_row_may_point_to_another_or_say_why_no_one_sees_it(self):
        replace(self.base, "care/booking/capability.md", "\n| Book a visit |",
                "\n| Book for a caller | front desk | a start | the visit | the time is taken: as in Book a visit |"
                "\n| Send a reminder | the product | nothing | a text | the visit is cancelled: no message, because "
                "the product sends it by itself |\n| Book a visit |")
        self.page("Book for a caller > the time is taken")
        self.assertEqual(self.errors(), [])

    def test_S15_a_page_that_names_no_row_fails(self):
        self.page("the clinic is shut")
        self.assertFails("[refusal]")

    def test_S15_a_page_that_words_it_differently_fails_and_a_copy_warns(self):
        self.page('Book a visit > the time is taken: "Sorry, gone"')
        self.assertFails("[refusal]")
        replace(self.base, "care/booking/book-visit.md", '"Sorry, gone"', '"That time has just gone"')
        self.assertEqual(self.errors(), [])
        self.assertTrue([w for w in cpm.check(self.base)["warnings"] if "copies the message" in w])


class Sizes(Base):
    """S16: what a person has to read stays short: warned over the limit, refused over 1.25 times it."""

    def assertNothingAboutLength(self):
        result = cpm.check(self.base)
        self.assertEqual(result["errors"], [])
        self.assertEqual([w for w in result["warnings"] if "words" in w or "at most" in w], [])

    def test_defect_a_long_feature_page_and_a_long_capability_page_are_not_refused_or_warned_about(self):
        for page in ("care/booking/book-visit.md", "care/booking/capability.md"):
            with open(os.path.join(self.base, page), "a", encoding="utf-8") as fh:
                fh.write("word " * 2000)
        self.assertNothingAboutLength()

    def test_defect_a_long_assumption_and_a_long_open_question_are_not_refused_or_warned_about(self):
        replace(self.base, "ASSUMPTIONS.md", "Basis: brief.md:3 names the calls.", "word " * 200 + "Basis: brief.md:3 names the calls.")
        replace(self.base, "QUESTIONS.md", "- Blocking: no", "- Note: " + "word " * 300 + "\n- Blocking: no")
        self.assertNothingAboutLength()

    def test_S16_an_assumption_is_one_line_with_its_basis(self):
        replace(self.base, "ASSUMPTIONS.md", " Basis: brief.md:3 names the calls.", "")
        self.assertFails("[size]")

    def test_defect_a_long_settled_question_is_not_refused_or_warned_about(self):
        replace(self.base, "QUESTIONS.md", "- Blocking: no", "- Blocking: no\n- Decided: no fee, %s on 2026-12-13 (A1)" % ("word " * 100))
        self.assertNothingAboutLength()


class CommandText(unittest.TestCase):
    """The command states the steps the script cannot see, and the product manager, who does the work, how it does it; these tests
    hold their texts to them."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            cls.skill = fh.read()
        with open(os.path.join(HERE, "..", "..", "..", "agents", "product-manager.md"), encoding="utf-8") as fh:
            cls.agent = fh.read()
        with open(os.path.join(HERE, "..", "reference", "ice.md"), encoding="utf-8") as fh:
            cls.ice = fh.read()

    def test_S2_thin_input_or_flag_starts_interview_mode(self):
        self.assertIn("--interview", self.skill)
        self.assertRegex(self.skill, r"(?i)one question at a time")
        self.assertRegex(self.skill, r"(?i)explicit yes")

    def test_S3_an_idea_starts_refine_mode(self):
        self.assertIn("propose-intent-options", self.agent)  # the product manager uses the skill; the command names none
        self.assertRegex(self.skill, r"(?i)one-pager")
        self.assertRegex(self.agent, r"(?i)no page of the\s+model is written before the person's yes")

    def test_S9_reviewer_gets_no_reasoning_and_one_round(self):
        self.assertIn("fresh-eyes-reviewer", self.skill)
        self.assertRegex(self.skill, r"(?i)never .*reasoning")
        self.assertIn("`checks.fresh-review` says how many rounds", self.skill)
        self.assertIn("a second round only at the deep depth, or when checks.fresh-review is twice", self.ice)

    def test_S10_stop_off_confirms_nothing(self):
        self.assertIn("human.specify-product", self.skill)
        self.assertRegex(self.skill, r"(?i)stop was skipped")

    def test_S11_run_record_and_status(self):
        self.assertIn("- `off`: nothing.", self.skill)
        self.assertIn("the status after each step", self.skill)
        self.assertIn("`_shared/keeping-records.md`", self.skill)
        self.assertIn("_unfiled", self.skill)

    def test_S12_a_stated_rule_is_never_changed_by_an_assumption(self):
        self.assertRegex(self.agent, r"(?i)an assumption never changes a\s+rule that a source states")
        with open(os.path.join(HERE, "..", "..", "..", "skills", "author-product-spec", "SKILL.md"), encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r"(?s)Such a change is a question to the person.*?the page keeps the rule as written, the default")

    def test_S8_the_product_manager_says_what_is_asked_first_and_changes_nothing_for_a_bug(self):
        self.assertLess(self.agent.index("**Understand the ask.**"), self.agent.index("**See what is there in the code.**"))
        self.assertLess(self.agent.index("**Find the why.**"), self.agent.index("**Write.**"))
        self.assertRegex(self.agent, r"(?i)you change nothing in it")

    def test_S2_the_interview_starts_from_the_questions_the_code_raised(self):
        self.assertLess(self.agent.index("**See what is there in the code.**"), self.agent.index("**Interview.** Start from the questions of step 2."))

    def test_every_scenario_is_named_in_the_command(self):
        for n in range(1, 13):
            self.assertIn("S%d" % n, self.ice)
            self.assertRegex(self.skill, r"\bS%d\b" % n)


if __name__ == "__main__":
    unittest.main(verbosity=1)
