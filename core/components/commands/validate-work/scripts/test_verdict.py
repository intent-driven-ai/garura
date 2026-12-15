#!/usr/bin/env python3
"""Tests of verdict.py: the verdict of each lens and overall, the comment, posting and the run record.

The tracker is never reached: a fake runner stands in for gh and glab.
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verdict as vd  # noqa: E402

FAILED_SCENARIO = {
    "feature": "fn-book", "title": "a booked slot is no longer offered", "status": "failed",
    "criteria": ["fn-book/criterion-2"], "lines": ["A booked slot is no longer offered to others."],
    "failed_step": {"n": 3, "of": 4, "kind": "failed", "step_id": "output-lacks",
                    "text": 'Then the output does not contain "10:00"',
                    "plain": "check that the text is not in what the last command printed",
                    "seen": "the output was: free slots 09:00 10:00"}}
BAD_STEP = {
    "feature": "fn-book", "title": "x", "status": "failed", "criteria": ["fn-book/never-1"], "lines": [""],
    "failed_step": {"n": 2, "of": 2, "kind": "not-in-library", "text": "Then the page looks right",
                    "plain": "the step matches no sentence of the step library", "seen": "it was not run"}}
FUNC_FAIL = {"verdict": "fail", "reason": "1 of 3 scenarios failed", "scenarios": [FAILED_SCENARIO],
             "untestable": [{"id": "fn-pay/never-1", "reason": "the payment provider has no test account yet"}]}
FUNC_PASS = {"verdict": "pass", "reason": "all 3 scenarios passed", "scenarios": [], "untestable": []}


def planned(*lenses, skipped=None):
    skipped = skipped or {}
    return {"lenses": [{"lens": l, "run": l not in skipped, "reason": skipped.get(l, ""),
                        "agent": None if l == "functional" else "%s-auditor" % l} for l in lenses]}


class TestLensVerdicts(unittest.TestCase):
    def test_S9_functional_takes_the_runner_verdict(self):
        self.assertEqual(vd.lens_verdict("functional", {"run": True}, FUNC_FAIL)[0], "fail")
        self.assertEqual(vd.lens_verdict("functional", {"run": True}, None)[0], "incomplete")

    def test_S11_performance_fails_on_a_measured_check_over_budget(self):
        audit = {"checks": [{"what": "API p95 for GET /slots", "value": "340 ms", "budget": "200 ms",
                             "source": "lab (k6, 3 runs)", "status": "fail"}]}
        v, why = vd.lens_verdict("performance", {"run": True}, audit)
        self.assertEqual(v, "fail")
        self.assertIn("340 ms against a budget of 200 ms", why)

    def test_S11_performance_with_nothing_measured_is_skipped_and_potential_impact_never_fails(self):
        audit = {"checks": [{"what": "LCP", "status": "not measured"}],
                 "not_checked": [{"what": "LCP", "why": "lighthouse is not installed"}],
                 "findings": [{"severity": "Critical", "evidence": "potential impact", "what": "big bundle"}]}
        v, why = vd.lens_verdict("performance", {"run": True}, audit)
        self.assertEqual(v, "skipped")
        self.assertIn("lighthouse is not installed", why)

    def test_S11_performance_passes_when_measured_and_within_budget(self):
        audit = {"checks": [{"what": "start-up", "value": "0.2 s", "budget": "0.5 s", "status": "pass"}]}
        self.assertEqual(vd.lens_verdict("performance", {"run": True}, audit)[0], "pass")

    def test_S9_accessibility_and_security_fail_only_on_proven_critical_or_high(self):
        high = {"findings": [{"severity": "High", "evidence": "measured"}], "mode": "deep"}
        manual = {"findings": [{"severity": "Critical", "evidence": "manual"},
                               {"severity": "Medium", "evidence": "measured"}], "mode": "quick"}
        self.assertEqual(vd.lens_verdict("security", {"run": True}, high)[0], "fail")
        self.assertEqual(vd.lens_verdict("accessibility", {"run": True}, manual)[0], "pass")
        self.assertEqual(vd.lens_verdict("accessibility", {"run": True}, {"skipped": "no screen"})[0], "skipped")

    def test_S5_a_lens_the_plan_skipped_keeps_its_reason(self):
        v, why = vd.lens_verdict("performance", {"run": False, "reason": "no number"}, None)
        self.assertEqual((v, why), ("skipped", "no number"))

    def test_S9_overall(self):
        L = lambda lens, v: {"lens": lens, "verdict": v}  # noqa: E731
        self.assertEqual(vd.overall([L("functional", "pass"), L("security", "fail")], True), "fail")
        self.assertEqual(vd.overall([L("functional", "incomplete"), L("security", "pass")], True), "incomplete")
        self.assertEqual(vd.overall([L("functional", "skipped"), L("security", "pass")], True), "incomplete")
        self.assertEqual(vd.overall([L("functional", "pass"), L("performance", "skipped")], True), "pass")
        self.assertEqual(vd.overall([L("performance", "skipped")], False), "skipped")


class Files(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, name, data):
        path = os.path.join(self.tmp, name)
        with open(path, "w") as fh:
            json.dump(data, fh)
        return path

    def collect(self, plan, functional, **audits):
        args = ["collect", "--plan", self.put("plan.json", plan), "--functional", self.put("f.json", functional),
                "--issue", "42", "--out", os.path.join(self.tmp, "verdict.json"),
                "--comment", os.path.join(self.tmp, "comment.md")]
        for lens, data in audits.items():
            args += ["--audit", "%s=%s" % (lens, self.put("audit-%s.json" % lens, data))]
        with redirect_stdout(io.StringIO()):
            vd.main(args)
        with open(os.path.join(self.tmp, "verdict.json")) as fh:
            return json.load(fh)


class TestComment(Files):
    def test_S8_a_failure_names_criterion_and_step_in_plain_words_and_points_to_fix_work(self):
        v = self.collect(planned("functional", "performance", skipped={"performance": "no number"}), FUNC_FAIL)
        text = v["comment"]
        self.assertIn("## QA verdict for #42: fail", text)
        self.assertIn("`fn-book/criterion-2` \"A booked slot is no longer offered to others.\": step 3 of 4 "
                      "(check that the text is not in what the last command printed) failed", text)
        self.assertIn("/fix-work #42", text)
        self.assertNotIn('does not contain "10:00"', text)  # the eval's exact check stays hidden
        self.assertIn("`fn-pay/never-1`: the payment provider has no test account yet", text)
        self.assertIn("| Performance | skipped | no number |", text)

    def test_S8_a_step_not_in_the_library_asks_for_a_person_not_fix_work(self):
        func = dict(FUNC_FAIL, scenarios=[BAD_STEP], untestable=[])
        text = self.collect(planned("functional"), func)["comment"]
        self.assertIn("the eval needs a person, because step 2 of 2 was not run", text)
        self.assertNotIn("/fix-work", text)

    def test_S16_a_lens_a_person_turned_off_is_named_and_not_waited_for(self):
        plan = planned("functional", "security", skipped={"functional": "not run: hidden tests are off at light"})
        self.assertEqual(self.collect(plan, None, security={"findings": []})["overall"], "incomplete")
        plan["lenses"][0]["turned_off"] = True
        v = self.collect(plan, None, security={"findings": []})
        self.assertEqual(v["overall"], "pass")
        self.assertIn("| Functional (hidden eval) | skipped | not run: hidden tests are off at light |", v["comment"])

    def test_S16_a_pass_says_what_was_checked_and_what_was_not(self):
        plan = planned("functional", "security", skipped={"functional": "not run: hidden tests are off at light"})
        plan["lenses"][0]["turned_off"] = True
        plan["not_planned"] = [{"lens": "performance", "why": "CONSTRAINTS.md sets no check for it"}]
        text = self.collect(plan, None, security={"findings": []})["comment"]
        self.assertIn("## QA verdict for #42: pass, for what was checked\n", text)
        self.assertIn("**Checked:** security.\n**Not checked:** what each feature does, by hidden tests the builder never saw (not run: "
                      "hidden tests are off at light); speed and size (CONSTRAINTS.md sets no check for it).", text)
        whole = self.collect(planned("functional"), FUNC_PASS)["comment"]
        self.assertIn("## QA verdict for #42: pass\n", whole)
        self.assertNotIn("Not checked", whole)

    def own(self, verdict, reason, tail=""):
        plan = planned("functional", "own-tests", skipped={"functional": "not run: hidden tests are off at light"})
        plan["lenses"][0]["turned_off"] = True
        path = self.put("own.json", {"verdict": verdict, "reason": reason, "command": "npm test", "tail": tail})
        args = ["collect", "--plan", self.put("plan.json", plan), "--functional", "none.json", "--own-tests", path, "--issue", "42",
                "--out", os.path.join(self.tmp, "v.json"), "--comment", os.path.join(self.tmp, "c.md")]
        with redirect_stdout(io.StringIO()):
            vd.main(args)
        with open(os.path.join(self.tmp, "v.json")) as fh:
            return json.load(fh)

    def test_S18_the_projects_own_tests_are_named_as_such_and_decide_the_verdict(self):
        v = self.own("pass", "the project's own tests (`npm test`), not the hidden ones pass")
        self.assertEqual(v["overall"], "pass")
        self.assertIn("| The project's own tests | pass |", v["comment"])
        self.assertIn("**Checked:** the project's own tests, the ones written with the code, run once.", v["comment"])
        self.assertIn("pass, for what was checked", v["comment"])
        v = self.own("fail", "they fail", "1 failed: books twice")
        self.assertEqual(v["overall"], "fail")
        self.assertIn("1 failed: books twice", v["comment"])
        self.assertIn("/fix-work #42", v["comment"])

    def test_S18_beside_another_lens_a_failing_own_suite_fails_the_whole_and_a_green_one_is_counted_as_its_own(self):
        plan = planned("functional", "own-tests", "security", skipped={"functional": "not run: hidden tests are off at light"})
        plan["lenses"][0]["turned_off"] = True
        for result, whole, words in (({"verdict": "fail", "reason": "they fail", "command": "npm test"}, "fail", "/fix-work #42"),
                                     ({"verdict": "pass", "passed": 12, "reason": "the project's own tests, 12 passed", "command": "npm test"},
                                      "pass", "**Checked:** the project's own tests, 12 passed (the ones written with the code, run once); security.")):
            args = ["collect", "--plan", self.put("plan.json", plan), "--own-tests", self.put("own.json", result), "--audit",
                    "security=" + self.put("sec.json", {"findings": []}), "--issue", "42", "--out", os.path.join(self.tmp, "v.json"),
                    "--comment", os.path.join(self.tmp, "c.md")]
            with redirect_stdout(io.StringIO()):
                vd.main(args)
            with open(os.path.join(self.tmp, "v.json")) as fh:
                v = json.load(fh)
            self.assertEqual(v["overall"], whole)
            self.assertIn(words, v["comment"])
            self.assertIn("by hidden tests the builder never saw (not run", v["comment"])

    def test_S9_a_result_of_an_earlier_run_is_no_result_of_this_one(self):
        functional, audit = self.put("func.json", FUNC_PASS), self.put("sec.json", {"findings": []})
        for path in (functional, audit):
            os.utime(path, (1000, 1000))
        with redirect_stdout(io.StringIO()):
            vd.main(["collect", "--plan", self.put("plan.json", planned("functional", "security")), "--functional", functional, "--audit",
                     "security=" + audit, "--issue", "42", "--out", os.path.join(self.tmp, "v.json"), "--comment", os.path.join(self.tmp, "c.md")])
        with open(os.path.join(self.tmp, "v.json")) as fh:
            v = json.load(fh)
        self.assertEqual((v["overall"], [l["verdict"] for l in v["lenses"]]), ("incomplete", ["incomplete", "incomplete"]))

    def test_the_whole_verdict_is_kept_for_the_sign_off_with_no_run_record(self):
        issue = os.path.join(self.tmp, "42")
        vd.keep_overall(issue, "## QA verdict for #42: pass, for what was checked\n\n**Not checked:** security (no row).\n")
        self.assertEqual(vd.read_json(os.path.join(issue, "checkpoint", "validate-work.json"))["not_checked"], "security (no row).")
        vd.keep_overall(issue, "## QA verdict for #42: pass\n\nAll good.\n")
        self.assertIsNone(vd.read_json(os.path.join(issue, "checkpoint", "validate-work.json"))["not_checked"])
        self.assertEqual(vd.read_json(os.path.join(issue, "checkpoint", "validate-work.json"))["overall"], "pass")

    def test_S9_one_verdict_per_lens_and_overall_with_findings_worst_first(self):
        sec = {"mode": "code", "findings": [
            {"severity": "Low", "evidence": "measured", "where": "a.py:1", "what": "verbose error", "fix": "trim"},
            {"severity": "High", "evidence": "measured", "where": "b.py:9", "what": "SQL built from input",
             "fix": "use a parameter"}]}
        v = self.collect(planned("functional", "security"), FUNC_PASS, security=sec)
        self.assertEqual([(l["lens"], l["verdict"]) for l in v["lenses"]],
                         [("functional", "pass"), ("security", "fail")])
        self.assertEqual(v["overall"], "fail")
        self.assertLess(v["comment"].index("High at b.py:9"), v["comment"].index("Low at a.py:1"))

    def test_S9_an_auditor_answer_that_cannot_be_read_is_incomplete(self):
        path = os.path.join(self.tmp, "bad.json")
        with open(path, "w") as fh:
            fh.write("not json")
        args = ["collect", "--plan", self.put("plan.json", planned("security")), "--audit", "security=%s" % path,
                "--issue", "42", "--out", os.path.join(self.tmp, "v.json"), "--comment", os.path.join(self.tmp, "c.md")]
        with redirect_stdout(io.StringIO()):
            vd.main(args)
        with open(os.path.join(self.tmp, "v.json")) as fh:
            self.assertEqual(json.load(fh)["lenses"][0]["verdict"], "incomplete")


class FakeRunner:
    def __init__(self, pr=None):
        self.seen, self.pr = [], pr

    def __call__(self, argv):
        self.seen.append(argv)
        if argv[1:3] in (["pr", "view"], ["mr", "view"]):
            return (0, json.dumps(self.pr), "") if self.pr else (1, "", "no pull requests found")
        return 0, "", ""


class TestPost(unittest.TestCase):
    def test_S10_with_the_stop_on_nothing_is_posted_without_a_plain_yes(self):
        run = FakeRunner()
        for reply in (None, "sounds good", "whatever you think"):
            r = vd.post(vd.AdapterClient("github", run), "body", "42", "feature/42-x", "on", reply)
            self.assertFalse(r["posted"])
        self.assertEqual(run.seen, [])

    def test_S10_with_a_plain_yes_it_posts_and_with_the_stop_off_it_records_the_skip(self):
        run = FakeRunner()
        r = vd.post(vd.AdapterClient("github", run), "body", "42", "feature/42-x", "on", "Yes, post it.")
        self.assertEqual((r["posted"], r["on"], r["stop"]), (True, "issue", "asked"))
        r = vd.post(vd.AdapterClient("github", run), "body", "42", "feature/42-x", "off")
        self.assertEqual(r["stop"], "skipped")

    def test_S9_one_comment_on_the_open_pull_request_through_the_adapter_verbs(self):
        run = FakeRunner(pr={"number": 7, "state": "OPEN", "url": "u"})
        r = vd.post(vd.AdapterClient("github", run), "body", "42", "feature/42-x", "off")
        self.assertEqual((r["on"], r["number"]), ("pr", 7))
        self.assertEqual(run.seen[0][:4], ["gh", "pr", "view", "feature/42-x"])
        self.assertEqual(run.seen[1][:4], ["gh", "pr", "comment", "7"])
        self.assertEqual(len(run.seen), 2)

    def test_S9_merged_work_gets_the_comment_on_the_issue_and_gitlab_uses_its_verbs(self):
        run = FakeRunner(pr={"iid": 7, "state": "merged"})
        r = vd.post(vd.AdapterClient("gitlab", run), "body", "42", "main", "off")
        self.assertEqual((r["on"], r["number"]), ("issue", 42))
        self.assertEqual(run.seen[-1][:4], ["glab", "issue", "note", "42"])

    def test_S9_a_host_that_does_not_answer_is_named_and_nothing_is_posted(self):
        def down(argv):
            return 1, "", "HTTP 502"
        r = vd.post(vd.AdapterClient("github", down), "body", "42", "feature/42-x", "off")
        self.assertEqual((r["ok"], r["posted"]), (False, False))
        self.assertIn("HTTP 502", r["reason"])

    def test_S9_nothing_to_post_on(self):
        r = vd.post(vd.AdapterClient("github", FakeRunner()), "body", "_unfiled", "main", "off")
        self.assertFalse(r["posted"])
        self.assertIn("no open pull request", r["reason"])


class TestRecord(Files):
    def test_S12_every_run_writes_its_run_record_and_status(self):
        v = self.collect(planned("functional", "accessibility", skipped={"accessibility": "the product has no screen"}),
                         FUNC_PASS)
        self.assertEqual(v["overall"], "pass")
        issue = os.path.join(self.tmp, "issues", "42")
        posted = self.put("posted.json", {"posted": True, "on": "pr", "number": 7, "stop": "skipped"})
        with redirect_stdout(io.StringIO()):
            vd.main(["record", "--verdict", os.path.join(self.tmp, "verdict.json"), "--issue-dir", issue,
                     "--time", "20261212-1030", "--read", "the eval, CONSTRAINTS.md", "--posted", posted])
        with open(os.path.join(issue, "evidence", "validate-work-20261212-1030.md")) as fh:
            text = fh.read()
        self.assertIn("Overall verdict: pass.", text)
        self.assertIn("- Accessibility: skipped. the product has no screen", text)
        self.assertIn("Posted as one comment on the pull request #7. The person's stop was skipped.", text)
        with open(os.path.join(issue, "checkpoint", "validate-work.json")) as fh:
            self.assertEqual(json.load(fh)["step"], "recorded")


if __name__ == "__main__":
    unittest.main()
