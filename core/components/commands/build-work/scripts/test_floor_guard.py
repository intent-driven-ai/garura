#!/usr/bin/env python3
"""Tests for floor_guard.py (S6: the floor guard stops a weakening diff). Run: python3 test_floor_guard.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "floor_guard.py")


def diff(path, removed=(), added=(), deleted=False, context=()):
    head = "diff --git a/%s b/%s\n" % (path, path)
    if deleted:
        head += "deleted file mode 100644\n"
    body = "--- a/%s\n+++ b/%s\n@@ -1,%d +1,%d @@\n" % (path, path, len(removed) + len(context),
                                                         len(added) + len(context))
    body += "".join(" %s\n" % c for c in context)
    body += "".join("-%s\n" % r for r in removed) + "".join("+%s\n" % a for a in added)
    return head + body


class FloorGuard(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def guard(self, text):
        path = os.path.join(self.dir, "change.diff")
        with open(path, "w") as fh:
            fh.write(text)
        p = subprocess.run([sys.executable, SCRIPT, "--diff-file", path], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def moves(self, text):
        code, out = self.guard(text)
        return code, sorted({f["move"] for f in out["findings"]})

    def test_S6_clean_feature_code_passes(self):
        """S6: a diff that only adds working code and a real test is clean."""
        code, out = self.guard(diff("src/booking.py", added=["def book(slot):", "    return slot.take()"]) +
                               diff("tests/test_booking.py", added=["def test_x():", "    assert book(s) == 1"]))
        self.assertEqual(code, 0, out)

    def test_S6_move_1_lowered_coverage_threshold(self):
        """S6 move 1: a fail-under number lowered is a weakening."""
        self.assertEqual(self.moves(diff("pyproject.toml", ["fail_under = 90"], ["fail_under = 70"])), (1, [1]))

    def test_S6_move_1_lint_rule_to_warn_and_strict_off(self):
        self.assertEqual(self.moves(diff(".eslintrc.json", ['  "no-unused-vars": "error",'],
                                         ['  "no-unused-vars": "warn",']))[1], [1])
        self.assertEqual(self.moves(diff("tsconfig.json", ['  "strict": true,'], ['  "strict": false,']))[1], [1])

    def test_S6_raising_a_threshold_is_silent(self):
        """Tightening the bar is silent; only a loosening is a finding."""
        self.assertEqual(self.moves(diff("pyproject.toml", ["fail_under = 70"], ["fail_under = 90"]))[0], 0)

    def test_S6_move_1_line_taken_out_of_constraints(self):
        text = diff("CONSTRAINTS.md", removed=["| Types | zero type errors | `tsc --noEmit` | every edit |"],
                    context=["## Enforced"])
        self.assertEqual(self.moves(text)[1], [1])

    def test_S6_move_2_skip_added_and_test_file_deleted(self):
        """S6 move 2: a skip added, an only added, or a test file deleted makes a test easier."""
        self.assertEqual(self.moves(diff("tests/test_booking.py", added=["@pytest.mark.skip(reason='flaky')"]))[1], [2])
        self.assertEqual(self.moves(diff("src/booking.test.ts", added=["it.only('books', () => {"]))[1], [2])
        self.assertEqual(self.moves(diff("tests/test_booking.py", removed=["def test_x():"], deleted=True))[1], [2])

    def test_S6_move_2_assertions_removed(self):
        text = diff("tests/test_booking.py", removed=["    assert a == 1", "    assert b == 2"], added=["    pass"])
        self.assertEqual(self.moves(text)[1], [2])

    def test_S6_move_3_suppression_comments(self):
        """S6 move 3: a new suppression comment silences a checker."""
        for line in ("x = f()  # type: ignore", "import os  # noqa: F401", "// @ts-ignore",
                     "/* eslint-disable */", "if debug:  # pragma: no cover", "/* istanbul ignore next */"):
            self.assertEqual(self.moves(diff("src/a.py", added=[line]))[1], [3], line)

    def test_S6_move_4_unfinished_work(self):
        """S6 move 4: a stub, an empty catch, an except that only passes, or a TODO in the code."""
        for lines in (["    raise NotImplementedError"], ['  throw new Error("Not implemented");'],
                      ["  } catch (e) {}"], ["    except Exception:", "        pass"], ["    # TODO: handle refunds"]):
            self.assertEqual(self.moves(diff("src/booking.py", added=lines))[1], [4], lines)

    def test_a_todo_inside_a_test_is_not_unfinished_code(self):
        self.assertEqual(self.moves(diff("tests/test_booking.py", added=["    # TODO: more cases"]))[0], 0)

    def test_S6_move_5_new_exception_row(self):
        """S6 move 5: a row added to the Exceptions table of CONSTRAINTS.md."""
        text = diff("CONSTRAINTS.md", added=["| E1 | coverage | src/legacy/ | old code | tech lead | 2027-03-01 |"],
                    context=["## Exceptions", "| ID | Rule | Path | Reason | Owner | Expires |", "|----|------|"])
        self.assertEqual(self.moves(text)[1], [5])

    def test_tasks_and_run_records_are_not_read(self):
        text = diff("tasks/todo.md", ["- [ ] 2 Book"], ["- [x] 2 Book"]) + \
            diff(".garura/project/issues/42/runs/build-work.md", added=["TODO: nothing"])
        self.assertEqual(self.moves(text)[0], 0)

    def test_S6_against_a_git_base_with_an_untracked_file(self):
        """The guard reads the diff from the task's start commit plus files git does not track yet."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(os.path.join(repo, "src"))

        def git(*a):
            return subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True, check=True)

        git("init", "-q")
        git("config", "user.email", "builder@example.com")
        git("config", "user.name", "builder")
        with open(os.path.join(repo, "src", "a.py"), "w") as fh:
            fh.write("x = 1\n")
        git("add", ".")
        git("commit", "-qm", "start")
        base = git("rev-parse", "HEAD").stdout.strip()
        with open(os.path.join(repo, "src", "b.py"), "w") as fh:
            fh.write("y = g()  # type: ignore\n")
        p = subprocess.run([sys.executable, SCRIPT, "--base", base, "--repo", repo], capture_output=True, text=True)
        out = json.loads(p.stdout)
        self.assertEqual(p.returncode, 1, out)
        self.assertEqual(out["findings"][0]["file"], "src/b.py")
        self.assertEqual(out["findings"][0]["move"], 3)

    def test_a_guard_that_cannot_run_exits_2(self):
        """Never let a 2 read as a 0: no git repo is a failure to run, not a clean result."""
        p = subprocess.run([sys.executable, SCRIPT, "--base", "HEAD", "--repo", self.dir], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertFalse(json.loads(p.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
