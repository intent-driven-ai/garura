#!/usr/bin/env python3
"""Tests for fixing a finding of the open review: which one, the proof of a missing test, and a lowered
bar put back (reference/ice.md S17, S18, S19). The tracker is the project's own local files.

    python3 test_findings.py
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import check_analysis  # noqa: E402
import check_scope  # noqa: E402
import findings  # noqa: E402
import fix_run  # noqa: E402
import guard_check  # noqa: E402
import restore_bar  # noqa: E402
import review_record as rr  # noqa: E402
import analysis  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
from test_manifest_support import ANALYSIS, Project, call, write  # noqa: E402

CODE = "def refund(paid, asked):\n    if asked > paid:\n        raise ValueError('more than was paid')\n    return asked\n"
PAGE = "# Feature: Pay back\n\n- Must never: more is paid back than was paid\n"
INDEX = "features:\n  - {id: fn-pay-back, stage: confirmed, page: pay-back.md}\n"
OLD_TEST = ("import unittest\nfrom src.refund import refund\n\n\nclass T(unittest.TestCase):\n"
            "    def test_pays_back(self):\n        self.assertEqual(refund(5, 5), 5)\n\n"
            "    def test_part(self):\n        self.assertEqual(refund(5, 2), 2)\n")
GUARD = ("import unittest\nfrom src.refund import refund\n\n\nclass Never(unittest.TestCase):\n"
         "    def test_never_more_than_was_paid(self):\n        with self.assertRaises(ValueError):\n            refund(5, 6)\n")
WEAK = GUARD.replace("with self.assertRaises(ValueError):\n            refund(5, 6)", "self.assertEqual(refund(5, 4), 4)")
F = [{"id": "F1", "severity": "Required", "file": "src/refund.py", "line": 4, "what": "the refund is paid twice", "sources": ["code-reviewer"]},
     {"id": "F2", "severity": "Required", "criterion": "fn-pay-back/never-1", "what": "no test would fail if this stopped being true",
      "bare": True, "test": True, "sources": ["coverage-reviewer"]},
     {"id": "F3", "severity": "Optional", "file": "src/refund.py", "line": 1, "what": "the name of the module misleads", "sources": ["code-reviewer"]}]
SEVEN = {**{k: ANALYSIS[k] for k in ("title", "approve", "expectations", "context", "history", "approach", "blast_radius", "assumptions")},
         "intent": {"changes": False, "which": "fn-pay-back", "page": "pay-back.md", "words": "more is paid back than was paid", "says": "It stays."}}
GUARDED = {"file": "src/refund.py", "line": 2, "from": "if asked > paid:", "to": "if False:"}


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = fn(*a, **k)
    return code, json.loads(out.getvalue().strip().splitlines()[-1])


class Host:
    """The pull request of feature/12-refund, as the shared tracker client gives it."""

    def __init__(self, sha, found, last_id=4):
        self.comments = [{"body": "<!-- review-work:verdict %s -->\n## Review: changes requested\n%s" % (
            sha, rr.pack("findings", {"commit": sha, "findings": found, "last_id": last_id})), "at": "t"}]
        self.state = "open"

    def view_pr(self, ref):
        return {"number": 7, "state": self.state, "head": "feature/12-refund", "base": "main", "comments": self.comments} \
            if str(ref) in ("7", "feature/12-refund") else None

    def find_prs(self, issue=None):
        return [{"number": 7, "state": self.state, "head": "feature/12-refund"}] if str(issue) == "12" else []


class Base(unittest.TestCase):
    files = {}

    def setUp(self):
        self.repo = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")
        for path, text in dict({"src/__init__.py": "", "tests/__init__.py": "", "src/refund.py": CODE, ".garura/product/product/_index.yaml": INDEX,
                                ".garura/product/product/pay-back.md": PAGE, "tests/test_refund.py": OLD_TEST,
                                ".gitignore": "__pycache__/\n.garura/project/issues/*/context/\nnode_modules/\n"}, **self.files).items():
            self.write(path, text)
        self.base = self.commit("start")
        self.git("switch", "-q", "-c", "feature/12-refund")
        self.issue = os.path.join(self.repo, ".garura/project/issues/12")
        self.work = os.path.join(self.issue, "context/fix-work")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args), capture_output=True, text=True, check=True).stdout.strip()

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))

    def read(self, rel):
        with open(os.path.join(self.repo, rel), encoding="utf-8") as fh:
            return fh.read()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def w(self, name):
        return os.path.join(self.work, name)


class WhichFinding(Base):
    """S17"""

    def setUp(self):
        super().setUp()
        self.host = Host(self.commit("feat: pay back (#12)"), F)

    def pick(self, typed, host=None):
        return quiet(findings.main, ["pick", "--typed", typed, "--repo", self.repo], host or self.host)

    def ids(self, typed):
        code, out = self.pick(typed)
        self.assertEqual(code, 0, out)
        return [(f["id"], f["kind"]) for f in out["findings"]]

    def test_s17_ids_all_fix_it_and_plain_words_name_findings(self):
        self.assertEqual(self.ids("--finding F2,F1"), [("F2", "test"), ("F1", "behaviour")])
        self.assertEqual(self.ids("--finding F3"), [("F3", "behaviour")])
        for typed in ("--finding all", "fix it", "#12", "please fix the findings of the review", ""):
            self.assertEqual([i for i, _ in self.ids(typed)], ["F1", "F2"], typed)  # every must-fix one
        self.assertEqual(self.ids("the refund gets paid twice"), [("F1", "behaviour")])

    def test_s17_other_words_are_a_defect_of_its_own(self):
        for typed in ("patients cannot see their visits on a phone", "pressing F5 loses the form", "#31 the export is empty"):
            self.assertEqual(self.ids(typed), [], typed)

    def test_s17_the_work_is_on_the_pull_requests_own_branch(self):
        out = self.pick("F1")[1]
        self.assertEqual((out["branch"], out["on_branch"], out["issue"], out["pr"]), ("feature/12-refund", True, "12", 7))
        self.git("switch", "-q", "main")
        self.assertFalse(self.pick("#12 F1")[1]["on_branch"])
        code, out = quiet(findings.main, ["take", "--finding", "F1", "--issue-dir", self.issue, "--repo", self.repo], self.host)
        self.assertEqual(code, 2)
        self.assertIn("pull request's own branch", out["error"])

    def test_s17_unknown_fixed_and_accepted_are_refused_in_plain_words(self):
        self.commit("fix(refund): pay once (F1, #12)")
        self.host.comments.append({"body": rr.pack("accepted", {"pr": 7, "by": "the owner", "at": "2026-12-13T10:00:00Z",
                                                                "why": "it ships next week", "until": None, "findings": [F[1]]})})
        for fid, why in (("F9", "holds no such finding; it holds F1, F2, F3"), ("F4", "already fixed"), ("F1", "already fixed it"),
                         ("F2", "the owner accepted it as it is, because it ships next week")):
            code, out = self.pick("--finding %s,F3" % fid)
            self.assertEqual((code, out["ok"]), (1, False))
            self.assertIn(why, out["plain"])
            self.assertIn("F3 can be fixed", out["plain"])
        code, out = self.pick("fix it")
        self.assertEqual((code, out["nothing_left"]), (0, True))
        self.assertIn("/review-work", out["plain"])
        self.assertFalse(os.path.exists(self.work))

    def test_s17_an_id_with_no_open_pull_request_is_refused(self):
        self.host.state = "merged"
        code, out = self.pick("--finding F1")
        self.assertEqual(code, 1)
        self.assertIn("no pull request of this work is open", out["plain"])
        self.assertEqual(self.ids("fix it"), [])

    def test_s17_words_that_fit_two_findings_ask_which(self):
        host = Host(self.git("rev-parse", "HEAD"), [F[0], dict(F[0], id="F2", file="src/b.py")])
        code, out = self.pick("the refund is paid twice", host)
        self.assertEqual((code, [c["id"] for c in out["candidates"]]), (1, ["F1", "F2"]))

    def test_s17_take_writes_the_report_without_the_place_and_the_finding_beside_it(self):
        args = ["take", "--finding", "F1", "--issue-dir", self.issue, "--repo", self.repo]
        self.write("src/refund.py", CODE + "x = 1\n")
        code, out = quiet(findings.main, args, self.host)
        self.assertEqual(code, 1)
        self.assertIn("starts clean", out["plain"])
        self.git("checkout", "-q", "--", ".")
        self.assertEqual(quiet(findings.main, args, self.host)[0], 0)
        report = self.read(os.path.relpath(self.w("report.md"), self.repo))
        self.assertIn("F1 (Required), from the review of pull request #7", report)
        self.assertNotIn("src/refund.py", report)  # the test writer may read it
        data = json.loads(self.read(os.path.relpath(self.w("finding.json"), self.repo)))
        self.assertEqual((data["kind"], data["base"], data["start_head"]), ("behaviour", self.base, self.git("rev-parse", "HEAD")))

    def test_s17_the_commit_names_the_finding(self):
        start = self.git("rev-parse", "HEAD")
        self.write("tests/test_never.py", GUARD)
        args = ["check-commit", "--start-head", start, "--issue", "12", "--finding", "F2", "--tests", "tests/test_never.py", "--repo", self.repo]
        self.commit("fix(refund): a test holds the promise (#12)")
        self.assertIn("does not end with (F2, #12)", " ".join(quiet(fix_run.main, args)[1]["problems"]))
        self.git("commit", "-q", "--amend", "-m", "fix(refund): a test holds the promise (F2, #12)")
        self.assertEqual(quiet(fix_run.main, args)[0], 0)
        self.assertEqual(list(rr.fixed_since(findings.ask_git(self.repo), start)), ["F2"])


class SeveralTogether(Base):
    """S24: several findings fixed together have one analysis, one page and one yes; each keeps its own parts and its own commit."""

    def setUp(self):
        super().setUp()
        self.host = Host(self.commit("feat: pay back (#12)"), F)

    def run_it(self, *args):
        return quiet(findings.main, [*args, "--issue-dir", self.issue, "--repo", self.repo], self.host)

    def analysed(self, **second):
        promise = {"id": "fn-pay-back", "page": "pay-back.md", "criterion": "Must never: more is paid back than was paid"}
        first = {"finding": "F1", "outcome": "fix", "summary": "Twice.", "location": {"file": "src/refund.py"}, "feature": promise, "sources": ["x"],
                 "reproduction": {"steps": ["Ask for 5 back"], "command": "python3", "seen": "10 comes back", "expected": "5 comes back", "reproduced": True},
                 "cause": {"what": "the amount is doubled", "why": "a factor stands in it"}, "scope": [{"file": "src/refund.py", "change": "no factor"}]}
        guard = {"finding": "F2", "outcome": "test", "summary": "No test.", "guarded": GUARDED, "feature": promise, "sources": ["x"],
                 "reproduction": {"steps": ["Ask for 6 back on 5"], "expected": "It is refused."}}
        said = {"outcome": "fix", "summary": "Two findings.", **SEVEN, "scope": first["scope"], "items": [first, dict(guard, **second)],
                "expectations": [{"id": "E1", "finding": "F1", "says": "5 comes back once."}, {"id": "E2", "finding": "F2", "says": "6 on 5 is refused."}]}
        self.write(os.path.relpath(self.w("analysis.json"), self.repo), said)
        return quiet(check_analysis.main, ["--analysis", self.w("analysis.json"), "--parts", self.w("parts"), "--report", self.w("report.md"), "--findings", "F1,F2",
                                           "--product", os.path.join(self.repo, ".garura/product/product"), "--repo", self.repo])

    def test_S24_one_report_one_analysis_and_each_finding_gets_its_own_parts(self):
        code, out = self.run_it("together", "--findings", "F1,F2")
        self.assertEqual((code, [f["kind"] for f in out["findings"]], out["alone"]), (0, ["behaviour", "test"], False))
        report = self.read(os.path.relpath(self.w("report.md"), self.repo))
        self.assertIn("the refund is paid twice", report)
        self.assertIn("no test would fail", report)
        code, out = self.analysed()
        self.assertEqual((code, out["outcome"]), (0, "fix"), out)
        for fid, kind, there, hidden in (("F1", "behaviour", "5 comes back once", "6 on 5"), ("F2", "test", "6 on 5 is refused", "comes back once")):
            code, out = self.run_it("take", "--finding", fid)
            self.assertEqual((code, out["kind"]), (0, kind), out)
            part = self.read(os.path.relpath(self.w("parts/tests.md"), self.repo))
            self.assertIn(there, part)
            self.assertNotIn(hidden, part)
            self.assertEqual(os.path.exists(self.w("parts/builder.md")), kind == "behaviour")  # what was cut for the first does not stay for the second
            self.assertEqual(self.read(os.path.relpath(self.w("report.md"), self.repo)), report)  # the yes was given to it

    def test_S24_a_lowered_bar_among_them_says_on_the_page_what_comes_back(self):
        import analysis
        self.run_it("together", "--findings", "F1,F2")
        self.assertIn("F2: say in its summary what was lowered and what comes back", " ".join(self.analysed(outcome="bar", summary="", guarded=None)[1]["errors"]))
        code, out = self.analysed(outcome="bar", summary="Coverage went from 90 to 70; 90 comes back.", guarded=None)
        self.assertEqual(code, 0, out)
        said = json.loads(self.read(os.path.relpath(self.w("analysis.json"), self.repo)))
        self.assertIn("- F2, Coverage went from 90 to 70; 90 comes back.", dict(analysis.page_parts(said))["The approach"])

    def test_S24_a_finding_with_nothing_to_fix_keeps_its_question_and_the_others_go_on(self):
        self.run_it("together", "--findings", "F1,F2")
        code, out = self.analysed(outcome="needs_decision", stop={"reason": "two readings", "question": "Is a fee paid back too?"}, guarded=None)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.run_it("take", "--finding", "F1")[0], 0)
        code, out = self.run_it("take", "--finding", "F2")
        self.assertEqual((code, "Is a fee paid back too?" in out["plain"]), (1, True))

    def test_S24_an_analysis_that_leaves_a_finding_out_or_lies_about_its_scope_is_refused(self):
        self.run_it("together", "--findings", "F1,F2")
        self.assertIn("no item for F2", " ".join(self.analysed(finding="F7")[1]["errors"]))
        self.assertIn("holds every file of its items", " ".join(self.analysed(outcome="fix", scope=[{"file": "src/other.py", "change": "x"}])[1]["errors"]))
        code, out = self.run_it("together", "--findings", "F1,F9")
        self.assertEqual((code, "holds no such finding" in out["plain"]), (1, True))


class OneYesForSeveral(unittest.TestCase):
    """S24, from the one page to the commit of each finding, and what a changed analysis stops."""

    def test_S24_one_page_and_one_yes_carry_each_finding_to_its_own_commit_until_the_analysis_changes(self):
        p = Project("fix-work", {"fix-work": "on"}, level="light")
        self.addCleanup(p.close)
        p.git("switch", "-q", "-c", "feature/9-book")
        write("src/bill.py", "y = 1\n")
        p.commit("feat: a bill (#9)", 1700000000)
        host = Host(subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
                    [dict(F[0], file="src/book.py", what="a cancelled visit is listed"), dict(F[0], id="F2", file="src/bill.py", what="a cancelled visit is billed")])
        host.view_pr = lambda ref: {"number": 7, "state": "open", "head": "feature/9-book", "base": "main", "comments": host.comments}
        do = lambda *a: quiet(findings.main, [*a, "--issue-dir", p.issue], host)  # noqa: E731
        self.assertEqual(do("together", "--findings", "F1,F2")[0], 0)
        p.start()
        item = lambda fid, file: {"finding": fid, "outcome": "fix", "summary": "x", "feature": ANALYSIS["feature"], "scope": [{"file": file, "change": "left out"}],  # noqa: E731
                                  "reproduction": {"steps": ["cancel"], "seen": "there in " + fid, "expected": "gone"}, "cause": {"what": "cause of " + fid, "why": "w"}}
        said = dict(ANALYSIS, items=[item("F1", "src/book.py"), item("F2", "src/bill.py")], scope=[{"file": f, "change": "left out"} for f in ("src/book.py", "src/bill.py")],
                    expectations=[{"id": "E1", "finding": "F1", "says": "It is off the list."}, {"id": "E2", "finding": "F2", "says": "It is not billed."}])
        write(p.work + "/analysis.json", said)
        page = call(analysis.main, ["page", "--command", "fix-work", "--issue-dir", p.issue])[1]
        for words in ("It is off the list", "It is not billed", "F1, cause of F1", "F2, src/bill.py"):
            self.assertIn(words, page["show"])
        p.records.append({"type": "assistant", "timestamp": run_check.stamp(p.now()), "message": {"role": "assistant", "content": [{"type": "text", "text": page["show"]}]}})
        p.say("yes, approved")
        self.assertTrue(run_check.record_stop(p.run, "yes, approved", projects=p.projects)["ok"])

        def fixed(fid, file, test):
            code, out = do("take", "--finding", fid)
            self.assertEqual(code, 0, out)
            self.assertIn("You approved this on", p.again("--new"))  # no analyst, and nobody is asked again
            write(file, "z = 2\n")
            write(test, "def test_it(): assert True\n")
            quiet(check_scope.main, ["snapshot", "--files", test, "--out", p.work + "/snap.json"])
            return quiet(check_scope.main, ["check", "--analysis", p.work + "/analysis.json", "--start-head", out["start_head"], "--issue", "9", "--work", p.work,
                                            "--tests-snapshot", p.work + "/snap.json"])[1]
        self.assertEqual(fixed("F1", "src/book.py", "tests/test_f1.py")["problems"], [])
        p.commit("fix(book): it is off the list (F1, #9)", 1700000100)
        self.assertEqual(fixed("F2", "src/bill.py", "tests/test_f2.py")["problems"], [])
        write(p.work + "/analysis.json", dict(said, approve="Something else as well."))
        out = quiet(check_scope.main, ["check", "--analysis", p.work + "/analysis.json", "--start-head", "HEAD", "--issue", "9", "--work", p.work, "--tests-snapshot", p.work + "/snap.json"])[1]
        self.assertIn("You said yes on", " ".join(out["problems"]))  # F2 waits for the new yes, and the commit of F1 stays
        self.assertIn("(F1, #9)", subprocess.run(["git", "log", "-1", "--format=%s"], capture_output=True, text=True).stdout)


class MissingTest(Base):
    """S18"""

    def analysis(self, **change):
        a = dict({"outcome": "test", "summary": "Nothing checks that a refund stays within what was paid.", "scope": [],
                  "feature": {"id": "fn-pay-back", "criterion": "Must never: more is paid back than was paid"},
                  "guarded": GUARDED, "sources": [{"part": "guarded", "source": "src/refund.py:2"}],
                  "reproduction": {"steps": ["Ask for 6 back on 5"], "expected": "It is refused."}, **SEVEN}, **change)
        self.write(os.path.relpath(self.w("analysis.json"), self.repo), a)

    def guard(self, test=GUARD, **change):
        self.analysis(**change)
        self.write("tests/test_never.py", test)
        before = self.git("status", "--porcelain"), self.read("src/refund.py")
        code, out = quiet(guard_check.main, ["--analysis", self.w("analysis.json"), "--cmd", "python3 -m unittest tests.test_never",
                                             "--log-dir", self.w("checks"), "--out", self.w("checks/guard.json"), "--repo", self.repo])
        self.assertEqual((self.git("status", "--porcelain"), self.read("src/refund.py")), before)  # never the person's files
        return code, out

    def test_s18_green_on_the_code_and_red_on_the_broken_copy(self):
        code, out = self.guard()
        self.assertEqual((code, out["green"], out["copy"], out["broken"]), (0, "passed", "passed", "failed"), out)
        self.assertTrue(os.path.isfile(self.w("checks/guard.json")))

    def test_s18_a_test_that_stays_green_on_the_broken_copy_fails_the_check(self):
        code, out = self.guard(WEAK)
        self.assertEqual((code, out["ok"], out["broken"]), (1, False, "passed"))
        self.assertIn("does not guard the behaviour", out["plain"])

    def test_s18_a_test_that_fails_today_shows_wrong_behaviour(self):
        code, out = self.guard(GUARD.replace("refund(5, 6)", "refund(5, 5)"))
        self.assertEqual((code, out["green"], out["copy"]), (1, "failed", None))
        self.assertIn("--kind behaviour", out["plain"])

    def test_s18_a_break_that_does_not_run_proves_nothing(self):
        code, out = self.guard(guarded=dict(GUARDED, to="if asked > paid"))
        self.assertEqual((code, out["broken"]), (1, "did_not_run"))

    def test_s18_installed_dependencies_are_linked_and_a_change_of_the_same_size_is_seen(self):
        self.write("node_modules/lib/index.js", "x\n")
        self.assertEqual(self.guard(guarded=dict(GUARDED, to="if asked < paid:"))[0], 0)  # as many letters as before

    def test_s18_the_analysis_names_one_line_of_the_code_as_it_reads(self):
        self.write(os.path.relpath(self.w("report.md"), self.repo), "no test\n")

        def check(**change):
            self.analysis(**change)
            return quiet(check_analysis.main, ["--analysis", self.w("analysis.json"), "--parts", self.w("parts"), "--report",
                                               self.w("report.md"), "--product", os.path.join(self.repo, ".garura/product/product"), "--repo", self.repo])
        self.assertEqual(check()[0], 0, check())
        for change, says in (({"guarded": dict(GUARDED, line=3)}, "reads"), ({"guarded": dict(GUARDED, to="if asked  > paid:")}, "must change"),
                             ({"guarded": dict(GUARDED, file="tests/test_refund.py")}, "product's code"), ({"guarded": None}, "needs the file"),
                             ({"scope": [{"file": "src/refund.py", "change": "x"}]}, "scope stays empty"),
                             ({"feature": None}, "No feature of the product model is named"),
                             ({"reproduction": {"steps": ["Break src/refund.py"], "expected": "It is refused."}}, "names the guarded line")):
            code, out = check(**change)
            self.assertEqual(code, 1, change)
            self.assertIn(says, " ".join(out["errors"]))

    def test_s18_no_product_code_changes(self):
        self.analysis()
        self.write("tests/test_never.py", GUARD)
        snap = self.w("tests-snapshot.json")
        quiet(check_scope.main, ["snapshot", "--files", "tests/test_never.py", "--repo", self.repo, "--out", snap])
        args = ["check", "--analysis", self.w("analysis.json"), "--start-head", self.git("rev-parse", "HEAD"), "--issue", "12",
                "--tests-snapshot", snap, "--repo", self.repo, "--work", ".garura/project/issues/12/context/fix-work"]
        self.assertIn("No one said yes", " ".join(quiet(check_scope.main, args)[1]["problems"]))
        patch = unittest.mock.patch.object(check_scope, "waits_for_yes", return_value=None)
        patch.start()
        self.addCleanup(patch.stop)
        self.assertEqual(quiet(check_scope.main, args)[0], 0)
        self.write("src/refund.py", CODE + "\n")
        self.assertIn("src/refund.py changed", " ".join(quiet(check_scope.main, args)[1]["problems"]))


class LoweredBar(Base):
    """S19"""

    files = {"setup.cfg": "[coverage:report]\nfail_under = 90\nshow = yes\n", "src/a.py": "def a():\n    return load()\n",
             ".garura/product/arch/CONSTRAINTS.md": "# Constraints\n\n## Floor\n- coverage 90\n- no secret\n\n## Exceptions\n| Id | Why |\n|---|---|\n"}

    def restore(self, move, path, what, *more, commit=True):
        start = self.commit("feat: a change (#12)") if commit else self.start
        self.start = start
        self.write(os.path.relpath(self.w("finding.json"), self.repo), {
            "id": "F1", "kind": "bar", "file": path, "line": 0, "move": move, "what": what, "base": self.base, "start_head": start})
        if getattr(self, "said_yes", True):
            self.says()
        code, out = quiet(restore_bar.main, ["--finding", self.w("finding.json"), "--out", self.w("checks/restore.json"), "--repo", self.repo] + list(more))
        return code, out

    def scope(self):
        return quiet(check_scope.main, ["check", "--restored", self.w("checks/restore.json"), "--start-head", self.start, "--issue", "12",
                                        "--repo", self.repo, "--work", ".garura/project/issues/12/context/fix-work"])

    def says(self, page="# Approve: 90 comes back\n", **stop):
        """The page of this run, and what the person answered to it."""
        rel = os.path.relpath(self.w(""), self.repo)
        self.write(rel + "/stop.md", page)
        self.write(rel + "/stop.json", {"ok": True, "sha256": stop_page.digest(page)})
        self.write(rel + "/run.json", {"stops": [dict({"stop": "human.fix-work", "answer": "yes", "finding": "F1", "page": stop.pop("to", None) or stop_page.digest(page)}, **stop)]})

    def test_s19_nothing_is_put_back_before_the_person_said_yes(self):
        self.said_yes = False
        low = "[coverage:report]\nfail_under = 60\nshow = yes\n"
        self.write("setup.cfg", low)
        code, out = self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")
        self.assertEqual((code, self.read("setup.cfg")), (1, low))
        self.assertIn("No one said yes to putting this back", out["plain"])
        for answer in ({"answer": None}, {"declined": True}, {"to": "of another page"}):
            self.says(**answer)
            self.assertEqual(self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")[0], 1, answer)
        self.assertIn("No one said yes", " ".join(self.scope()[1]["problems"]))
        self.says(finding="F9")  # the yes to another finding
        self.assertEqual(self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")[0], 1)
        self.says()
        self.assertEqual(self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")[0], 0)
        self.assertEqual(self.scope()[0], 0)

    def test_s19_a_threshold_reads_again_as_it_did_and_the_rest_of_the_file_stays(self):
        self.write("setup.cfg", "[coverage:report]\nfail_under = 60\nshow = no\n")
        code, out = self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")
        self.assertEqual((code, out["clean"]), (0, True), out)
        self.assertEqual(self.read("setup.cfg"), "[coverage:report]\nfail_under = 90\nshow = no\n")
        self.assertEqual(self.scope()[0], 0)
        self.write("src/refund.py", CODE + "\n")
        self.assertEqual(self.scope()[0], 1)

    def test_s19_a_file_keeps_its_own_line_endings(self):
        def raw(text=None):
            with open(os.path.join(self.repo, "setup.cfg"), "rb" if text is None else "wb") as fh:
                return fh.read() if text is None else fh.write(text)
        before = b"[coverage:report]\r\nfail_under = 90\r\nshow = yes\r\nlast\n"
        raw(before)
        self.base = self.commit("chore: written on another machine")
        raw(before.replace(b"90", b"60").replace(b"yes", b"no"))
        code, out = self.restore(1, "setup.cfg", "a threshold of the quality bar was lowered: `fail_under = 60`")
        self.assertEqual((code, raw()), (0, before.replace(b"yes", b"no")), out)

    def test_s19_a_deleted_test_comes_back(self):
        os.remove(os.path.join(self.repo, "tests/test_refund.py"))
        code, out = self.restore(2, "tests/test_refund.py", "a test was made easier: `the test file was deleted`")
        self.assertEqual((code, self.read("tests/test_refund.py")), (0, OLD_TEST), out)

    def test_s19_a_test_taken_out_of_its_file_comes_back_where_it_was(self):
        self.write("tests/test_refund.py", OLD_TEST.replace("    def test_pays_back(self):\n        self.assertEqual(refund(5, 5), 5)\n\n", ""))
        code, out = self.restore(2, "tests/test_refund.py", "The change deletes a test.")
        self.assertEqual((code, self.read("tests/test_refund.py")), (0, OLD_TEST), out)

    def test_s19_a_skip_and_a_suppression_go(self):
        self.write("tests/test_refund.py", OLD_TEST.replace("    def test_part", "    @unittest.skip('later')\n    def test_part"))
        self.write("src/a.py", "def a():\n    return load()  # noqa\n")
        code, out = self.restore(2, "tests/test_refund.py", "a test was made easier: `@unittest.skip('later')`")
        self.assertEqual((code, out["clean"], self.read("tests/test_refund.py")), (0, False, OLD_TEST), out)
        self.assertEqual([h["file"] for h in out["left"]], ["src/a.py"])  # another finding: named, not touched
        self.commit("fix(refund): the test runs again (F1, #12)")
        code, out = self.restore(3, "src/a.py", "a checker was silenced: `return load()  # noqa`")
        self.assertEqual((code, out["clean"], self.read("src/a.py")), (0, True, self.files["src/a.py"]), out)

    def test_s19_the_constraints_get_their_lines_back_in_order_and_lose_the_exception(self):
        self.write(".garura/product/arch/CONSTRAINTS.md", self.files[".garura/product/arch/CONSTRAINTS.md"].replace("- coverage 90\n- no secret\n", "") + "| E1 | too hard |\n")
        self.commit("feat: less (#12)")
        for move, what in ((1, "The coverage floor was taken out of CONSTRAINTS.md."), (5, "an exception was added: `| E1 | too hard |`")):
            code, out = self.restore(move, ".garura/product/arch/CONSTRAINTS.md", what)
            self.assertEqual(code, 0, out)
            self.assertEqual(self.scope()[0], 0)
        self.assertEqual(self.read(".garura/product/arch/CONSTRAINTS.md"), self.files[".garura/product/arch/CONSTRAINTS.md"])

    def test_s19_a_mark_on_new_code_is_left_for_a_hand_and_then_proved(self):
        self.write("src/a.py", self.files["src/a.py"] + "\n\ndef b():\n    return 1 / 0  # type: ignore\n")
        what = "a checker was silenced: `return 1 / 0  # type: ignore`"
        code, out = self.restore(3, "src/a.py", what)
        self.assertEqual((code, [h["line"] for h in out["by_hand"]]), (1, [6]))
        self.write("src/a.py", self.read("src/a.py").replace("  # type: ignore", ""))
        code, out = self.restore(3, "src/a.py", what, "--check", commit=False)
        self.assertEqual((code, out["files"]), (0, ["src/a.py"]), out)


if __name__ == "__main__":
    unittest.main()
