#!/usr/bin/env python3
"""S14: a run of /validate-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class ValidateWorkRun(ManifestCase, unittest.TestCase):
    command = "validate-work"
    pages_scenario = "S17"  # S17: the practice pages gathered for the run
    page_scenario = "S15"
    depth_scenario = "S16"
    files = {"lens-plan.json": {"lenses": [{"lens": n, "run": True} for n in (
        "functional", "performance", "accessibility", "security")]}}


if __name__ == "__main__":
    unittest.main()
