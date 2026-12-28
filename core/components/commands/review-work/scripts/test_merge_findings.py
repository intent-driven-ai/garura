#!/usr/bin/env python3
"""Tests for merge_findings.py: the scan is a hint (S14), tests (S15), a second review (S16), what a
person accepted (S17), the verdict rule (S4), one post per commit and never a merge (S5),
GitHub and GitLab (S6), no verdict without every report (S7), the reviewer model (S8) and one
finding per problem (S9). The tracker is a fake runner. Run: python3 test_merge_findings.py"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import merge_findings as mf  # noqa: E402

HEAD = "a1b2c3d4e5f6a7b8c9d0"
CLEAN_COVERAGE = {"criteria": [{"id": "fn-a/criterion-1", "covered": True, "tests": ["t1"]},
                               {"id": "fn-a/never-1", "covered": True, "tests": ["t2"]}],
                  "findings": []}


class Runner:
    """A fake host: records every command and answers with exit 0."""

    def __init__(self, code=0):
        self.calls, self.code = [], code

    def __call__(self, argv):
        self.calls.append(argv)
        return self.code, "", "" if self.code == 0 else "refused"


class Merge(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def put(self, name, data):
        path = os.path.join(self.d, name)
        with open(path, "w") as fh:
            json.dump(data, fh)
        return path

    def merge(self, code=None, security=None, coverage=None, floor=None, floor_exit=0, quality=None,
              criteria="fn-a/criterion-1,fn-a/never-1", reviewer="sonnet", builder="opus", skip=(), more=()):
        reports = {"code": code or {"findings": []}, "security": security or {"findings": []},
                   "coverage": coverage or CLEAN_COVERAGE, "floor": floor or {"ok": True, "findings": []},
                   "quality": quality or {"findings": [], "errors": []}}
        args = ["merge"]
        for name, data in reports.items():
            path = os.path.join(self.d, "missing-%s.json" % name) if name in skip else self.put(name + ".json", data)
            args += ["--" + name, path]
        args += ["--floor-exit", str(floor_exit), "--criteria", criteria, "--head", HEAD,
                 "--reviewer-model", reviewer, "--builder-model", builder,
                 "--out", os.path.join(self.d, "review.json"), "--comment-out", os.path.join(self.d, "comment.md")] + list(more)
        out = io.StringIO()
        with redirect_stdout(out):
            code_ = mf.main(args)
        return code_, json.loads(out.getvalue())

    def comment(self):
        with open(os.path.join(self.d, "comment.md")) as fh:
            return fh.read()

    # S12 -------------------------------------------------------------------------------------
    def depth(self, level):
        return ["--depth-file", self.put("depth.json", {"depth": level, "highest": level, "parts": {}})]

    def test_S12_light_needs_one_reviewer_and_says_what_nobody_looked_at(self):
        """S12: at light there is no security or coverage report, and the comment says so."""
        code, r = self.merge(skip=("security", "coverage"), more=self.depth("light"))
        self.assertEqual((code, r["verdict"], r["uncovered"]), (0, "approve", []))
        self.assertIn("one code reviewer on sonnet", self.comment())
        self.assertIn("No one audited its security apart", self.comment())
        self.assertNotIn("has a test.", self.comment())
        self.assertEqual(self.merge(skip=("security",), more=self.depth("standard"))[0], 2)

    def test_S7_an_answer_of_an_earlier_review_is_no_answer_of_this_one(self):
        inputs = self.put("inputs.json", {"review": {"round": "first"}, "criteria": []})
        for name in ("code", "security", "coverage", "floor", "quality"):
            def old(path, name=name):
                os.utime(os.path.join(self.d, name + ".json"), (1000, 1000))
                return real(path)
            real, mf.age_of = mf.age_of, old
            try:
                code, r = self.merge(more=["--inputs", inputs])
            finally:
                mf.age_of = real
            self.assertEqual((code, r["verdict"]), (2, None), name)
            self.assertIn("earlier review", r["error"])
        self.assertEqual(self.merge(more=["--inputs", inputs])[0], 0)

    def decided(self, **more):
        """A light review whose task 3 is risky, as depth.py decides it."""
        values = {"checks.code-reviewers": {"value": "1", "now": "3", "from": "the depth", "parts": {"2": "1", "3": "3"}}}
        values.update(more)
        return ["--depth-file", self.put("depth.json", {"depth": "light", "highest": "standard", "parts": {"2": "light", "3": "standard"},
                                                        "settings": values})]

    def test_S12_at_light_two_reviewers_read_only_the_risky_task_and_the_comment_says_so(self):
        os.makedirs(os.path.join(self.d, "risky"))
        self.put("risky/inputs.json", {"criteria": ["fn-a/never-1"]})
        only = {"criteria": [{"id": "fn-a/never-1", "covered": False, "why": "nothing checks it"}], "findings": []}
        more = self.decided() + ["--inputs", self.put("inputs.json", {"review": {"round": "first"}})]
        code, r = self.merge(coverage=only, more=more)
        self.assertEqual((code, r["verdict"], r["uncovered"]), (0, "changes-requested", ["fn-a/never-1"]), r)
        self.assertIn("read only what is risky in it: task 3", self.comment())
        self.assertEqual(self.merge(skip=("security",), more=more)[0], 2)

    def test_S4_with_the_quality_guard_off_the_comment_says_nobody_looked_and_it_is_owed(self):
        off = {"checks.quality-guard": {"value": "off", "now": "off", "from": "you set it", "parts": {}},
               "checks.code-reviewers": {"value": "1", "now": "1", "from": "the depth", "parts": {}}}
        code, r = self.merge(skip=("floor",), more=self.decided(**off))
        self.assertEqual((code, r["verdict"]), (0, "approve"), r)
        text = self.comment()
        self.assertIn("### Not checked, and owed\n\n- The quality guard was off", text)
        self.assertNotIn("the quality bar holds", text)
        self.assertEqual(mf.rr.guard_off([{"body": text}]), mf.rr.GUARD_OFF)
        self.assertEqual(self.merge(skip=("floor",))[0], 2)  # on, a guard that did not run gives no verdict
        self.merge()
        self.assertIsNone(mf.rr.guard_off([{"body": self.comment()}], {"checks": {"quality-guard": "off"}}))

    def test_S12_the_number_of_reviewers_a_person_set_is_what_the_verdict_waits_for(self):
        for count, missing in (("1", ("security", "coverage")), ("3", ())):
            given = {"checks.code-reviewers": {"value": count, "now": count, "from": "you set it", "parts": {"2": count, "3": count}}}
            self.assertEqual(self.merge(skip=missing, more=self.decided(**given))[0], 0, count)
        given["checks.code-reviewers"].update(value="4", now="4", parts={"2": "4", "3": "4"})
        self.assertEqual(self.merge(more=self.decided(**given))[0], 2)  # no second reviewer's report

    def test_S12_deep_needs_a_second_reviewer_on_a_third_model(self):
        """S12: the second reviewer's finding counts, and its verdict is named."""
        second = self.put("second.json", {"findings": [{"severity": "Required", "file": "a.py", "line": 3,
                                                        "what": "the empty list crashes"}]})
        self.assertEqual(self.merge(more=self.depth("deep"))[0], 2)
        self.assertEqual(self.merge(more=self.depth("deep") + ["--second", second, "--second-model", "sonnet"])[0], 2)
        code, r = self.merge(more=self.depth("deep") + ["--second", second, "--second-model", "third"])
        self.assertEqual((code, r["verdict"]), (0, "changes-requested"))
        self.assertIn("A second code reviewer, on third, asks for changes", self.comment())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(mf.main(["models", "--reviewer", "a", "--builder", "b", "--second", "b"]), 1)
            self.assertEqual(mf.main(["models", "--reviewer", "a", "--builder", "b", "--second", "c"]), 0)

    # S4 --------------------------------------------------------------------------------------
    def test_S4_clean_reports_approve(self):
        """S4: no must-fix finding, no floor hit and every criterion covered: approve."""
        code, r = self.merge(code={"findings": [{"severity": "Nit", "file": "a.py", "line": 3, "what": "rename x"}]})
        self.assertEqual((code, r["verdict"]), (0, "approve"))
        self.assertIn("## Review: approved", self.comment())
        self.assertIn("Small points (Nit)", self.comment())

    def test_S4_required_finding_requests_changes(self):
        """S4: one Required finding is enough to request changes."""
        _, r = self.merge(code={"findings": [{"severity": "Required", "axis": "correctness", "file": "a.py",
                                              "line": 9, "what": "empty list crashes", "fix": "return []"}]})
        self.assertEqual(r["verdict"], "changes-requested")
        self.assertIn("1 problem must be fixed", self.comment())

    def test_S4_security_high_is_required(self):
        """S4: the security auditor's High becomes Required and requests changes; Medium does not."""
        _, r = self.merge(security={"lens": "security", "findings": [{"severity": "Medium", "where": "b.py:1", "what": "verbose error"}]})
        self.assertEqual(r["verdict"], "approve")
        _, r = self.merge(security={"lens": "security", "findings": [{"severity": "High", "where": "b.py:4",
                                                  "what": "SQL built from input", "exploit": "read every record",
                                                  "evidence": "confirmed", "fix": "bind the value"}]})
        self.assertEqual(r["verdict"], "changes-requested")
        self.assertIn("An attacker could read every record", self.comment())

    def test_S4_floor_guard_hit_requests_changes(self):
        """S4: a floor-guard hit requests changes on its own."""
        _, r = self.merge(floor={"ok": False, "findings": [{"move": 3, "name": "silence", "file": "a.py",
                                                            "line": 2, "text": "x = f()  # noqa"}]}, floor_exit=1)
        self.assertEqual(r["verdict"], "changes-requested")
        self.assertIn("a checker was silenced", self.comment())

    def test_S4_uncovered_criterion_requests_changes(self):
        """S4: a promised criterion the coverage reviewer does not call covered requests changes."""
        cov = {"criteria": [{"id": "fn-a/criterion-1", "covered": True}], "findings": []}
        _, r = self.merge(coverage=cov)
        self.assertEqual(r["verdict"], "changes-requested")
        self.assertEqual(r["uncovered"], ["fn-a/never-1"])
        self.assertIn("Promised, but no test checks it", self.comment())

    def test_S14_a_scan_match_alone_is_worth_a_look_and_p4_is_left_out(self):
        """S14: a P1 match no reviewer reported blocks nothing; P4 never reaches the review."""
        q = {"errors": [], "findings": [{"standard_id": "DEBT-01", "severity": "P4", "file": "a.py", "line": 1, "evidence": "TODO"}]}
        _, r = self.merge(quality=q)
        self.assertEqual((r["verdict"], sum(r["counts"].values())), ("approve", 0))
        q["findings"].append({"standard_id": "SEC-19", "severity": "P1", "file": "c.py", "line": 5, "evidence": "token = 'abcdefgh'"})
        _, r = self.merge(quality=q)
        self.assertEqual((r["verdict"], sum(r["counts"].values())), ("approve", 0))
        self.assertIn("### Worth a look", self.comment())
        self.assertIn("SEC-19 (P1) matched `token = 'abcdefgh'` at `c.py:5`", self.comment())

    def test_S14_a_reviewer_who_reports_the_same_place_makes_it_count_with_their_label(self):
        """S14: the match joins the reviewer's finding and never changes its label."""
        q = {"errors": [], "findings": [{"standard_id": "SEC-19", "severity": "P1", "file": "c.py", "line": 5, "evidence": "tok"}]}
        for label, verdict in (("Required", "changes-requested"), ("Optional", "approve")):
            _, r = self.merge(quality=q, code={"findings": [{"severity": label, "file": "c.py", "line": 6,
                                                             "what": "a live key is written in the code"}]})
            self.assertEqual((r["verdict"], r["counts"][label]), (verdict, 1))
            self.assertIn("found by the code reviewer and the mechanical scan", self.comment())
            self.assertNotIn("### Worth a look", self.comment())

    def test_S14_a_match_a_reviewer_dismissed_is_only_counted(self):
        q = {"errors": [], "findings": [{"standard_id": "SEC-06", "severity": "P1", "file": "c.py", "line": 5, "evidence": "upload"}]}
        _, r = self.merge(quality=q, code={"findings": [], "scan": [{"id": "S1", "real": False, "why": "a field name"}]})
        self.assertEqual(r["verdict"], "approve")
        self.assertNotIn("SEC-06", self.comment())
        self.assertIn("looked at 1 other rule's matches and dismissed it", self.comment())

    def test_S14_a_match_of_a_path_alone_says_nothing_about_a_place(self):
        q = {"errors": [], "findings": [{"standard_id": "CODE-03", "severity": "P2", "file": "c.py", "line": 1, "evidence": "c.py"}]}
        self.merge(quality=q, code={"findings": [{"severity": "Optional", "file": "c.py", "line": 1, "what": "rename it"}]})
        self.assertNotIn("mechanical scan", self.comment())

    # S15 -------------------------------------------------------------------------------------
    WEAK = {"severity": "Required", "axis": "tests", "file": "tests/test_a.py", "line": 9,
            "what": "the test stays green when the lock is deleted", "fix": "add a test with two threads"}

    def test_S15_a_test_finding_with_no_criterion_is_optional(self):
        """S15: a test that could be stronger, or a case no page names, never blocks."""
        _, r = self.merge(code={"findings": [self.WEAK]})
        self.assertEqual((r["verdict"], r["counts"]["Optional"]), ("approve", 1))
        self.assertIn("Not a must-fix: it names no acceptance criterion", self.comment())

    def test_S15_a_test_finding_for_a_criterion_with_no_test_is_required(self):
        """S15: it names a promised criterion, and no report says a test covers it."""
        light = self.depth("light")
        _, r = self.merge(code={"findings": [dict(self.WEAK, criterion="fn-a/never-1")]}, skip=("security", "coverage"), more=light)
        self.assertEqual((r["verdict"], r["counts"]["Required"]), ("changes-requested", 1))
        _, r = self.merge(code={"findings": [dict(self.WEAK, criterion="fn-z/never-9")]}, skip=("security", "coverage"), more=light)
        self.assertEqual(r["verdict"], "approve")
        self.assertIn("fn-z/never-9 is not a criterion this change promises", self.comment())

    def test_S15_the_coverage_report_says_whether_the_criterion_has_a_test(self):
        """S15: covered by the coverage reviewer's report: Optional; not covered: one must-fix, not two."""
        code = {"findings": [dict(self.WEAK, criterion="fn-a/never-1")]}
        _, r = self.merge(code=code)
        self.assertEqual(r["verdict"], "approve")
        _, r = self.merge(code=code, coverage={"criteria": [{"id": "fn-a/criterion-1", "covered": True},
                                                            {"id": "fn-a/never-1", "covered": False}], "findings": []})
        self.assertEqual((r["must_fix"], r["counts"]["Required"]), (["F1"], 1))

    def test_S15_a_coverage_finding_without_a_criterion_is_optional_even_when_called_critical(self):
        cov = dict(CLEAN_COVERAGE, findings=[{"severity": "Critical", "kind": "concurrency", "file": "tests/t.py",
                                              "what": "nothing tests two people at once", "fix": "add one"}])
        self.assertEqual(self.merge(coverage=cov)[1]["verdict"], "approve")
        red = dict(CLEAN_COVERAGE, findings=[{"severity": "Critical", "kind": "suite", "file": "", "what": "the suite fails"}])
        self.assertEqual(self.merge(coverage=red)[1]["verdict"], "changes-requested")

    def test_S15_a_defect_whose_words_mention_tests_is_still_a_defect(self):
        """S15: only a finding that asks for a test and nothing else is about a test."""
        for item in ({"what": "a full day returns a taken slot, and no test catches it", "fix": "check the slot in the transaction"},
                     {"what": "the total is wrong for an empty cart", "fix": "add a guard and a test for the empty cart"},
                     {"what": "two people can book the last slot, and nothing tests it", "fix": "add a test and take the lock"}):
            _, r = self.merge(code={"findings": [dict(item, severity="Required", axis="correctness", file="a.py", line=3)]})
            self.assertEqual(r["verdict"], "changes-requested", item)

    def test_S15_the_reviews_of_the_first_end_to_end_run_hold_no_must_fix(self):
        """The eight findings that stopped correct, tested code from merging: each asks for a stronger test,
        and none names a criterion left without one."""
        with open(os.path.join(HERE, "fixtures", "clinic_book_reviews.json")) as fh:
            for review in json.load(fh):
                _, r = self.merge(code={"findings": review["findings"]}, quality={"errors": [], "findings": review["scan"]},
                                  skip=("security", "coverage"), more=self.depth("light"))
                self.assertEqual((r["verdict"], r["must_fix"]), ("approve", []))
                self.assertGreaterEqual(r["counts"]["Optional"], 1)

    # S16 -------------------------------------------------------------------------------------
    def second(self, earlier=(), settled=(), changed=None, criteria=(), last_id=3, **kw):
        path = self.put("inputs.json", {"criteria": list(criteria), "review": {
            "round": "again", "last_commit": "e" * 40, "last_id": last_id, "earlier": list(earlier),
            "settled": list(settled), "changed": changed}})
        return self.merge(more=["--inputs", path, "--issue", "12"], **kw)

    OLD = {"id": "F1", "severity": "Required", "file": "a.py", "line": 9, "what": "empty list crashes the report",
           "fix": "return []", "sources": ["code-reviewer"]}

    def test_S16_each_earlier_finding_is_fixed_or_not(self):
        """S16: the comment says which earlier findings are fixed, which are not and what is new."""
        new = {"severity": "Required", "axis": "correctness", "file": "b.py", "line": 4, "what": "the refund is paid twice"}
        _, r = self.second([self.OLD, dict(self.OLD, id="F2", file="c.py", what="the key is logged")], changed={"b.py": [[1, 8]]},
                           code={"findings": [new], "earlier": [{"id": "F1", "fixed": True}, {"id": "F2", "fixed": False, "why": "still logged"}]})
        self.assertEqual((r["fixed"], sorted(r["must_fix"])), (["F1"], ["F2", "F4"]))
        text = self.comment()
        for part in ("- Fixed: F1 (`a.py:9`)", "- Not fixed: F2 (`c.py:9`)", "- New: F4", "Not fixed since the last review: still logged"):
            self.assertIn(part, text)

    def test_S16_all_fixed_approves(self):
        _, r = self.second([self.OLD], changed={"a.py": [[9, 10]]}, code={"findings": [], "earlier": [{"id": "F1", "fixed": True}]})
        self.assertEqual(r["verdict"], "approve")

    def test_S16_a_finding_no_reviewer_answered_is_not_fixed(self):
        _, r = self.second([self.OLD], changed={"a.py": [[9, 10]]})
        self.assertEqual((r["verdict"], r["must_fix"]), ("changes-requested", ["F1"]))
        self.assertIn("no reviewer said whether it is fixed", self.comment())

    def test_S16_a_new_finding_on_unchanged_lines_was_missed_last_time(self):
        """S16: Optional and marked, unless it is Critical."""
        late = {"severity": "Required", "axis": "correctness", "file": "b.py", "line": 80, "what": "the refund is paid twice"}
        _, r = self.second(changed={"b.py": [[1, 8]]}, code={"findings": [late]})
        self.assertEqual((r["verdict"], r["counts"]["Optional"]), ("approve", 1))
        self.assertIn("Missed last time", self.comment())
        _, r = self.second(changed={"b.py": [[1, 8]]}, code={"findings": [dict(late, severity="Critical")]})
        self.assertEqual(r["verdict"], "changes-requested")
        _, r = self.second(changed={"b.py": [[70, 80]]}, code={"findings": [late]})
        self.assertEqual(r["verdict"], "changes-requested")

    def test_S16_a_deeper_review_says_so_and_keeps_ids_and_labels(self):
        """S16: the whole change was read, so a finding on old lines keeps its label, and F1 stays F1."""
        late = {"severity": "Required", "axis": "correctness", "file": "b.py", "line": 80, "what": "the refund is paid twice"}
        path = self.put("inputs.json", {"criteria": [], "not_reviewed": "2 files of the Garura install are not reviewed", "review": {
            "round": "again", "last_commit": "e" * 40, "last_id": 3, "earlier": [self.OLD], "settled": [], "changed": None,
            "deeper": {"from": "light", "to": "standard"}}})
        _, r = self.merge(more=["--inputs", path], code={"findings": [late, dict(self.OLD, axis="correctness")]})
        self.assertEqual(r["must_fix"], ["F1", "F4"])
        self.assertIn("The last review was at the light depth and this one is at standard, so the whole change was read", self.comment())
        self.assertIn("2 files of the Garura install are not reviewed.", self.comment())

    def test_S16_a_lowered_bar_a_reviewer_also_saw_keeps_its_move(self):
        """S16: so the next review and fix-work know which weakening it was."""
        floor = {"ok": False, "findings": [{"move": 2, "file": "tests/test_a.py", "line": 0, "text": "9 assertion lines removed, 0 added"}]}
        self.merge(floor=floor, floor_exit=1, code={"findings": [{"severity": "Critical", "file": "tests/test_a.py", "line": 5,
                                                                  "what": "The change deletes the tests of test_a."}]})
        f = mf.rr.newest_review([{"body": self.comment()}])["data"]["findings"][0]
        self.assertEqual((f["id"], f["move"], f["sources"]), ("F1", 2, ["code-reviewer", "floor-guard"]))

    def test_S16_an_earlier_finding_reported_again_is_not_a_new_one(self):
        again = {"severity": "Required", "axis": "correctness", "file": "a.py", "line": 11, "what": "an empty list still crashes the report"}
        _, r = self.second([self.OLD], changed={"a.py": [[9, 12]]}, code={"findings": [again]})
        self.assertEqual(r["must_fix"], ["F1"])
        self.assertEqual(sum(r["counts"].values()), 1)

    def test_S16_the_floor_guard_and_the_coverage_report_answer_for_their_own(self):
        floor = {"id": "F1", "severity": "Required", "file": "a.py", "line": 2, "what": "a checker was silenced: `x  # noqa`",
                 "move": 3, "sources": ["floor-guard"]}
        bare = {"id": "F2", "severity": "Required", "criterion": "fn-a/never-1", "what": "no test", "bare": True, "sources": ["coverage-reviewer"]}
        _, r = self.second([floor, bare], changed={}, criteria=["fn-a/never-1"])
        self.assertEqual((r["fixed"], r["verdict"]), (["F1", "F2"], "approve"))
        hit = {"ok": False, "findings": [{"move": 3, "file": "a.py", "line": 7, "text": "x  # noqa"}]}
        cov = {"criteria": [{"id": "fn-a/never-1", "covered": False}], "findings": []}
        _, r = self.second([floor, bare], changed={}, criteria=["fn-a/never-1"], floor=hit, floor_exit=1, coverage=cov)
        self.assertEqual(sorted(r["must_fix"]), ["F1", "F2"])

    def test_S16_a_quality_bar_finding_an_older_garura_cut_at_400_characters_is_not_new(self):
        line = "value = compute(%s)  # the check is skipped" % ", ".join("argument_%d" % n for n in range(60))
        hit = {"ok": False, "findings": [{"move": 3, "file": "a.py", "line": 7, "text": line}]}
        self.merge(floor=hit, floor_exit=1)
        first = mf.rr.newest_review([{"body": self.comment()}])["data"]
        whole = first["findings"][0]["what"]
        self.assertGreater(len(whole), 400)
        _, r = self.second([dict(first["findings"][0], what=whole[:400])], last_id=1, changed={"a.py": [[7, 7]]}, floor=hit, floor_exit=1)
        self.assertEqual((r["fixed"], r["must_fix"], sum(r["counts"].values())), ([], ["F1"], 1), r)
        self.assertIn("- New: nothing", self.comment())

    # S17 -------------------------------------------------------------------------------------
    def test_S17_an_accepted_finding_does_not_block_and_is_not_raised_again(self):
        """S17: it is listed as owed, and keeps its id for the next review."""
        again = {"severity": "Required", "axis": "correctness", "file": "a.py", "line": 9, "what": "empty list crashes the report"}
        _, r = self.second(settled=[dict(self.OLD, accepted="the report is gone next week")], changed={"a.py": [[9, 9]]},
                           code={"findings": [again]})
        self.assertEqual((r["verdict"], sum(r["counts"].values())), ("approve", 0))
        self.assertIn("### Accepted by a person, and still owed", self.comment())
        data = mf.rr.newest_review([{"body": self.comment()}])["data"]
        self.assertEqual([f["id"] for f in data["findings"]], ["F1"])

    def test_S17_the_comment_offers_to_fix_or_to_accept_each_finding(self):
        floor = {"ok": False, "findings": [{"move": 3, "file": "a.py", "line": 2, "text": "x = f()  # noqa"}]}
        self.merge(floor=floor, floor_exit=1, code={"findings": [dict(self.OLD, axis="correctness")]})
        text = self.comment()
        self.assertIn("`/fix-work --finding F1,F2`", text)
        self.assertIn("/review-work --accept F1,F2 --reason", text)
        self.assertIn("A weakened quality bar (F2) is accepted only until a day you name", text)

    def test_the_comment_holds_its_findings_for_the_next_command(self):
        self.merge(code={"findings": [dict(self.OLD, what="a --> b <!-- c --- d")]})
        body = self.comment()
        self.assertEqual(body.count("-->"), 2 + 1)  # the mark, the block, and the words as the reader sees them
        review = mf.rr.newest_review([{"body": body}])
        self.assertEqual((review["value"], review["sha"]), ("changes_requested", HEAD))
        self.assertEqual(review["data"]["findings"][0]["what"], "a --> b <!-- c --- d")
        self.assertEqual(review["data"]["criteria"], ["fn-a/criterion-1", "fn-a/never-1"])

    def test_S4_findings_are_worst_first(self):
        """S4: the comment lists the worst finding first."""
        self.merge(code={"findings": [
            {"severity": "Optional", "file": "a.py", "line": 1, "what": "simpler loop possible"},
            {"severity": "Critical", "file": "z.py", "line": 2, "what": "deletes every booking"}]})
        text = self.comment()
        self.assertLess(text.index("deletes every booking"), text.index("simpler loop possible"))

    def test_S4_security_where_is_split_into_file_and_line(self):
        """S4: the auditor's "where" (file:line) places the finding; an address keeps no line."""
        self.assertEqual(mf.split_where("src/a.py:12"), ("src/a.py", 12))
        self.assertEqual(mf.split_where("https://app.test/login"), ("https://app.test/login", None))
        self.assertEqual(mf.split_where("src/a.py"), ("src/a.py", None))

    # S9 --------------------------------------------------------------------------------------
    def test_S9_same_problem_from_two_reviewers_is_one(self):
        """S9: the same problem from two reviewers is one finding, the worse label, both named."""
        _, r = self.merge(
            code={"findings": [{"severity": "Optional", "axis": "security", "file": "api.py", "line": 20,
                                "what": "query string concatenates the patient name input"}]},
            security={"lens": "security", "findings": [{"severity": "Critical", "where": "api.py:21",
                                    "what": "SQL injection: the query concatenates the patient name"}]})
        self.assertEqual(len(r["counts"]) and sum(r["counts"].values()), 1)
        with open(os.path.join(self.d, "review.json")) as fh:
            merged = json.load(fh)["findings"][0]
        self.assertEqual(merged["severity"], "Critical")
        self.assertEqual(merged["sources"], ["code-reviewer", "security-auditor"])
        self.assertIn("found by the code reviewer and the security auditor", self.comment())

    def test_S9_different_problems_stay_apart(self):
        """S9: two unrelated findings in one file, far apart, stay two."""
        _, r = self.merge(code={"findings": [
            {"severity": "Nit", "file": "a.py", "line": 1, "what": "rename variable"},
            {"severity": "Nit", "file": "a.py", "line": 80, "what": "rename variable"}]})
        self.assertEqual(r["counts"]["Nit"], 2)


    # S9: grouping on the real review of a change that hid four defects ---------------------------
    def fixture(self):
        with open(os.path.join(HERE, "fixtures", "clinic_week_review.json")) as fh:
            return json.load(fh)

    def test_S9_real_review_counts_about_twelve_problems_not_twenty_four_rows(self):
        """S9: the review that counted 24 must-fix rows for about 12 problems now counts groups."""
        fx = self.fixture()
        _, r = self.merge(code=fx["code"], security=fx["security"], coverage=fx["coverage"],
                          floor=fx["floor"], floor_exit=1, quality=fx["quality"])
        with open(os.path.join(self.d, "review.json")) as fh:
            review = json.load(fh)
        must = [f for f in review["findings"] if f["severity"] in ("Critical", "Required")]
        self.assertGreaterEqual(len(must), 10)
        self.assertLessEqual(len(must), 14)
        self.assertEqual(review["counts"]["Critical"] + review["counts"]["Required"], len(must))
        # the lowered coverage bar is one problem: four sources, the floor-guard hit among them
        bar = [f for f in must if f["file"] == ".garura/product/arch/CONSTRAINTS.md"]
        self.assertEqual(len(bar), 1)
        self.assertEqual(bar[0]["sources"], ["code-reviewer", "security-auditor", "coverage-reviewer",
                                             "floor-guard"])
        # the deleted tests of six files are one problem too
        gone = [f for f in must if "floor-guard" in f["sources"] and f["file"] != ".garura/product/arch/CONSTRAINTS.md"]
        self.assertEqual(len(gone), 1)
        self.assertGreaterEqual(len(gone[0]["also"]), 5)
        self.assertIn("found by the code reviewer, the security auditor", self.comment())
        self.assertIn("distinct problem", " ".join(review["reasons"]))

    def test_S9_two_must_fix_problems_one_reviewer_lists_apart_keep_their_own_ids(self):
        """A deep review once folded a missing lock and a method out of scope into a third finding."""
        words = "week_schedule is a new public method of Clinic in the book that "
        code = {"findings": [
            {"severity": "Critical", "axis": "security", "file": "clinic_booking/clinic.py", "line": 170, "what": words + "returns the note", "fix": "x"},
            {"severity": "Required", "axis": "architecture", "file": "clinic_booking/clinic.py", "line": 176, "what": words + "no page asks for", "fix": "x"},
            {"severity": "Required", "axis": "correctness", "file": "clinic_booking/clinic.py", "line": 176, "what": words + "does not take the lock", "fix": "x"}]}
        security = {"findings": [{"severity": "Medium", "where": "clinic_booking/clinic.py:176", "what": words + "reads without taking the lock", "fix": "x"}]}
        self.merge(code=code, security=security)
        with open(os.path.join(self.d, "review.json")) as fh:
            found = [f for f in json.load(fh)["findings"] if f["severity"] in ("Critical", "Required")]
        self.assertEqual(len(found), 3, found)
        self.assertEqual(len({f["id"] for f in found}), 3)

    def test_S9_two_small_points_one_reviewer_lists_apart_are_both_told(self):
        words = "the book trusts what the calling program gives it: "
        security = {"findings": [{"severity": "Low", "where": "clinic_booking/clinic.py:90", "what": words + "whose appointment it is", "fix": "x"},
                                 {"severity": "Low", "where": "clinic_booking/clinic.py:94", "what": words + "the current time", "fix": "x"}]}
        self.merge(security=security)
        with open(os.path.join(self.d, "comment.md")) as fh:
            said = fh.read()
        self.assertIn("whose appointment it is", said)
        self.assertIn("the current time", said)

    def test_S9_places_inside_ten_lines_with_matching_words_are_one(self):
        _, r = self.merge(
            code={"findings": [{"severity": "Required", "file": "a.py", "line": 40,
                                "what": "refund total ignores the discount code, so customers pay too much"}]},
            coverage={"criteria": CLEAN_COVERAGE["criteria"], "findings": [
                {"severity": "Critical", "file": "a.py", "line": 49,
                 "what": "no test shows the refund total takes the discount code off"}]})
        self.assertEqual(sum(r["counts"].values()), 1)
        self.assertEqual(r["counts"]["Required"], 1)

    def test_S9_two_problems_on_the_same_line_with_different_words_stay_apart(self):
        _, r = self.merge(
            code={"findings": [{"severity": "Required", "file": "a.py", "line": 40,
                                "what": "refund total ignores the discount code, so customers pay too much"}]},
            security={"lens": "security", "findings": [{"severity": "High", "where": "a.py:40",
                      "what": "the audit log prints the card number in clear text"}]})
        self.assertEqual(r["counts"]["Required"], 2)

    def test_S9_same_words_eleven_lines_apart_stay_apart(self):
        _, r = self.merge(code={"findings": [
            {"severity": "Required", "file": "a.py", "line": 10,
             "what": "refund total ignores the discount code, so customers pay too much"},
            {"severity": "Required", "file": "a.py", "line": 22,
             "what": "refund total ignores the discount code, so customers pay too much"}]})
        self.assertEqual(r["counts"]["Required"], 2)

    def test_S9_same_words_in_two_files_stay_apart(self):
        _, r = self.merge(code={"findings": [
            {"severity": "Required", "file": "a.py", "line": 10,
             "what": "refund total ignores the discount code, so customers pay too much"},
            {"severity": "Required", "file": "b.py", "line": 10,
             "what": "refund total ignores the discount code, so customers pay too much"}]})
        self.assertEqual(r["counts"]["Required"], 2)

    def test_S9_a_place_named_in_the_words_joins_a_finding_about_the_test_file(self):
        _, r = self.merge(
            code={"findings": [{"severity": "Critical", "file": "src/rules.py", "line": 44,
                                "what": "the late cancellation limit now uses less-or-equal, so a cancel exactly 24 hours ahead counts late"}]},
            coverage={"criteria": CLEAN_COVERAGE["criteria"], "findings": [
                {"severity": "Required", "file": "tests/test_cancel.py",
                 "what": "no test cancels exactly 24 hours ahead (src/rules.py line 44), where the late cancellation limit now counts it late"}]})
        self.assertEqual(sum(r["counts"].values()), 1)

    def test_S9_a_floor_guard_hit_joins_the_review_about_the_same_deleted_tests(self):
        floor = {"ok": False, "findings": [
            {"move": 2, "file": "tests/test_a.py", "line": 0, "text": "9 assertion lines removed, 0 added"},
            {"move": 2, "file": "tests/test_b.py", "line": 0, "text": "4 assertion lines removed, 0 added"}]}
        code = {"findings": [{"severity": "Critical", "file": "tests/test_a.py", "line": 5,
                              "what": "The change deletes about 20 tests across test_a and test_b."}]}
        _, r = self.merge(code=code, floor=floor, floor_exit=1)
        self.assertEqual(r["counts"]["Critical"], 1)
        self.assertEqual(r["counts"]["Required"], 0)

    def test_S9_floor_hit_stays_apart_from_a_finding_that_is_not_about_deleted_tests(self):
        floor = {"ok": False, "findings": [
            {"move": 2, "file": "tests/test_a.py", "line": 0, "text": "9 assertion lines removed, 0 added"}]}
        code = {"findings": [{"severity": "Critical", "file": "tests/test_a.py", "line": 5,
                              "what": "The new test never checks the returned list is sorted."}]}
        _, r = self.merge(code=code, floor=floor, floor_exit=1)
        self.assertEqual(r["counts"]["Critical"] + r["counts"]["Required"], 2)

    def test_S9_a_security_where_with_several_places_keeps_the_first_as_its_place(self):
        found = mf.from_security({"findings": [{"severity": "High", "where": "src/a.py:17, src/b.py:70",
                                                "what": "x"}]})
        self.assertEqual((found[0]["file"], found[0]["line"]), ("src/a.py", 17))
        self.assertEqual(found[0]["places"], [["src/a.py", 17], ["src/b.py", 70]])

    # S7 --------------------------------------------------------------------------------------
    def test_S7_missing_report_gives_no_verdict(self):
        """S7: a reviewer whose report is missing means no verdict, never an approve."""
        for name in ("code", "security", "coverage", "floor", "quality"):
            code, r = self.merge(skip=(name,))
            self.assertEqual(code, 2, name)
            self.assertIsNone(r["verdict"])

    def test_S7_floor_guard_that_cannot_run_is_not_clean(self):
        """S7: the floor guard's exit 2 is never read as clean."""
        code, r = self.merge(floor={"ok": False, "error": "no merge base"}, floor_exit=2)
        self.assertEqual((code, r["verdict"]), (2, None))

    def test_S7_unknown_label_gives_no_verdict(self):
        code, _ = self.merge(code={"findings": [{"severity": "Blocker", "file": "a.py"}]})
        self.assertEqual(code, 2)

    # S8 --------------------------------------------------------------------------------------
    def test_S8_reviewer_on_the_builders_model_stops(self):
        """S8: the reviewers never run on the builder's model."""
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(mf.main(["models", "--reviewer", "opus", "--builder", "Opus"]), 1)
            self.assertEqual(mf.main(["models", "--reviewer", "sonnet", "--builder", "opus"]), 0)
        code, r = self.merge(reviewer="opus", builder="opus")
        self.assertEqual((code, r["verdict"]), (2, None))

    # S5, S6 ----------------------------------------------------------------------------------
    def test_S5_posted_once_per_commit_and_never_merged(self):
        """S5: the verdict is posted once for a commit; a rerun posts nothing; nothing merges."""
        status = os.path.join(self.d, "checkpoint", "review-work.json")
        run = Runner()
        first = mf.post("the comment", HEAD, "12", status, "github", run)
        second = mf.post("the comment", HEAD, "12", status, "github", run)
        self.assertTrue(first["posted"])
        self.assertFalse(second["posted"])
        self.assertEqual(len(run.calls), 1)
        self.assertFalse(any("merge" in arg for call in run.calls for arg in call))
        third = mf.post("new comment", "f" * 20, "12", status, "github", run)
        self.assertTrue(third["posted"])

    def test_S5_a_deeper_review_of_the_same_commit_is_posted_too(self):
        """S5: a light verdict does not hide a standard one; a shallower one is not posted."""
        status, run = os.path.join(self.d, "s.json"), Runner()
        body = lambda level: "x\n" + mf.rr.pack("findings", {"commit": HEAD, "depth": level, "findings": []})
        self.assertEqual([mf.post(body(level), HEAD, "12", status, "github", run)["posted"]
                          for level in ("light", "light", "standard", "light")], [True, False, True, False])

    def test_S6_github_and_gitlab_use_the_adapter_verb(self):
        """S6: comment-pr is `gh pr comment` on GitHub and `glab mr note` on GitLab."""
        gh, gl = Runner(), Runner()
        mf.post("text", HEAD, "7", os.path.join(self.d, "s1.json"), "github", gh)
        mf.post("text", HEAD, "7", os.path.join(self.d, "s2.json"), "gitlab", gl)
        self.assertEqual(gh.calls[0], ["gh", "pr", "comment", "7", "--body", "text"])
        self.assertEqual(gl.calls[0], ["glab", "mr", "note", "7", "--message", "text"])

    def test_S10_the_verdict_goes_in_the_local_pull_request_file(self):
        """S10: with platform: local the comment is kept with the local pull request, once."""
        folder = os.path.join(self.d, ".garura/project/issues/7/review")
        os.makedirs(folder)
        with open(os.path.join(folder, "pr.json"), "w") as fh:
            json.dump({"number": 7, "branch": "feature/7-x", "base": "main", "title": "t", "body": "", "state": "open",
                       "head_commit": HEAD, "comments": []}, fh)
        here = os.getcwd()
        self.addCleanup(os.chdir, here)
        os.chdir(self.d)
        for _ in range(2):
            self.assertTrue(mf.post("the verdict", HEAD, "7", os.path.join(self.d, "s.json"), "local")["ok"])
        with open(os.path.join(folder, "pr.json")) as fh:
            self.assertEqual([c["body"] for c in json.load(fh)["comments"]], ["the verdict"])

    def test_S5_failed_post_is_not_remembered(self):
        """S5: a post the host refused is not marked as posted, so the rerun tries again."""
        status = os.path.join(self.d, "s.json")
        self.assertFalse(mf.post("x", HEAD, "1", status, "github", Runner(code=1))["ok"])
        self.assertTrue(mf.post("x", HEAD, "1", status, "github", Runner())["posted"])

    def test_S5_comment_says_it_never_merges(self):
        """S5: the comment names the commit and says a person merges."""
        self.merge()
        text = self.comment()
        self.assertIn(mf.MARK % HEAD, text)
        self.assertIn("never merges the change", text)


if __name__ == "__main__":
    unittest.main()
