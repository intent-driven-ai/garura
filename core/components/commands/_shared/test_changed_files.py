#!/usr/bin/env python3
"""Tests of changed_files.py: the list of a folder's files made before an agent works and the one made after say what it did to them.

    python3 test_changed_files.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class ChangedFiles(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)

    def write(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_fn_find_lessons_E13_the_lists_before_and_after_name_a_changed_a_new_a_removed_and_a_linked_file(self):
        import changed_files
        for path, text in ((".gitignore", "*.log\n"), ("app/book.py", "one\n"), ("app/gone.py", "one\n"), ("app/same.py", "one\n"),
                           ("app/turned.py", "one\n"), ("other/out.py", "one\n")):
            self.write(path, text)
        subprocess.run(["git", "-C", self.root, "init", "-q"], check=True)
        subprocess.run(["git", "-C", self.root, "add", "-A"], check=True)
        before = changed_files.listed(self.root, "app")
        self.assertEqual(sorted(before), ["app/book.py", "app/gone.py", "app/same.py", "app/turned.py"])
        self.write("app/book.py", "two\n")           # changed
        self.write("app/new.py", "one\n")            # new, and git does not know it yet
        self.write("app/run.log", "one\n")           # ignored
        self.write("other/out.py", "two\n")          # outside the folder
        os.remove(os.path.join(self.root, "app/gone.py"))
        os.symlink("same.py", os.path.join(self.root, "app/link.py"))
        os.remove(os.path.join(self.root, "app/turned.py"))
        os.symlink("same.py", os.path.join(self.root, "app/turned.py"))  # a file that is now a link
        after = changed_files.listed(self.root, "app")
        self.assertEqual(changed_files.differ(before, after), ["app/book.py", "app/gone.py", "app/link.py", "app/new.py", "app/turned.py"])
        self.assertEqual(after["app/link.py"], "a link to same.py")


if __name__ == "__main__":
    unittest.main()
