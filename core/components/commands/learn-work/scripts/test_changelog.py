#!/usr/bin/env python3
"""Tests of changelog.py: entries are appended in Keep a Changelog style, never rewritten (S5)."""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import changelog as cl  # noqa: E402

OLD = """# Changelog

## [Unreleased]

### Added
- Clinic opening hours (#40)

### Fixed
- A typo on the sign-in page (#39)

## [1.0.0] - 2026-11-01
### Added
- First release
"""


class TestAdd(unittest.TestCase):
    def test_a_new_file_starts_with_the_header(self):
        """S5 — a changelog entry is appended under [Unreleased], in Keep a Changelog style."""
        new, added, skipped = cl.add(None, [{"section": "Added", "text": "Book a visit", "ref": "#42"}])
        self.assertTrue(new.startswith("# Changelog\n"))
        self.assertIn("Keep a Changelog", new)
        self.assertIn("## [Unreleased]\n### Added\n- Book a visit (#42)\n", new.replace("\n\n### Added", "\n### Added"))
        self.assertEqual(added, ["- Book a visit (#42)"])

    def test_an_entry_goes_under_its_section_and_nothing_old_changes(self):
        """S5 — appended, never rewritten: every old line stays, in order."""
        new, added, _ = cl.add(OLD, [{"section": "Added", "text": "Book a visit", "ref": "#42"},
                                     {"section": "Security", "text": "Sign-in locks after five tries", "ref": "#43"},
                                     {"section": "Changed", "text": "Slots are 30 minutes", "ref": "#44"}])
        self.assertTrue(cl.only_added(OLD.splitlines(), new.splitlines()))
        lines = new.splitlines()
        self.assertEqual(lines[lines.index("- Clinic opening hours (#40)") + 1], "- Book a visit (#42)")
        order = [l for l in lines[:lines.index("## [1.0.0] - 2026-11-01")] if l.startswith("### ")]
        self.assertEqual(order, ["### Added", "### Changed", "### Fixed", "### Security"])
        self.assertLess(new.index("Sign-in locks"), new.index("## [1.0.0]"))

    def test_no_unreleased_section_is_added_above_the_first_release(self):
        old = "# Changelog\n\n## [1.0.0] - 2026-11-01\n### Added\n- First release\n"
        new, _, _ = cl.add(old, [{"section": "Fixed", "text": "Past dates are refused", "ref": "#42"}])
        self.assertLess(new.index("## [Unreleased]"), new.index("## [1.0.0]"))
        self.assertTrue(cl.only_added(old.splitlines(), new.splitlines()))

    def test_an_entry_already_there_is_skipped(self):
        new, added, skipped = cl.add(OLD, [{"section": "Added", "text": "Clinic opening hours", "ref": "#40"}])
        self.assertEqual(added, [])
        self.assertEqual(skipped, ["- Clinic opening hours (#40)"])
        self.assertEqual(new, OLD)

    def test_a_bad_section_is_refused(self):
        with self.assertRaises(cl.Refused):
            cl.add(OLD, [{"section": "Improved", "text": "x"}])

    def test_only_added_catches_a_rewrite(self):
        """S5 — a changed or removed line is a rewrite."""
        self.assertFalse(cl.only_added(["a", "b"], ["a", "B"]))
        self.assertFalse(cl.only_added(["a", "b"], ["a"]))
        self.assertTrue(cl.only_added(["a", "b"], ["a", "x", "b", "y"]))


class TestCommandLine(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.file = os.path.join(self.root, "CHANGELOG.md")

    def tearDown(self):
        shutil.rmtree(self.root)

    def call(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cl.main(list(args))
        return code, json.loads(buf.getvalue())

    def test_add_then_verify_against_git(self):
        """S5 — verify proves the file only grew since the last commit, and catches a rewrite."""
        run = lambda *a: subprocess.run(["git", "-C", self.root] + list(a), check=True, capture_output=True)
        run("init", "-q")
        run("config", "user.email", "t@example.com")
        run("config", "user.name", "Tester")
        with open(self.file, "w") as fh:
            fh.write(OLD)
        run("add", ".")
        run("commit", "-q", "-m", "c")
        code, out = self.call("add", "--file", self.file, "--section", "Fixed", "--text", "Past dates are refused",
                              "--ref", "#42")
        self.assertEqual(code, 0, out)
        code, out = self.call("verify", "--file", self.file, "--repo", self.root)
        self.assertEqual(code, 0, out)
        with open(self.file) as fh:
            text = fh.read()
        with open(self.file, "w") as fh:
            fh.write(text.replace("- First release", "- The first release"))
        code, out = self.call("verify", "--file", self.file, "--repo", self.root)
        self.assertEqual(code, 1)

    def test_entries_from_lessons_json(self):
        path = os.path.join(self.root, "lessons.json")
        with open(path, "w") as fh:
            json.dump({"lessons": [{"id": "L1", "goes_to": "context"},
                                   {"id": "L2", "goes_to": "changelog",
                                    "changelog": {"section": "Added", "text": "Book a visit", "ref": "#42"}}]}, fh)
        code, out = self.call("add", "--file", self.file, "--entries", path)
        self.assertEqual(out["added"], ["- Book a visit (#42)"])

    def test_dry_run_writes_nothing(self):
        code, out = self.call("add", "--file", self.file, "--section", "Added", "--text", "x", "--dry-run")
        self.assertEqual(code, 0)
        self.assertFalse(os.path.exists(self.file))


class LineEndings(unittest.TestCase):
    def test_a_changelog_keeps_its_own_line_endings(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "CHANGELOG.md")
            old = b"# Changelog\r\n\r\n## [Unreleased]\r\n\r\n## [1.0.0]\r\n- first\r\n"
            with open(path, "wb") as fh:
                fh.write(old)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cl.main(["add", "--file", path, "--section", "Added", "--text", "Patients book visits"]), 0)
            with open(path, "rb") as fh:
                new = fh.read()
        self.assertIn(b"- Patients book visits\r\n", new)
        self.assertEqual(new.count(b"\n"), new.count(b"\r\n"))


if __name__ == "__main__":
    unittest.main()
