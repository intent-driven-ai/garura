#!/usr/bin/env python3
"""Every script that reads a list of files from git reads a name as it is: with spaces, with letters of any
alphabet, and whatever the person's own git settings say about how a diff names its files.

    python3 test_git_names.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for command in ("fix-work", "review-work", "build-work"):
    sys.path.insert(0, os.path.join(HERE, "..", command, "scripts"))
import agent_brief  # noqa: E402
import fix_common  # noqa: E402
import fix_run  # noqa: E402
import floor_guard  # noqa: E402
import where  # noqa: E402
import precheck  # noqa: E402
import review_record as rr  # noqa: E402
import reviewer_inputs  # noqa: E402
import rollback  # noqa: E402

CODE, TEST, RECORD = "src/café au lait.py", "tests/test_日本.py", ".garura/project/issues/9/evidence/über.md"


class AnyName(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.email", "t@example.com"), ("user.name", "t"), ("diff.noprefix", "true")):
            self.git("config", key, value)
        self.put(CODE, "x = 1\n")
        self.put(TEST, "def test_x():\n    assert True\n")
        self.base = self.save("start")
        self.git("switch", "-q", "-c", "feature/9-x")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, check=True).stdout.strip()

    def put(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)

    def save(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def weaken(self):
        self.put(CODE, "x = 1  # noqa\n")
        os.remove(os.path.join(self.root, TEST))

    def test_the_floor_guard_sees_the_change(self):
        self.weaken()
        self.put("src/é.py", "raise NotImplementedError\n")
        found = floor_guard.parse_diff(floor_guard.diff_from_git(self.root, self.base))
        self.assertEqual(sorted(found), sorted([CODE, TEST, "src/é.py"]))
        self.assertTrue(found[TEST]["deleted"])

    def test_the_fix_and_its_brief_see_the_change(self):
        self.weaken()
        self.put("src/é.py", "y = 1\n")
        self.assertEqual(fix_common.changes(self.root, self.base), {CODE: "M", TEST: "D", "src/é.py": "A"})
        self.assertEqual(agent_brief.changed_since(self.root, self.base), sorted([CODE, TEST, "src/é.py"]))
        self.assertEqual(sorted(precheck.check("- [x] Task 1: x\n", precheck.default_git, self.root)["dirty"]), sorted([CODE, TEST, "src/é.py"]))

    def test_the_fix_commit_is_found_to_hold_its_files(self):
        self.put(CODE, "x = 2\n")
        self.put(TEST, "def test_x():\n    assert 1\n")
        self.save("fix(x): it counts (#9)")
        args = fix_run.argparse.Namespace(repo=self.root, home=self.root, place=where.Place(self.root, self.root), start_head=self.base, issue="9", finding=None, tests=[TEST], scope=[CODE])
        self.assertEqual(fix_run.check_commit(args)["problems"], [])
        self.put(CODE, "x = 3\n")
        self.assertIn("is changed but not in the commit", " ".join(fix_run.check_commit(args)["problems"]))

    def test_the_rollback_plan_and_the_reviewers_see_the_change(self):
        self.put(CODE, "x = 2\n")
        self.save("feat: x")
        ask = lambda *a: (lambda p: (p.returncode, p.stdout, p.stderr))(subprocess.run(  # noqa: E731
            ["git", "-C", self.root] + list(a), capture_output=True, text=True))
        self.assertEqual(rollback.changed(ask, "main...feature/9-x"), {CODE: {"state": "M", "added": ["x = 2"], "removed": ["x = 1"]}})
        out = os.path.join(self.root, ".garura/out")
        r = reviewer_inputs.collect(self.base, out, [], "product", self.root)
        self.assertEqual(r["touched"], 1)
        with open(os.path.join(out, "change.diff"), encoding="utf-8") as fh:
            self.assertIn("+x = 2", fh.read())
        self.assertEqual(reviewer_inputs.changed_lines(["%s..HEAD" % self.base], self.root), {CODE: {1}})

    def test_a_run_record_is_one_whatever_its_name(self):
        self.put(RECORD, "run\n")
        commit = self.save("docs(runs): x")
        ask = lambda *a: (0, self.git(*a))  # noqa: E731
        self.assertTrue(rr.only_run_records(ask, commit))


if __name__ == "__main__":
    unittest.main()
