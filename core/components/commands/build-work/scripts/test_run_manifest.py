#!/usr/bin/env python3
"""S13: a run of /build-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class BuildWorkRun(ManifestCase, unittest.TestCase):
    command = "build-work"
    page_scenario = "S15"
    depth_scenario = "S14"
    settings = {"build-work": "on"}
    status = {"mode": "auto"}
    not_here = ("tasks",)

    def test_a_run_that_finished_no_task_closes_as_incomplete(self):
        p = self.project()
        p.put(p.issue + "/runs/build-work-1.md")
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("tasks", [m["step"] for m in out["missing"]])

    def test_two_tasks_in_one_commit_are_named(self):
        p = self.project()
        p.do_all(leave_out="commit")
        with open("tasks/todo.md", encoding="utf-8") as fh:
            todo = fh.read().replace("- [ ]", "- [x]")
        p.put("tasks/todo.md", todo)
        p.commit("feat: both", p.now())
        _, out = p.check()
        self.assertIn("one commit ticks it together", " ".join(m["what"] for m in out["missing"]))


if __name__ == "__main__":
    unittest.main()
