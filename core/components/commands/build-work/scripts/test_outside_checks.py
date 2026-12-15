#!/usr/bin/env python3
"""S14: which checks of the quality bar run, by the depth of the work. Run: python3 test_outside_checks.py"""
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

    def run_it(self, parts, *more, depth="light"):
        self.put("depth.json", json.dumps({"depth": depth, "highest": "standard", "parts": parts}))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = outside_checks.main(["--depth-file", "depth.json", "--base", "main", "--out", "o.json",
                                        "--log", "o.txt"] + list(more))
        return code, json.loads(out.getvalue())

    def test_S14_light_runs_types_and_secrets_and_names_what_it_left_out(self):
        code, out = self.run_it({"1": "standard", "2": "light", "3": "standard"})
        self.assertEqual((code, out["covers"], out["left_out"]), (0, "types and secrets", ["Code security"]), out)
        self.assertEqual([r["dimension"] for r in out["rows"]], ["Types", "Secrets"])
        with open("o.txt", encoding="utf-8") as fh:
            self.assertIn("scan main..HEAD", fh.read())

    def test_S14_a_raised_task_since_the_last_checkpoint_runs_the_full_bar(self):
        code, out = self.run_it({"1": "light", "2": "standard", "3": "light"})
        self.assertEqual((code, out["covers"], len(out["rows"])), (0, "full", 3), out)

    def test_S14_one_task_is_checked_by_its_own_depth(self):
        self.assertEqual(self.run_it({"2": "light"}, "--task", "2")[1]["covers"], "types and secrets")
        self.assertEqual(self.run_it({"2": "deep"}, "--task", "2", depth="deep")[1]["covers"], "full")

    def test_S14_a_check_that_fails_or_cannot_run_is_never_a_pass(self):
        for command, result in (("echo broken; false", "fail"), ("no-such-tool-here", "not run"),
                                ("curl <address>", "not run")):
            self.put(".garura/product/arch/CONSTRAINTS.md", CONSTRAINTS.replace("echo types-ran", command))
            code, out = self.run_it({"2": "light"})
            self.assertEqual((code, out["rows"][0]["result"]), (1, result), out)
        self.assertEqual(self.run_it({"2": "light"}, "--set", "address=x")[1]["rows"][0]["command"], "curl x")

    def test_S14_no_quality_bar_is_not_a_pass(self):
        os.remove(".garura/product/arch/CONSTRAINTS.md")
        self.assertEqual(self.run_it({})[0], 2)


if __name__ == "__main__":
    unittest.main()
