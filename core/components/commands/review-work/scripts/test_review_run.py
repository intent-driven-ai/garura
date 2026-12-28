#!/usr/bin/env python3
"""S3, S7, S13: each reviewer hands in its own thin form, the verdict is merged from those forms by rule, a reviewer that
stopped gives no verdict, and the person's page is written by script and passes stop_page.py.

    python3 test_review_run.py
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import merge_findings as mf  # noqa: E402
import review_run  # noqa: E402
import stop_page  # noqa: E402

ISSUE = ".garura/project/issues/9"
WORK = ISSUE + "/context/review-work"
CODE = {"role": "code-reviewer", "job": "review", "status": "done", "says": "Read it all.", "findings": [
    {"severity": "Required", "kind": "correctness", "where": "src/book.py:42", "what": "a full day still gives a slot",
     "breaks": "fn-a criterion 1", "fix": "check the slot inside the transaction"}],
    "scan": [{"id": "S1", "real": False, "why": "a fixture"}]}
SECURITY = {"role": "security-auditor", "job": "review", "status": "done", "says": "Nothing to exploit.", "findings": []}
COVERAGE = {"role": "coverage-reviewer", "job": "review", "status": "done", "says": "One gap.",
            "criteria": [{"id": "fn-a/criterion-1", "covered": True}, {"id": "fn-a/never-1", "covered": False}],
            "findings": [{"severity": "Required", "kind": "edges", "where": "tests/test_book.py", "what": "no test books a slot twice",
                          "breaks": "fn-a never 1", "criterion": "fn-a/never-1", "fix": "add a test that books it twice"}]}


class ReviewRun(unittest.TestCase):
    def setUp(self):
        self.before = os.getcwd()
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        os.chdir(self.root)
        self.addCleanup(os.chdir, self.before)
        os.makedirs(WORK)

    def hand(self, *forms, at=None):
        at = at or time.time()
        with open(os.path.join(WORK, "handoffs.json"), "w", encoding="utf-8") as fh:
            json.dump({"forms": [dict(f, at=at) for f in forms], "settled": [], "pages": 0}, fh)

    def merged(self, *more):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mf.main(["merge", "--code", WORK + "/code.json", "--security", WORK + "/security.json", "--coverage", WORK + "/coverage.json",
                            "--floor", self.floor(), "--quality", self.quality(), "--criteria", "fn-a/criterion-1,fn-a/never-1", "--head", "abc1234",
                            "--reviewer-model", "sonnet", "--builder-model", "opus", "--issue", "9",
                            "--out", WORK + "/review.json", "--comment-out", WORK + "/comment.md", *more])
        return code, json.loads(out.getvalue())

    def floor(self):
        with open(WORK + "/floor.json", "w", encoding="utf-8") as fh:
            json.dump({"ok": True, "findings": []}, fh)
        return WORK + "/floor.json"

    def quality(self):
        with open(WORK + "/quality.json", "w", encoding="utf-8") as fh:
            json.dump({"findings": [], "errors": []}, fh)
        return WORK + "/quality.json"

    def test_S3_S4_each_reviewers_thin_form_becomes_its_report_and_the_verdict_is_decided_by_rule(self):
        self.hand(CODE, SECURITY, COVERAGE)
        out = review_run.reports(ISSUE)
        self.assertEqual((out["ok"], len(out["written"])), (True, 3), out)
        with open(WORK + "/code.json", encoding="utf-8") as fh:
            code = json.load(fh)
        self.assertEqual((code["findings"][0]["file"], code["findings"][0]["line"], code["findings"][0]["axis"]), ("src/book.py", 42, "correctness"))
        code_, result = self.merged()
        self.assertEqual((code_, result["verdict"]), (0, "changes-requested"), result)
        self.assertEqual(result["uncovered"], ["fn-a/never-1"])

    def test_S12_the_second_code_reviewer_is_told_apart_by_its_job(self):
        self.hand(CODE, dict(CODE, job="second-review", findings=[]), SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        with open(WORK + "/second.json", encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["findings"], [])
        with open(WORK + "/code.json", encoding="utf-8") as fh:
            self.assertEqual(len(json.load(fh)["findings"]), 1)

    def test_S7_a_reviewer_that_stopped_or_a_form_of_an_earlier_review_gives_no_verdict(self):
        self.hand(CODE, dict(SECURITY, status="stopped", says="the context tool could not run"), COVERAGE)
        out = review_run.reports(ISSUE)
        self.assertFalse(out["ok"])
        self.assertIn("security auditor could not review", out["plain"])
        self.assertFalse(os.path.exists(WORK + "/security.json"))
        self.hand(CODE, SECURITY, COVERAGE, at=time.time() - 600)
        review_run.reports(ISSUE)
        with open(WORK + "/inputs.json", "w", encoding="utf-8") as fh:
            json.dump({"review": {"round": "first"}}, fh)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mf.main(["merge", "--code", WORK + "/code.json", "--security", WORK + "/security.json", "--coverage", WORK + "/coverage.json",
                            "--floor", self.floor(), "--quality", self.quality(), "--head", "abc", "--inputs", WORK + "/inputs.json",
                            "--out", WORK + "/review.json", "--comment-out", WORK + "/comment.md"])
        self.assertEqual(code, 2)
        self.assertIn("earlier review", json.loads(out.getvalue())["error"])

    def test_S13_the_page_is_written_by_script_and_passes_the_check(self):
        self.hand(CODE, SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        self.merged()
        out = review_run.page(ISSUE, "9")
        with open(out["draft"], encoding="utf-8") as fh:
            text = fh.read()
        judged = stop_page.check(text, {}, self.root)
        self.assertEqual(judged["errors"], [])
        self.assertIn("asks for changes", text)
        self.assertIn("a full day still gives a slot", text)

    def test_defect_the_page_names_all_six_findings(self):
        whats = ["a full day still gives a slot", "a past day can be booked", "a cancelled visit keeps its slot", "the name is logged in clear",
                 "the list reads every slot one by one", "the button has no label"]
        found = [dict(CODE["findings"][0], what=what, severity=severity, where="src/book.py:%d" % n)
                 for n, (what, severity) in enumerate(zip(whats, ["Required"] * 4 + ["Optional"] * 2), 1)]
        self.hand(dict(CODE, findings=found), SECURITY, dict(COVERAGE, findings=[], criteria=[{"id": "fn-a/criterion-1", "covered": True},
                                                                                              {"id": "fn-a/never-1", "covered": True}]))
        review_run.reports(ISSUE)
        self.merged()
        with open(review_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            text = fh.read()
        for what in whats:
            self.assertIn(what, text)

    def test_defect_an_open_question_stands_on_the_review_page_in_full(self):
        import handoff
        path = ISSUE + "/context/grounding-questions.md"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(handoff.entry_of({"q": "Q1", "decides": "product", "question": "Is a late move counted like a late cancellation?", "propose": "No, a late move is free",
                                       "matters": "A patient could move a visit late and then cancel it in time.", "example": "A clinic counts both; an airline counts each change."},
                                      "review-work", "tech-lead", "the brief, which speaks of cancelling only"))
        self.hand(CODE, SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        self.merged()
        with open(review_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            text = fh.read()
        for part in ("Is a late move counted like a late cancellation?", "No, a late move is free", "the brief, which speaks of cancelling only",
                     "A patient could move a visit late and then cancel it in time.", "A clinic counts both; an airline counts each change."):
            self.assertIn(part.rstrip("."), text)
        self.assertNotIn("Also open", text)
        self.assertEqual(stop_page.check(text, stop_page.open_questions(path), self.root)["errors"], [])

    def drafted(self):
        with open(review_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            return fh.read()

    @staticmethod
    def read_as(text):
        """The words as a person reads them: what only escapes or marks code is left out."""
        return text.replace("\\", "").replace("`", "")

    def test_defect_a_finding_that_holds_code_gets_its_page(self):
        from test_manifest_support import as_written
        what = "handlers[name](request) is called for a name nobody checked"
        self.hand(dict(CODE, findings=[dict(CODE["findings"][0], what=what)]), SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        self.merged()
        text = self.drafted()
        self.assertEqual(stop_page.check(text, {}, self.root)["errors"], [])
        self.assertIn(what, self.read_as(text))
        as_written(self, text, what)
        os.remove(WORK + "/comment.md")  # a link under Full files that leads nowhere is still refused
        self.assertIn("comment.md leads to no file", " ".join(stop_page.check(text, {}, self.root)["errors"]))

    def test_defect_an_open_question_that_holds_code_gets_its_page(self):
        import handoff
        from test_manifest_support import as_written
        path = ISSUE + "/context/grounding-questions.md"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(handoff.entry_of({"q": "Q1", "decides": "product", "question": "May handlers[name](request) run for a name nobody checked?",
                                       "propose": "No", "matters": "Anyone could call anything.", "example": "A clinic; a shop."},
                                      "review-work", "tech-lead", "the brief"))
        self.hand(CODE, SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        self.merged()
        text = self.drafted()
        self.assertEqual(stop_page.check(text, stop_page.open_questions(path), self.root)["errors"], [])
        self.assertIn("May handlers[name](request) run", self.read_as(text))
        as_written(self, text, "May handlers[name](request) run")

    def test_defect_a_long_finding_still_open_stands_whole_on_the_page_of_the_next_review(self):
        what = "a full day still gives a slot " + " ".join("step%d" % n for n in range(1, 101))
        self.assertGreater(len(what), 400)
        found = dict(CODE, findings=[dict(CODE["findings"][0], what=what)])
        self.hand(found, SECURITY, COVERAGE)
        review_run.reports(ISSUE)
        self.merged()
        with open(WORK + "/comment.md", encoding="utf-8") as fh:
            last = mf.rr.newest_review([{"body": fh.read()}])["data"]  # what the next review knows of this one
        with open(WORK + "/inputs.json", "w", encoding="utf-8") as fh:
            json.dump({"criteria": [], "review": {"round": "again", "last_commit": "a" * 40, "last_id": last["last_id"],
                                                   "earlier": last["findings"], "settled": [], "changed": {}}}, fh)
        self.hand(dict(CODE, findings=[], earlier=[{"id": "F1", "fixed": False, "why": "still so"}]), SECURITY, dict(COVERAGE, findings=[]))
        review_run.reports(ISSUE)
        self.assertEqual(self.merged("--inputs", WORK + "/inputs.json")[0], 0)
        self.assertIn(what, self.drafted())

    def test_the_records_are_committed_alone_and_nothing_else(self):
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"]):
            subprocess.run(["git"] + args, check=True, capture_output=True)
        for path in ("src/a.py", ISSUE + "/evidence/review-work-1.md", ISSUE + "/review/accepted.md"):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("x\n")
        out = review_run.keep(ISSUE, "9")
        self.assertTrue(out["committed"], out)
        self.assertEqual(sorted(out["files"]), [ISSUE + "/evidence/review-work-1.md", ISSUE + "/review/accepted.md"])
        left = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
        self.assertIn("src/", left)
        self.assertEqual(review_run.keep(ISSUE, "9")["committed"], False)


if __name__ == "__main__":
    unittest.main()
