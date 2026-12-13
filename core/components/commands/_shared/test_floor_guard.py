#!/usr/bin/env python3
"""Tests for floor_guard.py, the one guard for the five weakening moves.

    python3 test_floor_guard.py

It holds the cases of build-work's guard (S6 there: a weakening diff stops the task) and of
fix-work's guard (S6 there: the floor holds after a fix, and the quality bar never moves).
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

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "floor_guard.py")
sys.path.insert(0, HERE)
import floor_guard  # noqa: E402


def diff(path, removed=(), added=(), deleted=False, context=()):
    head = "diff --git a/%s b/%s\n" % (path, path)
    if deleted:
        head += "deleted file mode 100644\n"
    body = "--- a/%s\n+++ b/%s\n@@ -1,%d +1,%d @@\n" % (path, path, len(removed) + len(context),
                                                         len(added) + len(context))
    body += "".join(" %s\n" % c for c in context)
    body += "".join("-%s\n" % r for r in removed) + "".join("+%s\n" % a for a in added)
    return head + body


class FromADiff(unittest.TestCase):
    """build-work's cases: a unified diff read from a file."""

    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def guard(self, text, *extra):
        path = os.path.join(self.dir, "change.diff")
        with open(path, "w") as fh:
            fh.write(text)
        p = subprocess.run([sys.executable, SCRIPT, "--diff-file", path] + list(extra), capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def moves(self, text, *extra):
        code, out = self.guard(text, *extra)
        return code, sorted({f["move"] for f in out["findings"]})

    def test_S6_clean_feature_code_passes(self):
        """S6: a diff that only adds working code and a real test is clean."""
        code, out = self.guard(diff("src/booking.py", added=["def book(slot):", "    return slot.take()"]) +
                               diff("tests/test_booking.py", added=["def test_x():", "    assert book(s) == 1"]))
        self.assertEqual(code, 0, out)

    def test_S6_move_1_lowered_coverage_threshold(self):
        """S6 move 1: a fail-under number lowered is a weakening."""
        self.assertEqual(self.moves(diff("pyproject.toml", ["fail_under = 90"], ["fail_under = 70"])), (1, [1]))

    def test_S6_move_1_fail_under_taken_out(self):
        self.assertEqual(self.moves(diff("setup.cfg", ["addopts = --cov-fail-under=80"], ["addopts = -q"]))[1], [1])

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

    def test_a_loose_skip_word_counts_only_in_a_test(self):
        self.assertEqual(self.moves(diff("tests/test_a.py", added=["        self.skipTest('later')"]))[1], [2])
        self.assertEqual(self.moves(diff("src/list.js", added=["const rest = items.skip(1);"]))[0], 0)

    def test_S6_an_assertion_moved_to_another_test_file_is_not_lost(self):
        """S6: the case of a real task, which moved a helper and its pytest.fail line out of a test file
        into tests/helpers.py; only the spaces around it changed."""
        helper = ["def refusal_of(call: Callable[[], object]) -> BookingError:",
                  '    """Run a call that must be refused, and return the refusal."""',
                  "    try:", "        call()", "    except BookingError as error:", "        return error",
                  '    pytest.fail("The request was accepted, but it should have been refused.")']
        moved = diff("tests/helpers.py", added=helper) + diff(
            "tests/test_set_working_hours.py", removed=helper, added=["from tests.helpers import refusal_of"])
        self.assertEqual(self.guard(moved), (0, {"ok": True, "findings": [], "files": 2}))
        renamed = diff("tests/test_a.py", removed=["    assert a == 1", "    assert b == 2"]) + \
            diff("tests/deep/test_b.py", added=["        assert a == 1"])
        code, out = self.guard(renamed)
        self.assertEqual((code, [f["text"] for f in out["findings"]]), (1, ["1 assertion lines removed, 0 added"]))

    def test_S6_one_added_line_answers_for_one_removed_line_only(self):
        twice = diff("tests/test_a.py", removed=["    assert a == 1"]) + diff("tests/test_b.py", removed=["    assert a == 1"]) + \
            diff("tests/test_c.py", added=["    assert a == 1"])
        self.assertEqual(len(self.guard(twice)[1]["findings"]), 1)
        in_code = diff("tests/test_a.py", removed=["    assert a == 1"]) + diff("src/a.py", added=["    assert a == 1"])
        self.assertEqual(self.guard(in_code)[0], 1)

    def test_S6_move_2_assertions_removed(self):
        text = diff("tests/test_booking.py", removed=["    assert a == 1", "    assert b == 2"], added=["    pass"])
        self.assertEqual(self.moves(text)[1], [2])

    def test_S6_move_3_suppression_comments(self):
        """S6 move 3: a new suppression comment silences a checker."""
        for line in ("x = f()  # type: ignore", "import os  # noqa: F401", "// @ts-ignore",
                     "/* eslint-disable */", "if debug:  # pragma: no cover", "/* istanbul ignore next */",
                     "x = run()  # nosec", "@SuppressWarnings(\"unchecked\")", "x := f() //nolint"):
            self.assertEqual(self.moves(diff("src/a.py", added=[line]))[1], [3], line)

    def test_S6_move_4_unfinished_work(self):
        """S6 move 4: a stub, an empty catch, an except that only passes, or a TODO in the code."""
        for lines in (["    raise NotImplementedError"], ['  throw new Error("Not implemented");'],
                      ["  } catch (e) {}"], ["    except Exception:", "        pass"], ["    # TODO: handle refunds"],
                      ["    except ValueError: pass"], ["  todo!()"], ["<!-- FIXME: the real copy -->"]):
            self.assertEqual(self.moves(diff("src/booking.py", added=lines))[1], [4], lines)

    def test_a_todo_inside_a_test_is_not_unfinished_code(self):
        self.assertEqual(self.moves(diff("tests/test_booking.py", added=["    # TODO: more cases"]))[0], 0)

    def test_S6_move_5_new_exception_row(self):
        """S6 move 5: a row added to the Exceptions table of CONSTRAINTS.md."""
        text = diff("CONSTRAINTS.md", added=["| E1 | coverage | src/legacy/ | old code | tech lead | 2027-03-01 |"],
                    context=["## Exceptions", "| ID | Rule | Path | Reason | Owner | Expires |", "|----|------|"])
        self.assertEqual(self.moves(text)[1], [5])

    def test_S6_a_fixed_bar_makes_any_constraints_change_a_finding(self):
        """fix-work's S6: a fix never moves the quality bar, so even a tightening is a finding."""
        code, out = self.guard(diff("CONSTRAINTS.md", ["- coverage 80%"], ["- coverage 90%"]), "--bar", "fixed")
        self.assertEqual(code, 1)
        self.assertEqual([f["kind"] for f in out["findings"]], ["bar"])

    def test_tasks_run_records_and_documents_are_not_read(self):
        text = diff("tasks/todo.md", ["- [ ] 2 Book"], ["- [x] 2 Book"]) + \
            diff(".garura/project/issues/42/runs/build-work.md", added=["TODO: nothing"]) + \
            diff("docs/guide.md", added=["# TODO list for readers"])
        self.assertEqual(self.moves(text)[0], 0)

    def test_every_finding_names_its_move_kind_file_and_line(self):
        _, out = self.guard(diff("src/a.py", added=["x = f()  # type: ignore"]))
        f = out["findings"][0]
        self.assertEqual((f["move"], f["name"], f["kind"], f["file"], f["line"]), (3, "silence", "suppression", "src/a.py", 1))

    def test_no_input_cannot_run(self):
        p = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


def sh(repo, *cmd):
    return subprocess.run(list(cmd), cwd=repo, capture_output=True, text=True, check=True).stdout


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


CODE = "def total(basket, codes):\n    return basket['sum'] - sum(basket['discounts'][c] for c in codes)\n"
FIXED = "def total(basket, codes):\n    return basket['sum'] - sum(basket['discounts'][c] for c in set(codes))\n"
OLD_TEST = ("import unittest\nfrom src.discounts import total\n\n\nclass TotalTest(unittest.TestCase):\n"
            "    def test_one_code(self):\n"
            "        self.assertEqual(total({\"sum\": 50, \"discounts\": {\"SAVE5\": 5}}, [\"SAVE5\"]), 45)\n")
NEW_TEST = ("import unittest\nfrom src.discounts import total\n\n\nclass TwiceTest(unittest.TestCase):\n"
            "    def test_code_entered_twice_comes_off_once(self):\n"
            "        self.assertEqual(total({\"sum\": 50, \"discounts\": {\"S\": 5}}, [\"S\", \"S\"]), 45)\n")


class AgainstAStartCommit(unittest.TestCase):
    """fix-work's cases and build-work's git case: the diff since a start commit, untracked files included."""

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        write(self.repo, "src/__init__.py", "")
        write(self.repo, "src/discounts.py", CODE)
        write(self.repo, "tests/test_discounts.py", OLD_TEST)
        write(self.repo, "CONSTRAINTS.md", "# Constraints\n")
        sh(self.repo, "git", "init", "-q", "-b", "main")
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
        sh(self.repo, "git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "start")
        self.start = sh(self.repo, "git", "rev-parse", "HEAD").strip()

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def guard(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = floor_guard.main(["--start-head", self.start, "--repo", self.repo] + list(extra))
        return code, json.loads(out.getvalue())

    def kinds(self, *extra):
        return sorted({f["kind"] for f in self.guard(*extra)[1]["findings"]})

    def test_the_files_of_the_garura_install_are_not_read_and_are_counted(self):
        """A project that updates Garura on its branch gets no finding about Garura's own code."""
        write(self.repo, ".garura/install-manifest.json", json.dumps({"record": {"components": [".claude/skills/fix-work"]}}))
        write(self.repo, ".claude/skills/fix-work/scripts/a.py", "x = f()  # noqa\n")
        write(self.repo, "CLAUDE.md.new", "new\n")
        code, out = self.guard()
        self.assertEqual((code, out["not_reviewed"]), (0, "3 files of the Garura install are not reviewed"))
        write(self.repo, ".claude/skills/mine/a.py", "x = f()  # noqa\n")
        self.assertEqual([f["file"] for f in self.guard()[1]["findings"]], [".claude/skills/mine/a.py"])

    def test_S6_a_clean_fix_passes_the_floor(self):
        """S6: the fix and a new test with real assertions are clean."""
        write(self.repo, "src/discounts.py", FIXED)
        write(self.repo, "tests/test_twice.py", NEW_TEST)
        code, out = self.guard("--bar", "fixed")
        self.assertEqual(code, 0, out)

    def test_S6_suppression_stub_and_skip_are_found(self):
        """S6: a suppression comment, a stub and a skipped test are violations."""
        write(self.repo, "src/discounts.py", FIXED + "x = 1  # noqa\n\ndef later():\n    raise NotImplementedError\n"
              "try:\n    pass\nexcept Exception:\n    pass\n")
        write(self.repo, "tests/test_twice.py", NEW_TEST.replace("    def test_", "    @unittest.skip('later')\n    def test_"))
        self.assertEqual(self.kinds(), ["skip", "stub", "suppression"])

    def test_S6_a_deleted_test_and_lost_assertions_are_found(self):
        """S6: a removed test file and a test that lost its assertion are violations."""
        os.remove(os.path.join(self.repo, "tests/test_discounts.py"))
        self.assertEqual(self.kinds(), ["deleted-test"])
        write(self.repo, "tests/test_discounts.py", OLD_TEST.replace(
            '        self.assertEqual(total({"sum": 50, "discounts": {"SAVE5": 5}}, ["SAVE5"]), 45)\n',
            "        total({'sum': 50, 'discounts': {}}, [])\n"))
        self.assertEqual(self.kinds(), ["assertions"])

    def test_S6_the_quality_bar_never_changes_in_a_fix(self):
        """S6: CONSTRAINTS.md changed is a violation when the bar is fixed."""
        write(self.repo, "CONSTRAINTS.md", "# Constraints\n\nnothing\n")
        self.assertEqual(self.kinds("--bar", "fixed"), ["bar"])

    def test_S6_a_word_todo_in_code_is_not_a_stub(self):
        """S6: the word todo in code (a todo list) is not a stub; a TODO comment is."""
        write(self.repo, "src/discounts.py", FIXED + "todo_items = []\n")
        self.assertEqual(self.kinds(), [])
        write(self.repo, "src/discounts.py", FIXED + "# TODO: handle codes\n")
        self.assertEqual(self.kinds(), ["stub"])

    def test_S6_an_untracked_file_is_read(self):
        """The guard reads files git does not track yet."""
        write(self.repo, "src/b.py", "y = g()  # type: ignore\n")
        code, out = self.guard()
        self.assertEqual(code, 1, out)
        self.assertEqual((out["findings"][0]["file"], out["findings"][0]["move"]), ("src/b.py", 3))

    def test_S6_no_start_commit_cannot_run(self):
        """S6: the guard says it cannot run (2), never clean (0)."""
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(floor_guard.main(["--start-head", "0" * 40, "--repo", self.repo]), 2)

    def test_a_guard_outside_a_repository_exits_2(self):
        """Never let a 2 read as a 0: no git repository is a failure to run, not a clean result."""
        empty = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, empty, True)
        p = subprocess.run([sys.executable, SCRIPT, "--base", "HEAD", "--repo", empty], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertFalse(json.loads(p.stdout)["ok"])

    def test_the_answer_is_also_written_to_a_file(self):
        out = os.path.join(self.repo, ".garura", "checks", "floor.json")
        self.guard("--out", out)
        with open(out) as fh:
            self.assertTrue(json.load(fh)["ok"])


class TestFileNames(unittest.TestCase):
    def test_test_file_names(self):
        """The test-file pattern knows the common ecosystems and leaves code alone."""
        for path in ("tests/x.py", "src/test_x.py", "pkg/x_test.go", "web/x.test.ts", "a/b.spec.js",
                     "src/test/java/BookingTest.java", "src/BookingTests.cs"):
            self.assertTrue(floor_guard.is_test(path), path)
        for path in ("src/discounts.py", "src/latest.py", "src/contest.js"):
            self.assertFalse(floor_guard.is_test(path), path)


if __name__ == "__main__":
    unittest.main()
