#!/usr/bin/env python3
"""S12: a run of /merge-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
from test_manifest_support import ManifestCase  # noqa: E402


class MergeWorkRun(ManifestCase, unittest.TestCase):
    command = "merge-work"
    pages_scenario = "S15"  # S15: no step reads a practice page
    page_scenario = "S13"
    not_here = ("accept",)  # only a run whose review asked for changes has it; checked below

    def test_S14_a_merge_over_findings_needs_their_acceptance_on_record(self):
        for answer, record in (("accept F1 because the tests come next week", True), ("approved", False)):
            p = self.project()
            self.files = {"ready.json": {"needs_acceptance": True}}
            p.files = self.files
            for step in run_check.all_steps(p.run.manifest()):
                if step["id"] == "stop":
                    p.answer(answer)
                elif step["id"] == "accept":
                    if record:
                        p.put(p.work + "/accept.json", {"ok": True, "words": answer})
                        p.put(p.work + "/ready-after.json", {"ready": True})
                else:
                    p.do_step(step)
            code, out = p.check()
            self.assertEqual(code, 0 if record else 1, out)
            self.assertEqual({m["step"] for m in out["missing"]}, set() if record else {"accept"})


if __name__ == "__main__":
    unittest.main()
