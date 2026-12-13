#!/usr/bin/env python3
"""build-work runs the shared floor guard (S6). The guard's own cases live in _shared/test_floor_guard.py.

    python3 test_floor_wiring.py
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import floor_guard  # noqa: E402

COMMAND = os.path.dirname(HERE)


class FloorWiring(unittest.TestCase):
    def test_S6_the_command_runs_the_shared_guard_against_the_task_start(self):
        with open(os.path.join(COMMAND, "SKILL.md"), encoding="utf-8") as fh:
            skill = fh.read()
        self.assertIn("`<S>` is `.claude/skills/_shared/`", skill)
        self.assertIn("task_step.py finish", skill)
        with open(os.path.join(HERE, "task_step.py"), encoding="utf-8") as fh:  # it runs the guard for the command
            self.assertIn('os.path.join(SHARED, "floor_guard.py"), "--base", head', fh.read())
        self.assertFalse(os.path.exists(os.path.join(HERE, "floor_guard.py")), "no copy of the guard here")

    def test_S6_a_weakening_diff_stops_the_task(self):
        """S6: the guard exits 1 on a weakening move, so the task stops and asks."""
        with tempfile.NamedTemporaryFile("w", suffix=".diff", delete=False) as fh:
            fh.write("diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n@@ -1,0 +1,1 @@\n"
                     "+x = f()  # type: ignore\n")
        self.addCleanup(os.remove, fh.name)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = floor_guard.main(["--diff-file", fh.name])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out.getvalue())["findings"][0]["move"], 3)


if __name__ == "__main__":
    unittest.main()
