#!/usr/bin/env python3
"""Tests of lessons.py: the lesson check, the person's stop, the context updates and the run record.

The propose tests run the real context tool from this repository's source, on a scratch project, so
they prove what lands where: a waiting update in the issue's short-term context, and nothing in
project context, Garura's own context or the global context.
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
id: technology/compare-dates-as-dates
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
INPUT = {"issues": [42], "pull_requests": [{"number": 17}],
         "evidence": [{"id": "E1", "kind": "fix-run", "issue": 42, "text": "the form compared dates as text",
                       "source": ".garura/project/issues/42/evidence/fix-work-20261210-1200.md:3",
                       "path": ".garura/project/issues/42/evidence/fix-work-20261210-1200.md", "line": 3},
                      {"id": "E2", "kind": "commit", "issue": 42, "text": "feat: book a visit", "source": "commit abc"}]}
LESSONS = {"lessons": [
    {"id": "L1", "issue": 42, "goes_to": "context", "evidence": ["E1"],
     "rule": "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.",
     "context": {"shelf": "knowledge/technology", "slug": "compare-dates-as-dates",
                 "title": "Compare dates as dates", "draft": DRAFT}},
    {"id": "L2", "issue": 42, "goes_to": "changelog", "evidence": ["E2"],
     "changelog": {"section": "Added", "text": "A patient can book a visit", "ref": "#42"}},
    {"id": "L3", "issue": 42, "goes_to": "adr", "evidence": ["E1"],
     "rule": "When the product stores dates, keep them in UTC, because the clinics sit in two time zones.",
     "adr": {"decision": "Store every date in UTC", "reasons": ["two time zones"],
             "alternatives": ["local time: breaks across zones"], "affects": ["app/book.py"]}}],
    "questions": []}


class TestCheck(unittest.TestCase):
    def test_good_lessons_pass(self):
        self.assertEqual(ls.check(INPUT, LESSONS), [])

    def test_each_lesson_is_a_rule_with_evidence(self):
        """S2 — each lesson is "when X, do Y, because Z" and cites evidence the collector found."""
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["rule"] = "Dates are tricky."
        bad["lessons"][1]["evidence"] = []
        bad["lessons"][2]["evidence"] = ["E9"]
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("[L1] the rule is not", errors)
        self.assertIn("[L2] cites no evidence", errors)
        self.assertIn("[L3] cites E9", errors)

    def test_a_context_draft_is_a_shelf_entry(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["context"]["draft"] = "just text"
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("provenance: learned", errors)
        self.assertIn("## Rationale", errors)

    def test_garura_or_global_context_is_refused(self):
        """S4 — nothing is written to Garura's or the global context; a lesson naming them is refused."""
        for place in ("core/components/context/knowledge/technology", "~/.phoenix/core/context/knowledge",
                      "phoenix-context/knowledge", "~/.phoenix/core/memory/knowledge", "phoenix-memory/knowledge"):  # the last two are the older names
            bad = copy.deepcopy(LESSONS)
            bad["lessons"][0]["context"]["shelf"] = place
            self.assertTrue(any("Garura's own or the global context" in e for e in ls.check(INPUT, bad)), place)

    def test_an_adr_lesson_needs_its_brief(self):
        """S6 — an ADR lesson carries the brief author-decision drafts from."""
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][2]["adr"] = {"decision": ""}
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


class TestPropose(unittest.TestCase):
    """S3 — lessons go to the project's context only as proposals a person approves."""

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
        self.inp = os.path.join(self.root, "in.json")
        self.les = os.path.join(self.root, "lessons.json")
        self.out = os.path.join(self.root, "proposed.json")
        for path, data in ((self.inp, INPUT), (self.les, LESSONS)):
            with open(path, "w") as fh:
                json.dump(data, fh)

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_tool(self, argv):
        done = subprocess.run(argv, capture_output=True, text=True, env=self.env)
        return done.returncode, done.stdout, done.stderr

    def files(self):
        return sorted(os.path.relpath(os.path.join(b, f), self.root) for b, _, fs in os.walk(self.root) for f in fs
                      if ".git" not in b)

    def test_a_context_lesson_becomes_one_waiting_update_and_nothing_else(self):
        before = self.files()
        r = ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool)
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(r["proposed"]), 1)
        p = r["proposed"][0]
        self.assertEqual((p["lesson"], p["status"]), ("L1", "waiting"))
        self.assertEqual(p["target_path"], "42/context/lessons/compare-dates-as-dates.md")
        self.assertEqual(p["promote_to"], ".garura/core/context/knowledge/technology/compare-dates-as-dates.md")
        new = sorted(set(self.files()) - set(before))
        self.assertEqual(len([f for f in new if "/review/context-updates/" in f]), 1, new)
        # S4 — no file in project context, the lesson's own place or the global context
        self.assertFalse(os.path.exists(os.path.join(self.short, "42", "context", "lessons")))
        self.assertFalse(os.path.exists(os.path.join(self.garura, "core", "context")))
        self.assertEqual(os.listdir(self.phoenix), [".git"])
        update_file = [f for f in new if "/review/context-updates/" in f][0]
        with open(os.path.join(self.root, update_file)) as fh:
            record = json.load(fh)
        self.assertEqual(record["update"]["target_tier"], "short-term")
        self.assertEqual(record["update"]["sources"][0]["path"], "42/evidence/fix-work-20261210-1200.md")

    def test_S8_nothing_is_proposed_without_the_plain_yes_the_run_recorded(self):
        path = os.path.join(self.root, "run.json")
        for stops, held in (([], True), ([{"answer": "sounds good"}], True), ([{"answer": "yes, approved"}], False), ([{"skipped": True}], False)):
            with open(path, "w") as fh:
                json.dump({"stops": stops}, fh)
            self.assertEqual(ls.held_back(path) is not None, held, stops)

    def test_a_second_run_proposes_nothing_again(self):
        ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool)
        r = ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool)
        self.assertEqual(r["proposed"], [])
        self.assertEqual(r["already"], ["L1"])

    def test_bad_lessons_propose_nothing(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["evidence"] = []
        calls = []
        r = ls.propose(INPUT, bad, TOOL, self.out, run=lambda argv: calls.append(argv) or (0, "", ""))
        self.assertFalse(r["ok"])
        self.assertEqual(calls, [])


class TestRecord(unittest.TestCase):
    def test_every_run_writes_its_status_and_one_run_record(self):
        """S9 — every run writes its status and one run record under the issue's folder."""
        root = tempfile.mkdtemp()
        try:
            issue_dir = os.path.join(root, "42")
            files = {}
            for name, data in (("in", INPUT), ("lessons", LESSONS),
                               ("proposed", {"proposed": [{"lesson": "L1", "update": "mu-20261212-001",
                                                           "promote_to": "x.md", "target_path": "t"}]}),
                               ("changelog", {"added": ["- A patient can book a visit (#42)"]}),
                               ("uat", {"posted": True, "number": 42, "verdict": "pass"})):
                files[name] = os.path.join(root, name + ".json")
                with open(files[name], "w") as fh:
                    json.dump(data, fh)
            a = argparse.Namespace(issue_dir=issue_dir, time="20261212-1030", input=files["in"],
                                   lessons=files["lessons"], proposed=files["proposed"],
                                   changelog=files["changelog"], adr=[".garura/product/arch/adr/012-store-dates-in-utc.md"],
                                   uat=files["uat"], stop="on", reply="yes")
            r = ls.record(a)
            with open(r["run_record"]) as fh:
                text = fh.read()
            for part in ("mu-20261212-001", "A patient can book a visit", "012-store-dates-in-utc",
                         "Signed off and recorded on #42", "the person replied: \"yes\"", "E1,"):
                self.assertIn(part, text)
            with open(os.path.join(issue_dir, "checkpoint", "learn-work.json")) as fh:
                self.assertEqual(json.load(fh)["step"], "recorded")
        finally:
            shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
