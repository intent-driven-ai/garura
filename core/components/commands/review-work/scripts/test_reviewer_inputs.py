#!/usr/bin/env python3
"""Tests for reviewer_inputs.py (S3: every reviewer gets the change, the feature pages and the
design, and never the hidden eval, the run records, the author's plan or another reviewer's
findings). Each test builds a throwaway git repository. Run: python3 test_reviewer_inputs.py"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reviewer_inputs as ri  # noqa: E402

INDEX = """features:
  - {id: fn-book-visit, capability: cap-booking, intents: [bi-1], stage: proposed, page: booking/fn-book-visit.md}
  - {id: fn-cancel-visit, capability: cap-booking, intents: [bi-1], stage: proposed, page: booking/fn-cancel-visit.md}
"""


def sh(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), check=True, capture_output=True, text=True).stdout


class ReviewerInputs(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        sh(self.repo, "init", "-b", "main")
        sh(self.repo, "config", "user.email", "dev@example.com")
        sh(self.repo, "config", "user.name", "Dev")
        self.write(".garura/product/product/_index.yaml", INDEX)
        self.write(".garura/product/product/booking/fn-book-visit.md", "# Feature: Book a visit\n")
        self.write(".garura/product/product/booking/capability.md", "# Capability: Booking\n")
        self.write(".garura/product/arch/DESIGN.md", "Test command: pytest\n")
        self.write(".garura/product/arch/CONSTRAINTS.md", "# Constraints\n")
        self.write("src/old.py", "x = 1\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "base")
        self.base = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-b", "feature/42-book")
        self.write("src/book.py", "def book():\n    return True\n")
        self.write("tests/test_book.py", "def test_book():\n    assert True\n")
        self.write(".garura/project/issues/42/evidence/eval/fn-book-visit.feature.md", "Scenario: hidden\n")
        self.write(".garura/project/issues/42/evidence/build-work-20261212.md", "I chose X because\n")
        self.write(".garura/project/issues/42/specs/plan.md", "# Plan: book\n")
        os.remove(os.path.join(self.repo, "src/old.py"))
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "feat: book a visit, because the builder reasoned so")
        self.out = os.path.join(self.repo, ".garura/project/issues/42/context/review-work/inputs")

    def tearDown(self):
        shutil.rmtree(self.repo)

    def write(self, path, text):
        full = os.path.join(self.repo, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write(text)

    def collect(self, criteria=("fn-book-visit/criterion-1", "fn-book-visit/never-1")):
        return ri.collect(self.base, self.out, list(criteria), ".garura/product/product", self.repo)

    def test_S3_reviewers_get_change_pages_and_design(self):
        """S3: the change, the touched files, the feature pages and the design go to every reviewer."""
        r = self.collect()
        self.assertTrue(r["ok"], r)
        with open(r["inputs"]) as fh:
            inputs = json.load(fh)
        self.assertEqual(inputs["touched"], ["src/book.py", "tests/test_book.py"])
        self.assertEqual(inputs["feature_pages"], [".garura/product/product/booking/fn-book-visit.md"])
        self.assertEqual(inputs["actions_tables"], [".garura/product/product/booking/capability.md"])
        self.assertEqual(inputs["contract"], [".garura/product/arch/DESIGN.md", ".garura/product/arch/CONSTRAINTS.md"])
        self.assertEqual(inputs["criteria"], ["fn-book-visit/criterion-1", "fn-book-visit/never-1"])

    def test_S3_hidden_eval_run_records_and_plan_never_reach_a_reviewer(self):
        """S3: the eval, the builder's run records, the plan and commit messages are not in the diff."""
        r = self.collect()
        with open(os.path.join(self.out, "change.diff")) as fh:
            diff = fh.read()
        self.assertIn("src/book.py", diff)
        for hidden in ("eval/", "Scenario: hidden", "evidence/", "I chose X", "specs/plan.md", "because the builder"):
            self.assertNotIn(hidden, diff)
        with open(r["inputs"]) as fh:
            text = fh.read()
        self.assertNotIn("/eval/", text.replace("issues/<issue>/evidence/eval/", ""))
        self.assertNotIn("evidence/", text.replace("issues/<issue>/evidence/eval/", ""))

    def test_S3_another_reviewers_findings_are_refused(self):
        """S3: a path holding another reviewer's findings or the self-review is refused."""
        self.write("security-findings.json", "{}\n")
        self.write("docs/self-review.md", "- [x] safe\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "oops")
        r = self.collect()
        self.assertEqual(sorted(r["refused"]), ["docs/self-review.md", "security-findings.json"])
        with open(r["inputs"]) as fh:
            self.assertNotIn("security-findings.json", json.load(fh)["touched"])

    def test_S3_page_the_index_lacks_is_named(self):
        """S3: a criterion whose feature has no page is named, never guessed."""
        r = self.collect(["fn-cancel-visit/criterion-1", "fn-gone/never-1"])
        self.assertEqual(r["missing_pages"], ["fn-cancel-visit", "fn-gone"])

    def test_S12_the_reviewers_of_the_risky_tasks_get_those_files_and_criteria_alone(self):
        """S12: at light the security auditor and the coverage reviewer read what is risky, and no more."""
        self.write("src/login.py", "def login(): pass\n")
        self.write(".garura/project/issues/42/specs/plan.md", "# Plan\n\n## Task 1: Book\n**Covers:** fn-book-visit/criterion-1\n**Files likely touched:** src/book.py\n\n"
                   "## Task 2: Sign in\n**Covers:** fn-book-visit/never-1\n**Files likely touched:** `src/login.py` (new)\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "feat: sign in")
        crit = ["fn-book-visit/criterion-1", "fn-book-visit/never-1"]
        r = ri.collect(self.base, self.out, crit, "product", self.repo, risky=["2"])
        self.assertEqual(r["risky"], {"folder": os.path.join(self.out, "risky"), "tasks": ["2"], "files": 1})
        with open(os.path.join(self.out, "risky", "inputs.json")) as fh:
            mine = json.load(fh)
        self.assertEqual((mine["touched"], mine["criteria"], mine["only_tasks"]), (["src/login.py"], crit[1:], ["2"]))
        with open(mine["diff"]) as fh:
            self.assertNotIn("src/book.py", fh.read())
        with open(r["inputs"]) as fh:
            self.assertIn("src/book.py", json.load(fh)["touched"])
        self.assertIsNone(self.collect()["risky"])
        self.assertFalse(os.path.exists(os.path.join(self.out, "risky")))  # an older one is taken away

    def test_S12_the_reviewers_get_the_tests_checks_test_scope_picks(self):
        """S12: the reviewers run the tests of what the change touched, or the whole suite at full or with --rc."""
        self.write(".garura/product/arch/DESIGN.md", "Test command: `pytest -q`\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-m", "design")
        path = os.path.join(self.repo, "depth.json")
        for settings, scope, command in (({}, "changed", "pytest -q tests/test_book.py"),
                                         ({"checks.test-scope": {"value": "full", "from": "the release candidate", "now": "full", "parts": {}}},
                                          "full", "pytest -q")):
            self.write("depth.json", json.dumps({"depth": "standard", "highest": "standard", "parts": {}, "settings": settings}))
            with contextlib.redirect_stdout(io.StringIO()) as out:
                ri.main(["--merge-base", self.base, "--out-dir", self.out, "--depth-file", path, "--repo", self.repo])
            said = json.loads(out.getvalue())
            with open(said["inputs"]) as fh:
                tests = json.load(fh)["tests"]
            self.assertEqual((tests["scope"], tests["command"]), (scope, command), said)
            self.assertEqual(said["tests"], tests["plain"])
        self.assertIn("release candidate", tests["why"])
        self.write(".garura/product/arch/DESIGN.md", "no command here\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ri.main(["--merge-base", self.base, "--out-dir", self.out, "--depth-file", path, "--repo", self.repo])
        self.assertIn("run the project's own test command", json.loads(out.getvalue())["tests"])

    # S16 -------------------------------------------------------------------------------------
    F1 = {"id": "F1", "severity": "Required", "file": "src/book.py", "line": 1, "what": "two visits share a time", "criterion": None}

    def host(self, findings, *accepted, commit=None, criteria=("fn-book-visit/criterion-1",)):
        commit = commit or sh(self.repo, "rev-parse", "HEAD").strip()
        bodies = ["<!-- review-work:verdict %s -->\n## Review: changes requested\n%s" % (commit, ri.rr.pack("findings", {
            "commit": commit, "depth": "light", "findings": findings, "criteria": list(criteria), "last_id": len(findings)}))]
        bodies += [ri.rr.pack("accepted", {"pr": 7, "by": "x", "at": "2026-12-13T10:00:00Z", "why": "it ships", "until": None,
                                           "findings": [f]}) for f in accepted]

        class Host:
            def view_pr(self, ref):
                return {"number": 7, "comments": [{"body": b, "at": "t"} for b in bodies]}
        return Host()

    def again(self, host, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = ri.main(["--merge-base", self.base, "--out-dir", self.out, "--pr", "7", "--repo", self.repo, "--criteria",
                            "fn-book-visit/criterion-1,fn-book-visit/never-1"] + list(args), host)
        with open(os.path.join(self.out, "inputs.json")) as fh:
            return code, json.loads(out.getvalue()), json.load(fh)

    def test_S16_a_second_review_gets_what_changed_and_the_last_findings(self):
        """S16: the range starts at the last verdict's commit, and the last must-fix findings come with it."""
        optional = dict(self.F1, id="F2", severity="Optional")
        done = dict(self.F1, id="F3")
        host = self.host([self.F1, optional, done], done)
        self.write("src/book.py", "def book():\n    lock()\n    return True\n")
        sh(self.repo, "commit", "-qam", "fix")
        code, r, inputs = self.again(host)
        self.assertEqual((code, r["round"], inputs["touched"]), (0, "again", ["src/book.py"]))
        review = inputs["review"]
        self.assertEqual([f["id"] for f in review["earlier"]], ["F1"])
        self.assertEqual([(f["id"], f.get("accepted")) for f in review["settled"]], [("F3", "it ships"), ("F2", None)])
        self.assertEqual((review["changed"], review["last_id"]), ({"src/book.py": [[2, 2]]}, 3))
        self.assertEqual(inputs["criteria"], ["fn-book-visit/never-1"])  # claimed since; the other was checked
        with open(os.path.join(self.out, "change.diff")) as fh:
            self.assertNotIn("tests/test_book.py", fh.read())

    def test_S16_lines_a_merge_of_the_base_brought_in_are_not_the_change(self):
        host = self.host([self.F1])
        sh(self.repo, "checkout", "-q", "main")
        self.write("src/other.py", "y = 2\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "someone else")
        self.base = sh(self.repo, "rev-parse", "HEAD").strip()
        sh(self.repo, "checkout", "-q", "feature/42-book")
        sh(self.repo, "merge", "-q", "--no-edit", "main")
        code, r, inputs = self.again(host)
        self.assertEqual((code, r["nothing_new"]), (1, True))
        self.assertIn("--accept", r["error"])

    def test_S16_a_rewritten_history_is_read_whole(self):
        code, _, inputs = self.again(self.host([self.F1], commit="d" * 40))
        self.assertEqual((code, inputs["review"]["changed"]), (0, None))
        self.assertIn("src/book.py", inputs["touched"])
        self.assertEqual(len(inputs["criteria"]), 2)

    def test_S16_a_deeper_review_gets_the_whole_change_and_the_last_findings(self):
        """S16: the last verdict was light; a standard review reads everything, also with nothing changed."""
        for level, code_, changed, criteria in (("standard", 0, None, 2), ("light", 1, {}, 1)):
            path = os.path.join(self.repo, ".garura/project/issues/42/context/review-work/depth.json")
            self.write(os.path.relpath(path, self.repo), json.dumps({"depth": level, "highest": level, "parts": {}}))
            code, r, inputs = self.again(self.host([self.F1]), "--depth-file", path)
            self.assertEqual((code, inputs["review"]["changed"], len(inputs["criteria"])), (code_, changed, criteria), level)
            self.assertEqual([f["id"] for f in inputs["review"]["earlier"]], ["F1"])
            self.assertEqual(r["deeper"], {"from": "light", "to": "standard"} if level == "standard" else None)

    def test_S14_the_files_of_the_garura_install_reach_no_reviewer(self):
        """S14: they are left out of the diff and the files, and counted in one line."""
        self.write(".garura/install-manifest.json", json.dumps({"record": {"components": [".claude/skills/fix-work"]}}))
        self.write(".claude/skills/fix-work/SKILL.md", "Garura's own\n")
        self.write(".claude/skills/mine/SKILL.md", "the project's\n")
        self.write("CLAUDE.md.new", "new\n")
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "update Garura")
        r = self.collect()
        self.assertEqual(r["not_reviewed"], "2 files of the Garura install are not reviewed")
        with open(r["inputs"]) as fh:
            self.assertEqual(json.load(fh)["touched"], [".claude/skills/mine/SKILL.md", "src/book.py", "tests/test_book.py"])
        with open(os.path.join(self.out, "change.diff")) as fh:
            diff = fh.read()
        self.assertNotIn("Garura's own", diff)
        self.assertNotIn("CLAUDE.md.new", diff)
        self.assertIn("the project's", diff)

    def test_S14_the_pages_drawn_from_the_screens_reach_no_reviewer_and_their_sources_do(self):
        for path in (".garura/product/ux/index.html", ".garura/product/ux/screens/book.html", ".garura/product/ux/screens/book.md", "web/index.html"):
            self.write(path, "words of %s\n" % path)
        sh(self.repo, "add", "-A")
        sh(self.repo, "commit", "-qm", "the screens")
        with open(self.collect()["inputs"]) as fh:
            self.assertEqual(json.load(fh)["touched"], [".garura/product/ux/screens/book.md", "src/book.py", "tests/test_book.py", "web/index.html"])
        with open(os.path.join(self.out, "change.diff")) as fh:
            self.assertNotIn(".garura/product/ux/screens/book.html", fh.read())

    def test_S16_the_status_file_answers_when_the_comment_holds_no_findings(self):
        commit = sh(self.repo, "rev-parse", "HEAD").strip()
        host = self.host([self.F1])
        host.view_pr = lambda ref: {"number": 7, "comments": []}
        self.assertIsNone(ri.last_review(host, "7", self.repo))
        self.write("checkpoint/review-work.json", json.dumps({"last": {"pr": "7", "commit": commit, "findings": [self.F1]}}))
        self.assertEqual(ri.last_review(host, "7", self.repo)["commit"], commit)

    def test_S14_the_reviewers_get_the_scan_grouped_by_rule(self):
        """S14: one entry a rule, worst first, with no P4 and no match that only says a file exists."""
        row = lambda rule, sev, path, line, text: {"standard_id": rule, "severity": sev, "file": path, "line": line, "evidence": text}
        self.write("scan.json", json.dumps({"findings": [
            row("CODE-03", "P2", "a.py", 1, "a.py"), row("DEBT-1", "P4", "a.py", 2, "TODO"),
            row("DATA-17", "P2", "a.py", 3, "email"), row("SEC-06", "P1", "a.py", 4, "upload"), row("SEC-06", "P1", "b.py", 5, "upload")]}))
        r = ri.write_hints(os.path.join(self.repo, "scan.json"), self.out)
        with open(r["hints"]) as fh:
            matches = json.load(fh)["matches"]
        self.assertEqual([(m["id"], m["rule"], m["places"]) for m in matches],
                         [("S1", "SEC-06", [["a.py", 4], ["b.py", 5]]), ("S2", "DATA-17", [["a.py", 3]])])

    def test_empty_change_is_not_ok(self):
        r = ri.collect(sh(self.repo, "rev-parse", "HEAD").strip(), self.out, [], "product", self.repo)
        self.assertFalse(r["ok"])


class TheScanIsAScript(unittest.TestCase):
    """S14: the mechanical scan is a script that asks the context tool for its patterns; no agent and no gatherer."""

    def setUp(self):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
        import test_manifest_support as support
        self.support, self.before = support, os.getcwd()
        self.repo = os.path.realpath(tempfile.mkdtemp())
        os.chdir(self.repo)
        support.lay_tool()
        self.out = ".garura/project/issues/42/context/review-work/inputs"
        support.write(self.out + "/change.diff", "diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n@@ -0,0 +1 @@\n+password = 'hunter2hunter2'\n")
        support.write(self.out + "/touched.txt", "src/a.py\n")
        support.write("src/a.py", "password = 'hunter2hunter2'\n")

    def tearDown(self):
        os.chdir(self.before)
        shutil.rmtree(self.repo, ignore_errors=True)

    def test_it_asks_the_context_tool_for_its_patterns_and_hands_the_matches_on_as_hints(self):
        out = ri.scan(".garura/project/issues/42", self.out, self.repo)
        self.assertTrue(out["ok"], out)
        self.assertTrue(os.path.isfile(".garura/project/issues/42/context/review-work/scan/findings.json"))
        with open(self.out + "/scan.json", encoding="utf-8") as fh:
            self.assertIn("None is a problem until a reviewer says so", json.load(fh)["what"])

    def test_patterns_no_tier_holds_are_an_error_and_never_an_empty_scan(self):
        half = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, half, ignore_errors=True)
        self.support.fixture_pages(half)
        os.remove(os.path.join(half, "context", ri.TAXONOMY))
        self.support.lay_tool(half, self.support.empty_phoenix(os.path.join(half, "phoenix")))
        with self.assertRaises(RuntimeError):
            ri.scan(".garura/project/issues/42", self.out, self.repo)
        self.assertFalse(os.path.exists(self.out + "/scan.json"))


if __name__ == "__main__":
    unittest.main()
