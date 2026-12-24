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
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lessons as ls  # noqa: E402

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
Parse the date before comparing it.

## Rationale
A text comparison let a past date through in #42.

## Evolve when
Never.

## Provenance
learned from #42
"""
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
     "context": {"shelf": "standards", "slug": "compare-dates-as-dates",
                 "title": "Compare dates as dates", "draft": DRAFT}},
    {"id": "L3", "goes_to": "adr", "evidence": ["E1"],
     "rule": "When the product stores dates, keep them in UTC, because the clinics sit in two time zones.",
     "adr": {"decision": "Store every date in UTC", "reasons": ["two time zones"],
             "alternatives": ["local time: breaks across zones"], "affects": ["app/book.py"]}}],
    "product": [{"id": "P1", "now": "A patient can book a visit without calling.", "before": "They called.", "evidence": ["E3"]}], "questions": []}
JUDGED = {"answers": [{"id": "L1", "verdict": "new", "shelf": "standards", "seen_on": [42], "why": "Nothing says it.", "says": None},
                      {"id": "L3", "verdict": "already-said", "shelf": "decision", "seen_on": [42], "why": "A record holds it.",
                       "says": {"from": "this-project", "subject": "Dates in UTC", "heading": "Decision", "tier": "project", "path": "001-utc.md"}}]}


class TestCheck(unittest.TestCase):
    def test_good_lessons_pass(self):
        self.assertEqual(ls.check(INPUT, LESSONS), [])

    def test_S2_each_lesson_is_a_rule_with_evidence_and_so_is_each_change_of_the_product(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["rule"] = "Dates are tricky."
        bad["lessons"][1]["evidence"] = ["E9"]
        bad["product"][0]["evidence"] = []
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("[L1] the rule is not", errors)
        self.assertIn("[P1] cites no evidence", errors)
        self.assertIn("[L3] cites E9", errors)

    def test_S2_a_lesson_that_rests_on_a_commit_message_alone_is_refused(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["evidence"] = ["E2"]
        for shelf, wrong in (("standards", True), ("design", True), ("templates", True), ("work-intelligence", False)):
            bad["lessons"][0]["context"]["shelf"] = shelf
            self.assertEqual(any("cites no file that was built" in e for e in ls.check(INPUT, bad)), wrong, shelf)

    def test_S5_a_line_for_the_release_notes_is_no_lesson(self):
        """What the run on #1194 drafted: two lines for the changelog."""
        bad = copy.deepcopy(LESSONS)
        bad["lessons"].append({"id": "L4", "goes_to": "changelog", "evidence": ["E2"], "changelog": {"section": "Added", "text": "x", "ref": "#42"}})
        self.assertTrue(any("release notes is no lesson" in e for e in ls.check(INPUT, bad)))
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            self.assertNotIn("CHANGELOG", fh.read())

    def test_the_drafts_of_the_run_on_1194_are_refused_when_they_rest_on_its_commit_alone(self):
        """Its one commit was the only fact, two lessons retold the fix and two lines were release notes."""
        entry = lambda slug, rule: {"id": slug, "goes_to": "context", "evidence": ["E1"], "rule": rule,  # noqa: E731
                                    "context": {"shelf": "standards", "slug": slug, "title": slug, "draft": DRAFT.replace("learned:42", "learned:1194")}}
        old = "When a script reads records that an earlier version wrote, go on without a part that is missing and say what was missing, because one old record stopped the whole collection."
        drafts = {"product": [], "lessons": [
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
        self.assertEqual(ls.check({"issues": [1194], "home": 1194, "evidence": [commit, built]}, {"product": [], "lessons": [kept]}), [])

    def test_S2_only_the_four_shelves_and_nothing_secret_or_of_the_hidden_eval(self):
        for change, said in (({"shelf": "knowledge/technology"}, "must be one of standards, design, work-intelligence, templates"),
                             ({"draft": DRAFT.replace("Parse the date", "See evidence/eval/fn-book.feature, parse the date")}, "hidden eval"),
                             ({"draft": DRAFT.replace("Parse the date", "Ask ana@example.com, parse the date")}, "email"),
                             ({"draft": DRAFT.replace("conditions:\n  stage: internal\n", "")}, "needs conditions"),
                             ({"draft": DRAFT.replace("Parse the date before comparing it.", "")}, "Recommendation is empty")):
            bad = copy.deepcopy(LESSONS)
            bad["lessons"][0]["context"].update(change)
            self.assertIn(said, "\n".join(ls.check(INPUT, bad)))

    def test_S2_no_name_no_path_of_this_machine_and_no_secret_in_a_lesson_or_a_change_of_the_product(self):
        """This repository is public, and so may the next one be."""
        for words, said in (("Ask Rana Haddad first.", "names Rana Haddad"), ("See /Users/rana/notes.", "path of this machine"), ("See /home/rana/notes.", "path of this machine"),
                            ("The password: hunter2hunter2 was in the log.", "key or a password"), ("Use api_key=abc123def456ghi first.", "key or a password")):
            for place in ("draft", "now"):
                bad = copy.deepcopy(LESSONS)
                if place == "draft":
                    bad["lessons"][0]["context"]["draft"] = DRAFT.replace("Parse the date before comparing it.", words)
                else:
                    bad["product"][0]["now"] = words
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

    def test_S10_out_of_date_documents_together_make_at_most_one_lesson(self):
        inp = copy.deepcopy(INPUT)
        inp["evidence"] += [{"id": i, "kind": "drift", "issue": 42, "text": "x", "source": "docs/a.md:1"} for i in ("E8", "E9")]
        data = copy.deepcopy(LESSONS)
        data["lessons"][0]["context"]["shelf"] = "work-intelligence"
        data["lessons"][0]["evidence"] = ["E8", "E9"]
        self.assertEqual(ls.check(inp, data), [])
        data["lessons"][1]["evidence"] = ["E9"]
        self.assertTrue(any(e.startswith("[L1, L3]") and "at most one lesson" in e for e in ls.check(inp, data)))
        data["lessons"][1]["evidence"] = ["E9", "E1"]
        self.assertEqual(ls.check(inp, data), [])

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
            self.assertEqual(fh.read(), DRAFT.replace("provenance: learned:42", "provenance: learned:42\nseen_on: #42"))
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
            self.assertEqual(fh.read(), page.replace("Compare dates as text.", "Parse the date before comparing it."))
        self.assertFalse(os.path.exists(os.path.join(self.garura, self.PAGE)))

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
        self.assertFalse(ls.a_person_said_yes(path))

    def test_a_second_run_writes_nothing_again(self):
        self.assertEqual(self.write()["written"], [self.PAGE])
        self.assertEqual(self.write()["written"], [])
        self.assertEqual(len(self.tool("updates")["updates"]), 1)


class TestManager(unittest.TestCase):
    """S20 — the product manager's word is held to what a script can check."""

    INDEX = {"fn-book": {"id": "fn-book", "stage": "confirmed", "kind": "features"}, "fn-old": {"id": "fn-old", "stage": "superseded", "kind": "features"},
             "cap-visits": {"id": "cap-visits", "kind": "capabilities"}}

    def errors(self, **a):
        return "\n".join(ls.manager_errors({"answers": [dict({"id": "P1", "verdict": "page-wrong", "parts": ["fn-book"], "change": "x", "why": "y"}, **a)]}, LESSONS["product"], self.INDEX))

    def test_S20_each_change_has_one_answer_that_names_live_parts_and_a_reason(self):
        self.assertEqual(self.errors(), "")
        self.assertEqual(self.errors(verdict="missing", parts=["cap-visits"], name="Book a visit"), "")
        self.assertEqual(self.errors(verdict="not-product", parts=[], change=None), "")
        for change, said in (({"id": "P2"}, "exactly one answer"), ({"verdict": "fine"}, "verdict must be"), ({"why": ""}, "why is empty"), ({"change": ""}, "change is empty"),
                             ({"parts": ["fn-old"]}, "no live part"), ({"parts": []}, "names no part"), ({"verdict": "missing"}, "needs its name")):
            self.assertIn(said, self.errors(**change))
        self.assertTrue(ls.manager_errors(None, LESSONS["product"], self.INDEX))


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


class TestRecord(unittest.TestCase):
    def test_every_run_writes_its_status_and_one_run_record(self):
        """S9 — every run writes its status and one run record under the issue's folder."""
        root = tempfile.mkdtemp()
        try:
            issue_dir = os.path.join(root, "42")
            work = os.path.join(issue_dir, "context", "learn-work")
            os.makedirs(work)
            for name, data in (("lessons-input", INPUT), ("lessons", LESSONS), ("judged", JUDGED),
                               ("outcome", {"nothing": False, "product": [{"id": "P1", "verdict": "page-wrong", "parts": ["fn-book"], "change": "A patient books online.", "why": "y"}]}),
                               ("model-written", {"ok": True, "changed": ["product/book.md"]}),
                               ("proposed", {"proposed": [{"lesson": "L1", "update": "mu-20261212-001", "target_path": "core/context/standards/x.md", "status": "applied"}]}),
                               ("uat", {"posted": True, "number": 42, "verdict": "pass"})):
                with open(os.path.join(work, name + ".json"), "w") as fh:
                    json.dump(data, fh)
            a = argparse.Namespace(issue_dir=issue_dir, time="20261212-1030", adr=[".garura/product/arch/adr/012-store-dates-in-utc.md"],
                                   uat=os.path.join(work, "uat.json"), stop="on", reply="yes")
            r = ls.record(a)
            with open(r["run_record"]) as fh:
                text = fh.read()
            for part in ("written to the project's context: core/context/standards/x.md", "already-said: A record holds it.", "A patient books online.", "product/book.md", "012-store-dates-in-utc",
                         "Signed off and recorded on #42", "the person replied: \"yes\"", "E1,"):
                self.assertIn(part, text)
            with open(os.path.join(issue_dir, "checkpoint", "learn-work.json")) as fh:
                self.assertEqual(json.load(fh)["step"], "recorded")
        finally:
            shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
