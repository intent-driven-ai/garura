#!/usr/bin/env python3
"""S7, S9, S15: each auditor hands in its own thin form, the verdict is decided from those forms by script, an auditor
that stopped leaves its lens incomplete, and the person's page is written by script and passes stop_page.py.

    python3 test_lens_run.py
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
import lens_run  # noqa: E402
import stop_page  # noqa: E402
import verdict  # noqa: E402

ISSUE = ".garura/project/issues/9"
WORK = ISSUE + "/context/validate-work"
PLAN = {"ok": True, "lenses": [{"lens": "functional", "run": False, "reason": "hidden tests are off"},
                               {"lens": "performance", "run": True, "agent": "performance-auditor"},
                               {"lens": "security", "run": True, "agent": "security-auditor"}]}
PERFORMANCE = {"role": "performance-auditor", "job": "audit", "status": "done", "says": "One budget is over.", "mode": "deep",
               "checks": [{"what": "p95 of GET /slots", "budget": "300 ms", "value": "420 ms", "status": "fail"}],
               "findings": [{"severity": "High", "where": "src/slots.py:12", "what": "every slot is read one by one", "breaks": "p95 of GET /slots",
                             "evidence": "measured", "fix": "read the day's slots in one query"}]}
SECURITY = {"role": "security-auditor", "job": "audit", "status": "done", "says": "Nothing to exploit.", "mode": "code", "findings": []}


class LensRun(unittest.TestCase):
    def setUp(self):
        self.before = os.getcwd()
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        os.chdir(self.root)
        self.addCleanup(os.chdir, self.before)
        os.makedirs(WORK)
        with open(WORK + "/lens-plan.json", "w", encoding="utf-8") as fh:
            json.dump(PLAN, fh)
        past = time.time() - 60
        os.utime(WORK + "/lens-plan.json", (past, past))

    def hand(self, *forms, at=None):
        with open(os.path.join(WORK, "handoffs.json"), "w", encoding="utf-8") as fh:
            json.dump({"forms": [dict(f, at=at or time.time()) for f in forms], "settled": [], "pages": 0}, fh)

    def collect(self):
        with contextlib.redirect_stdout(io.StringIO()):
            verdict.main(["collect", "--plan", WORK + "/lens-plan.json", "--audit", "performance=%s/audit-performance.json" % WORK,
                          "--audit", "security=%s/audit-security.json" % WORK, "--issue", "9", "--out", WORK + "/verdict.json", "--comment", WORK + "/comment.md"])
        with open(WORK + "/verdict.json", encoding="utf-8") as fh:
            return json.load(fh)

    def test_S7_S9_each_auditors_form_becomes_its_answer_and_the_verdict_is_decided_by_script(self):
        self.hand(PERFORMANCE, SECURITY)
        self.assertEqual(len(lens_run.reports(ISSUE)["written"]), 2)
        got = {l["lens"]: l["verdict"] for l in self.collect()["lenses"]}
        self.assertEqual(got, {"functional": "skipped", "performance": "fail", "security": "pass"})

    def test_S9_an_auditor_that_stopped_or_a_form_of_an_earlier_run_leaves_its_lens_incomplete(self):
        self.hand(PERFORMANCE, dict(SECURITY, status="stopped", says="no address was given"))
        out = lens_run.reports(ISSUE)
        self.assertIn("security auditor could not work", out["plain"])
        self.assertEqual({l["lens"]: l["verdict"] for l in self.collect()["lenses"]}["security"], "incomplete")
        self.hand(PERFORMANCE, SECURITY, at=time.time() - 600)
        lens_run.reports(ISSUE)
        self.assertEqual({l["lens"]: l["verdict"] for l in self.collect()["lenses"]}["performance"], "incomplete")

    def test_S15_the_page_is_written_by_script_and_passes_the_check(self):
        self.hand(PERFORMANCE, SECURITY)
        lens_run.reports(ISSUE)
        self.collect()
        with open(lens_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            text = fh.read()
        judged = stop_page.check(text, {}, self.root)
        self.assertEqual(judged["errors"], [])
        self.assertIn("performance: fail", text)

    def test_defect_an_open_question_stands_on_the_qa_page_in_full(self):
        import handoff
        path = ISSUE + "/context/grounding-questions.md"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(handoff.entry_of({"q": "Q1", "decides": "product", "question": "Is a late move counted like a late cancellation?", "propose": "No, a late move is free",
                                       "matters": "A patient could move a visit late and then cancel it in time.", "example": "A clinic counts both; an airline counts each change."},
                                      "validate-work", "tech-lead", "the brief, which speaks of cancelling only"))
        self.hand(PERFORMANCE, SECURITY)
        lens_run.reports(ISSUE)
        self.collect()
        with open(lens_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            text = fh.read()
        for part in ("Is a late move counted like a late cancellation?", "No, a late move is free", "the brief, which speaks of cancelling only",
                     "A patient could move a visit late and then cancel it in time.", "A clinic counts both; an airline counts each change."):
            self.assertIn(part.rstrip("."), text)
        self.assertNotIn("Also open", text)
        self.assertEqual(stop_page.check(text, stop_page.open_questions(path), self.root)["errors"], [])

    def test_defect_code_in_the_reason_of_a_lens_is_no_link_on_the_qa_page(self):
        from test_manifest_support import as_written
        why = "handlers[name](request) could not be reached without a sign-in"
        self.hand(PERFORMANCE, dict(SECURITY, skipped=why))
        lens_run.reports(ISSUE)
        self.collect()
        with open(lens_run.page(ISSUE, "9")["draft"], encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(stop_page.check(text, {}, self.root)["errors"], [])
        as_written(self, text, why)

    def test_the_records_are_committed_on_the_issues_branch_only(self):
        for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"],
                     ["commit", "-q", "--allow-empty", "-m", "start"]):
            subprocess.run(["git"] + args, check=True, capture_output=True)
        os.makedirs(ISSUE + "/evidence")
        with open(ISSUE + "/evidence/validate-work-1.md", "w", encoding="utf-8") as fh:
            fh.write("x\n")
        self.assertFalse(lens_run.keep(ISSUE, "9")["committed"])
        subprocess.run(["git", "checkout", "-q", "-b", "feature/9-x"], check=True)
        out = lens_run.keep(ISSUE, "9")
        self.assertEqual(out["files"], [ISSUE + "/evidence/validate-work-1.md"])


if __name__ == "__main__":
    unittest.main()
