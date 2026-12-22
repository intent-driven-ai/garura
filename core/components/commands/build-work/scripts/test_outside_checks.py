#!/usr/bin/env python3
"""S14: which checks of the quality bar run, and when, by the depth of the work and each row's "Runs at".
Run: python3 test_outside_checks.py"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import outside_checks  # noqa: E402

CONSTRAINTS = """# Constraints

## Enforced
| Dimension | Rule | Why this number | Checked by | Runs at |
|---|---|---|---|---|
| Tests | all pass | - | `true tests` | task end |
| Types | no type error | - | `echo types-ran` | every edit |
| Secrets | none in the change | - | `echo scan <base>..HEAD \\| cat` | every commit |
| Code security | no new finding | - | `echo security-ran` | checkpoint |
"""
TODO = "- [x] Task 1: A\n- [x] Checkpoint: one\n- [x] Task 2: B\n- [ ] Task 3: C\n"


class Outside(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        os.makedirs(".garura/product/arch")
        os.makedirs(".garura/project/issues/_unfiled/specs")
        self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS)
        self.put(".garura/product/arch/DESIGN.md", "Test command: `true tests`\n")
        self.put(".garura/project/issues/_unfiled/specs/todo.md", TODO)

    def put(self, path, text):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_it(self, parts, *more, depth="light", bar=None):
        decided = {"depth": depth, "highest": "standard", "parts": parts}
        if bar:  # a value the person set, for every part
            decided["settings"] = {"checks.quality-bar": {"value": bar, "from": "you set it", "now": bar,
                                                          "parts": dict.fromkeys(parts, bar)}}
        self.put("depth.json", json.dumps(decided))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = outside_checks.main(["--depth-file", "depth.json", "--base", "main", "--out", "o.json",
                                        "--log", "o.txt"] + list(more))
        return code, json.loads(out.getvalue())

    def test_S14_basic_runs_types_and_secrets_and_names_what_it_left_out(self):
        code, out = self.run_it({"1": "standard", "2": "light", "3": "standard"}, bar="basic")
        self.assertEqual((code, out["covers"]), (0, "types and secrets"), out)
        self.assertEqual(out["left_out"], [{"dimension": "Code security", "why": "checks.quality-bar is basic"}])
        self.assertEqual([r["dimension"] for r in out["rows"]], ["Types", "Secrets"])
        with open("o.txt", encoding="utf-8") as fh:
            self.assertIn("scan main..HEAD", fh.read())

    def test_S14_a_raised_task_since_the_last_checkpoint_runs_the_full_bar(self):
        code, out = self.run_it({"1": "light", "2": "standard", "3": "light"})
        self.assertEqual((code, out["covers"], len(out["rows"])), (0, "full", 3), out)

    def test_S14_one_task_is_checked_by_its_own_depth(self):
        self.assertEqual(self.run_it({"2": "light"}, "--task", "2")[1]["covers"], "none")
        self.assertEqual(self.run_it({"2": "deep"}, "--task", "2", depth="deep")[1]["covers"], "full")

    def test_S14_a_check_that_fails_or_cannot_run_is_never_a_pass(self):
        for command, result in (("echo broken; false", "fail"), ("no-such-tool-here", "not run"),
                                ("curl <address>", "not run")):
            self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS.replace("echo types-ran", command))
            code, out = self.run_it({"2": "standard"})
            self.assertEqual((code, out["rows"][0]["result"]), (1, result), out)
        self.assertEqual(self.run_it({"2": "standard"}, "--set", "address=x")[1]["rows"][0]["command"], "curl x")

    def test_S14_end_runs_nothing_at_a_checkpoint(self):
        """At end (light) a checkpoint in the middle of the run runs no check outside the tests, and says when they run."""
        code, out = self.run_it({"2": "light"}, "--at", "checkpoint")
        self.assertEqual((code, out["ok"], out["covers"], out["rows"]), (0, True, "none", []), out)
        self.assertEqual(out["plain"], "No check outside the tests is due at this checkpoint: checks.quality-bar is end, "
                                       "so they run once before the run ends.")

    def test_S14_end_runs_every_due_row_at_the_end(self):
        """At end (light) the run's end runs every row once: the older cells and each row due at the end."""
        code, out = self.run_it({"2": "light"}, "--at", "end")
        self.assertEqual((code, out["at"], out["covers"]), (0, "end", "full"), out)
        self.assertEqual([r["dimension"] for r in out["rows"]], ["Types", "Secrets", "Code security"])

    def test_S14_a_row_runs_only_when_its_cadence_is_due(self):
        """A row whose Runs at names a cadence for the depth runs only when that cadence is due."""
        self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS.replace(
            "every commit", "light: run end; standard: checkpoint; deep: every task"))
        names = lambda out: [r["dimension"] for r in out["rows"]]  # noqa: E731
        out = self.run_it({"2": "standard"}, "--at", "checkpoint", depth="standard")[1]
        self.assertEqual((names(out), out["due_at"]["Secrets"]), (["Types", "Secrets", "Code security"], "checkpoint"), out)
        out = self.run_it({"2": "deep"}, "--task", "2", depth="deep")[1]
        self.assertEqual(names(out), ["Types", "Secrets"], out)  # Code security runs at a checkpoint, not after a task
        out = self.run_it({"2": "light"}, "--at", "end", bar="checkpoint")[1]
        self.assertEqual(out["due_at"]["Secrets"], "run end", out)
        out = self.run_it({"2": "light"}, "--at", "checkpoint", bar="checkpoint")[1]
        self.assertEqual(names(out), ["Types", "Code security"], out)
        self.assertIn("Not due yet: Secrets (run end).", out["plain"])

    def test_S14_a_ci_row_is_left_out_and_named(self):
        """A row that runs at review or in CI is left out and named, at every depth."""
        self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS + "| Accessibility | 0 serious axe findings | WCAG 2.2 AA "
                 "| `npx pa11y-ci` | CI |\n| Licences | none forbidden | - | `echo licences` | review |\n")
        for level in ("light", "standard", "deep"):
            out = self.run_it({"2": level}, "--at", "end", depth=level)[1]
            self.assertEqual(out["left_out"], [{"dimension": "Accessibility", "why": "it runs in CI"},
                                               {"dimension": "Licences", "why": "it runs at review"}], level)
            self.assertIn("Left out: Accessibility, which runs in CI.", out["plain"])
            self.assertNotIn("Accessibility", [r["dimension"] for r in out["rows"]])

    def test_S14_an_older_cell_runs_as_today(self):
        """An older cell, such as "checkpoint and run end", runs whenever the bar calls."""
        self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS.replace("| checkpoint |", "| checkpoint and run end |"))
        out = self.run_it({"2": "deep"}, "--task", "2", depth="deep")[1]
        self.assertEqual([r["dimension"] for r in out["rows"]], ["Types", "Secrets", "Code security"], out)
        self.assertEqual(out["due_at"], {})

    def test_S14_no_quality_bar_is_not_a_pass(self):
        os.remove(".garura/product/arch/CONSTRAINTS.md")
        self.assertEqual(self.run_it({})[0], 2)


if __name__ == "__main__":
    unittest.main()
