#!/usr/bin/env python3
"""S2: the author's self-review is a script. The same change gives the same checklist, and it informs the people who
read the pull request, never the verdict.

    python3 test_self_review.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import self_review  # noqa: E402

PLAN = """# Plan: Book a visit
Issue: #9

## Task 1: Book a visit
**Covers:** fn-book/criterion-1
**Files likely touched:** src/book.py, tests/test_book.py
"""


class SelfReview(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "test")
        self.put("README.md", "# x\n")
        self.put(".garura/project/issues/9/specs/plan.md", PLAN)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")
        self.base = subprocess.run(["git", "-C", self.root, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def git(self, *args):
        subprocess.run(["git", "-C", self.root] + list(args), check=True, capture_output=True)

    def put(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def commit(self, message, files):
        for rel, text in files.items():
            self.put(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def review(self):
        return self_review.review(self.root, self.base, ".garura/project/issues/9/specs/plan.md", 9)

    def test_a_tidy_change_ticks_every_check_a_script_can_decide(self):
        self.commit("feat(book): a person books a visit (#9)", {"src/book.py": "def book():\n    return 1\n",
                    "tests/test_book.py": "def test_book():\n    assert True\n"})
        out = self.review()
        self.assertEqual(out["failed"], 0, out["text"])
        for line in ("- [x] Matches the issue", "- [x] No stray artifacts", "- [x] Tests present", "- [x] Commits are clean", "- [x] No secrets"):
            self.assertIn(line, out["text"])
        self.assertIn("- [?] Docs in step", out["text"])
        self.assertEqual(out["text"], self.review()["text"])  # the same change, the same list

    def test_each_problem_names_its_place_and_never_a_secret_value(self):
        self.commit("added stuff", {"src/book.py": "def book():\n    print('here')\n    return 1\n", "src/other.py": "x = 1\n",
                    "config/prod.env": "API_TOKEN=ghp_abcdefghijklmnopqrstuvwxyz0123456789\n"})
        out = self.review()
        text = out["text"]
        self.assertIn("- [ ] Matches the issue", text)
        self.assertIn("src/other.py", text)
        self.assertIn("- [ ] No stray artifacts: `src/book.py:2`", text)
        self.assertIn("- [ ] Tests present", text)
        self.assertIn("- [ ] Commits are clean", text)
        self.assertIn("- [ ] No secrets: `config/prod.env`", text)
        self.assertNotIn("ghp_", text)
        self.assertGreaterEqual(out["failed"], 5)

    def test_it_never_decides_the_verdict(self):
        self.commit("feat: x (#9)", {"src/book.py": "x = 1\n"})
        text = self.review()["text"]
        for word in ("Critical", "Required", "approve", "changes requested"):
            self.assertNotIn(word, text)
        self.assertIn("never the verdict", " ".join(self_review.__doc__.split()))


if __name__ == "__main__":
    unittest.main()
