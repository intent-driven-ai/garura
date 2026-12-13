#!/usr/bin/env python3
"""Tests for garura_install.py: which files are Garura's own install, and not the project's work.

    python3 test_garura_install.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import garura_install as gi  # noqa: E402


class Installed(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def manifest(self, **record):
        path = os.path.join(self.root, gi.MANIFEST)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            json.dump({"version": 2, "record": record}, fh)

    def ours(self, path, base=None):
        return gi.ours(path, gi.read(self.root, base))

    def test_what_the_manifest_lists_is_ours_and_the_rest_is_the_projects(self):
        self.manifest(components=[".claude/skills/fix-work", ".claude/agents/code-builder.md"], tools=[".garura/core/tools/x"],
                      retired=[".claude/skills/old"], context_system={"tool": ".garura/core/tools/context", "guide": ".claude/rules/g.md"})
        for path in (".claude/skills/fix-work/scripts/a.py", ".claude/agents/code-builder.md", ".garura/core/tools/x/i.js",
                     ".claude/skills/old/SKILL.md", ".claude/rules/g.md", gi.MANIFEST, "CLAUDE.md.new"):
            self.assertTrue(self.ours(path), path)
        for path in (".claude/skills/fix-work-2/a.py", ".claude/skills/mine/SKILL.md", "CLAUDE.md", ".garura/core/config.yaml", "src/a.py"):
            self.assertFalse(self.ours(path), path)

    def test_the_list_cannot_hide_the_products_code(self):
        self.manifest(components=["src", ".claude/skills/../../src", "/etc", ".claude", ".claude/skills"], tools=[None, ""])
        for path in ("src/a.py", ".claude/skills/mine/SKILL.md"):
            self.assertFalse(self.ours(path), path)

    def test_what_the_last_install_held_counts_when_an_update_took_it_away(self):
        self.manifest(components=[".claude/skills/gone"])
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", self.root] + args, check=True)
        self.manifest(components=[".claude/skills/new"])
        self.assertFalse(self.ours(".claude/skills/gone/SKILL.md"))
        self.assertTrue(self.ours(".claude/skills/gone/SKILL.md", "HEAD"))

    def test_no_manifest_or_a_broken_one(self):
        self.assertFalse(self.ours(".claude/skills/fix-work/SKILL.md"))
        self.manifest()
        with open(os.path.join(self.root, gi.MANIFEST), "w") as fh:
            fh.write("[1")
        self.assertFalse(self.ours("src/a.py"))

    def test_the_one_line(self):
        self.assertEqual([gi.line(n) for n in (0, 1, 3)], [None, "1 file of the Garura install is not reviewed",
                                                           "3 files of the Garura install are not reviewed"])


if __name__ == "__main__":
    unittest.main()
