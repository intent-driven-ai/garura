#!/usr/bin/env python3
"""The analysis of a change (#1249): its seven parts, the history behind it, the page a person approves and the two parts of a fix.

    python3 test_analysis.py
"""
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
import analysis  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
import where  # noqa: E402
from test_manifest_support import ANALYSIS, Project, call, write  # noqa: E402

FIX = dict(ANALYSIS, reproduction={"steps": ["Cancel a visit", "Open the list"], "seen": "the visit is listed", "expected": "the visit is gone"},
           blast_radius={"reaches": "The day list reads it too.", "missed": "No test cancels a visit.", "tests": [
               {"test": "tests/test_book.py::test_list", "do": "rewrite", "why": "it expects the cancelled visit"}, {"test": "tests/test_day.py", "do": "run"}]})


def but(**more):
    return dict(copy.deepcopy(FIX), **more)


class SevenParts(unittest.TestCase):
    def says(self, a, words, kind=analysis.FIX, **more):
        self.assertIn(words, " | ".join(analysis.problems(a, kind, **more)))

    def test_one_sentence_in_each_part_is_enough(self):
        self.assertEqual(analysis.problems(FIX, analysis.FIX), [])

    def test_a_part_that_is_missing_or_empty_is_refused_and_named(self):
        for key, name in analysis.PARTS:
            for value in (None, "", {}):
                self.says(but(**{key: value}), "The analysis has no part %s; all seven are needed, each with one sentence or more" % name)
        self.assertEqual(analysis.problems(but(assumptions=[]), analysis.FIX), [])  # an empty list says that there is none

    def test_no_opening_is_refused_and_one_that_names_a_file_too(self):
        self.says(but(approve=" "), "does not open by saying what the person approves")
        self.says(but(approve="book.py changes."), "name the file book.py")

    def test_an_analysis_with_no_today_no_should_or_no_gap_is_refused(self):
        self.says(but(context=dict(FIX["context"], today="")), "The analysis does not say how it works today")
        self.says(but(approach=dict(FIX["approach"], should="")), "The analysis does not say how it should work")
        self.says(but(approach=dict(FIX["approach"], gap="")), "The analysis does not say the gap")

    def test_an_approach_that_rests_on_nothing_and_does_not_say_so_is_refused(self):
        rests = dict(FIX["approach"], rests_on=[{"what": "one list for each clinic"}])
        self.says(but(approach=rests), "The approach rests on one list for each clinic, which has no source, and Assumptions does not say so")
        rests["rests_on"][0]["assumption"] = 1
        self.says(but(approach=rests), "Assumptions does not say so")  # there is no first assumption
        self.assertEqual(analysis.problems(but(approach=rests, assumptions=[{"says": "One list for each clinic.", "from": "made up"}]), analysis.FIX), [])

    def test_an_assumption_with_no_mark_of_where_it_comes_from_is_refused(self):
        self.says(but(assumptions=[{"says": "One list."}]), "whether a source suggests it")
        self.says(but(assumptions=[{"says": "One list.", "from": "source"}]), "names none")

    def test_a_rewritten_test_has_its_reason_and_a_fix_says_why_its_tests_missed_it(self):
        self.says(but(blast_radius=dict(FIX["blast_radius"], tests=[{"test": "tests/x.py", "do": "rewrite"}])), "says that tests/x.py is rewritten, and not why")
        self.says(but(blast_radius=dict(FIX["blast_radius"], missed="")), "did not catch the defect")
        self.assertEqual(analysis.problems(but(blast_radius=dict(FIX["blast_radius"], missed="")), analysis.REQUIREMENT), [])

    def test_a_fix_changes_no_intent_and_a_changed_one_says_what_it_reads_afterwards(self):
        self.says(but(intent={"changes": True, "says": "x", "afterwards": "y"}), "A fix changes no intent")
        self.says(but(intent={"changes": True, "says": "x"}), "what the intent reads afterwards", analysis.REQUIREMENT)


class WhereItCameFrom(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")
        self.first = self.commit("def total(codes):\n    return 0\n", "feat: a total (#3)")
        self.bad = self.commit("def total(codes):\n    return sum(codes)\n", "feat: two codes at once (#5)\n\nCloses #5")
        self.commit("def total(codes):\n    return sum(codes)  # money\n", "chore: a word (#8)")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, text, message):
        write(os.path.join(self.root, "total.py"), text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "--short", "HEAD")

    def history(self, **how):
        class Host:
            def view_issue(self, number):
                if number == "3":
                    raise analysis.sys.modules["tracker"].HostError("no answer")
                return {"title": "Issue %s" % number, "state": "closed", "body": "Combine two codes."}
        import tracker
        self.assertTrue(tracker)
        return analysis.history(where.Place(self.root, self.root), ["total.py"], client=Host(), **how)

    def test_the_words_of_the_wrong_logic_lead_to_the_commit_that_brought_it_in_and_to_its_issue(self):
        said = self.history(words="sum(codes)")
        self.assertEqual([c["commit"] for c in said["commits"]], [self.bad])
        self.assertEqual(said["issues"], [{"issue": "5", "title": "Issue 5", "state": "closed", "text": "Combine two codes."}])

    def test_lines_lead_to_every_commit_that_changed_them_and_an_issue_nobody_can_read_is_named(self):
        said = self.history(lines="2-2")
        self.assertEqual([c["issues"] for c in said["commits"]], [["8"], ["5"], ["3"]])
        self.assertEqual(said["issues"][-1], {"issue": "3", "not_read": "no answer"})
        self.assertIn("No commit", self.history(words="nothing of the kind")["plain"])

    def test_a_commit_the_history_does_not_hold_is_refused(self):
        came = lambda c: but(history={"says": "x", "introduced": {"commit": c, "why": "nobody entered it twice"}, "looked": [{"source": "commit", "gave": "x"}]})  # noqa: E731
        self.assertEqual(analysis.problems(came(self.bad), analysis.FIX, code=self.root), [])
        for wrong in ("deadbeef", "HEAD", "", "--all"):
            self.assertIn("which is not in the history of the code", " ".join(analysis.problems(came(wrong), analysis.FIX, code=self.root)), wrong)

    def test_a_fix_names_the_commit_or_says_what_was_looked_at(self):
        nothing = but(history={"says": "It was always so."})
        self.assertIn("does not name the commit that brought the defect in", " ".join(analysis.problems(nothing, analysis.FIX)))
        self.assertNotIn("does not name the commit", " ".join(analysis.problems(nothing, analysis.REQUIREMENT)))


class ThePageOfAFix(unittest.TestCase):
    def project(self, setting="on", said=FIX):
        p = Project("fix-work", {"fix-work": setting}, level="light")
        self.addCleanup(p.close)
        p.start()
        write(p.work + "/report.md", "A cancelled visit is listed.\n")
        write(p.work + "/analysis.json", said)
        return p

    def page(self, p, *more):
        return call(analysis.main, ["page", "--command", "fix-work", "--issue-dir", p.issue, *more])[1]

    def test_the_page_opens_with_what_the_person_approves_and_holds_every_part_whole(self):
        out = self.page(self.project())
        self.assertEqual(out["next"], "ask", out)
        self.assertEqual(out["show"].split("## What you approve\n")[1].splitlines()[0], FIX["approve"])
        for _, text in analysis.page_parts(FIX):
            self.assertIn(text, out["show"])
        self.assertIn("tests/test_book.py::test_list: it expects the cancelled visit", out["show"])

    def test_with_the_stop_off_the_page_is_shown_and_nobody_is_waited_for(self):
        out = self.page(self.project("off"))
        self.assertEqual((out["next"], "The gap" in out["show"]), ("go-on", True))

    def test_a_page_that_says_anything_else_than_the_analysis_is_refused(self):
        p = self.project()
        draft = self.page(p)["show"]
        for new in (draft.replace("A cancelled visit is not on the list.", "Something else."), draft.replace("## Assumptions\nNone.", "## Assumptions\n- one more")):
            write(p.work + "/stop-draft.md", new)
            code, out = call(stop_page.main, ["--command", "fix-work", "--issue-dir", p.issue, "--draft", p.work + "/stop-draft.md"])
            self.assertEqual(code, 1)
            self.assertIn("does not say what the analysis says", " ".join(out["errors"]))

    def test_when_the_person_says_what_is_wrong_the_page_comes_back_with_what_changed(self):
        p = self.project()
        self.assertIn("First time.", self.page(p)["show"])
        write(p.work + "/analysis.json", but(approach=dict(FIX["approach"], says="They are left out in the day list too.")))
        changed = self.page(p, "--said", "the day list too")["show"].split("## What changed since last time\n")[1].split("\n## ")[0]
        self.assertIn('You said: "the day list too"', changed)
        self.assertIn("They are left out in the day list too", changed)

    def approved(self, p):
        p.records.append({"type": "assistant", "timestamp": "2026-12-29T10:00:00Z", "message": {"role": "assistant", "content": [{"type": "text", "text": self.page(p)["show"]}]}})
        p.say("yes, approved")
        return run_check.record_stop(p.run, "yes, approved", projects=p.projects)

    def test_the_yes_counts_until_a_word_of_the_analysis_changes_and_then_the_page_says_what(self):
        import doubt
        p = self.project()
        self.assertTrue(self.approved(p)["ok"])
        self.assertTrue(doubt.yes_of(p.work)["counts"])
        write(p.work + "/analysis.json", json.dumps(FIX, indent=4))  # the same, laid out in another way
        self.assertTrue(doubt.yes_of(p.work)["counts"])
        write(p.work + "/analysis.json", but(scope=FIX["scope"] + [{"file": "src/day.py", "change": "the day list too"}]))
        self.assertFalse(doubt.yes_of(p.work)["counts"])
        self.assertRegex(self.page(p)["show"], r"You said yes on .*\. Then: .*\. Now: .*src/day\.py")

    def test_no_yes_is_recorded_to_an_analysis_that_changed_after_its_page(self):
        p = self.project()
        self.page(p)
        write(p.work + "/analysis.json", but(title="another"
                                             , approve="Something else is approved."))
        self.assertIn("changed after the page was made", run_check.record_stop(p.run, "yes, approved", projects=p.projects)["plain"])


class TheTwoParts(unittest.TestCase):
    def test_each_gets_its_own_and_neither_gets_the_commit_or_why_nobody_noticed(self):
        a = but(history={"says": "x", "introduced": {"commit": "abc1234", "why": "the test of it was weak"}, "must_hold": ["a visit that is moved stays listed"]})
        tests, builder = analysis.cut_parts(a)
        for words in ("the visit is listed", "A cancelled visit is not on the list", "tests/test_book.py::test_list", "a visit that is moved stays listed"):
            self.assertIn(words, tests)
        self.assertNotIn("tests/test_day.py", tests)  # it is only run
        for words in ("the list reads every row", "src/book.py", "a visit that is moved stays listed"):
            self.assertIn(words, builder)
        for part, hidden in ((tests, ("src/book.py", "reads every row")), (builder, ("test_book", "A cancelled visit is not on the list"))):
            for words in hidden + ("abc1234", "was weak"):
                self.assertNotIn(words, part)

    def test_of_several_findings_each_gets_only_its_own(self):
        one = lambda f, seen, file: {"finding": f, "outcome": "fix", "reproduction": {"steps": ["x"], "seen": seen, "expected": "y"},  # noqa: E731
                                     "cause": {"what": "cause of " + f, "why": "z"}, "scope": [{"file": file, "change": "c"}]}
        a = but(items=[one("F1", "a visit is listed", "src/book.py"), one("F3", "a bill is sent", "src/bill.py")],
                expectations=[{"id": "E1", "finding": "F1", "says": "The visit is gone."}, {"id": "E2", "finding": "F3", "says": "No bill is sent."}],
                blast_radius={"tests": [{"finding": "F1", "test": "tests/test_book.py", "do": "rewrite", "why": "w"}]})
        tests, builder = analysis.cut_parts(a, "F3")
        self.assertIn("No bill is sent", tests)
        self.assertIn("cause of F3", builder)
        for part, hidden in ((tests, ("The visit is gone", "tests/test_book.py", "a visit is listed")), (builder, ("cause of F1", "src/book.py"))):
            for words in hidden:
                self.assertNotIn(words, part)


if __name__ == "__main__":
    unittest.main()
