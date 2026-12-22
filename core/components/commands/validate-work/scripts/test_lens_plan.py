#!/usr/bin/env python3
"""Tests of lens_plan.py: which lenses run, why one is skipped, and what each auditor is given."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lens_plan as lp  # noqa: E402

CONSTRAINTS = """# Constraints

## Floor (always enforced, no setup needed)
- No secrets in source

## Enforced
| Dimension | Rule | Why this number | Checked by | Runs at |
|-----------|------|-----------------|------------|---------|
| Types | zero type errors | the floor | `mypy .` | every edit |
| Page speed | LCP at most 2.5 s on the booking page | the published good threshold | `npx lighthouse http://localhost:3000 --output json` | CI |
| API latency | p95 under 200 ms for GET /slots | a simple read | `k6 run load/slots.js` | CI |
| Start-up | `--help` run under 0.5 s | people run it often | `hyperfine 'clinic --help'` | CI |
| Batch import | 10000 records in under 60 s | the nightly window | `python3 bench/import.py` | CI |
| Response size | keep responses small | none yet | `curl -s localhost:3000/slots` | CI |
| Cold start | the service is ready in 3 s | the health check | (none yet) | CI |
| Accessibility | zero critical or serious violations | the floor | `npx @axe-core/cli http://localhost:3000` | CI |
| Dependencies | nothing at high or above | lower is noise | `osv-scanner -r .` | CI |

## Measured, not yet enforced
| Metric | Today | Direction |
|--------|-------|-----------|
| Project coverage | 62.4% | must not fall |
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.issue = os.path.join(self.tmp, ".garura", "project", "issues", "42")
        os.makedirs(os.path.join(self.issue, "evidence", "eval"))
        with open(os.path.join(self.issue, "evidence", "eval", "fn-a.feature"), "w") as fh:
            fh.write("# Feature: fn-a\n")
        self.constraints = os.path.join(self.tmp, "CONSTRAINTS.md")
        self.ux = os.path.join(self.tmp, "design", "ux")
        os.makedirs(self.ux)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_constraints(self, text):
        with open(self.constraints, "w") as fh:
            fh.write(text)

    def plan(self, lenses=None, address=None):
        result = lp.plan(self.issue, lenses, self.constraints, self.ux, address)
        return {l["lens"]: l for l in result["lenses"]}


class TestWhichLenses(Base):
    def test_S4_default_is_functional_plus_every_lens_constraints_enforces(self):
        self.write_constraints(CONSTRAINTS)
        self.assertEqual(list(self.plan()), ["functional", "performance", "accessibility", "security"])

    def test_S4_default_with_only_a_security_row(self):
        self.write_constraints("## Enforced\n| Dimension | Rule | Checked by | Runs at |\n|---|---|---|---|\n"
                               "| Secrets | none in source | `gitleaks detect --redact` | CI |\n")
        self.assertEqual(list(self.plan()), ["functional", "security"])

    def test_S4_lens_names_only_those_lenses(self):
        self.write_constraints(CONSTRAINTS)
        self.assertEqual(list(self.plan(["security"])), ["security"])

    def test_S4_an_unknown_lens_stops_with_exit_2(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = lp.main(["--issue-dir", self.issue, "--lens", "speed"])
        self.assertEqual(code, 2)
        self.assertIn("unknown lens speed", json.loads(buf.getvalue())["error"])

    def test_S1_functional_is_skipped_with_a_reason_when_there_is_no_eval(self):
        shutil.rmtree(os.path.join(self.issue, "evidence", "eval"))
        f = self.plan(["functional"])["functional"]
        self.assertFalse(f["run"])
        self.assertIn("/shape-work", f["reason"])


class TestPerformance(Base):
    def test_S11_each_row_is_sorted_into_its_kind_of_work(self):
        self.write_constraints(CONSTRAINTS)
        p = self.plan()["performance"]
        kinds = {b["dimension"]: b["kind"] for b in p["budgets"]}
        self.assertEqual(kinds, {"Page speed": "web page", "API latency": "API response",
                                 "Start-up": "start-up or setup", "Batch import": "batch job"})
        self.assertTrue(p["run"])
        self.assertEqual(p["budgets"][1]["command"], "k6 run load/slots.js")

    def test_S5_a_row_with_no_number_or_no_tool_is_not_used_and_says_why(self):
        self.write_constraints(CONSTRAINTS)
        p = self.plan()["performance"]
        why = {n["dimension"]: n["why_not"] for n in p["not_usable"]}
        self.assertEqual(why, {"Response size": "the row has no number",
                               "Cold start": "the row has no tool"})

    def test_S5_performance_with_no_usable_row_is_skipped_never_invented(self):
        self.write_constraints("## Enforced\n| Dimension | Rule | Checked by | Runs at |\n|---|---|---|---|\n"
                               "| Page speed | fast pages | `npx lighthouse x` | CI |\n")
        p = self.plan(["performance"])["performance"]
        self.assertFalse(p["run"])
        self.assertIn("both a number and a tool", p["reason"])
        self.assertEqual(p["budgets"], [])

    def test_S5_performance_asked_for_with_no_row_is_skipped(self):
        self.write_constraints("## Enforced\n| Dimension | Rule | Checked by | Runs at |\n|---|---|---|---|\n")
        p = self.plan(["performance"])["performance"]
        self.assertFalse(p["run"])
        self.assertIn("sets no performance number", p["reason"])

    def test_S5_no_constraints_file_skips_performance(self):
        p = self.plan(["performance"])["performance"]
        self.assertFalse(p["run"])
        self.assertIn("no CONSTRAINTS.md", p["reason"])


class TestAccessibilityAndSecurity(Base):
    def test_S6_a_product_with_no_screen_skips_accessibility(self):
        self.write_constraints(CONSTRAINTS)
        with open(os.path.join(self.ux, "NO-SURFACE.md"), "w") as fh:
            fh.write("# No human-facing surface\n")
        a = self.plan()["accessibility"]
        self.assertFalse(a["run"])
        self.assertIn("no screen", a["reason"])

    def test_accessibility_is_deep_with_a_tool_and_quick_without(self):
        self.write_constraints(CONSTRAINTS)
        self.assertEqual(self.plan()["accessibility"]["mode"], "deep")
        self.write_constraints("## Enforced\n| Dimension | Rule | Checked by | Runs at |\n|---|---|---|---|\n")
        a = self.plan(["accessibility"])["accessibility"]
        self.assertEqual((a["run"], a["mode"], a["bar"]), (True, "quick", "WCAG 2.2 AA"))
        self.assertEqual(self.plan(["accessibility"], "http://localhost:3000")["accessibility"]["mode"], "deep")

    def test_security_runs_on_the_code_or_the_running_product(self):
        self.write_constraints(CONSTRAINTS)
        self.assertEqual(self.plan()["security"]["mode"], "code")
        self.assertEqual(self.plan(address="http://localhost:3000")["security"]["mode"], "running product")
        self.assertEqual(self.plan()["security"]["tools"][0]["command"], "osv-scanner -r .")


class TestIsolation(Base):
    def test_S7_no_auditor_is_given_the_eval_or_another_lens_findings(self):
        self.write_constraints(CONSTRAINTS)
        eval_dir = os.path.join(self.issue, "evidence", "eval")
        for lens, entry in self.plan().items():
            if lens == "functional":
                self.assertIn(eval_dir, entry["gives"])
                self.assertIsNone(entry["agent"])
                continue
            self.assertTrue(entry["agent"].endswith("-auditor"))
            self.assertFalse(any("eval" in g or "audit-" in g for g in entry["gives"]), entry["gives"])
            self.assertIn(eval_dir, entry["never"])
            self.assertIn("the other lenses' findings", entry["never"])
            self.assertIn("the builder's reasoning", entry["never"])


class HiddenTestsOff(Base):
    def test_S16_with_the_hidden_tests_off_the_functional_lens_is_not_run_and_says_why(self):
        path = os.path.join(self.tmp, "depth.json")
        for value, run in (("off", False), ("must-never", True), ("all", True)):
            with open(path, "w") as fh:
                json.dump({"depth": "light", "highest": "light", "parts": {}, "settings": {
                    "checks.hidden-tests": {"value": value, "now": value, "from": "you set it", "parts": {}}}}, fh)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(lp.main(["--issue-dir", self.issue, "--constraints", self.constraints, "--lens", "functional",
                                          "--depth-file", path]), 0)
            lens = json.loads(out.getvalue())["lenses"][0]
            self.assertEqual((lens["run"], lens.get("turned_off", False)), (run, not run))
            self.assertEqual(lens["reason"], "" if run else "not run: hidden tests are off because you set checks.hidden-tests")

    def light(self, *more, design=None):
        """The plan of a run at light, as depth.py decides it."""
        path = os.path.join(self.tmp, "depth.json")
        with open(path, "w") as fh:
            json.dump({"depth": "light", "highest": "standard", "parts": {"fn-a": "standard"}}, fh)  # fn-a is risky
        out = io.StringIO()
        with redirect_stdout(out):
            lp.main(["--issue-dir", self.issue, "--constraints", self.constraints, "--ux", self.ux, "--depth-file", path, "--design",
                     design or os.path.join(self.tmp, "none.md")] + list(more))
        return json.loads(out.getvalue())

    def test_S16_at_light_the_hidden_tests_are_off_for_a_risky_feature_too_and_the_reason_says_light(self):
        self.write_constraints(CONSTRAINTS)
        plan = self.light()
        lens = plan["lenses"][0]
        self.assertEqual((lens["run"], lens["reason"]), (False, "not run: hidden tests are off at light"))
        self.assertEqual([l["lens"] for l in plan["lenses"]], ["functional", "own-tests", "performance", "accessibility", "security"])
        self.assertEqual(plan["not_planned"], [])

    def test_S18_the_projects_own_tests_run_whatever_other_lens_runs_and_only_when_the_hidden_ones_are_off(self):
        self.write_constraints(CONSTRAINTS)
        design = os.path.join(self.tmp, "DESIGN.md")
        with open(design, "w") as fh:
            fh.write("Test command: `npm test`\n")
        plan = {l["lens"]: l for l in self.light(design=design)["lenses"]}
        self.assertEqual((plan["own-tests"]["run"], plan["security"]["run"]), (True, True))
        self.assertIn("own-tests", [l["lens"] for l in self.light("--lens", "functional,security", design=design)["lenses"]])
        self.assertNotIn("own-tests", [l["lens"] for l in self.light("--lens", "security", design=design)["lenses"]])  # the person named one lens
        self.assertNotIn("own-tests", [l["lens"] for l in lp.plan(self.issue, None, self.constraints, self.ux, design=design)["lenses"]])

    def test_S18_the_own_tests_lens_says_whether_the_files_run_apart(self):
        """S18 (#1187): the design's `Test files run apart:` line decides; no line or a no is one call, with why."""
        design = os.path.join(self.tmp, "DESIGN.md")
        for line, apart, why in (("Test files run apart: yes\n", True, ""), ("", False, "the design does not say the test files can run apart"),
                                 ("Test files run apart: no \u2014 they share one database\n", False, "the design says they share one database")):
            with open(design, "w") as fh:
                fh.write("## Tests\n\nTest command: `npm test`\n" + line)
            lens = self.light(design=design)["lenses"][1]
            self.assertEqual((lens["apart"], lens["apart_why"]), (apart, why), line)

    def test_S18_with_nothing_else_to_run_the_projects_own_tests_are_planned(self):
        design = os.path.join(self.tmp, "DESIGN.md")
        with open(design, "w") as fh:
            fh.write("## Tests\n\nTest command: `npm test`\n")
        plan = self.light(design=design)
        self.assertEqual([(l["lens"], l["run"]) for l in plan["lenses"]], [("functional", False), ("own-tests", True)])
        self.assertEqual(plan["lenses"][1]["command"], "npm test")
        self.assertEqual([n["lens"] for n in plan["not_planned"]], ["performance", "accessibility", "security"])
        none = self.light()["lenses"][1]
        self.assertEqual((none["run"], "names no test command" in none["reason"]), (False, True))


if __name__ == "__main__":
    unittest.main()
