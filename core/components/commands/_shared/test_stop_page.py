#!/usr/bin/env python3
"""The one page of a stop: its length, its parts, its questions and its links.

    python3 test_stop_page.py
"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stop_page  # noqa: E402

PAGE = """# Approve: what the clinic's booking does

## What you approve
Patients book and cancel their own visits. Your yes lets the design start.

## What changed since last time
First time.

## Assumptions that matter most
- A patient gets in with a code by text (A2).

## Open questions

### Q1: Is a late move counted like a late cancellation?
- Answer (proposed): No.
- Rests on: change.md:6, which speaks of cancelling only.
- Why it matters: A patient could move a visit late and then cancel it in time.
- Example: A clinic counts both; a hairdresser allows one late move; an airline counts each change.

## Full files
- [the product model](.garura/product/product/README.md)
"""
QUESTIONS = """# Questions

## Q1 — Late moves
- Question: Is a late move counted?
- Proposed answer: No.
- Rests on: change.md:6
- Blocking: no

## Q2 — The fee
- Question: How large is the fee?
- Proposed answer: none: no source gives a number
- Blocking: no

## Q3 — Reminders
- Question: When do reminders go out?
- Proposed answer: The day before.
- Rests on: brief.md:10

## Q4 — Texts or email
- Question: Texts or email?
- Decided: texts (A30)

## Settled
- Q5: The name of the clinic: not shown (person, 2026-12-13)
"""


class Page(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        self.put(".garura/product/product/README.md", "# Model\n")
        self.work = ".garura/project/issues/9/context/learn-work"

    def put(self, path, text):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_page(self, text=PAGE, command="learn-work", *more):
        """The page of a command that shows no analysis (those that do are in test_analysis.py), with the questions of the model."""
        more = more or (("--questions", ".garura/product/product/QUESTIONS.md") if command == "learn-work" else ())
        self.put(self.work + "/stop-draft.md", text)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = stop_page.main(["--command", command, "--issue-dir", ".garura/project/issues/9",
                                   "--draft", self.work + "/stop-draft.md"] + list(more))
        return code, json.loads(out.getvalue())

    def refused(self, text, words, **how):
        code, out = self.run_page(text, **how)
        self.assertEqual(code, 1, out)
        self.assertIn(words, " ".join(out["errors"]))

    def test_a_whole_page_is_kept_and_stands(self):
        code, out = self.run_page()
        self.assertEqual((code, out["ok"], out["questions"]), (0, True, ["Q1"]), out)
        self.assertEqual(stop_page.standing(self.work), (None, PAGE))
        self.put(self.work + "/stop.md", PAGE + "more\n")
        self.assertIn("changed after", stop_page.standing(self.work)[0])

    def asked(self, record, at="2026-12-17T10:42:03Z", started=1700000000):
        self.put(self.work + "/run.json", json.dumps({"command": "learn-work", "started": started}))
        base = {"work": "write capability C14", "project": "Garura", "want": ["domain-knowledge"], "questions": [], "search": "quick", "judged": False,
                "at": at, "sections": []}
        self.put(".garura/project/issues/9/context/asked/product-manager.json", json.dumps({"issue": 9, "role": "product-manager", "asked": [{**base, **record}]}))

    def assumptions(self):
        return dict(stop_page.sections(stop_page.read(self.work + "/stop.md"), "##"))["Assumptions that matter most"]

    def test_a_degraded_ask_adds_a_line(self):
        self.asked({"degraded": {"from": "full", "reason": "the run reached its budget cap."}})
        code, out = self.run_page()
        self.assertEqual((code, out["context_notes"]), (0, 1), out)
        self.assertEqual(self.assumptions(), "- A patient gets in with a code by text (A2).\n"
                         "- The product manager's ask for \"write capability C14\" was answered by the plain word search, not the finder: "
                         "the finder reached its spending cap. Check the guidance it rests on.")
        self.assertEqual(stop_page.standing(self.work)[0], None)

    def test_an_unanswered_ask_adds_a_line(self):
        self.asked({"unanswered_because": "the finder reached its spending cap, and the plain search could not read Phoenix context."})
        code, out = self.run_page(PAGE.replace("- A patient gets in with a code by text (A2).", "None."))
        self.assertEqual((code, out["context_notes"]), (0, 1), out)
        self.assertEqual(self.assumptions(), "- The product manager could not get the guidance for \"write capability C14\": the finder reached its spending cap, "
                         "and the plain search could not read Phoenix context. The work went on without it.")

    def test_an_ask_before_the_run_or_one_the_finder_answered_adds_no_line(self):
        self.asked({"degraded": {"from": "full", "reason": "the run reached its budget cap."}}, started=1900000000)
        self.assertEqual(self.run_page()[1]["context_notes"], 0)
        self.asked({"judged": True, "search": "full"})
        code, out = self.run_page()
        self.assertEqual((out["context_notes"], stop_page.standing(self.work)), (0, (None, PAGE)))

    def test_defect_a_page_of_2000_words_is_kept(self):
        long = PAGE.replace("First time.", "word " * 2000)
        code, out = self.run_page(long)
        self.assertEqual((code, out["ok"]), (0, True), out)
        self.assertEqual(stop_page.standing(self.work), (None, long.strip() + "\n"))

    def test_a_refused_long_page_takes_the_older_page_away(self):
        self.run_page()
        self.refused(PAGE.replace("First time.", "word " * 2000).replace("## Full files", "## Other"), "no part '## Full files'")
        self.assertIn("not written", stop_page.standing(self.work)[0])

    def test_each_part_must_be_there_filled_and_in_order(self):
        for part in stop_page.PARTS:
            self.refused(PAGE.replace("## " + part, "## Other"), "no part '## %s'" % part)
        self.refused(PAGE.replace("First time.", ""), "is blank")
        swapped = PAGE.replace("## What you approve", "## X").replace(
            "## What changed since last time", "## What you approve").replace("## X", "## What changed since last time")
        self.refused(swapped, "in this order")

    def test_the_first_part_speaks_in_the_persons_words(self):
        self.refused(PAGE.replace("Your yes", "README.md holds it. Your yes"), "names the file README.md")

    def test_each_question_has_its_parts(self):
        for part in ("Answer (proposed)", "Rests on", "Why it matters", "Example"):
            line = next(ln for ln in PAGE.splitlines() if ln.startswith("- " + part))
            self.refused(PAGE.replace(line + "\n", ""), "has no '%s' line" % part.split(" (")[0])
        self.refused(PAGE.replace("### Q1: Is", "### Is"), "does not start with its id")

    def test_a_technical_choice_has_the_form_for_an_architect(self):
        area = ("### Q1: Front end\n- To decide: **rendering**: on the server.\n- Recommendation: One front end.\n- Because: The pages must be found.\n- Rejected: **SPA**: not found.\n"
                "- Revisit when: a second team comes.\n- Source: recommendation by the tech lead.\n\n## Full files")
        page = PAGE[:PAGE.index("### Q1")] + area + PAGE.split("## Full files")[1]
        self.assertEqual(self.run_page(page)[0], 0)
        for part, _ in stop_page.AREA_PARTS:
            line = next(ln for ln in page.splitlines() if ln.startswith("- " + part))
            self.refused(page.replace(line + "\n", ""), "has no '%s' line" % part)

    def test_no_proposed_answer_needs_its_reason_and_rests_on_nothing(self):
        bare = PAGE.replace("- Rests on: change.md:6, which speaks of cancelling only.\n", "")
        self.refused(bare.replace("Answer (proposed): No.", "Answer: none."), "does not say why")
        self.assertEqual(self.run_page(bare.replace(
            "Answer (proposed): No.", "Answer: none proposed, because no source says it."))[0], 0)

    def test_no_open_question_is_left_out(self):
        self.put(".garura/product/product/QUESTIONS.md", QUESTIONS)
        self.assertEqual(stop_page.open_questions(".garura/product/product/QUESTIONS.md"), {"Q1": True, "Q2": False, "Q3": True})
        self.refused(PAGE, "Q3 is open and is not on the page")
        also = PAGE.replace("## Full files", "Also open, each with its proposed answer in the file: Q2, Q3\n\n## Full files")
        self.refused(also, "Q2 is only named")
        # no other page asks Q2 or Q3, so naming them is not enough, however well their file backs them
        self.put(".garura/product/product/QUESTIONS.md", QUESTIONS.replace("none: no source gives a number", "20 euros\n- Rests on: brief.md:3"))
        self.refused(also, "Q3")
        full = "".join("### %s: One more thing to decide?\n- Answer (proposed): Yes.\n- Rests on: brief.md:3\n- Why it matters: It changes the work.\n"
                       "- Example: A clinic, a shop, a bank.\n\n" % q for q in ("Q2", "Q3"))
        self.assertEqual(self.run_page(PAGE.replace("## Full files", full + "## Full files"))[0], 0)

    def test_the_other_commands_keep_their_questions_with_the_issue(self):
        self.put(".garura/project/issues/9/context/grounding-questions.md",
                 "- id: Q-scale-1\n  question: How many?\n  proposed_answer: null\n  basis: null\n  user_decision: null\n"
                 "- id: Q-scale-2\n  question: Now?\n  user_decision: in_scope\n  user_answer: yes\n")
        self.refused(PAGE, "Q-scale-1 is open", command="design-tech")

    def test_the_page_of_design_ux_links_the_screens_and_says_how_to_open_them(self):
        self.put(".garura/product/ux/SCREENS.md", "# Screens\n")
        self.assertIn("does not link .garura/product/ux/SCREENS.md", stop_page.screens_problem(PAGE))
        self.assertIsNone(stop_page.screens_problem(PAGE + "- [the screens](.garura/product/ux/SCREENS.md)\n"))
        self.put(".garura/product/ux/index.html", "x\n")
        both = PAGE + "- [the other screens](.garura/product/ux/SCREENS.md)\n- [the screens](.garura/product/ux/index.html)"
        self.assertIn("does not say how to open it", stop_page.screens_problem(both))
        self.assertIsNone(stop_page.screens_problem(both + ": double-click it, or type open .garura/product/ux/index.html\n"))
        self.put(".garura/product/ux/QUESTIONS.md", "# Questions\n")
        self.put("draft.md", PAGE)
        out = stop_page.keep("design-ux", ".garura/project/issues/9", "draft.md")
        self.assertIn("does not link .garura/product/ux/index.html", " ".join(out["errors"]))
        self.assertNotIn(".garura/product/ux", " ".join(stop_page.keep("design-tech", ".garura/project/issues/9", "draft.md")["errors"]))

    def test_a_question_whose_lines_run_on_is_shown_with_all_of_them(self):
        self.put("QUESTIONS.md", "## Q1 — Late moves\n- Question: Is a late move counted?\n- Proposed answer: No.\n  A second move on the same day is counted.\n"
                 "- Rests on: change.md:6\n  and the call with the clinic.\n- Why it matters: a patient could move a visit late\n"
                 "- Example: a clinic counts both;\n  a salon allows one late move.\n")
        shown = stop_page.questions_in_full("QUESTIONS.md")["Q1"]
        for part in ("No. A second move on the same day is counted.", "change.md:6 and the call with the clinic.",
                     "a clinic counts both; a salon allows one late move."):
            self.assertIn(part, shown)

    def test_a_question_another_page_of_this_run_asks_may_be_named_only(self):
        self.put(".garura/product/product/QUESTIONS.md", QUESTIONS.split("## Q3")[0])
        self.put(self.work + "/run.json", json.dumps({"command": "learn-work", "started": 1700000000}))
        second = "### Q2: How large is the fee?\n- Answer: none proposed, because no source gives a number.\n- Why it matters: It is charged.\n- Example: A clinic, a shop.\n\n"
        self.put("first.md", PAGE.replace("## Full files", second + "## Full files"))
        kept = stop_page.keep("learn-work", ".garura/project/issues/9", "first.md", questions=[".garura/product/product/QUESTIONS.md"], beside="choices")
        self.assertTrue(kept["ok"], kept)
        named = PAGE.replace("## Full files", "Also open: Q2\n\n## Full files")
        code, out = self.run_page(named)
        self.assertEqual((code, out["ok"]), (0, True), out)
        os.utime(self.work + "/choices/stop.md", (1600000000, 1600000000))  # a page of an earlier run
        self.refused(named, "Q2 is only named")

    def test_defect_a_dead_link_under_open_questions_is_refused_and_code_in_backticks_is_not(self):
        asked = "Is a late move counted like a late cancellation?"
        self.refused(PAGE.replace(asked, asked + " See [the line](gone.md)."), "gone.md leads to no file")
        code, out = self.run_page(PAGE.replace(asked, asked + " The code is `x[a](b)`."))
        self.assertEqual((code, out["ok"]), (0, True), out)

    def test_a_link_leads_somewhere(self):
        self.refused(PAGE.replace(".garura/product/product/README.md", ".garura/product/product/GONE.md"), "leads to no file")
        self.refused(PAGE.replace("[the product model](.garura/product/product/README.md)", "the product model"), "holds no link")


ASK = ("`notes/todo.txt` is a shopping note with one new line. I propose to leave it out, because no task names it. "
       "Type: commit it, leave it out, or ignore it.\n")


class AboutFiles(unittest.TestCase):
    """merge-work S17: a file nobody can place gets one short question in plain words, not a page."""

    put, run_page = Page.put, Page.run_page

    def setUp(self):
        Page.setUp(self)
        self.work = ".garura/project/issues/9/context/merge-work"
        self.put(self.work + "/left.json", json.dumps({"unsure": [{"file": "notes/todo.txt"}]}))

    def ask(self, text=ASK):
        return self.run_page(text, "merge-work", "--files")

    def test_one_short_question_is_kept_and_stands(self):
        code, out = self.ask()
        self.assertEqual((code, out["ok"]), (0, True), out)
        self.assertEqual(stop_page.standing(self.work + "/files"), (None, ASK))

    def test_a_heading_a_file_left_out_or_no_word_to_type_is_refused(self):
        self.put(self.work + "/left.json", json.dumps({"unsure": [{"file": "notes/todo.txt"}, {"file": "debug.log"}]}))
        two = ASK + "\n`debug.log` is what a tool wrote. I propose to ignore it, because tools make such files. Type: commit it, leave it out, or ignore it.\n"
        self.assertEqual(self.ask(two)[0], 0)
        for text, words in ((ASK, "debug.log"), ("# Approve\n\n" + two, "heading"), (two.replace("ignore it.\n", "\n"), "ignore it")):
            code, out = self.ask(text)
            self.assertEqual(code, 1, words)
            self.assertIn(words, " ".join(out["errors"]))

    def test_defect_a_question_about_a_file_with_a_long_reason_is_asked_as_it_is(self):
        long = ASK.replace("because no task names it", "because " + "no task names it and " * 20 + "it is a note")
        self.assertGreater(len(long.split()), 100)
        code, out = self.ask(long)
        self.assertEqual((code, out["ok"]), (0, True), out)
        self.assertEqual(stop_page.standing(self.work + "/files"), (None, long))


COMPONENTS = os.path.join(HERE, "..", "..")
COMMANDS_WITH_INTENT = ("build-work", "design-tech", "design-ux", "fix-work", "learn-work", "merge-work", "review-work", "shape-work",
                        "specify-product", "validate-work")


class WhatTheTextsAskFor(unittest.TestCase):
    """#1247: what a person approves is as long as it has to be; the texts ask for clear writing, never for a number of words."""

    def text(self, *path):
        return " ".join(stop_page.read(os.path.join(COMPONENTS, *path)).split())

    def test_defect_the_rule_for_asking_a_person_names_no_number_of_words(self):
        said = self.text("skills", "_shared", "asking-a-person.md")
        self.assertNotRegex(said, r"(?i)\b[\d,]+ words")
        for asked in (r"whole sentences?", r"first reading|first read", r"(decides?\b.{0,30}\bfirst)|(first\b.{0,40}\bdecides?)",
                      r"twice|repeat"):
            self.assertRegex(said, "(?i)" + asked)

    def test_defect_no_commands_intent_names_a_number_of_words_for_a_page(self):
        page = r"(?i)\bpage"
        sized = r"(?i)\b(at most|about|over|under) [\d,]+ words|\b[\d,]+ words a file"
        found = [(command, clause.strip()) for command in COMMANDS_WITH_INTENT
                 for line in stop_page.read(os.path.join(COMPONENTS, "commands", command, "reference", "ice.md")).splitlines()
                 for clause in re.split(r"[;.] ", line)
                 if re.search(sized, clause) and (re.search(page, clause) or re.search(r"(?i)a task block|the source of a flow|words a file", clause))]
        self.assertEqual(found, [])

    def test_defect_the_fresh_reviewer_of_a_document_is_asked_for_what_is_said_twice_and_what_cannot_be_understood(self):
        for command in ("specify-product", "design-ux", "design-tech", "shape-work"):
            with self.subTest(command):
                said = self.text("commands", command, "reference", "review-questions.md")
                self.assertRegex(said, r"(?i)\btwice\b|more than once|repeat")
                self.assertRegex(said, r"(?i)understand|understood|unclear")


# A correction round wrote Q6, Q7 and Q8 below '## Settled' (#1160).
BELOW = """# Open questions

## Q1 — Late moves
- Question: Is a late move counted?
- Proposed answer: No.
- Rests on: change.md:6
- Why it matters: a patient could move a visit late
- Example: a clinic; a salon; a gym

## Settled
- Q5 — The name of the clinic: not shown. Decided 2026-12-16
## Q6 — The decision records
- Question: Does each decision record still wait for a yes?
- Proposed answer: yes.
- Rests on: code: handoff.py:1089
- Why it matters: a record accepted with no yes binds the build
- Example: a shop's payment provider; a clinic's sign-in method
- Q4 — Texts or email: texts. Decided 2026-12-15
### Q7: The fee
- Question: How large is the fee?
- Proposed answer: none: no source gives a number
#### Q8 - Reminders
- Question: When do reminders go out?
- Proposed answer: The day before.
- Rests on: brief.md:10
"""


class QuestionsWherever(unittest.TestCase):
    """Every reader of QUESTIONS.md names the same open questions, above and below '## Settled' (#1160)."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.product = os.path.join(self.root, "product")
        os.makedirs(self.product)
        self.path = os.path.join(self.product, "QUESTIONS.md")
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write(BELOW)

    def test_question_blocks_reads_every_heading_form_above_and_below_settled(self):
        blocks = stop_page.question_blocks(self.path)
        self.assertEqual(list(blocks), ["Q1", "Q6", "Q7", "Q8"])
        self.assertTrue(blocks["Q6"].startswith("## Q6 — The decision records\n"))
        self.assertTrue(blocks["Q7"].startswith("### Q7: The fee\n"))
        self.assertTrue(blocks["Q8"].startswith("#### Q8 - Reminders\n"))
        self.assertTrue(all(b.endswith("\n") and not b.endswith("\n\n") for b in blocks.values()))
        self.assertNotIn("Settled", blocks["Q1"])
        self.assertEqual(stop_page.below_settled(self.path), ["Q6", "Q7", "Q8"])
        self.assertEqual(stop_page.open_questions(self.path), {"Q1": True, "Q6": True, "Q7": False, "Q8": True})
        self.assertEqual(stop_page.question_blocks(os.path.join(self.root, "none.md")), {})
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("# Questions\n\n## **Q2** The fee\n- Question: How large?\n\n## Q-fee: The other fee\n- Question: Which?\n")
        self.assertEqual(list(stop_page.question_blocks(self.path)), ["Q2", "Q-fee"])

    def test_a_settled_line_after_an_open_block_does_not_close_it(self):
        blocks = stop_page.question_blocks(self.path)
        self.assertNotIn("Q4", blocks["Q6"])  # the settled line of Q4 ends Q6's block
        self.assertNotIn("Q4", blocks)
        self.assertIn("Q6", stop_page.open_questions(self.path))  # its "Decided" is Q4's, not Q6's

    def test_every_reader_names_the_same_open_questions(self):
        import types
        sys.path.insert(0, os.path.join(HERE, "..", "specify-product", "scripts"))
        import features
        import from_code
        import handoff
        run = types.SimpleNamespace(root=self.root, manifest=lambda: {"lead": {"questions": "product/QUESTIONS.md"}})
        ids = ["Q1", "Q6", "Q7", "Q8"]
        self.assertEqual(list(stop_page.open_questions(self.path)), ids)
        self.assertEqual([q for q, _ in handoff.written_questions(run)], ids)
        self.assertEqual(list(features.question_blocks(self.product)), ids)
        self.assertIn("### Q6: Does each decision record still wait for a yes?", dict(handoff.written_questions(run))["Q6"])
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write("\n## Q9 — Again\n- Question: Again?\n- Proposed answer: yes\n- Rests on: person: Q8\n")
        self.assertEqual(from_code.repeated(self.product, ids + ["Q9"], ["Q8"]), {"Q9": ["Q8"]})


if __name__ == "__main__":
    unittest.main()
