"""Tests for the /fix-work scripts (#1076). Run from this folder or the repo root:
    python3 -m unittest test_fix_work
    python3 -m unittest core/components/plays/fix-work/scripts/test_fix_work.py

Each test builds a small git project in a temporary folder: a shop's discount code (src/), its
two earlier tests (tests/), a plan file and a model page, and the run's folder W under
.garura/project/issues/41/context/fix-work/. The project's test tool is fixtures/fake_runner.py,
which writes a JUnit XML report from outcomes.json.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
SPINE = os.path.join(FIX, "spine.yaml")
ISSUES = os.path.join(FIX, "issues.json")

CONFIG = """\
platform: github
trackers:
  work:
    platform: github
    owner: example-org
    name: example-repo
gates:
{gates}
"""


def run(script, *args, cwd=None):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script), *args],
                          capture_output=True, text=True, cwd=cwd)
    return proc.returncode, proc.stdout, proc.stderr


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(textwrap.dedent(data) if isinstance(data, str) else json.dumps(data, indent=2))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=Tester", "-c", "user.email=t@example.com",
                           *args], capture_output=True, text=True, check=True).stdout.strip()


class Base(unittest.TestCase):
    """A git project with the defect in it, and the run's folder W."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        r = self.repo
        shutil.copy(os.path.join(FIX, "fake_runner.py"), self.mk(r))
        write(os.path.join(r, "src", "discount.py"), "def apply_code(order, code):\n    order.append(code)\n")
        write(os.path.join(r, "src", "receipt.py"), "TAX = 'down'\n")
        write(os.path.join(r, "tests", "test_discount.py"), "def test_applies_once(): ...\n")
        write(os.path.join(r, ".garura", "project", "plans", "41.yaml"), "id: 41\n")
        write(os.path.join(r, ".garura", "product", "product-os", "page.md"), "# Page\n")
        # outcomes.json and out/ stand for the test tool's own state, not code
        write(os.path.join(r, ".gitignore"), "outcomes.json\nout/\n")
        self.outcomes({"discount::applies_once": "pass", "discount::two_codes": "pass"})
        git(r, "init", "-q")
        git(r, "add", "-A")
        git(r, "commit", "-q", "-m", "start")
        self.head = git(r, "rev-parse", "HEAD")
        self.w = os.path.join(r, ".garura", "project", "issues", "41", "context", "fix-work")
        self.config = os.path.join(self.tmp, "config.yaml")
        self.set_gates("  default: on\n  classes:\n    standard: on\n  plays:\n    fix-work: off")
        self.understanding = os.path.join(self.w, "understanding.json")
        shutil.copy(os.path.join(FIX, "understanding-fix.json"), self.mk(self.understanding, file=True))
        shutil.copytree(os.path.join(FIX, "parts"), os.path.join(self.w, "parts"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def mk(path, file=False):
        os.makedirs(os.path.dirname(path) if file else path, exist_ok=True)
        return path

    def set_gates(self, gates):
        write(self.config, CONFIG.format(gates=gates))

    def outcomes(self, data):
        os.makedirs(os.path.join(self.repo, "out"), exist_ok=True)
        write(os.path.join(self.repo, "outcomes.json"), data)

    def new_need(self):
        shutil.copy(os.path.join(FIX, "understanding-new-need.json"), self.understanding)

    def edit_understanding(self, **changes):
        u = load(self.understanding)
        u.update(changes)
        write(self.understanding, u)


# --- the snapshot and the report -----------------------------------------------------------------

class TakeSnapshot(Base):
    def snap(self, issue):
        return run("take_snapshot.py", "--issue", str(issue), "--config", self.config, "--out",
                   os.path.join(self.w, "tracker-snapshot.json"), "--issues-json", ISSUES)

    def test_open_issue_writes_snapshot_and_report(self):
        code, _, err = self.snap(41)
        self.assertEqual(code, 0, err)
        snap = load(os.path.join(self.w, "tracker-snapshot.json"))
        self.assertEqual((snap["issue"], snap["items"][0]["id"], snap["items"][0]["state"]), ("41", "41", "open"))
        report = read(os.path.join(self.w, "report.md"))
        self.assertTrue(report.startswith("# Guest total is wrong"))
        self.assertIn("the total is reduced twice", report)

    def test_closed_issue_stops(self):
        code, out, _ = self.snap(42)
        self.assertEqual(code, 1)
        self.assertIn("closed", out)
        self.assertFalse(os.path.exists(os.path.join(self.w, "tracker-snapshot.json")))

    def test_unknown_issue_is_bad_input(self):
        self.assertEqual(self.snap(999)[0], 2)


# --- the understanding ---------------------------------------------------------------------------

class CheckUnderstanding(Base):
    def setUp(self):
        super().setUp()
        run("take_snapshot.py", "--issue", "41", "--config", self.config, "--out",
            os.path.join(self.w, "tracker-snapshot.json"), "--issues-json", ISSUES)

    def check(self, parts=None):
        out = os.path.join(self.w, "understanding-check.json")
        code, _, err = run("check_understanding.py", "--understanding", self.understanding, "--parts",
                           parts or os.path.join(self.w, "parts"), "--spine", SPINE, "--repo", self.repo,
                           "--report", os.path.join(self.w, "report.md"), "--out", out)
        self.assertNotEqual(code, 2, err)
        return code, load(out)

    def test_fix_understanding_passes(self):
        code, rep = self.check()
        self.assertEqual((code, rep["problems"]), (0, []))
        self.assertEqual(rep["feature"], "ft-apply-discount")
        self.assertEqual(len(rep["found_on_the_way"]), 1)

    def test_new_need_passes(self):
        self.new_need()
        code, rep = self.check()
        self.assertEqual((code, rep["outcome"]), (0, "new_need"))

    def test_new_need_with_no_text_fails(self):
        self.new_need()
        self.edit_understanding(new_need="  ")
        self.assertEqual(self.check()[0], 1)

    def test_cause_copying_the_report_fails(self):
        u = load(self.understanding)
        u["cause"]["logic"] = ("The total is reduced twice. The guest pays less than the right price "
                               "because the code is applied again.")
        write(self.understanding, u)
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("logic copies the report" in p for p in rep["problems"]))

    def test_unknown_feature_and_missing_files_fail(self):
        u = load(self.understanding)
        u["feature"]["id"] = "ft-nowhere"
        u["cause"]["file"] = "src/nowhere.py"
        u["files_to_change"] = ["src/gone.py"]
        write(self.understanding, u)
        problems = self.check()[1]["problems"]
        self.assertTrue(any("ft-nowhere is not in the spine" in p for p in problems))
        self.assertTrue(any("src/nowhere.py, which does not exist" in p for p in problems))
        self.assertTrue(any("src/gone.py does not exist" in p for p in problems))

    def test_no_feature_for_a_fix_fails(self):
        self.edit_understanding(feature=None)
        self.assertTrue(any("no feature" in p for p in self.check()[1]["problems"]))

    def test_existing_test_without_why_and_open_without_update_fail(self):
        u = load(self.understanding)
        u["existing_tests"][1]["why_it_passes"] = ""
        u["open"] = [{"point": "How long a code lasts", "memory_update": ""}]
        u["sources"].append({"part": "cause", "source": ""})
        write(self.understanding, u)
        problems = self.check()[1]["problems"]
        self.assertTrue(any("discount::two_codes has no why_it_passes" in p for p in problems))
        self.assertTrue(any("How long a code lasts has no memory_update" in p for p in problems))
        self.assertTrue(any("Source entry 4" in p for p in problems))

    def test_builder_part_with_tests_heading_and_steps_fails(self):
        parts = os.path.join(FIX, "parts-bad")
        code, rep = self.check(parts)
        problems = rep["problems"]
        self.assertEqual(code, 1)
        self.assertTrue(any("existing test's id discount::applies_once" in p for p in problems))
        self.assertTrue(any("tests/test_discount.py" in p for p in problems))
        self.assertTrue(any("Expectation heading" in p for p in problems))
        self.assertTrue(any("numbered steps list" in p for p in problems))

    def test_spec_and_test_file_names_are_caught_but_plain_words_are_not(self):
        b = os.path.join(self.w, "parts", "builder.md")
        write(b, read(b) + "\nThe latest_total stays. As the spec says.\n")
        self.assertEqual(self.check()[0], 0)
        write(b, read(b) + "\nSee cart.spec.ts and order_test.go.\n")
        problems = self.check()[1]["problems"]
        self.assertTrue(any("cart.spec.ts" in p for p in problems))
        self.assertTrue(any("order_test.go" in p for p in problems))


# --- the agree stop -----------------------------------------------------------------------------

class FixGate(Base):
    def resolve(self, skip="false", by=None):
        out = os.path.join(self.w, "fix-gate.json")
        args = ["resolve", "--config", self.config, "--skip-agree", skip, "--out", out]
        if by:
            args += ["--by", by]
        code, _, err = run("fix_gate.py", *args)
        self.assertEqual(code, 0, err)
        return out, load(out)

    def test_off_by_setting_is_settled_and_says_not_agreed(self):
        _, gate = self.resolve()
        self.assertEqual((gate["state"], gate["settled"], gate["agreed"]), ("skipped_by_config", True, False))
        self.assertIn("not agreed by a person", gate["note"])

    def test_nothing_set_means_off(self):
        self.set_gates("  conditional:\n    streak: 3")
        _, gate = self.resolve()
        self.assertEqual((gate["state"], gate["source"]), ("skipped_by_config", "none set (off)"))

    def test_on_waits_then_sent_back_then_agreed(self):
        self.set_gates("  plays:\n    fix-work: on")
        out, gate = self.resolve()
        self.assertEqual((gate["state"], gate["settled"]), ("waiting", False))
        run("fix_gate.py", "record", "--gate", out, "--answer", "sent_back", "--by", "the technical lead")
        self.assertFalse(load(out)["settled"])
        run("fix_gate.py", "record", "--gate", out, "--answer", "agreed", "--by", "the technical lead")
        gate = load(out)
        self.assertTrue(gate["settled"] and gate["agreed"] and gate["agreed_at"])

    def test_skip_key_is_recorded_and_pinned_ignores_it(self):
        self.set_gates("  plays:\n    fix-work: on")
        _, gate = self.resolve("true", by="the developer")
        self.assertEqual((gate["state"], gate["skipped_by"], gate["settled"]), ("skipped_by_key", "the developer", True))
        self.set_gates("  plays:\n    fix-work: pinned")
        _, gate = self.resolve("true")
        self.assertEqual((gate["state"], gate["settled"]), ("waiting", False))
        self.assertIn("pinned", gate["problems"][0])

    def test_old_skip_flag_and_wrong_answer(self):
        out = os.path.join(self.w, "g.json")
        self.assertEqual(run("fix_gate.py", "resolve", "--config", self.config, "--skip-arg", "false",
                             "--out", out)[0], 0)
        self.assertEqual(run("fix_gate.py", "record", "--gate", out, "--answer", "confirmed", "--by", "x")[0], 2)


# --- the check and the test check ------------------------------------------------------------------

class RunCheckAndCheckTests(Base):
    TESTS = [{"id": "repeat::once_on_order", "file": "tests/test_repeat.py", "wrong_result": 1,
              "expected_result": "a code entered twice is on the order once"},
             {"id": "repeat::total_drops_once", "file": "tests/test_repeat.py", "wrong_result": 2,
              "expected_result": "the total drops once for a code entered twice"}]
    OLD = {"discount::applies_once": "pass", "discount::two_codes": "pass"}

    def setUp(self):
        super().setUp()
        self.harness = os.path.join(self.w, "harness.json")
        self.check_dir = os.path.join(self.w, "check")
        self.set_harness(tests=[])

    def set_harness(self, tests, no_test=None, corrected=None, files=("tests/test_repeat.py",)):
        write(self.harness, {
            "test_command": "python3 fake_runner.py out/report.xml",
            "report": {"format": "junit-xml", "path": "out/report.xml"}, "cwd": ".",
            "test_files": list(files), "tests": tests, "no_test": no_test or [],
            "corrected": corrected or []})

    def check_run(self, kind):
        return run("run_check.py", "--harness", self.harness, "--run", kind, "--out-dir",
                   self.check_dir, "--repo", self.repo, cwd=self.repo)

    def check_tests(self):
        out = os.path.join(self.w, "test-check.json")
        code, _, err = run("check_tests.py", "--harness", self.harness, "--parts",
                           os.path.join(self.w, "parts", "tests.md"), "--check-dir", self.check_dir,
                           "--understanding", self.understanding, "--repo", self.repo,
                           "--start-head", self.head, "--out", out, cwd=self.repo)
        self.assertNotEqual(code, 2, err)
        return code, load(out)

    def red(self):
        self.assertEqual(self.check_run("baseline")[0], 0)
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "def test_once_on_order(): ...\n")
        self.set_harness(self.TESTS)
        self.outcomes(dict(self.OLD, **{"repeat::once_on_order": "fail", "repeat::total_drops_once": "fail"}))
        self.assertEqual(self.check_run("first")[0], 0)

    def green(self, last=None):
        write(os.path.join(self.repo, "src", "discount.py"),
              "def apply_code(order, code):\n    if code not in order:\n        order.append(code)\n")
        all_pass = {k: "pass" for k in load(os.path.join(self.repo, "outcomes.json"))}
        self.outcomes(dict(all_pass, **{"repeat::total_drops_once": "fail"}))
        self.check_run("again")
        self.outcomes(last or all_pass)
        self.check_run("last")
        self.check_run("tidy")

    def test_defect_fixed_red_green_tidy_passes(self):
        self.red()
        self.assertEqual(load(os.path.join(self.check_dir, "sent-back.json"))["tests"], [])
        self.assertEqual(load(os.path.join(self.w, "failing.json"))["still_failing"],
                         ["a code entered twice is on the order once",
                          "the total drops once for a code entered twice"])
        self.green()
        code, rep = self.check_tests()
        self.assertEqual((code, rep["problems"]), (0, []))
        self.assertEqual((rep["tests"], rep["project_tests"]), (2, 4))

    def test_failing_names_hold_no_test_id(self):
        self.red()
        text = read(os.path.join(self.w, "failing.json"))
        self.assertNotIn("repeat::", text)
        self.assertNotIn("test_repeat", text)

    def test_corrected_test_with_reason_passes(self):
        self.OLD = dict(self.OLD, **{"discount::total_after_repeat": "pass"})
        self.outcomes(self.OLD)
        self.set_harness([], files=("tests/test_repeat.py", "tests/test_discount.py"))
        self.check_run("baseline")
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "def test_once_on_order(): ...\n")
        write(os.path.join(self.repo, "tests", "test_discount.py"), "def test_total_after_repeat(): 90\n")
        corrected = [{"id": "discount::total_after_repeat", "file": "tests/test_discount.py",
                      "reason": "It asserted 80, the doubled discount; the right total is 90."}]
        tests = self.TESTS + [{"id": "discount::total_after_repeat", "file": "tests/test_discount.py",
                               "wrong_result": 2, "expected_result": "the total drops once"}]
        self.set_harness(tests, corrected=corrected, files=("tests/test_repeat.py", "tests/test_discount.py"))
        self.outcomes(dict(self.OLD, **{"repeat::once_on_order": "fail", "repeat::total_drops_once": "fail",
                                        "discount::total_after_repeat": "fail"}))
        self.check_run("first")
        self.green()
        code, rep = self.check_tests()
        self.assertEqual((code, rep["problems"]), (0, []))
        self.assertEqual(rep["corrected"], ["discount::total_after_repeat"])
        # the same correction with no reason fails
        corrected[0]["reason"] = ""
        self.set_harness(tests, corrected=corrected, files=("tests/test_repeat.py", "tests/test_discount.py"))
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("gives no reason" in p for p in rep["problems"]))

    def test_old_test_file_changed_with_no_correction_fails(self):
        self.set_harness([], files=("tests/test_repeat.py", "tests/test_discount.py"))
        self.check_run("baseline")
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "def test_once_on_order(): ...\n")
        write(os.path.join(self.repo, "tests", "test_discount.py"), "# weakened\n")
        self.set_harness(self.TESTS, files=("tests/test_repeat.py", "tests/test_discount.py"))
        self.outcomes(dict(self.OLD, **{"repeat::once_on_order": "fail", "repeat::total_drops_once": "fail"}))
        self.check_run("first")
        self.green()
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("tests/test_discount.py changed between the baseline and the first run" in p
                            for p in rep["problems"]))

    def test_run_of_only_part_of_the_tests_fails(self):
        self.red()
        self.green(last={"repeat::once_on_order": "pass", "repeat::total_drops_once": "pass"})
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("ran only part of the project's tests: 2 of 4" in p for p in rep["problems"]))

    def test_test_passing_at_first_is_sent_back(self):
        self.check_run("baseline")
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "x\n")
        self.set_harness(self.TESTS)
        self.outcomes(dict(self.OLD, **{"repeat::once_on_order": "pass", "repeat::total_drops_once": "fail"}))
        self.check_run("first")
        sent = load(os.path.join(self.check_dir, "sent-back.json"))["tests"]
        self.assertEqual([(s["id"], s["wrong_result"], s["result"]) for s in sent],
                         [("repeat::once_on_order", 1, "pass")])
        self.green()
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("first run, repeat::once_on_order is pass" in p for p in rep["problems"]))

    def test_code_before_red_fails(self):
        self.check_run("baseline")
        write(os.path.join(self.repo, "src", "discount.py"), "early = True\n")
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "x\n")
        self.set_harness(self.TESTS)
        self.outcomes(dict(self.OLD, **{"repeat::once_on_order": "fail", "repeat::total_drops_once": "fail"}))
        self.check_run("first")
        self.green()
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("code written before every test failed" in p for p in rep["problems"]))

    def test_test_changed_after_first_fails(self):
        self.red()
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "def test_once_on_order(): pass  # weakened\n")
        self.green()
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("tests/test_repeat.py changed between the first run" in p for p in rep["problems"]))

    def test_wrong_result_with_no_test_fails_and_no_test_line_passes(self):
        self.red()
        self.green()
        self.set_harness(self.TESTS[:1])
        code, rep = self.check_tests()
        self.assertIn("Wrong result 2 has no test and no line that says why.", rep["problems"])
        self.set_harness(self.TESTS[:1], no_test=[{"wrong_result": 2, "why": "the total is shown only by the payment page"}])
        self.assertEqual(self.check_tests()[0], 0)

    def test_new_need_is_ok_with_note_only_when_nothing_changed(self):
        self.new_need()
        code, rep = self.check_tests()
        self.assertEqual((code, rep["note"]), (0, "new need: nothing fixed"))
        write(os.path.join(self.repo, "src", "discount.py"), "changed = True\n")
        code, rep = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("src/discount.py changed" in p for p in rep["problems"]))


# --- what the builder is handed --------------------------------------------------------------------

class CheckBuilderInputs(Base):
    def setUp(self):
        super().setUp()
        self.harness = os.path.join(self.w, "harness.json")
        write(self.harness, {"test_command": "x", "report": {"format": "junit-xml", "path": "r.xml"},
                             "cwd": ".", "test_files": ["tests/test_repeat.py"],
                             "tests": [{"id": "repeat::once_on_order", "file": "tests/test_repeat.py",
                                        "wrong_result": 1, "expected_result": "a code entered twice is on the order once"}],
                             "no_test": [], "corrected": []})
        write(os.path.join(self.w, "failing.json"), {"still_failing": ["a code entered twice is on the order once"]})

    def contract(self, **extra):
        inputs = {"builder_part": os.path.join(self.w, "parts", "builder.md"),
                  "still_failing": os.path.join(self.w, "failing.json")}
        inputs.update(extra.pop("inputs", {}))
        data = {"task": "Fix the defect from the builder's part.", "inputs": inputs,
                "avoid_paths": ["tests/**", "**/test_*.py"],
                "outputs": {"report": os.path.join(self.w, "build", "report-1.json")}}
        data.update(extra)
        write(os.path.join(self.w, "contracts", "builder-1.json"), data)
        out = os.path.join(self.w, "builder-inputs-check.json")
        code, _, err = run("check_builder_inputs.py", "--contracts", os.path.join(self.w, "contracts"),
                           "--harness", self.harness, "--out", out, "--repo", self.repo,
                           "--start-head", self.head)
        self.assertNotEqual(code, 2, err)
        return code, load(out)

    def test_clean_contract_passes(self):
        code, rep = self.contract()
        self.assertEqual((code, rep["problems"]), (0, []))

    def test_contract_naming_the_test_writers_part_fails(self):
        code, rep = self.contract(inputs={"extra": os.path.join(self.w, "parts", "tests.md")})
        self.assertEqual(code, 1)
        self.assertTrue(any("the test writer's part" in p for p in rep["problems"]))

    def test_contract_naming_the_understanding_fails(self):
        code, rep = self.contract(inputs={"extra": os.path.join(self.w, "understanding.json")})
        self.assertEqual(code, 1)
        self.assertTrue(any("names the understanding" in p for p in rep["problems"]))

    def test_contract_naming_an_existing_test_file_and_evals_fails(self):
        code, rep = self.contract(inputs={"a": "tests/test_discount.py",
                                          "b": ".garura/project/plans/41/evals/eval.41.md"})
        self.assertEqual(code, 1)
        self.assertTrue(any("test file tests/test_discount.py" in p for p in rep["problems"]))
        self.assertTrue(any("evals folder" in p for p in rep["problems"]))

    def test_builder_part_holding_an_existing_test_id_fails(self):
        b = os.path.join(self.w, "parts", "builder.md")
        write(b, read(b) + "\nLike discount::two_codes.\n")
        code, rep = self.contract()
        self.assertEqual(code, 1)
        self.assertTrue(any("test id discount::two_codes" in p for p in rep["problems"]))

    def test_new_need_has_no_builder(self):
        self.new_need()
        out = os.path.join(self.w, "builder-inputs-check.json")
        code, _, _ = run("check_builder_inputs.py", "--contracts", os.path.join(self.w, "contracts"),
                         "--harness", self.harness, "--out", out, "--repo", self.repo,
                         "--start-head", self.head)
        self.assertEqual((code, load(out)["note"]), (0, "new need: nothing fixed"))


# --- scope ---------------------------------------------------------------------------------------

class CheckScope(Base):
    def setUp(self):
        super().setUp()
        self.snapshot = os.path.join(self.w, "tracker-snapshot.json")
        run("take_snapshot.py", "--issue", "41", "--config", self.config, "--out", self.snapshot,
            "--issues-json", ISSUES)
        self.harness = os.path.join(self.w, "harness.json")
        write(self.harness, {"test_command": "x", "report": {"format": "junit-xml", "path": "out/report.xml"},
                             "cwd": ".", "test_files": ["tests/test_repeat.py"], "tests": []})
        write(os.path.join(self.repo, "src", "discount.py"), "fixed = True\n")
        write(os.path.join(self.repo, "tests", "test_repeat.py"), "x\n")

    def check(self, issues=ISSUES):
        out = os.path.join(self.w, "scope-check.json")
        code, _, err = run("check_scope.py", "--understanding", self.understanding, "--reports",
                           os.path.join(self.w, "build"), "--start-head", self.head, "--snapshot",
                           self.snapshot, "--config", self.config, "--harness", self.harness,
                           "--repo", self.repo, "--out", out, "--issues-json", issues)
        self.assertNotEqual(code, 2, err)
        return code, load(out)

    def test_named_files_and_tests_pass(self):
        code, rep = self.check()
        self.assertEqual((code, rep["problems"]), (0, []))

    def test_file_outside_without_reason_fails_and_with_reason_passes(self):
        write(os.path.join(self.repo, "src", "receipt.py"), "TAX = 'nearest'\n")
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("src/receipt.py changed, but the understanding does not name it" in p
                            for p in rep["problems"]))
        write(os.path.join(self.w, "build", "report-1.json"),
              {"files_changed": ["src/discount.py", "src/receipt.py"],
               "reasons": {"src/receipt.py": "apply_code's new check reads the order's codes through receipt.py's helper"}})
        code, rep = self.check()
        self.assertEqual((code, rep["problems"]), (0, []))
        self.assertEqual(rep["outside_with_reason"][0]["path"], "src/receipt.py")

    def test_plan_file_and_model_page_change_fail(self):
        write(os.path.join(self.repo, ".garura", "project", "plans", "41.yaml"), "id: 41\nstatus: Done\n")
        os.remove(os.path.join(self.repo, ".garura", "product", "product-os", "page.md"))
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("changed .garura/project/plans/41.yaml" in p for p in rep["problems"]))
        self.assertTrue(any("removed .garura/product/product-os/page.md" in p for p in rep["problems"]))

    def test_commit_fails(self):
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "a commit")
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("made a commit" in p for p in rep["problems"]))

    def test_changed_issue_fails(self):
        data = load(ISSUES)
        data["issues"][0]["state"] = "closed"
        data["issues"][0]["body"] = "changed"
        alt = os.path.join(self.tmp, "issues2.json")
        write(alt, data)
        code, rep = self.check(alt)
        self.assertEqual(code, 1)
        self.assertTrue(any("state of #41" in p for p in rep["problems"]))
        self.assertTrue(any("text of #41" in p for p in rep["problems"]))

    def test_new_need(self):
        self.new_need()
        code, rep = self.check()
        self.assertEqual(code, 1)  # code and a test changed, yet nothing is to be fixed
        os.remove(os.path.join(self.repo, "tests", "test_repeat.py"))
        git(self.repo, "checkout", "--", "src/discount.py")
        code, rep = self.check()
        self.assertEqual((code, rep["note"], rep["problems"]), (0, "new need: nothing fixed", []))


# --- the builder's reads ------------------------------------------------------------------------

class CheckSessionReads(Base):
    def test_builder_read_of_a_test_is_flagged_and_does_not_stop(self):
        harness = os.path.join(self.w, "harness.json")
        write(harness, {"test_files": ["tests/test_repeat.py"], "tests": []})
        ledger = os.path.join(self.tmp, "projects", "sess-1.jsonl")
        line = lambda tool, inp: json.dumps({"type": "assistant", "timestamp": "2026-12-11T10:00:00Z",
                                             "message": {"content": [{"type": "tool_use", "name": tool,
                                                                      "input": inp}]}}) + "\n"
        write(ledger, line("Read", {"file_path": "src/discount.py"}))
        sub = os.path.join(self.tmp, "projects", "sess-1", "subagents")
        write(os.path.join(sub, "agent-b.meta.json"), {"agentType": "code-builder"})
        write(os.path.join(sub, "agent-b.jsonl"), line("Bash", {"command": "cat tests/test_repeat.py"}))
        stamp = os.path.join(self.tmp, "stamp.json")
        write(stamp, {"ledger_file": ledger, "start_offset": 0, "started_at": "2026-12-11T09:00:00Z"})
        out = os.path.join(self.w, "session-reads.json")
        code, _, _ = run("check_session_reads.py", "--stamp", stamp, "--harness", harness,
                         "--plans-dir", ".garura/project/plans/", "--out", out)
        rep = load(out)
        self.assertEqual(code, 0)
        self.assertEqual([(f["path"], f["agent"]) for f in rep["flags"]], [("tests/test_repeat.py", "agent-b")])


class CopiedScripts(unittest.TestCase):
    def test_shared_scripts_are_unchanged_copies(self):
        main = os.path.join(HERE, "..", "..", "build-play", "references")
        for name in ("preflight.py", "session_stamp.py", "check_stop_condition.py", "platform_adapter.py"):
            with open(os.path.join(HERE, name), "rb") as a, open(os.path.join(main, name), "rb") as b:
                self.assertEqual(a.read(), b.read(), name)

    def test_fake_runner_is_build_works(self):
        theirs = os.path.join(HERE, "..", "..", "build-work", "scripts", "fixtures", "fake_runner.py")
        with open(os.path.join(FIX, "fake_runner.py"), "rb") as a, open(theirs, "rb") as b:
            self.assertEqual(a.read(), b.read())


if __name__ == "__main__":
    unittest.main()
