#!/usr/bin/env python3
"""Tests for check_tech_design.py, and for the steps of design-tech that a script cannot run.

    python3 test_check_tech_design.py

Each test names the scenario of reference/ice.md it checks (S1 ... S10).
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
COMMAND = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_tech_design as ctd  # noqa: E402

CAPABILITY = """# Capability: Book visits

Serves: bi-1

## Actions

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Book an appointment | patient, front desk | physiotherapist, start, visit type | the appointment | the time is taken: "That time has just gone - pick another"; the start is in the past: "Pick a time from now on" |
| Cancel an appointment | patient, front desk | the appointment | the cancelled appointment | it starts within 24 hours: "Call the clinic to cancel this late" |
| See my appointments | patient | nothing | the list | — |
"""

OLD_CAPABILITY = """# Capability: Pay a deposit

Superseded on 2026-12-01 by the decision to drop fees (README, Decisions).

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Pay a deposit | patient | card | receipt | the card is refused: "Try another card" |
"""

DATA = """# Data

## Appointment
Facts: patient, physiotherapist, start, visit type. States: booked -> cancelled.

## Patient
Facts: name, email.
"""

DESIGN = """# Design: clinic booking

Status: draft

## Stack

| Part | Choice and version | Why | Source |
|---|---|---|---|
| Runtime | Node.js 22 | the repo already uses it | https://nodejs.org/en/about/previous-releases |
| Store | PostgreSQL 16 | an exclusion constraint stops double booking (ADR 001) | https://www.postgresql.org/docs/16/rangetypes.html#RANGETYPES-CONSTRAINT |
| Framework | express 4.19 | the repo already uses it | UNVERIFIED |

## Structure

One service.

## Data

### Appointment
- Stored as: table `appointments`; no two booked rows of one physiotherapist overlap (exclusion constraint).

### Patient
- Stored as: table `patients`; email unique.

## Interfaces

Every refusal uses the error format in ## Errors.

### Book an appointment
Call: POST /appointments
Retry: the client sends an Idempotency-Key; a repeat with the same key returns the first result.

| Refused when | Code | Status |
|---|---|---|
| the time is taken: "That time has just gone - pick another" | SLOT_TAKEN | 409 |
| the start is in the past: "Pick a time from now on" | START_IN_PAST | 422 |

### Cancel an appointment
Call: POST /appointments/{id}/cancel
Retry: safe to repeat; a second cancel returns the cancelled appointment.

| Refused when | Code | Status |
|---|---|---|
| "Call the clinic to cancel this late" | TOO_LATE_TO_CANCEL | 422 |

### See my appointments
Call: GET /appointments?page=1
Retry: read only, safe to repeat.

## Errors

Body: `{error: {code, message}}`.

| Code | Status | Meaning |
|---|---|---|
| SLOT_TAKEN | 409 | the time is taken |
| START_IN_PAST | 422 | the start is in the past |
| TOO_LATE_TO_CANCEL | 422 | too late to cancel |

## Tests

Test command: `npm test`
Build command: `npm run build`
Test files run apart: yes

## Watching it run

| Question someone running it will ask | What answers it |
|---|---|
| How many bookings are refused, and why? | log `booking_refused` with the error code; measure `bookings_refused_total` |
| Is booking slow? | measure `booking_seconds`, read at p95 |

## Decisions

- [ADR 001](adr/001-keep-appointments-in-postgresql.md)

## Risks

- Time zones.
"""

ADR = """# ADR 001 — Keep appointments in PostgreSQL 16

**Status:** Proposed
**Date:** 2026-12-12
"""

CONSTRAINTS = """# Constraints

Last reviewed: 2026-12-12 by the tech lead

## Floor (always enforced, no setup needed)
- No new suppression comments

## Enforced
| Dimension | Rule | Checked by | Runs at |
|---|---|---|---|
| Types | zero type errors | `npx tsc --noEmit` | every edit |
| Dependencies | nothing at high or above | `osv-scanner scan source -r .` | CI |

## Measured, not yet enforced
| Metric | Today | Direction |
|---|---|---|

## Exceptions
| ID | Rule | Path | Reason | Owner | Expires |
|---|---|---|---|---|---|
| W1 | no-explicit-any | src/legacy/** | rewrite planned | tech lead | 2027-03-01 |
"""

COMPACT = DESIGN[:DESIGN.index("## Interfaces")] + """## Interfaces

### Booking

| Action | Call | Input | Result | Retry | Errors |
|---|---|---|---|---|---|
| Book an appointment | POST /appointments | physiotherapist, start, visit type | the appointment | Idempotency-Key; a repeat returns the first result | SLOT_TAKEN, START_IN_PAST |
| Cancel an appointment | POST /appointments/{id}/cancel | the appointment | the cancelled appointment | safe to repeat | TOO_LATE_TO_CANCEL |
| See my appointments | GET /appointments?page=1 | nothing | the list | read only, safe to repeat | none |

## Errors

Body: `{error: {code, message}}`.

| Code | Status | Refused when |
|---|---|---|
| SLOT_TAKEN | 409 | the time is taken: "That time has just gone - pick another" |
| START_IN_PAST | 422 | the start is in the past: "Pick a time from now on" |
| TOO_LATE_TO_CANCEL | 422 | "Call the clinic to cancel this late" |

""" + DESIGN[DESIGN.index("## Tests"):]


PACKAGE = {"dependencies": {"express": "^4.19.0", "pg": "^8.11.0"},
           "devDependencies": {"vitest": "^2.0.0"}, "scripts": {"test": "vitest run"},
           "engines": {"node": ">=22"}}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def quiet(argv):
    """Run the script's command line and keep its JSON off the test output."""
    with contextlib.redirect_stdout(io.StringIO()):
        return ctd.main(argv)


class Fixture(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.product = os.path.join(self.root, ".garura", "product", "product")
        self.design = os.path.join(self.root, ".garura", "product", "arch")
        self.constraints = os.path.join(self.root, ".garura", "product", "arch", "CONSTRAINTS.md")
        write(os.path.join(self.product, "care", "booking", "capability.md"), CAPABILITY)
        write(os.path.join(self.product, "care", "deposits", "capability.md"), OLD_CAPABILITY)
        write(os.path.join(self.product, "sources", "brief.md"), "| Action | x |\n|---|---|\n| Hidden | y |\n")
        write(os.path.join(self.product, "DATA.md"), DATA)
        write(os.path.join(self.design, "DESIGN.md"), DESIGN)
        write(os.path.join(self.root, ".garura", "product", "arch", "adr", "001-keep-appointments-in-postgresql.md"), ADR)
        write(self.constraints, CONSTRAINTS)
        write(os.path.join(self.root, "package.json"), json.dumps(PACKAGE))
        self.snap = os.path.join(self.root, "run", "product.json")
        self.assertEqual(quiet(["snapshot", "--product", self.product, "--out", self.snap]), 0)

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_check(self, repo=True):
        return ctd.check(self.product, self.design, self.constraints, self.snap, self.root if repo else None)

    def edit(self, path, old, new):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        write(path, text.replace(old, new))

    def problems(self, result, scenario):
        return [e["problem"] for e in result["errors"] if e["scenario"] == scenario]


class TestGoodDesign(Fixture):
    def test_a_complete_design_passes(self):
        result = self.run_check()
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["checked"]["actions"], 3)
        self.assertEqual(result["checked"]["refusals"], 3)

    def test_cli_exit_codes(self):
        args = ["check", "--product", self.product, "--design", self.design]
        self.assertEqual(quiet(args), 0)
        self.assertEqual(quiet(["check", "--product", os.path.join(self.root, "nope"), "--design", self.design]), 2)
        os.remove(os.path.join(self.design, "DESIGN.md"))
        self.assertEqual(quiet(args), 2)


class TestInterfaces(Fixture):
    def test_S1_an_action_with_no_interface_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "### Cancel an appointment", "### Cancel a visit")
        self.assertTrue(any("Cancel an appointment has no interface" in p
                            for p in self.problems(self.run_check(), "S1")))

    def test_S1_a_superseded_capability_and_the_sources_need_no_interface(self):
        joined = " ".join(self.problems(self.run_check(), "S1"))
        self.assertNotIn("Pay a deposit", joined)
        self.assertNotIn("Hidden", joined)

    def test_S1_a_refusal_may_be_named_by_its_row_and_one_no_person_sees_needs_no_code(self):
        """S1: the design names the Actions row and never has to copy the message."""
        self.edit(os.path.join(self.design, "DESIGN.md"),
                  '| the start is in the past: "Pick a time from now on" | START_IN_PAST | 422 |',
                  "| Book an appointment > the start is in the past | START_IN_PAST | 422 |")
        page = os.path.join(self.product, "care", "booking", "capability.md")
        self.edit(page, "| the list | — |", "| the list | there is none: no message, because the list is empty |")
        self.assertEqual(self.problems(self.run_check(), "S1"), [])

    def test_S1_a_refusal_with_no_error_code_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"),
                  '| the start is in the past: "Pick a time from now on" | START_IN_PAST | 422 |\n', "")
        self.assertTrue(any("has no error code" in p for p in self.problems(self.run_check(), "S1")))

    def test_S1_a_refusal_with_two_codes_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"),
                  '| the start is in the past: "Pick a time from now on" | START_IN_PAST | 422 |',
                  '| the start is in the past: "Pick a time from now on" | START_IN_PAST | 422 |\n'
                  '| "Pick a time from now on" | BAD_START | 400 |')
        self.assertTrue(any("needs exactly one" in p for p in self.problems(self.run_check(), "S1")))

    def test_S1_a_code_outside_the_one_error_list_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "| SLOT_TAKEN | 409 | the time is taken |\n", "")
        self.assertTrue(any("not in the one error list" in p for p in self.problems(self.run_check(), "S1")))

    def test_S1_no_errors_section_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "## Errors", "## Faults")
        self.assertTrue(any("no ## Errors" in p for p in self.problems(self.run_check(), "S1")))

    def test_S1_refusals_split_on_semicolons_and_breaks_but_not_inside_quotes(self):
        self.assertEqual(ctd.refusals('a: "x; y"; b: "z"<br>c'), ['a: "x; y"', 'b: "z"', "c"])
        self.assertEqual(ctd.refusals("—"), [])

    def test_S9_an_interface_with_no_retry_line_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"),
                  "Retry: the client sends an Idempotency-Key; a repeat with the same key returns the first result.\n", "")
        self.assertTrue(any("Book an appointment" in p for p in self.problems(self.run_check(), "S9")))


class TestStack(Fixture):
    def test_S2_a_stack_line_with_no_source_and_no_unverified_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "| the repo already uses it | UNVERIFIED |",
                  "| the repo already uses it | well known |")
        self.assertTrue(any("express" in p for p in self.problems(self.run_check(), "S2")))

    def test_S3_detect_reads_what_the_repo_already_uses(self):
        found = ctd.detect(self.root)
        self.assertIn("express", found["runtime"])
        self.assertNotIn("vitest", found["runtime"])
        self.assertEqual(found["test_command"], "vitest run")
        self.assertEqual(found["constraints"], [".garura/product/arch/CONSTRAINTS.md"])
        self.assertEqual(found["adr_dirs"], [".garura/product/arch/adr"])

    def test_S3_a_dependency_the_repo_uses_but_the_design_drops_is_flagged(self):
        result = self.run_check()
        flagged = [w["problem"] for w in result["warnings"] if w["scenario"] == "S3"]
        self.assertTrue(any("pg" in w for w in flagged))
        self.assertFalse(any("express" in w for w in flagged))


class TestDataAndDecisions(Fixture):
    def test_S8_a_thing_with_no_storage_entry_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "### Patient", "### People")
        self.assertTrue(any("Patient" in p for p in self.problems(self.run_check(), "S8")))

    def test_S5_a_missing_or_unproposed_adr_fails(self):
        self.edit(os.path.join(self.root, ".garura", "product", "arch", "adr", "001-keep-appointments-in-postgresql.md"),
                  "**Status:** Proposed", "**Status:** Rejected")
        self.assertTrue(self.problems(self.run_check(), "S5"))
        os.remove(os.path.join(self.root, ".garura", "product", "arch", "adr", "001-keep-appointments-in-postgresql.md"))
        self.assertTrue(any("does not exist" in p for p in self.problems(self.run_check(), "S5")))

    def test_S17_the_design_says_how_it_is_watched_or_why_nothing_is(self):
        path = os.path.join(self.design, "DESIGN.md")
        with open(path, encoding="utf-8") as fh:
            whole = fh.read()
        before, rest = whole.split("## Watching it run\n")
        table, after = rest.split("## Decisions")
        rows = [line for line in table.splitlines() if line.startswith("| ")]

        def said(body, heading="## Watching it run\n"):
            write(path, before + heading + body + "\n## Decisions" + after)
            return self.problems(self.run_check(), "S17")
        self.assertEqual(said(table), [])
        self.assertIn("missing", said("", heading="")[0])
        self.assertIn("is empty", said("\n")[0])
        self.assertIn("holds 1 questions", said(table.replace(rows[2] + "\n", ""))[0])
        self.assertIn("holds 5 questions", said(table.rstrip() + "\n" + (rows[2] + "\n") * 3)[0])
        self.assertIn("nothing that answers it", said(table.replace("measure `booking_seconds`, read at p95", " "))[0])
        self.assertEqual(said("Nothing to watch: it is a library, and nothing of it runs on its own.\n"), [])
        self.assertIn("not why", said("Nothing to watch.\n")[0])

    def test_a_design_with_no_test_command_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "Test command: `npm test`", "We test it.")
        self.assertTrue(self.problems(self.run_check(), "DESIGN"))


    def test_a_design_with_no_build_command_line_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "Build command: `npm run build`\n", "")
        self.assertTrue(any("build command" in p for p in self.problems(self.run_check(), "DESIGN")))

    def test_a_build_command_of_none_needs_a_reason(self):
        path = os.path.join(self.design, "DESIGN.md")
        self.edit(path, "Build command: `npm run build`", "Build command: none")
        self.assertTrue(any("build command" in p for p in self.problems(self.run_check(), "DESIGN")))
        self.edit(path, "Build command: none", "Build command: none \u2014 a script project, nothing to compile")
        self.assertFalse(self.problems(self.run_check(), "DESIGN"))


    def test_S24_the_tests_section_says_whether_the_test_files_run_apart(self):
        """S24 (#1187): the check refuses a Tests section without the line, and a no without its why."""
        path = os.path.join(self.design, "DESIGN.md")
        self.assertEqual(self.problems(self.run_check(), "S24"), [])
        self.edit(path, "Test files run apart: yes\n", "")
        self.assertTrue(any("run apart" in p for p in self.problems(self.run_check(), "S24")))
        self.edit(path, "Build command: `npm run build`\n", "Build command: `npm run build`\nTest files run apart: no\n")
        self.assertTrue(self.problems(self.run_check(), "S24"))
        self.edit(path, "Test files run apart: no\n", "Test files run apart: no \u2014 they share one database\n")
        self.assertEqual(self.problems(self.run_check(), "S24"), [])


class TestCompactInterfaces(Fixture):
    def setUp(self):
        super().setUp()
        write(os.path.join(self.design, "DESIGN.md"), COMPACT)

    def test_S1_one_table_for_each_capability_passes(self):
        result = self.run_check()
        self.assertTrue(result["ok"], result["errors"])

    def test_S1_an_action_with_no_row_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "| Cancel an appointment |", "| Cancel a visit |")
        self.assertTrue(any("Cancel an appointment has no interface" in p for p in self.problems(self.run_check(), "S1")))

    def test_S9_a_row_with_an_empty_retry_cell_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"), "| safe to repeat |", "|  |")
        self.assertTrue(any("Cancel an appointment" in p for p in self.problems(self.run_check(), "S9")))

    def test_S1_a_refusal_missing_from_the_mapping_table_fails(self):
        self.edit(os.path.join(self.design, "DESIGN.md"),
                  '| START_IN_PAST | 422 | the start is in the past: "Pick a time from now on" |\n', "")
        self.assertTrue(any("has no error code" in p for p in self.problems(self.run_check(), "S1")))

    def test_S11_the_compact_design_is_short(self):
        self.assertLess(len(COMPACT.splitlines()), 350)


class TestSizeBudget(Fixture):
    def test_S11_a_design_over_350_lines_is_an_error(self):
        path = os.path.join(self.design, "DESIGN.md")
        self.edit(path, "- Time zones.", "- Time zones.\n" + "- more\n" * 400)
        self.assertTrue(any("350" in p for p in self.problems(self.run_check(), "S11")))

    def test_S11_a_design_of_350_lines_or_fewer_is_fine(self):
        self.assertEqual(self.problems(self.run_check(), "S11"), [])

    def test_S11_more_than_four_adrs_is_an_error(self):
        path = os.path.join(self.design, "DESIGN.md")
        extra = ""
        for i in range(2, 6):
            name = "00%d-choice-%d.md" % (i, i)
            write(os.path.join(self.root, ".garura", "product", "arch", "adr", name), ADR)
            extra += "- [ADR 00%d](adr/%s)\n" % (i, name)
        self.edit(path, "## Risks", extra + "\n## Risks")
        self.assertTrue(any("most is 4" in p for p in self.problems(self.run_check(), "S11")))

    def test_S11_a_long_proposed_adr_warns_then_fails_and_an_accepted_one_is_left_alone(self):
        path = os.path.join(self.root, ".garura", "product", "arch", "adr", "001-keep-appointments-in-postgresql.md")
        for words, errors, warned in ((400, 0, 1), (500, 1, 0)):
            write(path, ADR + "word " * (words - len(ADR.split())))
            result = self.run_check()
            self.assertEqual(len(self.problems(result, "S11")), errors, result)
            self.assertEqual(len([w for w in result["warnings"] if w["scenario"] == "S11"]), warned)
        write(path, ADR.replace("Proposed", "Accepted") + "word " * 900)
        self.assertEqual(self.problems(self.run_check(), "S11"), [])

    def test_S11_four_adrs_are_fine(self):
        path = os.path.join(self.design, "DESIGN.md")
        extra = ""
        for i in range(2, 5):
            name = "00%d-choice-%d.md" % (i, i)
            write(os.path.join(self.root, ".garura", "product", "arch", "adr", name), ADR)
            extra += "- [ADR 00%d](adr/%s)\n" % (i, name)
        self.edit(path, "## Risks", extra + "\n## Risks")
        self.assertEqual(self.problems(self.run_check(), "S11"), [])


class TestCitations(Fixture):
    def test_S20_an_id_of_the_context_tool_in_a_file_a_person_or_a_builder_reads_fails(self):
        record = os.path.join(self.root, ".garura", "product", "arch", "adr", "001-keep-appointments-in-postgresql.md")
        for path, old in ((os.path.join(self.design, "DESIGN.md"), "## Risks"), (self.constraints, "## Floor"), (record, "**Date:**")):
            with self.subTest(path=os.path.basename(path)):
                self.edit(path, old, "Rests on c0-482cfd33edc5.\n\n" + old)
                (problem,) = self.problems(self.run_check(), "S20")
                self.assertIn("c0-482cfd33edc5", problem)
                self.assertIn(os.path.basename(path), problem)
                self.edit(path, "Rests on c0-482cfd33edc5.\n\n", "Rests on the interface rules, section \"Safe repeats\".\n\n")
                self.assertEqual(self.problems(self.run_check(), "S20"), [])


class TestConstraints(Fixture):
    def test_S4_an_enforced_row_with_no_command_fails(self):
        self.edit(self.constraints, "| `osv-scanner scan source -r .` |", "| a scanner |")
        self.assertTrue(any("names no command" in p for p in self.problems(self.run_check(), "S4")))

    def test_S4_a_missing_section_fails(self):
        self.edit(self.constraints, "## Measured, not yet enforced", "## Later")
        self.assertTrue(any("Measured" in p for p in self.problems(self.run_check(), "S4")))

    def test_S4_an_exception_with_no_owner_or_expiry_fails(self):
        self.edit(self.constraints, "| tech lead | 2027-03-01 |", "|  | soon |")
        found = self.problems(self.run_check(), "S4")
        self.assertTrue(any("no owner" in p for p in found))
        self.assertTrue(any("no expiry" in p for p in found))


class TestOutsideChecksScope(Fixture):
    def row(self, command):
        write(self.constraints, CONSTRAINTS.replace("`osv-scanner scan source -r .`", "`%s`" % command))

    def test_S12_a_secret_scan_of_the_whole_history_is_flagged(self):
        for command in ("gitleaks git .", "gitleaks detect --redact", "trufflehog git file://. --fail",
                        "git log --all -p | grep -i secret"):
            self.row(command)
            self.assertTrue(any("whole repository history" in p for p in self.problems(self.run_check(), "S12")),
                            command)

    def test_S12_a_secret_scan_of_the_change_is_fine(self):
        for command in ('gitleaks git --log-opts="main..HEAD" --redact', "gitleaks dir . --redact",
                        "trufflehog git file://. --since-commit main --fail", "git log main..HEAD -p"):
            self.row(command)
            self.assertEqual(self.problems(self.run_check(), "S12"), [], command)


class TestProductUnchanged(Fixture):
    def test_S6_a_changed_or_added_product_file_fails(self):
        self.edit(os.path.join(self.product, "DATA.md"), "Facts: name, email.", "Facts: name.")
        write(os.path.join(self.product, "QUESTIONS.md"), "Q1\n")
        found = self.problems(self.run_check(), "S6")
        self.assertTrue(any("DATA.md was changed" in p for p in found))
        self.assertTrue(any("QUESTIONS.md was added" in p for p in found))


class TestCommandSteps(unittest.TestCase):
    """The steps a script cannot run, checked in the command's own text."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            cls.skill = " ".join(fh.read().split())
        # the work is the tech lead's, so what it must hold is said in its file and its skills
        parts = os.path.join(COMMAND, "..", "..")
        for name, path in (("design", "skills/author-tech-design/SKILL.md"), ("bar", "skills/author-quality-floor/SKILL.md"), ("lead", "agents/tech-lead.md")):
            with open(os.path.join(parts, path), encoding="utf-8") as fh:
                setattr(cls, name, " ".join(fh.read().split()))
        with open(os.path.join(COMMAND, "reference", "review-questions.md"), encoding="utf-8") as fh:
            cls.questions = " ".join(fh.read().split())

    def test_S7_S18_one_page_before_the_work_and_one_at_the_end_that_follows_the_config(self):
        self.assertEqual((self.skill.count("--choices --answer"), self.skill.count("<I> --answer")), (1, 1))
        self.assertIn("S18", self.skill)
        self.assertIn("_shared/asking-a-person.md", self.skill)
        self.assertIn("human.design-tech", self.skill)
        self.assertIn("at most four", self.skill)

    def test_S19_wrong_questions_are_asked_again_and_the_words_go_to_the_context(self):
        for part in ("S19", "what an architect must settle first", "--remark", "`handoff.py fix --say`"):
            self.assertIn(part, self.skill)

    def test_S10_the_reviewer_gets_only_the_work_the_contract_and_the_questions(self):
        self.assertIn("fresh-eyes-reviewer", self.skill)
        self.assertIn("`checks.fresh-review` says how many rounds", self.skill)
        for question in ("a product rule the design breaks or leaves out", "an action with no interface",
                         "a refusal with no error code", "neither a source nor UNVERIFIED",
                         "an enforced constraint with no tool"):
            self.assertIn(question, self.questions)
        self.assertIn("reference/review-questions.md", self.skill)
        self.assertIn("Never pass it", self.skill)

    def test_S11_the_command_states_the_size_budget(self):
        self.assertIn("never over 350", self.skill)
        self.assertIn("350 lines", self.design)
        self.assertIn("at most four", self.lead)

    def test_S12_the_command_scopes_outside_checks_to_the_change(self):
        self.assertIn("S12", self.skill)
        self.assertIn("since the base branch", self.bar)

    def test_S20_files_cite_what_a_reader_can_follow_and_the_check_says_so(self):
        self.assertIn("S20", self.skill)
        self.assertIn("never the id", self.lead)

    def test_S5_adrs_are_accepted_only_after_a_yes(self):
        self.assertIn("Write every decision record as proposed", self.lead)  # that a script accepts it, and when, is in _shared/test_handoff.py
        self.assertIn("On an explicit yes", self.skill)
        self.assertIn("every record no person approved stays proposed", self.skill)


if __name__ == "__main__":
    unittest.main()
