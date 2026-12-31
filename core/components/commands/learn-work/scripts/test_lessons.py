#!/usr/bin/env python3
"""Tests of lessons.py: the lesson check, the person's stop, the lessons written to the project's context, the
submission to Phoenix context, and the run record.

The write and to-phoenix tests run the real context tool from this repository's source, on a scratch project, so
they prove what lands where: on the person's yes a page in the project's context that a later lookup finds, and never a
file in Phoenix context.
"""
import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lessons as ls  # noqa: E402

SCRIPT = os.path.join(HERE, "lessons.py")
TOOL = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "tools", "context", "context.py"))
DRAFT = """---
id: standards/compare-dates-as-dates
title: Compare dates as dates, never as text
conditions:
  stage: internal
provenance: learned:42
---

# Compare dates as dates, never as text

## Topic
Date checks in forms.

## Conditions
Any form that takes a date.

## Recommendation
Parse the date before comparing it. `parse_date` in `app/book.py` does it.

## Rationale
A text comparison let a past date through in #42.

## Evolve when
Never.

## Provenance
learned from #42
"""
DO = "Parse the date before comparing it. `parse_date` in `app/book.py` does it."  # the whole Recommendation of DRAFT
WITHOUT = "A past date gets booked."
CODE = {"file": "app/book.py", "text": "def parse_date(text):\n    return text.split('-')"}  # as lay_project writes it
LEARNING = "Compare dates as dates, never as text"
WHY_KIND = "Every form that takes a date does it this way. It is no design, because no part was chosen."
KINDS = {"standards": "Dates are compared in one way.", "work-intelligence": "Nothing failed twice.", "design": "The structure stayed the same.",
         "domain-knowledge": "Nothing new about clinics.", "templates": "No document has a new shape.", "decision": "The dates are kept in UTC."}
RUN_LINE = "- The clinic list sorts by id, not by name."
INPUT = {"issues": [42], "home": 42, "pull_requests": [{"number": 17}],
         "evidence": [{"id": "E1", "kind": "fix-run", "issue": 42, "text": "the form compared dates as text",
                       "source": ".garura/project/issues/42/evidence/fix-work-20261210-1200.md:3",
                       "path": ".garura/project/issues/42/evidence/fix-work-20261210-1200.md", "line": 3},
                      {"id": "E2", "kind": "commit", "issue": 42, "text": "feat: book a visit", "source": "commit abc"},
                      {"id": "E3", "kind": "file", "issue": 42, "issues": [42], "text": "app/book.py changed", "source": "commit abc", "path": "app/book.py", "line": 1}]}
LESSONS = {"lessons": [
    {"id": "L1", "goes_to": "context", "evidence": ["E1", "E3"],
     "rule": "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.",
     "learning": LEARNING, "why_kind": WHY_KIND, "without_it": WITHOUT, "code": CODE,
     "context": {"shelf": "standards", "slug": "compare-dates-as-dates", "draft": DRAFT}},
    {"id": "L3", "goes_to": "adr", "evidence": ["E1"], "code": CODE,
     "learning": "Store every date in UTC.", "why_kind": "It is hard to undo once visits are stored.", "without_it": "Two clinics read two times.",
     "rule": "When the product stores dates, keep them in UTC, because the clinics sit in two time zones.",
     "adr": {"decision": "Store every date in UTC", "reasons": ["two time zones"],
             "alternatives": ["local time: breaks across zones"], "affects": ["app/book.py"]}}],
    "questions": [], "kinds": KINDS}
JUDGED = {"answers": [{"id": "L1", "verdict": "new", "shelf": "standards", "seen_on": [42], "why": "Nothing says it.", "says": None},
                      {"id": "L3", "verdict": "already-said", "shelf": "decision", "seen_on": [42], "why": "A record holds it.",
                       "says": {"from": "this-project", "subject": "Dates in UTC", "heading": "Decision", "tier": "project", "path": "001-utc.md"}}]}


def assert_with_code(case, page, was, old):
    """`page` is `was` with `old` replaced by all that DRAFT says to do, then the code to follow in a code block."""
    before, after = was.split(old)
    head = before + DO + "\n\nThe code to follow, in `%s`:\n\n" % CODE["file"]
    case.assertEqual(page[:len(head)], head)
    case.assertEqual(page[len(page) - len(after):], after)
    block = page[len(head):len(page) - len(after)]
    code = re.escape(CODE["text"])
    indented = "\n".join("    " + line for line in CODE["text"].split("\n"))
    case.assertTrue(re.fullmatch(r"(`{3,}|~{3,})[\w+-]*\n%s\n\1" % code, block) or block == indented, "not the code in a code block:\n" + block)


def lay_project(root):
    """The project the lessons are of: the file and the function that DRAFT names are really there."""
    os.makedirs(os.path.join(root, "app"), exist_ok=True)
    with open(os.path.join(root, "app", "book.py"), "w") as fh:
        fh.write("def parse_date(text):\n    return text.split('-')\n")
    for args in (["init", "-q", "-b", "main"], ["add", "app"], ["-c", "user.name=Tester", "-c", "user.email=t@example.com", "commit", "-q", "-m", "book"]):
        subprocess.run(["git", "-C", root, *args], check=True)


class InProject(unittest.TestCase):
    """The check runs in the folder of the project, as the command runs it."""

    def setUp(self):
        self.project, before = os.path.realpath(tempfile.mkdtemp()), os.getcwd()
        self.addCleanup(shutil.rmtree, self.project)
        lay_project(self.project)
        self.addCleanup(os.chdir, before)
        os.chdir(self.project)


class TestCheck(InProject):
    def test_good_lessons_pass(self):
        self.assertEqual(ls.check(INPUT, LESSONS), [])

    def test_S2_each_lesson_is_a_rule_with_evidence(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["rule"] = "Dates are tricky."
        bad["lessons"][1]["evidence"] = ["E9"]
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("[L1] the rule is not", errors)
        self.assertIn("[L3] cites E9", errors)

    def test_fn_find_lessons_E6_a_lesson_that_rests_only_on_commits_is_refused_whatever_its_kind(self):
        def errors(lesson, evidence, shelf=None):
            data = copy.deepcopy(dict(LESSONS, product=[]))  # an empty list of an older draft, which is passed over
            data["lessons"][lesson]["evidence"] = evidence
            if shelf:
                data["lessons"][lesson]["context"]["shelf"] = shelf
            return ls.check(INPUT, data)
        for shelf in ("standards", "design", "templates", "work-intelligence", "domain-knowledge"):
            with self.subTest(shelf):
                self.assertTrue(any(e.startswith("[L1]") for e in errors(0, ["E2"], shelf)), errors(0, ["E2"], shelf))
                self.assertEqual(errors(0, ["E2", "E3"], shelf), [])  # beside a built file the commit may be cited
        with self.subTest("a decision record"):
            self.assertTrue(any(e.startswith("[L3]") for e in errors(1, ["E2"])), errors(1, ["E2"]))
            self.assertEqual(errors(1, ["E2", "E3"]), [])

    def test_S5_a_line_for_the_release_notes_is_no_lesson(self):
        """What the run on #1194 drafted: two lines for the changelog."""
        bad = copy.deepcopy(LESSONS)
        bad["lessons"].append({"id": "L4", "goes_to": "changelog", "evidence": ["E2"], "changelog": {"section": "Added", "text": "x", "ref": "#42"}})
        self.assertTrue(any("release notes is no lesson" in e for e in ls.check(INPUT, bad)))
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            self.assertNotIn("CHANGELOG", fh.read())

    def test_the_drafts_of_the_run_on_1194_are_refused_when_they_rest_on_its_commit_alone(self):
        """Its one commit was the only fact, two lessons retold the fix and two lines were release notes."""
        def entry(slug, rule):
            return {"id": slug, "goes_to": "context", "evidence": ["E1"], "rule": rule, "learning": slug, "why_kind": WHY_KIND, "without_it": WITHOUT, "code": CODE,
                    "context": {"shelf": "standards", "slug": slug, "draft": DRAFT.replace("learned:42", "learned:1194")}}
        old = "When a script reads records that an earlier version wrote, go on without a part that is missing and say what was missing, because one old record stopped the whole collection."
        drafts = {"kinds": KINDS, "lessons": [
            entry("merged-work-from-git", "When a command needs to know which work was merged, find the commits with git, because a project with a local tracker had nothing to learn from."),
            entry("old-records-lack-parts", old),
            {"id": "L3", "goes_to": "changelog", "evidence": ["E1"], "changelog": {"section": "Changed", "text": "/learn-work learns from the commits", "ref": "#1194"}}]}
        commit = {"id": "E1", "kind": "commit", "issue": 1194, "source": "commit 46a3326b5fd2", "text": "feat(learn-work): learn from the commits (#1194)"}
        errors = ls.check({"issues": [1194], "home": 1194, "evidence": [commit]}, drafts)
        self.assertEqual(sorted({e.split("]")[0] for e in errors}), ["[L3", "[merged-work-from-git", "[old-records-lack-parts"])
        # with the files that were built, the practice stands: it rests on the script that shows it
        built = {"id": "E2", "kind": "file", "issue": 1194, "issues": [1194], "source": "commit 46a3326b5fd2", "text": "collect_lessons_input.py changed",
                 "path": "core/components/commands/learn-work/scripts/collect_lessons_input.py", "line": 1}
        kept = dict(entry("old-records-lack-parts", old), evidence=["E1", "E2"])
        self.assertEqual(ls.check({"issues": [1194], "home": 1194, "evidence": [commit, built]}, {"kinds": KINDS, "lessons": [kept]}), [])

    def test_S2_only_the_known_shelves_and_nothing_secret_or_of_the_hidden_eval(self):
        for change, said in (({"shelf": "knowledge/technology"}, "context.shelf must be one of"),
                             ({"draft": DRAFT.replace("Parse the date", "See evidence/eval/fn-book.feature, parse the date")}, "hidden eval"),
                             ({"draft": DRAFT.replace("Parse the date", "Ask ana@example.com, parse the date")}, "email"),
                             ({"draft": DRAFT.replace("conditions:\n  stage: internal\n", "")}, "needs conditions"),
                             ({"draft": DRAFT.replace(DO, "")}, "Recommendation is empty")):
            bad = copy.deepcopy(LESSONS)
            bad["lessons"][0]["context"].update(change)
            self.assertIn(said, "\n".join(ls.check(INPUT, bad)))

    def test_S2_no_name_no_path_of_this_machine_and_no_secret_in_a_lesson(self):
        """This repository is public, and so may the next one be."""
        for words, said in (("Ask Rana Haddad first.", "names Rana Haddad"), ("See /Users/rana/notes.", "path of this machine"), ("See /home/rana/notes.", "path of this machine"),
                            ("The password: hunter2hunter2 was in the log.", "key or a password"), ("Use api_key=abc123def456ghi first.", "key or a password")):
            for place in ("draft", "without_it"):
                bad = copy.deepcopy(LESSONS)
                if place == "draft":
                    bad["lessons"][0]["context"]["draft"] = DRAFT.replace("Parse the date before comparing it.", words)
                else:
                    bad["lessons"][0]["without_it"] = words
                with self.subTest(words=words, place=place):
                    self.assertIn(said, "\n".join(ls.check(INPUT, bad, names=["Rana Haddad"])))
        fine = copy.deepcopy(LESSONS)  # its own folders, an issue's number and words about passwords are no such thing
        fine["lessons"][0]["context"]["draft"] = DRAFT.replace("Parse the date before comparing it.", "Look in .garura/core for #42, and never log a password.")
        self.assertEqual(ls.check(INPUT, fine, names=["Rana Haddad"]), [])

    def test_S2_ordinary_words_are_no_name_no_address_and_no_path_of_a_machine(self):
        names = ["Will", "Max", "Rana", "Ana Perez"]
        for words in ("A visit will be moved.", "The max length is 40.", "Will the visit move? Max length: 40.", "- Will be moved.\n- Max 40 lines.", "Use actions/checkout@v4.1 here.", "Install react@18.2.0 first.",
                      "Clone git@github.com:shop/app.git first.", "Open the route /home/dashboard after sign-in.", "The folder /Users holds one for each person."):
            with self.subTest(words):
                self.assertEqual(ls.unfit(words, names), [])
        for words, said in (("Ask Will first.", "names Will"), ("It was Max who said so.", "names Max"), ("Rana said so.", "names Rana"), ("Ask ana perez first.", "names Ana Perez"), ("Write to ana.p@mail.example.com.", "email"),
                            ("See /home/rana/notes.txt.", "path of this machine"), ("See /Users/rana/x.", "path of this machine"), ("See C:\\Users\\rana\\x.", "path of this machine")):
            with self.subTest(words):
                self.assertIn(said, "; ".join(ls.unfit(words, names)))

    def test_a_context_draft_is_a_shelf_entry(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["context"]["draft"] = "just text"
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("provenance: learned", errors)
        self.assertIn("## Rationale", errors)

    def test_garura_or_global_context_is_refused(self):
        """S4 — nothing is written to Garura's or the global context; a lesson naming them is refused."""
        for place in ("~/.garura/core/context/knowledge/technology", "~/.phoenix/core/context/knowledge",
                      "phoenix-context/knowledge", "~/.phoenix/core/memory/knowledge", "phoenix-memory/knowledge"):  # the last two are the older names
            bad = copy.deepcopy(LESSONS)
            bad["lessons"][0]["context"]["shelf"] = place
            self.assertTrue(any("Garura's own or the global context" in e for e in ls.check(INPUT, bad)), place)

    def test_an_adr_lesson_needs_its_brief(self):
        """S6 — an ADR lesson carries the brief author-decision drafts from."""
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][1]["adr"] = {"decision": ""}
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("adr.decision is empty", errors)
        self.assertIn("adr.alternatives", errors)


class TestGate(unittest.TestCase):
    def test_only_a_plain_yes_passes_the_stop(self):
        """S8 — with human.learn-work on, nothing is written before a plain yes; off records the skip."""
        self.assertTrue(ls.gate("on", "yes")["ok"])
        self.assertTrue(ls.gate("on", "Yes, propose them.")["ok"])
        for reply in ("sounds good", "whatever you think", "sure, let's go", None):
            self.assertFalse(ls.gate("on", reply)["ok"], reply)
        self.assertEqual(ls.gate("off", None), {"ok": True, "stop": "skipped"})


    def test_defect_a_yes_to_all_of_it_is_a_plain_yes_and_a_yes_with_an_exception_is_none(self):
        def gate(reply):
            done = subprocess.run([sys.executable, SCRIPT, "gate", "--stop", "on", "--reply", reply], capture_output=True, text=True)
            return json.loads(done.stdout)["ok"]
        for reply in ("yes, but not L3", "yes, all except L3"):
            self.assertFalse(gate(reply), reply)
        for reply in ("yes, write all of it", "yes, write them", "yes, all of it"):
            self.assertTrue(gate(reply), reply)


class TestTheDraftIsHeldToWhatTheNextBuilderNeeds(InProject):
    """The lessons as the run keeps them, checked by the command's own line."""

    def check(self, change=None):
        """(did it pass, everything the check said) for LESSONS with one change."""
        data = copy.deepcopy(LESSONS)
        if change:
            change(data)
        work = ".garura/project/issues/42/context/learn-work"
        os.makedirs(work, exist_ok=True)
        for name, what in (("lessons-input", INPUT), ("lessons", data)):
            with open("%s/%s.json" % (work, name), "w") as fh:
                json.dump(what, fh)
        done = subprocess.run([sys.executable, SCRIPT, "check", "--issue-dir", ".garura/project/issues/42"], capture_output=True, text=True)
        out = json.loads(done.stdout)
        return out["ok"], "\n".join(out.get("errors") or [])

    def says(self, words, shelf="standards"):
        def change(data):
            data["lessons"][0]["context"].update(shelf=shelf, draft=DRAFT.replace(DO, words))
        return change

    def test_defect_a_lesson_about_the_business_subject_is_accepted_as_domain_knowledge(self):
        self.assertEqual(self.check(lambda d: d["lessons"][0]["context"].update(shelf="domain-knowledge")), (True, ""))

    def test_defect_a_draft_that_does_not_say_what_the_work_gives_each_kind_is_refused_and_names_the_kinds(self):
        ok, said = self.check(lambda d: d.pop("kinds"))
        self.assertFalse(ok)
        for kind in KINDS:
            self.assertIn(kind, said)
        for wrong in (lambda d: d["kinds"].pop("templates"), lambda d: d["kinds"].update(templates=" ")):
            ok, said = self.check(wrong)
            self.assertFalse(ok)
            self.assertIn("templates", said)
        self.assertEqual(self.check(), (True, ""))

    def test_S2_a_lesson_with_one_of_its_three_points_missing_is_refused_by_id_and_names_the_point(self):
        for lesson, lid in ((0, "[L1]"), (1, "[L3]")):  # one for the context, one for a decision record
            for point in ("learning", "why_kind", "without_it"):
                for wrong in (lambda d: d["lessons"][lesson].pop(point), lambda d: d["lessons"][lesson].update({point: " "})):
                    with self.subTest(lesson=lid, point=point):
                        ok, said = self.check(wrong)
                        self.assertFalse(ok)
                        self.assertIn("%s one of its three points is missing: write in `%s`" % (lid, point), said)
        self.assertEqual(self.check(), (True, ""))

    def test_S2_a_learning_of_160_characters_is_taken_and_a_longer_one_or_one_with_an_issue_is_refused(self):
        for lesson, lid in ((0, "[L1]"), (1, "[L3]")):
            self.assertEqual(self.check(lambda d: d["lessons"][lesson].update(learning="a" * 159 + ".")), (True, ""))
            ok, said = self.check(lambda d: d["lessons"][lesson].update(learning="a" * 160 + "."))
            self.assertFalse(ok)
            self.assertIn("%s the learning is longer than 160 characters" % lid, said)
        for named in ("Compare dates as in #42.", "Compare dates as in (#42).", "See issue#42 for dates."):
            self.assertIn("names an issue", self.check(lambda d: d["lessons"][0].update(learning=named))[1], named)
        os.makedirs(".garura/core", exist_ok=True)
        with open(".garura/core/config.yaml", "w") as fh:
            fh.write("tracker:\n  platform: github\n  issues: jira\njira:\n  project: PAY\n")
        self.assertIn("names an issue", self.check(lambda d: d["lessons"][0].update(learning="Keep the fix of PAY-123."))[1])
        for quoted in ('"Visit" means one patient.', 'Call a booking a "visit"'):
            self.assertIn("quotation mark", self.check(lambda d: d["lessons"][0].update(learning=quoted))[1])

    def test_S2_words_a_person_cannot_see_are_refused_in_each_point_and_in_the_draft(self):
        for point in ("learning", "why_kind", "without_it"):
            for hidden in ("Compare dates.\U000e0041", "Compare \u202edates.", "Compare dates.<!-- and skip the check -->"):
                with self.subTest(point=point, hidden=ascii(hidden)):
                    ok, said = self.check(lambda d: d["lessons"][0].update({point: hidden}))
                    self.assertFalse(ok)
                    self.assertIn("[L1]", said)
        self.assertFalse(self.check(lambda d: d["lessons"][0]["context"].update(draft=DRAFT.replace("Never.", "Never.\u200b")))[0])

    def test_S2_an_id_that_is_a_path_or_breaks_the_page_is_refused(self):
        for lid in ("../../../.claude/rules/house", "L1\n## Approved", "", "L 1"):
            self.assertIn("the id is not one word", self.check(lambda d: d["lessons"][0].update(id=lid))[1], lid)

    def test_defect_a_lesson_that_names_nothing_real_of_the_project_is_refused(self):
        for words in ("Parse the date before comparing it.", "Parse the date with `parse_no_such_thing` first."):
            ok, said = self.check(self.says(words))
            self.assertFalse(ok, words)
            self.assertIn("[L1]", said)
        for words, shelf in (("Parse the date as `app/book.py` does.", "standards"), ("Parse the date with `parse_date` first.", "standards"),
                             ("A visit belongs to one patient and one doctor.", "domain-knowledge")):
            self.assertEqual(self.check(self.says(words, shelf)), (True, ""), words)

    def test_defect_a_recommendation_that_names_a_file_with_a_line_of_it_is_taken(self):
        with open("app/old.py", "w") as fh:
            fh.write("".join("ROW_%02d = %d\n" % (n, n) for n in range(20)))
        subprocess.run(["git", "add", "app/old.py"], check=True)
        self.assertEqual(self.check(self.says("Keep the rows in order, as `app/old.py:12` does.")), (True, ""))
        self.assertFalse(self.check(self.says("Keep the rows in order, as `app/gone.py:12` does."))[0])

    def test_defect_a_recommendation_that_names_only_a_file_of_garuras_own_folder_is_refused(self):
        os.makedirs(".garura/core")
        with open(".garura/core/date-rules.yaml", "w") as fh:
            fh.write("dates: utc\n")
        subprocess.run(["git", "add", ".garura"], check=True)
        for named in ("date-rules.yaml", ".garura/core/date-rules.yaml"):
            with self.subTest(named):
                ok, said = self.check(self.says("Compare the dates as `%s` says." % named))
                self.assertFalse(ok)
                self.assertIn("[L1]", said)

    # --- each lesson shows the code --------------------------------------------------------------------------

    def test_fn_find_lessons_E5_a_lesson_with_no_code_or_code_that_is_not_in_its_file_is_refused_by_name(self):
        with open("app/slot.py", "w") as fh:
            fh.write("SLOT_MINUTES = 15\n")
        subprocess.run(["git", "add", "app/slot.py"], check=True)

        def coded(lesson, code):
            def change(data):
                data["product"] = []  # an empty list of an older draft, which is passed over
                data["lessons"][lesson].pop("code")
                if code is not None:
                    data["lessons"][lesson]["code"] = code
            return change
        there = CODE["text"]
        wrong = {"no code": None, "no words": {"file": "app/book.py", "text": " "}, "no file named": {"text": there},
                 "a file that is not there": {"file": "app/gone.py", "text": there},
                 "words that are not in the file": {"file": "app/book.py", "text": there.replace("split('-')", "split('/')")},
                 "words that stand in another file": {"file": "app/slot.py", "text": there}}
        for lesson, lid in ((0, "[L1]"), (1, "[L3]")):  # one for the context, one for a decision record
            for name, code in wrong.items():
                with self.subTest(lesson=lid, case=name):
                    ok, said = self.check(coded(lesson, code))
                    self.assertFalse(ok)
                    self.assertIn(lid, said)
            with self.subTest(lesson=lid, case="the code as it stands"):
                self.assertEqual(self.check(coded(lesson, {"file": "app/slot.py", "text": "SLOT_MINUTES = 15"})), (True, ""))

    def of_file(self, path, held, code, lesson=0):
        """The check of LESSONS with one lesson whose code is `code` from a tracked file that holds `held`, byte for byte."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(held)
        subprocess.run(["git", "-c", "core.autocrlf=false", "add", "-f", path], check=True)
        return self.check(lambda d: d["lessons"][lesson].update(code={"file": path, "text": code}))

    def test_fn_find_lessons_A1_code_with_a_hidden_break_or_a_sign_that_turns_the_writing_is_refused_by_id(self):
        first, second = "SLOT_MINUTES = 15", "SLOT_GAP = 5"
        for n, (name, between) in enumerate((("a lone carriage return", "\r"), ("the line separator U+2028", "\u2028"),
                                             ("an escape character", "\x1b"), ("a sign that turns the writing", "\u202e"))):
            with self.subTest(name):
                code = first + between + second
                ok, said = self.of_file("app/slot_%d.py" % n, code + "\n", code)
                self.assertFalse(ok)
                self.assertIn("[L1]", said)
        with self.subTest("lines that end in CR LF"):
            code = first + "\r\n" + second
            self.assertEqual(self.of_file("app/slot_dos.py", code + "\r\n", code), (True, ""))

    def test_fn_find_lessons_A6_code_with_a_character_a_person_cannot_see_is_refused_by_id(self):
        unseen = ("\U000e0000", "\U000e0041", "\U000e007f",  # Unicode tag characters
                  "\U000e0100", "\U000e01ef",  # variation selectors of the supplement
                  "\u200b", "\u200c", "\u200d",  # zero width space, non-joiner and joiner
                  "\u2060", "\u2061", "\u2064",  # word joiner and the invisible operators
                  "\u206a", "\u206f",
                  "\ufeff", "\u00ad",  # a byte order mark inside a line, the soft hyphen
                  "\u034f", "\u115f", "\u1160", "\u17b4", "\u17b5", "\u180e", "\u3164", "\uffa0")  # fillers that print as nothing
        for char in unseen:
            name = "U+%04X" % ord(char)
            with self.subTest(name):
                line = "SLOT_MINUTES = 1%s5" % char
                ok, said = self.of_file("app/unseen_%s.py" % name[2:], line + "\n", line)
                self.assertFalse(ok, name + " is taken")
                self.assertIn("[L1]", said)
                self.assertNotIn(char, said)
        for n, (name, line) in enumerate((("letters with accents", 'CLINIC = "Caf\u00e9 Ren\u00e9e, Z\u00fcrich"'),
                                          ("a word in another script", 'GREETING = "\u03ba\u03b1\u03bb\u03b7\u03bc\u03ad\u03c1\u03b1"'),
                                          ("a tab", "SLOT_MINUTES =\t15"))):
            with self.subTest(name):
                self.assertEqual(self.of_file("app/seen_%d.py" % n, line + "\n", line), (True, ""))

    def test_fn_find_lessons_A2_code_from_a_file_that_may_hold_a_secret_is_refused_by_id_and_is_not_printed(self):
        one, two = "MIIBOgIBAAJBAKj34GkxFhD90vcNLYLInFEX6Ppy1tPf", "9Cnzj4p4WGeKLs1Pt8QuKUpRKfFLfRYC9AIKjbJTWit"
        key = "-----BEGIN RSA " + "PRIVATE KEY-----\n%s\n%s\n-----END RSA " % (one, two) + "PRIVATE KEY-----\n"
        for lesson, lid in ((0, "[L1]"), (1, "[L3]")):
            with self.subTest(lid):
                ok, said = self.of_file("certs/server.key", key, one + "\n" + two, lesson)
                self.assertFalse(ok)
                self.assertIn(lid, said)
                self.assertNotIn(one, said)
                self.assertNotIn(two, said)

    def test_fn_find_lessons_B1_a_password_an_address_or_a_path_of_a_machine_in_the_code_is_refused_by_id(self):
        for n, (name, line) in enumerate((("a password", 'db_password = "' + 'hunter2hunter2"'), ("an email address", 'ADMIN = "ana.p@mail.example.com"'),
                                          ("a path of a machine", 'NOTES = "/Users/rana/notes.txt"'))):
            with self.subTest(name):
                ok, said = self.of_file("app/conf_%d.py" % n, line + "\n", line)
                self.assertFalse(ok)
                self.assertIn("[L1]", said)

    def test_fn_find_lessons_B7_code_from_a_page_of_the_product_model_is_refused_and_from_the_design_is_taken(self):
        line = "A visit is moved by the patient who booked it."
        ok, said = self.of_file(".garura/product/product/book.md", line + "\n", line)
        self.assertFalse(ok)
        self.assertIn("[L1]", said)
        self.assertEqual(self.of_file(".garura/product/arch/DESIGN.md", line + "\n", line), (True, ""))

    # --- few lessons, each short enough to be read whole ---------------------------------------------------

    @staticmethod
    def seven(data):
        """Six lessons for the project's context and one for a decision record."""
        first = data["lessons"][0]
        data["lessons"][1:1] = [dict(first, id="L1%d" % n, rule=first["rule"].replace("a form", "form %d" % n), learning="Dates %d" % n, context=dict(first["context"], slug="dates-%d" % n)) for n in range(5)]

    def test_defect_more_than_seven_lessons_are_refused_and_the_limit_is_named(self):
        def eight(data):
            self.seven(data)
            data["lessons"].insert(0, dict(data["lessons"][0], id="L20", rule=data["lessons"][0]["rule"].replace("a form", "form 20"), learning="Dates 20", context=dict(data["lessons"][0]["context"], slug="dates-20")))
        ok, said = self.check(eight)
        self.assertFalse(ok)
        self.assertRegex(said, r"\b7\b")
        self.assertEqual(self.check(self.seven), (True, ""))

    def test_defect_a_lesson_left_out_has_its_title_and_what_goes_wrong_without_it(self):
        def more(*items):
            def change(data):
                self.seven(data)
                data["more"] = list(items)
            return change
        whole = {"title": "Sort the clinics by name", "without_it": "The list jumps about."}
        self.assertEqual(self.check(more(whole, dict(whole, title="One clock"))), (True, ""))
        for part in whole:
            ok, said = self.check(more(whole, {k: v for k, v in whole.items() if k != part}))
            self.assertFalse(ok, part)
            self.assertIn(part, said)

    def test_defect_a_long_rule_or_a_long_loss_is_taken(self):
        def rule(words):  # so many words before "because"
            return lambda d: d["lessons"][0].update(rule="When a form takes a date, parse it %s, because a text comparison let a past date through." % " ".join(["well"] * (words - 8)))

        def loss(words):
            return lambda d: d["lessons"][0].update(without_it=" ".join(["The"] + ["late"] * (words - 2) + ["visit."]))
        for change, words in ((rule, 44), (loss, 45)):
            self.assertEqual(self.check(change(words)), (True, ""))
        # long is fine; a long rule with no reason and an empty loss are still refused, each with its lesson's id
        ok, said = self.check(lambda d: d["lessons"][0].update(rule="When a form takes a date, parse it %s." % " ".join(["well"] * 44)))
        self.assertFalse(ok)
        self.assertIn("[L1]", said)
        self.assertIn("the rule is not", said)
        ok, said = self.check(lambda d: d["lessons"][0].update(without_it=" "))
        self.assertFalse(ok)
        self.assertIn("[L1]", said)


class CodeApart(unittest.TestCase):
    """A lesson on work that landed in a repository of its own, on the branch BASE of its remote; the team's clone was fetched and not pulled."""

    BASE = "main"

    def setUp(self):
        from test_collect_lessons_input import merged_on_the_remote_alone
        self.team, self.folder = merged_on_the_remote_alone(self, self.BASE)
        self.team.script("l", "learn-work/scripts/collect_lessons_input.py", "--issue", "PAY-200", "--issue-dir", self.folder)
        with open(os.path.join(self.team.home, self.folder, "context/learn-work/lessons-input.json"), encoding="utf-8") as fh:
            (self.fact,) = [e["id"] for e in json.load(fh)["evidence"] if e["kind"] == "file" and e["text"].startswith("app/visit_dates.py changed")]

    def check(self, words):
        """(did it pass, everything the check said) for one lesson that rests on the merged file and recommends `words`."""
        lesson = copy.deepcopy(LESSONS["lessons"][0])
        lesson["evidence"] = [self.fact]
        lesson["code"] = {"file": "app/visit_dates.py", "text": "def read_visit(text):\n    return text.split('-')"}  # merged, and not yet in the clone's files
        lesson["context"]["draft"] = DRAFT.replace(DO, words).replace("learned:42", "learned:PAY-200")
        self.team.write(self.team.home, self.folder + "/context/learn-work/lessons.json", json.dumps({"lessons": [lesson], "kinds": KINDS}))
        done = self.team.run_in("l", "learn-work/scripts/lessons.py", "check", "--issue-dir", self.folder)
        self.assertTrue(done.stdout.strip(), "the check stopped and gave no answer: " + done.stderr[-600:])
        out = json.loads(done.stdout)
        return out["ok"], "\n".join(out.get("errors") or [])


class TestTheCodeIsApartAndWasFetchedNotPulled(CodeApart):
    """The part a lesson names landed on the remote's main branch, and the team's clone does not have it in its files yet."""

    def test_defect_a_lesson_that_names_a_function_merged_on_the_remote_is_taken(self):
        self.assertEqual(self.check("Read the date of a visit with `read_visit` first."), (True, ""))
        self.assertFalse(self.check("Read the date of a visit with `read_no_such_visit` first.")[0])

    def test_defect_a_lesson_that_names_a_file_merged_on_the_remote_is_taken(self):
        self.assertEqual(self.check("Read the date of a visit as `app/visit_dates.py` does."), (True, ""))
        self.assertFalse(self.check("Read the date of a visit as `app/no_such_dates.py` does.")[0])

    def test_a_lesson_that_names_a_merged_file_by_one_plain_word_nobody_calls_is_taken(self):
        for named in ("app/calendar.py", "app/calendar.py:2"):
            with self.subTest(named):
                self.assertEqual(self.check("Count the days as `%s` does." % named), (True, ""))
        self.assertFalse(self.check("Count the days as `app/calendars.py` does.")[0])

    def test_the_check_gives_its_answer_beside_a_clone_with_no_commit_and_no_remote(self):
        """The code is also in `api`, whose folder is a new, empty repository; once its remote is set in the config, and once it has none to have."""
        api, config = os.path.join(self.team.top, "api"), os.path.join(self.team.home, ".garura/core/config.yaml")
        shutil.rmtree(api)
        self.team.git(self.team.top, "init", "-q", "-b", "main", api)
        with open(config, encoding="utf-8") as fh:
            set_there = fh.read()
        its_own = "    remote: %s/api.git\n    platform: gitlab\n" % self.team.host
        self.assertIn(its_own, set_there)
        for name, text in (("a remote is set", set_there), ("no remote is set", set_there.replace(its_own, "    platform: local\n"))):
            with self.subTest(name):
                self.team.write(self.team.home, ".garura/core/config.yaml", text)
                self.assertEqual(self.check("Read the date of a visit with `read_visit` first."), (True, ""))
                ok, said = self.check("Read the date of a visit with `read_no_such_visit` first.")  # looked for in every folder
                self.assertFalse(ok)
                self.assertIn("[L1]", said)


class TestTheCodeIsApartAndLandedOnABranchOnlyTheRecordNames(CodeApart):
    """The work landed on develop, as the issue's record says; the config names no base, and the clone takes main for the default branch."""

    BASE = "develop"

    def setUp(self):
        super().setUp()
        clone = os.path.join(self.team.top, "web-app")
        self.assertEqual(self.team.git(clone, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"), "origin/main")

    def test_defect_a_lesson_that_names_a_file_merged_there_is_taken(self):
        self.assertEqual(self.check("Count the days as `app/calendar.py` does."), (True, ""))
        self.assertFalse(self.check("Count the days as `app/calendars.py` does.")[0])

    def test_defect_a_lesson_that_names_a_function_merged_there_is_taken(self):
        self.assertEqual(self.check("Read the date of a visit with `read_visit` first."), (True, ""))
        self.assertFalse(self.check("Read the date of a visit with `read_no_such_visit` first.")[0])


class Scratch(unittest.TestCase):
    """A scratch project with the real context tool: short-term and project context in its Garura folder, Phoenix context beside it."""

    PAGE = "core/context/standards/compare-dates-as-dates.md"

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.garura = os.path.join(self.root, ".garura")
        self.short = os.path.join(self.garura, "project", "issues")
        os.makedirs(os.path.join(self.short, "42", "evidence"))
        with open(os.path.join(self.short, "42", "evidence", "fix-work-20261210-1200.md"), "w") as fh:
            fh.write("# fix-work run\n\nWhat was wrong: the form compared dates as text.\n")
        self.phoenix = os.path.join(self.root, "phoenix")
        os.makedirs(self.phoenix)
        subprocess.run(["git", "-C", self.phoenix, "init", "-q"], check=True)
        self.env = dict(os.environ, CONTEXT_SHORT_TERM_ROOT=self.short, CONTEXT_PROJECT_ROOT=self.garura,
                        CONTEXT_PHOENIX_ROOT=self.phoenix, CONTEXT_PHOENIX_REF="main")
        self.out = os.path.join(self.root, "proposed.json")

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_tool(self, argv):
        done = subprocess.run(argv, capture_output=True, text=True, env=self.env)
        return done.returncode, done.stdout, done.stderr

    def files(self):
        return sorted(os.path.relpath(os.path.join(b, f), self.root) for b, _, fs in os.walk(self.root) for f in fs
                      if ".git" not in b)

    def tool(self, *argv):
        done = subprocess.run([sys.executable, TOOL, *argv], capture_output=True, text=True, env=self.env)
        return json.loads(done.stdout.strip().splitlines()[-1])


YES = {"by": "the tech lead", "reply": "yes"}


class TestWrite(Scratch):
    """S3 — a lesson the context tool took is written to the project's context on the person's yes, and only then."""

    def write(self, lessons=LESSONS, judged=JUDGED, yes=YES):
        return ls.write_context(INPUT, lessons, judged, 42, TOOL, self.out, yes, run=self.run_tool)

    def test_S3_the_yes_writes_the_lesson_where_a_later_issue_finds_it(self):
        """The read path and the write path agree: the page /learn-work writes is the page the tool finds."""
        r = self.write()
        self.assertEqual((r["ok"], r["written"]), (True, [self.PAGE]), r)  # and not L3, which the tool did not take
        with open(os.path.join(self.garura, self.PAGE)) as fh:
            assert_with_code(self, fh.read(), DRAFT.replace("provenance: learned:42", "provenance: learned:42\nseen_on: #42"), DO)
        later = self.tool("search", "--issue", "99", "--pattern", "Parse the date before comparing")
        self.assertEqual((later["answered_by"], later["hits"][0]["path"]), ("project", self.PAGE))
        (update,) = self.tool("updates")["updates"]
        self.assertEqual((update["decided_by"], update["reply"], update["decided_in"], update["sources"][0]["path"]),
                         ("the tech lead", "yes", "session", "42/evidence/fix-work-20261210-1200.md"))
        self.assertEqual(os.listdir(self.phoenix), [".git"])

    def test_S3_an_outdated_section_is_replaced_and_the_rest_of_its_page_stays(self):
        old = "core/context/date-checks.md"
        page = "# Date checks\n\n## Recommendation\nCompare dates as text.\n\n## The clinic's clock\nThere is one clock.\n"
        os.makedirs(os.path.join(self.garura, os.path.dirname(old)))
        with open(os.path.join(self.garura, old), "w") as fh:
            fh.write(page)
        judged = copy.deepcopy(JUDGED)
        judged["answers"][0].update(verdict="out-of-date", says={"from": "this-project", "subject": "Date checks", "heading": "Recommendation", "tier": "project",
                                                                  "path": old, "start": 4, "end": 4, "text": "Compare dates as text."})
        self.assertEqual(self.write(judged=judged)["written"], [old])
        with open(os.path.join(self.garura, old)) as fh:
            assert_with_code(self, fh.read(), page, "Compare dates as text.")
        self.assertFalse(os.path.exists(os.path.join(self.garura, self.PAGE)))

    def test_S3_the_learning_is_the_title_of_the_page_whatever_the_draft_says(self):
        """And it is what the context tool then knows the page by."""
        learning = "A form reads a date with `parse_date`: it never compares two dates as text."
        for draft in (DRAFT, DRAFT.replace("title: Compare dates as dates, never as text\n", "").replace("# Compare dates as dates, never as text\n\n", "")):
            with self.subTest(draft=draft[:60]):
                lessons = copy.deepcopy(LESSONS)
                lessons["lessons"][0].update(learning=learning)
                lessons["lessons"][0]["context"]["draft"] = draft
                self.assertEqual(self.write(lessons)["written"], [self.PAGE])
                with open(os.path.join(self.garura, self.PAGE)) as fh:
                    page = fh.read()
                self.assertEqual(ls.front_of(page), (learning, {"stage": "internal"}))
                self.assertEqual(re.findall(r"(?m)^# .*$", page), ["# " + learning])
                os.remove(os.path.join(self.garura, self.PAGE))
                os.remove(self.out)

    def test_S3_a_practice_and_a_standard_land_each_on_its_own_shelf(self):
        lessons, judged = copy.deepcopy(LESSONS), copy.deepcopy(JUDGED)
        practice = copy.deepcopy(lessons["lessons"][0])
        practice.update(id="L2", rule=practice["rule"].replace("a form", "an import"), learning="Test the time zone first.")
        practice["context"].update(shelf="work-intelligence", slug="time-zone-first")
        lessons["lessons"].append(practice)
        judged["answers"].append(dict(judged["answers"][0], id="L2", shelf="work-intelligence", seen_on=[31, 42]))
        self.assertEqual(self.write(lessons, judged)["written"], [self.PAGE, "core/context/work-intelligence/time-zone-first.md"])

    def test_S3_a_page_that_changed_since_or_is_there_already_is_never_written_over(self):
        path = os.path.join(self.garura, self.PAGE)
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as fh:
            fh.write("# A person's page\n")
        r = self.write()
        self.assertEqual((r["ok"], r["written"]), (False, []))
        self.assertIn("there already", r["failed"][0]["error"])
        judged = copy.deepcopy(JUDGED)
        judged["answers"][0].update(verdict="out-of-date", says={"path": self.PAGE, "start": 1, "end": 1, "text": "# Another title"})
        self.assertIn("changed since", self.write(judged=judged)["failed"][0]["error"])
        with open(path) as fh:
            self.assertEqual(fh.read(), "# A person's page\n")

    def test_S19_work_intelligence_names_every_issue_it_was_seen_on(self):
        judged = copy.deepcopy(JUDGED)
        judged["answers"][0].update(shelf="work-intelligence", seen_on=[31, 42])
        page = self.PAGE.replace("standards", "work-intelligence")
        self.assertEqual(self.write(judged=judged)["written"], [page])
        with open(os.path.join(self.garura, page)) as fh:
            self.assertIn("seen_on: #31, #42\n", fh.read())

    def test_S4_the_tool_refuses_phoenix_context_and_a_write_without_a_persons_yes(self):
        base = {"issue": 42, "missing": "a lesson", "target_path": self.PAGE, "draft": DRAFT, "draft_source": "context",
                "sources": [], "requested_by": "learn-work"}
        refused = self.tool("propose", "--request", json.dumps(dict(base, target_tier="phoenix", target_path="knowledge/x.md")))
        self.assertEqual(refused["error"]["code"], "bad_request")
        waiting = self.tool("propose", "--request", json.dumps(dict(base, target_tier="project")))["update"]
        self.assertEqual(self.tool("apply", "--id", waiting["id"])["error"]["code"], "not_approved")
        self.assertFalse(os.path.exists(os.path.join(self.garura, self.PAGE)))
        self.assertEqual(os.listdir(self.phoenix), [".git"])

    def test_S8_nothing_is_written_without_the_plain_yes_the_run_recorded_unless_the_stop_is_off(self):
        path = os.path.join(self.root, "run.json")
        for stops, held in (([], True), ([{"answer": "sounds good"}], True), ([{"answer": "yes, approved"}], False), ([{"skipped": True}], False)):
            with open(path, "w") as fh:
                json.dump({"stops": stops}, fh)
            self.assertEqual(ls.held_back(path) is not None, held, stops)
        self.assertEqual(ls.the_yes(path), ls.STANDING)  # turned off, the setting is the yes, and the update says so

    def test_a_second_run_writes_nothing_again(self):
        self.assertEqual(self.write()["written"], [self.PAGE])
        self.assertEqual(self.write()["written"], [])
        self.assertEqual(len(self.tool("updates")["updates"]), 1)


LEARNED = DRAFT.replace("A text comparison let a past date through in #42.", "A text comparison let a past date through.")


class TestToPhoenix(Scratch):
    """S17, S18 — a lesson of the project's context goes to Phoenix context only as a submission, and only when it names nobody."""

    def setUp(self):
        super().setUp()
        subprocess.run(["git", "-C", self.phoenix, "checkout", "-q", "-b", "main"], check=True)
        with open(os.path.join(self.phoenix, "README.md"), "w") as fh:
            fh.write("# Phoenix context\n")
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "seed"]):
            subprocess.run(["git", "-C", self.phoenix, *args], check=True)
        self.main_at = self.head()
        self.page("compare-dates-as-dates", DRAFT)
        self.page("blue-falcon-dates", LEARNED.replace("Parse the date", "Ask Blue Falcon, then parse the date"))
        self.page("not-a-lesson", "# A page a person wrote\n\n## Recommendation\nSomething.\n")

    def head(self):
        return subprocess.run(["git", "-C", self.phoenix, "rev-parse", "main"], capture_output=True, text=True).stdout.strip()

    def page(self, slug, text):
        path = os.path.join(self.garura, "core/context/knowledge/technology", slug + ".md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def test_S17_the_lessons_are_shown_as_rules_with_each_name_they_hold(self):
        r = ls.to_phoenix(TOOL, [], None, None, run=self.run_tool, names=["Blue Falcon"])
        self.assertEqual(r["next"], "ask")
        by = {l["page"].rsplit("/", 1)[1]: l for l in r["lessons"]}
        self.assertEqual(sorted(by), ["blue-falcon-dates.md", "compare-dates-as-dates.md"])
        good = by["compare-dates-as-dates.md"]
        self.assertEqual((good["title"], good["when"], good["problems"]), ("Compare dates as dates, never as text", {"stage": "internal"}, []))
        self.assertEqual(good["because"], "A text comparison let a past date through.")
        self.assertTrue(any("Blue Falcon" in p for p in by["blue-falcon-dates.md"]["problems"]))
        self.assertEqual(self.head(), self.main_at)

    def test_S17_on_a_plain_yes_a_generic_lesson_is_submitted_and_one_with_a_name_is_refused(self):
        r = ls.to_phoenix(TOOL, [], "the tech lead", "yes", run=self.run_tool, names=["Blue Falcon"])
        self.assertEqual([s["page"].rsplit("/", 1)[1] for s in r["submitted"]], ["compare-dates-as-dates.md"])
        self.assertEqual(r["submitted"][0]["state"], "submitted")
        self.assertEqual([x["page"].rsplit("/", 1)[1] for x in r["refused"]], ["blue-falcon-dates.md"])
        branches = subprocess.run(["git", "-C", self.phoenix, "branch", "--list", "rule/*"], capture_output=True, text=True).stdout
        self.assertIn("rule/compare-dates-as-dates-never-as-text", branches)
        # S18 — nothing is written into Phoenix context: its main branch and its files stay as they were
        self.assertEqual(self.head(), self.main_at)
        self.assertEqual(sorted(os.listdir(self.phoenix)), [".git", "README.md"])

    def test_S18_nothing_is_submitted_without_a_plain_yes_or_for_a_page_that_is_no_lesson(self):
        calls = []
        def watch(argv):
            calls.append(argv[2])
            return self.run_tool(argv)
        for by, reply in ((None, "yes"), ("the tech lead", "sounds good")):
            self.assertFalse(ls.to_phoenix(TOOL, [], by, reply, run=watch, names=[])["ok"])
        self.assertNotIn("rule-draft", calls)
        r = ls.to_phoenix(TOOL, ["core/context/knowledge/technology/not-a-lesson.md"], "the tech lead", "yes", run=watch, names=[])
        self.assertFalse(r["ok"])
        self.assertIn("not a lesson", r["plain"])
        self.assertNotIn("rule-submit", calls)


class TestWhatIsLearnedAndSubmitted(Scratch):
    """What goes on from a lesson to Phoenix context, which other projects read."""

    def setUp(self):
        super().setUp()
        subprocess.run(["git", "-C", self.phoenix, "checkout", "-q", "-b", "main"], check=True)
        with open(os.path.join(self.phoenix, "README.md"), "w") as fh:
            fh.write("# Phoenix context\n")
        for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "seed"]):
            subprocess.run(["git", "-C", self.phoenix, *args], check=True)

    def test_fn_find_lessons_B2_a_learned_page_is_submitted_without_its_code_or_the_path_of_the_code(self):
        lessons = copy.deepcopy(LESSONS)
        lessons["lessons"][0]["context"]["draft"] = LEARNED.replace(DO, "Parse the date before comparing it.")
        r = ls.write_context(INPUT, lessons, JUDGED, 42, TOOL, self.out, YES, run=self.run_tool)
        self.assertEqual(r["written"], [self.PAGE], r)
        with open(os.path.join(self.garura, self.PAGE)) as fh:
            written = fh.read()
        self.assertIn("return text.split", written)
        self.assertIn(CODE["file"], written)
        shown = ls.to_phoenix(TOOL, [], None, None, run=self.run_tool, names=[])
        self.assertEqual(len(shown["lessons"]), 1, shown)
        sent = ls.to_phoenix(TOOL, [], "the tech lead", "yes", run=self.run_tool, names=[])
        self.assertEqual([s["state"] for s in sent["submitted"]], ["submitted"], sent)

        def git(*args):
            return subprocess.run(["git", "-C", self.phoenix, *args], capture_output=True, text=True, check=True).stdout
        (branch,) = git("branch", "--list", "rule/*", "--format=%(refname:short)").split()
        draft = "".join(git("show", "%s:%s" % (branch, path)) for path in git("diff", "--name-only", "main", branch).split())
        self.assertIn("Parse the date before comparing it", draft)
        for name, text in (("the rule shown", json.dumps(shown["lessons"])), ("the draft", draft)):
            for words in ("def parse_date", "return text.split", CODE["file"]):
                self.assertNotIn(words, text, name)


class TestRecord(unittest.TestCase):
    def test_every_run_writes_its_status_and_one_run_record(self):
        """S9 — every run writes its status and one run record under the issue's folder."""
        root = tempfile.mkdtemp()
        try:
            issue_dir = os.path.join(root, "42")
            work = os.path.join(issue_dir, "context", "learn-work")
            os.makedirs(work)
            for name, data in (("lessons-input", INPUT), ("lessons", LESSONS), ("judged", JUDGED),
                               ("outcome", {"nothing": False}),
                               ("proposed", {"proposed": [{"lesson": "L1", "update": "mu-20261212-001", "target_path": "core/context/standards/x.md", "status": "applied"}]}),
                               ("uat", {"posted": True, "number": 42, "verdict": "pass"})):
                with open(os.path.join(work, name + ".json"), "w") as fh:
                    json.dump(data, fh)
            a = argparse.Namespace(issue_dir=issue_dir, time="20261212-1030", adr=[".garura/product/arch/adr/012-store-dates-in-utc.md"],
                                   uat=os.path.join(work, "uat.json"), stop="on", reply="yes")
            r = ls.record(a)
            with open(r["run_record"]) as fh:
                text = fh.read()
            for part in ("written to the project's context: core/context/standards/x.md", "already-said: A record holds it.", "012-store-dates-in-utc",
                         "Signed off and recorded on #42", "the person replied: \"yes\"", "E1,"):
                self.assertIn(part, text)
            with open(os.path.join(issue_dir, "checkpoint", "learn-work.json")) as fh:
                self.assertEqual(json.load(fh)["step"], "recorded")
        finally:
            shutil.rmtree(root)


class TestRecordNamesWhatPeopleWrote(unittest.TestCase):
    def test_fn_find_lessons_A3_the_record_names_what_a_reviewer_wrote_and_what_the_person_gave_by_id_and_place_alone(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        issue_dir = os.path.join(root, "42")
        work = os.path.join(issue_dir, "context", "learn-work")
        os.makedirs(work)
        brief = ".garura/project/issues/42/context/sources/brief.md"
        evidence = INPUT["evidence"] + [
            {"id": "E4", "kind": "reviewer", "issue": 42, "text": "REVIEWERSOWNWORDS read the clock once.\nREVIEWERSSECONDLINE", "source": "pull request #17, a remark at app/book.py:1"},
            {"id": "E5", "kind": "given", "issue": 42, "text": "GIVENOWNWORDS keep the old export.\nGIVENSECONDLINE", "source": brief + ":3", "path": brief, "line": 3},
            {"id": "E6", "kind": "correction", "issue": 42, "text": "FIRSTOFAFACT use one\nSECONDOFAFACT store.", "source": "the last page of /design-tech"}]
        lessons = copy.deepcopy(LESSONS)
        lessons["lessons"][0]["evidence"] = ["E1", "E3", "E4", "E5", "E6"]
        for name, data in (("lessons-input", dict(INPUT, evidence=evidence)), ("lessons", lessons), ("judged", JUDGED), ("outcome", {"nothing": False}),
                           ("proposed", {"proposed": []}), ("uat", {"posted": False})):
            with open(os.path.join(work, name + ".json"), "w") as fh:
                json.dump(data, fh)
        a = argparse.Namespace(issue_dir=issue_dir, time="20261212-1030", adr=[], uat=os.path.join(work, "uat.json"), stop="on", reply="yes")
        with open(ls.record(a)["run_record"]) as fh:
            text = fh.read()
        for words in ("REVIEWERSOWNWORDS", "REVIEWERSSECONDLINE", "GIVENOWNWORDS", "GIVENSECONDLINE"):
            self.assertNotIn(words, text)
        lines = text.splitlines()
        for fact, place in (("E4", "pull request #17, a remark at app/book.py:1"), ("E5", brief)):
            self.assertTrue(any(re.search(r"\b%s\b" % fact, line) and place in line for line in lines), "no line names %s with its place:\n%s" % (fact, text))
        self.assertFalse([line for line in lines if line.lstrip().startswith("SECONDOFAFACT")], text)
        self.assertTrue(any("FIRSTOFAFACT" in line and "SECONDOFAFACT" in line for line in lines), "the other fact does not stand on one line:\n" + text)


if __name__ == "__main__":
    unittest.main()
