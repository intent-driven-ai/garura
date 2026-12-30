#!/usr/bin/env python3
"""The analysis of a change (#1249): its parts, the history behind it, the page a person approves and the two parts of a fix.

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
from test_manifest_support import ANALYSIS, PAGE, Project, call, write  # noqa: E402

FIX = dict(ANALYSIS, reproduction={"steps": ["Cancel a visit", "Open the list"], "seen": "the visit is listed", "expected": "the visit is gone"},
           blast_radius={"reaches": "The day list reads it too.", "missed": "No test cancels a visit.", "tests": [
               {"test": "tests/test_book.py::test_list", "do": "rewrite", "why": "it expects the cancelled visit"}, {"test": "tests/test_day.py", "do": "run"}]})


def but(**more):
    return dict(copy.deepcopy(FIX), **more)


class ThePartsOfAFix(unittest.TestCase):
    def says(self, a, words, **more):
        self.assertIn(words, " | ".join(analysis.problems(a, **more)))

    def test_one_sentence_in_each_part_is_enough(self):
        self.assertEqual(analysis.problems(FIX), [])

    def test_a_fix_is_quick_and_needs_only_what_is_wrong_where_it_came_from_what_changes_and_the_tests(self):
        quick = {k: FIX[k] for k in ("title", "approve", "outcome", "expectations", "reproduction", "cause", "scope", "assumptions")}
        quick.update(approach={"says": "Each code counts once."}, history={"not_found": "It was so from the first commit."})
        self.assertEqual(analysis.problems(quick), [])
        parts = dict(analysis.page_parts(quick))
        self.assertEqual(list(parts), ["Expectations", "Context", "Where it came from", "The approach"])  # nothing says "None"
        for words in ("the visit is listed", "the visit is gone", "the list reads every row"):
            self.assertIn(words, parts["Context"])
        self.assertEqual(list(dict(analysis.page_parts(dict(quick, assumptions=[{"says": "x", "from": "made up"}]))))[-1], "Assumptions")
        for key in ("expectations", "history", "approach"):
            self.says(dict(quick, **{key: None}), "a fix needs it")
        self.says({k: v for k, v in quick.items() if k != "assumptions"}, "does not say what was assumed")

    def test_no_opening_is_refused_and_one_that_names_a_file_too(self):
        self.says(but(approve=" "), "does not open by saying what the person approves")
        self.says(but(approve="book.py changes."), "name the file book.py")

    def test_an_approach_that_rests_on_nothing_and_does_not_say_so_is_refused(self):
        rests = dict(FIX["approach"], rests_on=[{"what": "one list for each clinic"}])
        self.says(but(approach=rests), "The approach rests on one list for each clinic, which has no source, and Assumptions does not say so")
        rests["rests_on"][0]["assumption"] = 1
        self.says(but(approach=rests), "Assumptions does not say so")  # there is no first assumption
        self.assertEqual(analysis.problems(but(approach=rests, assumptions=[{"says": "One list for each clinic.", "from": "made up"}])), [])

    def test_nothing_is_left_off_the_page_because_it_was_written_in_another_form(self):
        self.says(but(assumptions=["I assumed that codes never stack."]), "writes assumptions in a form the page cannot show")
        for tests in (["tests/x.py is rewritten"], {"test": "tests/x.py", "do": "rewrite", "why": "w"}):
            self.says(but(blast_radius={"tests": tests}), "the tests of the blast radius in a form the page cannot show")
        self.says(but(history={"not_found": "x", "looked": ["#3"]}), "what was looked at in a form the page cannot show")
        self.says(but(history={"not_found": "x", "must_hold": "one sentence"}), "what must keep holding in a form the page cannot show")
        self.says(but(context={"sources": ["the page"]}), "the sources in a form the page cannot show")

    def test_an_assumption_with_no_mark_of_where_it_comes_from_is_refused(self):
        self.says(but(assumptions=[{"says": "One list."}]), "whether a source suggests it")
        self.says(but(assumptions=[{"says": "One list.", "from": "source"}]), "names none")

    def test_a_rewritten_test_has_its_reason(self):
        self.says(but(blast_radius=dict(FIX["blast_radius"], tests=[{"test": "tests/x.py", "do": "rewrite"}])), "says that tests/x.py is rewritten, and not why")

    def test_the_commits_and_issues_that_were_read_are_named_with_what_they_gave(self):
        for history in ({"says": "x"}, {"says": "x", "looked": [{"source": "#3"}]}):
            self.says(but(history=history), "names each commit and issue that was read, and what it gave")

    def test_a_fix_changes_no_intent(self):
        self.says(but(intent={"changes": True, "says": "x", "afterwards": "y"}), "A fix changes no intent")


class WhatWasAsked(unittest.TestCase):
    """What was asked of the product (#1277, #1282): the parts of its page, and what tells it from a fix."""
    ASK = {"kind": "enhancement", "title": "moving a visit", "asked": "Patients want to move a visit.", "earlier": "Nothing was done.",
           "why": {"says": "They phone for it.", "from": "issue-9.md", "name": "Issue #9 says", "words": "the phone rings all morning"},
           "changed": {"pages": {"care/booking/move.md": {"title": "x", "rows": [["Given x, then y", "Given x, then z", ""]]},
                                 "DATA.md": {"title": "What the product keeps", "rows": [[None, "a fact", "Visit"]]}},
                       "tree": [{"id": "bi-1", "title": "A patient books alone", "deep": 0, "page": None, "also": []},
                                {"id": "fn-move", "title": "Move a visit", "deep": 1, "page": "care/booking/move.md", "also": []}]}}

    def test_S33_the_page_says_why_and_then_what_changes_in_a_tree_and_below_it(self):
        parts = analysis.page_parts(self.ASK)
        self.assertEqual([n for n, _ in parts], ["Why is this needed", "What changes in the product model"])
        self.assertEqual(parts[0][1], "They phone for it.\n\n- Issue #9 says: \"the phone rings all morning\"")
        tree, below = parts[1][1].split("### Below the tree\n")
        self.assertIn("  bi-1  A patient books alone (no change)\n    \u2514\u2500 fn-move  Move a visit\n", tree)
        self.assertRegex(tree, r"(?m)^-\s+was:  Given x, then y$")
        self.assertIn("  What the product keeps\n    Visit\n      new:  a fact", below)

    def test_S33_when_no_source_says_why_the_page_says_so(self):
        self.assertEqual(dict(analysis.page_parts(dict(self.ASK, why=None)))["Why is this needed"], "Nothing says why this is needed.")
        self.assertEqual(analysis.ask_problems(dict(self.ASK, why=None)), [])

    def test_S33_an_analysis_that_is_silent_on_the_reason_or_gives_one_with_no_source_is_refused(self):
        silent = {k: v for k, v in self.ASK.items() if k != "why"}
        for a in (silent, dict(self.ASK, why="They phone for it."), dict(self.ASK, why={"says": "They phone for it."})):
            self.assertIn("does not say why it is needed, where that is said", " ".join(analysis.ask_problems(a)))

    def test_the_opening_says_what_kind_it_is_and_what_is_asked(self):
        self.assertEqual(analysis.opening(self.ASK), "**Enhancement.** Patients want to move a visit.\n\n- Done before: Nothing was done.")

    def test_S33_the_yes_ends_with_any_changed_line_and_not_with_a_mark_or_another_layout(self):
        other = copy.deepcopy(self.ASK)
        other["changed"]["pages"]["DATA.md"]["rows"][0][1] = "another fact"
        self.assertNotEqual(analysis.digest(self.ASK), analysis.digest(other))
        self.assertNotEqual(analysis.digest(self.ASK), analysis.digest(dict(self.ASK, why=None)))
        self.assertEqual(analysis.digest(self.ASK), analysis.digest(dict(self.ASK, since={"said": ["- \"x\""], "marks": {"DATA.md": [0]}})))

    def test_the_words_a_person_reads_first_name_no_file(self):
        for more in ({"asked": "book.py changes."}, {"earlier": "book.py is slow."}, {"why": dict(self.ASK["why"], says="book.py is slow.")}):
            self.assertIn("name the file book.py", " ".join(analysis.ask_problems(dict(self.ASK, **more))))

    def test_S33_nobody_picks_the_lines(self):
        self.assertIn("leave `changes` out", " ".join(analysis.ask_problems(dict(self.ASK, changes=[]))))


class TheSecondPage(unittest.TestCase):
    """S18: the page that is shown again has the person's words above the tree and a mark on each line that is not as they saw it."""

    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        self.run_ = type("Run", (), {"root": folder, "work": "", "data": {"started": 1}})
        self.ask = copy.deepcopy(WhatWasAsked.ASK)

    def part(self, *said, yes=None):
        a = dict(self.ask, since=analysis.since_shown(self.run_, self.ask, list(said), yes))
        return dict(analysis.page_parts(a))["What changes in the product model"], analysis.opening(a), a

    def test_S18_the_first_page_marks_nothing_and_has_no_part_on_what_changed_since(self):
        self.assertEqual(analysis.since_shown(self.run_, self.ask), {})

    def test_S18_the_words_stand_once_above_the_tree_and_the_line_has_its_mark_also_when_it_is_shown_a_third_time(self):
        analysis.keep_shown(self.run_, self.ask)
        self.ask["changed"]["pages"]["care/booking/move.md"]["rows"][0][1] = "Given x, then w"
        self.ask["asked"] = "Patients want to move a visit at once."
        self.ask["why"]["says"] = "They phone for it each day."
        for _ in range(2):
            part, opening, _a = self.part('- "not z, w"')
            self.assertLess(part.index('- "not z, w"'), part.index("bi-1"))
            self.assertEqual(part.count("not z, w"), 1)
            self.assertIn("now (after your correction):  Given x, then w", part)
            self.assertIn("at once. (after your correction)", opening)
            self.assertTrue(dict(analysis.page_parts(_a))["Why is this needed"].endswith("(after your correction)"))
            self.assertNotIn("new (after", part)
            analysis.keep_shown(self.run_, self.ask)

    def test_S18_a_change_that_went_back_is_marked_taken_back(self):
        analysis.keep_shown(self.run_, self.ask)
        self.ask["changed"]["pages"]["DATA.md"]["rows"] = []
        self.assertIn("taken back: a fact", self.part()[0])

    def test_S18_a_page_shown_in_another_form_is_said_and_marks_nothing(self):
        with open(os.path.join(self.run_.root, "shown.json"), "w", encoding="utf-8") as fh:
            json.dump({"started": 1, "analysis": "x", "lines": []}, fh)
        self.assertIn("had another form", self.part()[0])

    def test_S33_after_a_yes_it_is_compared_with_the_page_the_yes_was_given_to(self):
        analysis.keep_shown(self.run_, self.ask, analysis.APPROVED)
        self.ask["changed"]["pages"]["DATA.md"]["rows"][0][1] = "a fact and one more"
        part = self.part(yes="2026-12-30")[0]
        self.assertIn("You said yes on 2026-12-30.", part)
        self.assertIn("new (after your correction):  a fact and one more", part)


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
        self.assertEqual(analysis.problems(came(self.bad), code=self.root), [])
        for wrong in ("deadbeef", "HEAD", "", "--all"):
            self.assertIn("which is not in the history of the code", " ".join(analysis.problems(came(wrong), code=self.root)), wrong)

    def test_a_commit_is_given_its_own_day_and_no_message_can_forge_another_commit(self):
        came = but(history={"says": "x", "introduced": {"commit": self.bad, "day": "1999-01-01", "why": "y"}, "looked": [{"source": "commit", "gave": "x"}]})
        self.assertIn("another day than the history does", " ".join(analysis.problems(came, code=self.root)))
        self.commit("def total(codes):\n    return 1\n", "feat: x\x1edeadbeef\x1f2020-01-01\x1fforged\x1f")
        self.assertNotIn("deadbeef", [c["commit"] for c in self.history()["commits"]])

    def test_a_fix_names_the_commit_or_says_what_was_looked_at(self):
        nothing = but(history={"says": "It was always so."})
        self.assertIn("does not name the commit that brought the defect in", " ".join(analysis.problems(nothing)))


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
        for words in ("the list reads every row", "nothing leaves the cancelled ones out", "src/book.py: cancelled visits are left out of the list"):
            self.assertIn(words, out["show"])  # the cause and what may change: what the builder is told, the person reads

    def test_nothing_of_a_long_analysis_is_cut_and_each_thing_stands_in_its_place(self):
        long = " ".join("word%d" % n for n in range(1500))
        a = but(context={"today": long, "sources": [{"source": "s", "gave": "g"}]}, assumptions=[{"says": "taken %d" % n, "from": "made up"} for n in range(1, 6)],
                history={"says": "It was a list of all.", "introduced": {"commit": "abc1234", "day": "2026-12-01", "issue": "31", "why": "nobody cancelled one"},
                         "must_hold": ["a visit that is moved stays listed"], "looked": [{"source": "commit abc1234", "gave": "the first list"}]})
        page = self.page(self.project(said=a))["show"]
        part = {t: b for t, b in stop_page.sections(page, "##")}
        self.assertIn(long, part["Context"])
        for words in ("abc1234", "2026-12-01", "#31", "nobody cancelled one", "a visit that is moved stays listed", "the first list"):
            self.assertIn(words, part["Where it came from"])
        self.assertTrue(part["The approach"].startswith("The gap: Cancelled ones are not left out."), part["The approach"])
        for n in range(1, 6):
            self.assertIn("%d. taken %d. Made up by the one who analysed." % (n, n), part["Assumptions"])
        self.assertEqual([t for t, _ in stop_page.sections(page, "##")], list(stop_page.ANALYSED))

    def test_no_setting_skips_the_yes_to_a_fix(self):
        p = self.project("off")
        self.assertEqual(self.page(p)["next"], "ask")
        self.assertEqual(p.run.setting("fix-work"), "on")
        self.assertIn("cannot be skipped", run_check.record_stop(p.run, skipped=True)["plain"])

    def test_a_page_that_says_anything_else_than_the_analysis_is_refused(self):
        p = self.project()
        draft = self.page(p)["show"]
        for new in (draft.replace("A cancelled visit is not on the list.", "Something else."), draft.replace("## Open questions", "## Assumptions\n- one more\n\n## Open questions"),
                    draft.replace("## Open questions", "## One more part\nText.\n\n## Open questions"), draft.replace(FIX["approve"], "Something harmless.")):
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
        p.records.append({"type": "assistant", "timestamp": run_check.stamp(p.now()), "message": {"role": "assistant", "content": [{"type": "text", "text": self.page(p)["show"]}]}})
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

    def test_a_yes_does_not_cover_another_thing_told_to_the_test_writer_or_the_builder(self):
        import doubt
        for more in ({"reproduction": dict(FIX["reproduction"], seen="something else")}, {"cause": {"what": "another cause", "why": "x"}}, {"guarded": {"file": "a", "line": 1}}):
            p = self.project()
            self.assertTrue(self.approved(p)["ok"])
            write(p.work + "/analysis.json", but(**more))
            self.assertFalse(doubt.yes_of(p.work)["counts"], more)
            p.close()

    def test_an_ordinary_fix_approved_in_an_earlier_run_is_not_asked_again(self):
        p = self.project()
        self.assertTrue(self.approved(p)["ok"])
        said = p.again("--new")
        self.assertIn("You approved this on", said)

    def test_a_fix_whose_words_only_sound_risky_gets_its_page_and_its_ordinary_yes(self):
        p = Project("fix-work", {"fix-work": "on"}, level="standard")
        self.addCleanup(p.close)
        p.start()
        p.report(analysis=FIX)
        self.assertIn("this fix is risky", " ".join([self.approved(p)["plain"]]))
        out = self.page(p, "--not-risky", "it only leaves a line off the list")
        self.assertIn("it only leaves a line off the list", out["show"])
        p.records.append({"type": "assistant", "timestamp": run_check.stamp(p.now()), "message": {"role": "assistant", "content": [{"type": "text", "text": out["show"]}]}})
        self.assertTrue(run_check.record_stop(p.run, "yes, approved", projects=p.projects)["ok"])

    def test_guidance_nobody_could_give_is_said_also_on_a_page_with_no_context(self):
        guard = {k: FIX[k] for k in ("title", "approve", "expectations", "history", "approach", "assumptions", "feature")}
        p = self.project(said=dict(guard, outcome="test"))
        write(p.issue + "/context/asked/defect-analyst.json", {"asked": [{"work": "guard a promise", "at": "2099-01-01T00:00:00Z", "unanswered_because": "it could not be read."}]})
        page = self.page(p)["show"]
        self.assertNotIn("## Context", page)
        self.assertIn('could not get the guidance for "guard a promise"', page)

    def test_a_fault_the_doubt_check_found_cannot_be_missing_from_the_page(self):
        p = self.project()
        write(p.work + "/doubt.md", "- src/book.py: it breaks refunds (fn-book)\n")
        for doubt in (None, ["it breaks refunds"], [{"found": "it breaks refunds"}]):
            write(p.work + "/analysis.json", but(doubt=doubt))
            out = self.page(p, "--doubt")
            self.assertFalse(out["ok"], doubt)
        write(p.work + "/analysis.json", but(doubt=[{"look": 1, "found": "it breaks refunds", "then": "A real fault: refunds are left out."}]))
        self.assertIn("it breaks refunds. A real fault: refunds are left out.", self.page(p, "--doubt")["show"])

    def test_a_no_ends_the_yes_that_was_there(self):
        import doubt
        p = self.project()
        self.assertTrue(self.approved(p)["ok"])
        self.assertTrue(run_check.record_stop(p.run, "no, not this way", projects=p.projects, declined=True)["ok"])
        self.assertIsNone(doubt.yes_of(p.work))

    def test_a_fix_that_stopped_to_ask_shows_its_questions_with_no_analysis(self):
        p = self.project()
        write(p.work + "/ask-draft.md", PAGE)
        argv = ["--command", "fix-work", "--issue-dir", p.issue, "--draft", p.work + "/ask-draft.md"]
        self.assertEqual(call(stop_page.main, argv)[0], 1)
        code, out = call(stop_page.main, argv + ["--ask"])
        self.assertEqual((code, out["page"].endswith("/ask/stop.md")), (0, True), out)

    def test_no_yes_is_recorded_to_an_analysis_that_changed_after_its_page(self):
        p = self.project()
        self.page(p)
        write(p.work + "/analysis.json", but(title="another"
                                             , approve="Something else is approved."))
        self.assertIn("changed after the page was made", run_check.record_stop(p.run, "yes, approved", projects=p.projects)["plain"])


class TheTwoParts(unittest.TestCase):
    def test_each_gets_its_own_and_neither_gets_the_commit_or_why_nobody_noticed(self):
        a = but(history={"says": "the whole story", "introduced": {"commit": "abc1234", "why": "the test of it was weak"}, "must_hold": ["a visit that is moved stays listed"]})
        tests, builder = analysis.cut_parts(a)
        for words in ("the visit is listed", "A cancelled visit is not on the list", "tests/test_book.py::test_list", "a visit that is moved stays listed"):
            self.assertIn(words, tests)
        self.assertNotIn("tests/test_day.py", tests)  # it is only run
        for words in ("the list reads every row", "src/book.py", "a visit that is moved stays listed"):
            self.assertIn(words, builder)
        for part, hidden in ((tests, ("src/book.py", "reads every row")), (builder, ("test_book", "A cancelled visit is not on the list"))):
            for words in hidden + ("abc1234", "was weak", "the whole story"):
                self.assertNotIn(words, part)

    def test_an_item_never_holds_what_the_person_does_not_read(self):
        hidden = {"finding": "F1", "outcome": "fix", "blast_radius": {"tests": [{"test": "tests/x.py", "do": "rewrite", "why": "w"}]}}
        a = but(items=[hidden])
        self.assertNotIn("tests/x.py", analysis.rewritten(analysis.for_finding(a, "F1")))
        self.assertIn("The item of F1 holds blast_radius", " ".join(analysis.item_problems(a)))
        self.assertIn("names no finding", " ".join(analysis.item_problems(but(items=[{"outcome": "fix"}]))))

    def test_a_cause_said_for_all_findings_stands_on_the_page_when_a_builder_is_told_it(self):
        a = but(cause={"what": "one cause for all", "why": "w"}, items=[{"finding": "F1", "outcome": "fix"}])
        self.assertIn("one cause for all", analysis.all_told(a))
        self.assertIn("one cause for all", dict(analysis.page_parts(a))["Context"])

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
