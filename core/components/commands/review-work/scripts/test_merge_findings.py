#!/usr/bin/env python3
"""Tests for merge_findings.py: the verdict rule (S4), one post per commit and never a merge (S5),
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
              criteria="fn-a/criterion-1,fn-a/never-1", reviewer="sonnet", builder="opus", skip=()):
        reports = {"code": code or {"findings": []}, "security": security or {"findings": []},
                   "coverage": coverage or CLEAN_COVERAGE, "floor": floor or {"ok": True, "findings": []},
                   "quality": quality or {"findings": [], "errors": []}}
        args = ["merge"]
        for name, data in reports.items():
            path = os.path.join(self.d, "missing-%s.json" % name) if name in skip else self.put(name + ".json", data)
            args += ["--" + name, path]
        args += ["--floor-exit", str(floor_exit), "--criteria", criteria, "--head", HEAD,
                 "--reviewer-model", reviewer, "--builder-model", builder,
                 "--out", os.path.join(self.d, "review.json"), "--comment-out", os.path.join(self.d, "comment.md")]
        out = io.StringIO()
        with redirect_stdout(out):
            code_ = mf.main(args)
        return code_, json.loads(out.getvalue())

    def comment(self):
        with open(os.path.join(self.d, "comment.md")) as fh:
            return fh.read()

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

    def test_S4_mechanical_p1_is_required_and_p4_left_out(self):
        """S4: the mechanical scan's P1 is Required; P4 never reaches the review."""
        q = {"errors": [], "findings": [{"standard_id": "DEBT-01", "severity": "P4", "file": "a.py", "line": 1, "evidence": "TODO"}]}
        _, r = self.merge(quality=q)
        self.assertEqual((r["verdict"], sum(r["counts"].values())), ("approve", 0))
        q["findings"].append({"standard_id": "SEC-19", "severity": "P1", "file": "c.py", "line": 5, "evidence": "token = 'abcdefgh'"})
        _, r = self.merge(quality=q)
        self.assertEqual(r["verdict"], "changes-requested")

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
        status = os.path.join(self.d, "status", "review-work.json")
        run = Runner()
        first = mf.post("the comment", HEAD, "12", status, "github", run)
        second = mf.post("the comment", HEAD, "12", status, "github", run)
        self.assertTrue(first["posted"])
        self.assertFalse(second["posted"])
        self.assertEqual(len(run.calls), 1)
        self.assertFalse(any("merge" in arg for call in run.calls for arg in call))
        third = mf.post("new comment", "f" * 20, "12", status, "github", run)
        self.assertTrue(third["posted"])

    def test_S6_github_and_gitlab_use_the_adapter_verb(self):
        """S6: comment-pr is `gh pr comment` on GitHub and `glab mr note` on GitLab."""
        gh, gl = Runner(), Runner()
        mf.post("text", HEAD, "7", os.path.join(self.d, "s1.json"), "github", gh)
        mf.post("text", HEAD, "7", os.path.join(self.d, "s2.json"), "gitlab", gl)
        self.assertEqual(gh.calls[0], ["gh", "pr", "comment", "7", "--body", "text"])
        self.assertEqual(gl.calls[0], ["glab", "mr", "note", "7", "--message", "text"])

    def test_S10_the_verdict_goes_in_the_local_pull_request_file(self):
        """S10: with platform: local the comment is kept with the local pull request, once."""
        folder = os.path.join(self.d, ".garura/project/issues/7")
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
