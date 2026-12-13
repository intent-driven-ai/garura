#!/usr/bin/env python3
"""Tests for check_command.py. Run: python3 test_check_command.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_command  # noqa: E402

SCRIPT = os.path.join(HERE, "check_command.py")

ICE = """# build-work

## Intent
Build one task.

## Context
A developer runs it.

## Expectation
- Scenario: S1 — a task with a failing test ends with the test passing
- Scenario: S2 — a task that breaks another test is stopped
"""


def make(files):
    folder = tempfile.mkdtemp(prefix="cmd-")
    for rel, text in files.items():
        path = os.path.join(folder, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return folder


def run(folder):
    proc = subprocess.run([sys.executable, SCRIPT, folder], capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout) if proc.stdout else None


class Scenarios(unittest.TestCase):
    def test_reads_written_ids_and_their_text(self):
        found = check_command.scenarios(ICE)
        self.assertEqual([(s["id"], s["text"]) for s in found], [
            ("S1", "a task with a failing test ends with the test passing"),
            ("S2", "a task that breaks another test is stopped"),
        ])

    def test_numbers_scenarios_with_no_id_in_order(self):
        found = check_command.scenarios("Scenario: first thing\n- Scenario: S7: seventh\n* Scenario: third one\n")
        self.assertEqual([s["id"] for s in found], ["S1", "S7", "S3"])
        self.assertEqual([s["written"] for s in found], [False, True, False])

    def test_bold_and_plain_scenario_lines(self):
        found = check_command.scenarios("- **Scenario:** S1 — bold\nScenario: S2 - plain\n## Scenarios\n")
        self.assertEqual([(s["id"], s["text"]) for s in found], [("S1", "bold"), ("S2", "plain")])

    def test_an_id_stands_on_its_own(self):
        s1 = {"id": "S1", "text": "x y z"}
        self.assertFalse(check_command.mentions("covers S10 and S11", s1))
        self.assertTrue(check_command.mentions("covers (S1).", s1))

    def test_first_five_words_match_with_case_and_punctuation_ignored(self):
        s = {"id": "S9", "text": "A task, with a failing test ends here"}
        self.assertTrue(check_command.mentions("Step 3: a TASK with a failing-test", s))
        self.assertFalse(check_command.mentions("a task with a", s))


class Command(unittest.TestCase):
    def test_covered_by_id_in_step_and_test_is_ok(self):
        folder = make({
            "SKILL.md": "1. Run the task (S1).\n2. Stop when another test breaks (S2).\n",
            "reference/ice.md": ICE,
            "scripts/run.py": "",
            "scripts/test_run.py": "# S1\n# S2\n",
        })
        code, out = run(folder)
        self.assertEqual(code, 0)
        self.assertEqual(out, {"ok": True, "scenarios": ["S1", "S2"], "uncovered_in_skill": [], "uncovered_in_tests": []})

    def test_covered_by_first_five_words_is_ok(self):
        folder = make({
            "SKILL.md": "A task with a failing test is run. A task that breaks another test stops.\n",
            "reference/ice.md": ICE,
            "tests/scenarios.md": "a task with a failing test\na task that breaks another\n",
        })
        self.assertEqual(run(folder)[0], 0)

    def test_uncovered_scenarios_are_named_and_exit_1(self):
        folder = make({
            "SKILL.md": "1. Run the task (S1).\n",
            "reference/ice.md": ICE,
            "scripts/test_run.py": "# S2\n",
        })
        code, out = run(folder)
        self.assertEqual(code, 1)
        self.assertEqual((out["ok"], out["uncovered_in_skill"], out["uncovered_in_tests"]), (False, ["S2"], ["S1"]))

    def test_a_script_that_is_not_a_test_does_not_count(self):
        folder = make({
            "SKILL.md": "S1 S2\n",
            "reference/ice.md": ICE,
            "scripts/run.py": "# S1 S2\n",
        })
        code, out = run(folder)
        self.assertEqual((code, out["uncovered_in_tests"]), (1, ["S1", "S2"]))

    def test_no_ice_is_not_ok(self):
        code, out = run(make({"SKILL.md": "x\n"}))
        self.assertEqual((code, out["ok"]), (1, False))
        self.assertIn("reference/ice.md", out["error"])

    def test_an_ice_with_no_scenario_is_not_ok(self):
        code, out = run(make({"SKILL.md": "x\n", "reference/ice.md": "## Intent\nx\n"}))
        self.assertEqual((code, out["ok"]), (1, False))
        self.assertIn("Scenario", out["error"])

    def test_wrong_usage_exits_2(self):
        proc = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
