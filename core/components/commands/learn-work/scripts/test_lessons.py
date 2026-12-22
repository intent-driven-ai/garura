#!/usr/bin/env python3
"""Tests of lessons.py: the lesson check, the person's stop, the lessons written to the project's context, the
submission to Phoenix context, and the run record.

The propose and to-phoenix tests run the real context tool from this repository's source, on a scratch project, so
they prove what lands where: on the person's yes a page in the project's context that a later lookup finds, without it a
waiting update only, and never a file in Phoenix context.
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

    def test_S10_out_of_date_documents_together_make_at_most_one_lesson(self):
        inp = copy.deepcopy(INPUT)
        inp["evidence"] += [{"id": i, "kind": "drift", "issue": 42, "text": "x", "source": "docs/a.md:1"} for i in ("E8", "E9")]
        data = copy.deepcopy(LESSONS)
        data["lessons"][0]["evidence"] = ["E8", "E9"]
        self.assertEqual(ls.check(inp, data), [])
        data["lessons"][2]["evidence"] = ["E9"]
        self.assertTrue(any(e.startswith("[L1, L3]") and "at most one lesson" in e for e in ls.check(inp, data)))
        data["lessons"][2]["evidence"] = ["E9", "E1"]
        self.assertEqual(ls.check(inp, data), [])

    def test_a_context_draft_is_a_shelf_entry(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["context"]["draft"] = "just text"
        errors = "\n".join(ls.check(INPUT, bad))
        self.assertIn("provenance: learned", errors)
        self.assertIn("## Rationale", errors)

    def test_a_lesson_changes_only_a_page_of_the_projects_context(self):
        """S3 — a lesson that supersedes a page names one inside core/context."""
        for path, ok in (("core/context/knowledge/technology/old.md", True), ("product/product/x.md", False),
                         ("core/context/learning/rules/x.md", False), ("../x.md", False)):
            bad = copy.deepcopy(LESSONS)
            bad["lessons"][0]["supersedes"] = {"tier": "project", "path": path}
            self.assertEqual(ls.check(INPUT, bad) == [], ok, path)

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


class Scratch(unittest.TestCase):
    """A scratch project with the real context tool: short-term and project context in its Garura folder, Phoenix context beside it."""

    PAGE = "core/context/knowledge/technology/compare-dates-as-dates.md"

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

    def tool(self, *argv):
        done = subprocess.run([sys.executable, TOOL, *argv], capture_output=True, text=True, env=self.env)
        return json.loads(done.stdout.strip().splitlines()[-1])


class TestPropose(Scratch):
    """S3 — a context lesson is written to the project's context on the person's yes, and only then."""

    def test_S3_without_a_yes_a_lesson_only_waits_and_nothing_is_written(self):
        before = self.files()
        r = ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool)
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(r["proposed"]), 1)
        p = r["proposed"][0]
        self.assertEqual((p["lesson"], p["status"], p["target_path"]), ("L1", "waiting", self.PAGE))
        self.assertEqual(r["written"], [])
        new = sorted(set(self.files()) - set(before))
        self.assertEqual(len([f for f in new if "/review/context-updates/" in f]), 1, new)
        # S4 — no file in project context or in Phoenix context
        self.assertFalse(os.path.exists(os.path.join(self.garura, "core", "context")))
        self.assertEqual(os.listdir(self.phoenix), [".git"])
        update_file = [f for f in new if "/review/context-updates/" in f][0]
        with open(os.path.join(self.root, update_file)) as fh:
            record = json.load(fh)
        self.assertEqual((record["update"]["target_tier"], record["update"]["draft_source"]), ("project", "context"))
        self.assertEqual(record["update"]["sources"][0]["path"], "42/evidence/fix-work-20261210-1200.md")

    def test_S3_the_yes_writes_the_lesson_where_a_later_issue_finds_it(self):
        """The read path and the write path agree: the page /learn-work writes is the page the tool finds."""
        run_file = os.path.join(self.root, "run.json")
        with open(run_file, "w") as fh:
            json.dump({"stops": [{"answer": "yes", "by": "the tech lead"}]}, fh)
        code = ls.main(["propose", "--input", self.inp, "--lessons", self.les, "--run", run_file, "--out", self.out,
                        "--tool", TOOL], run=self.run_tool)
        self.assertEqual(code, 0)
        with open(os.path.join(self.garura, self.PAGE)) as fh:
            self.assertEqual(fh.read(), DRAFT)
        found = self.tool("find", "--glob", "core/context/knowledge/**", "--tier", "project")
        self.assertEqual([m["path"] for m in found["matches"]], [self.PAGE])
        later = self.tool("search", "--issue", "99", "--pattern", "Parse the date before comparing")
        self.assertEqual((later["answered_by"], later["hits"][0]["path"]), ("project", self.PAGE))
        with open(self.out) as fh:
            self.assertEqual(json.load(fh)["proposed"][0]["status"], "applied")
        (update,) = self.tool("updates")["updates"]
        self.assertEqual((update["decided_by"], update["reply"], update["decided_in"]), ("the tech lead", "yes", "session"))
        self.assertEqual(os.listdir(self.phoenix), [".git"])

    def test_S3_a_lesson_that_supersedes_a_page_changes_it_and_adds_no_twin(self):
        old = "core/context/knowledge/technology/date-checks.md"
        os.makedirs(os.path.join(self.garura, os.path.dirname(old)))
        with open(os.path.join(self.garura, old), "w") as fh:
            fh.write("# Date checks\nCompare dates as text.\n")
        lessons = copy.deepcopy(LESSONS)
        lessons["lessons"][0]["supersedes"] = {"tier": "project", "path": old}
        r = ls.propose(INPUT, lessons, TOOL, self.out, run=self.run_tool, yes={"by": "the tech lead", "reply": "yes"})
        self.assertEqual(r["written"], [old], r)
        with open(os.path.join(self.garura, old)) as fh:
            self.assertEqual(fh.read(), DRAFT)
        self.assertFalse(os.path.exists(os.path.join(self.garura, self.PAGE)))

    def test_S4_the_tool_refuses_phoenix_context_and_a_write_without_a_persons_yes(self):
        base = {"issue": 42, "missing": "a lesson", "target_path": self.PAGE, "draft": DRAFT, "draft_source": "context",
                "sources": [], "requested_by": "learn-work"}
        refused = self.tool("propose", "--request", json.dumps(dict(base, target_tier="phoenix", target_path="knowledge/x.md")))
        self.assertEqual(refused["error"]["code"], "bad_request")
        waiting = self.tool("propose", "--request", json.dumps(dict(base, target_tier="project")))["update"]
        self.assertEqual(self.tool("apply", "--id", waiting["id"])["error"]["code"], "not_approved")
        self.assertFalse(os.path.exists(os.path.join(self.garura, self.PAGE)))
        self.assertEqual(os.listdir(self.phoenix), [".git"])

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
        yes = {"by": "the tech lead", "reply": "yes"}
        self.assertEqual(ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool, yes=yes)["written"], [self.PAGE])
        self.assertEqual(ls.propose(INPUT, LESSONS, TOOL, self.out, run=self.run_tool, yes=yes)["proposed"], [])

    def test_bad_lessons_propose_nothing(self):
        bad = copy.deepcopy(LESSONS)
        bad["lessons"][0]["evidence"] = []
        calls = []
        r = ls.propose(INPUT, bad, TOOL, self.out, run=lambda argv: calls.append(argv) or (0, "", ""))
        self.assertFalse(r["ok"])
        self.assertEqual(calls, [])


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
            files = {}
            for name, data in (("in", INPUT), ("lessons", LESSONS),
                               ("proposed", {"proposed": [{"lesson": "L1", "update": "mu-20261212-001",
                                                           "target_path": "core/context/knowledge/technology/x.md", "status": "applied"}]}),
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
            for part in ("written to the project's context: core/context/knowledge/technology/x.md", "A patient can book a visit", "012-store-dates-in-utc",
                         "Signed off and recorded on #42", "the person replied: \"yes\"", "E1,"):
                self.assertIn(part, text)
            with open(os.path.join(issue_dir, "checkpoint", "learn-work.json")) as fh:
                self.assertEqual(json.load(fh)["step"], "recorded")
        finally:
            shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
