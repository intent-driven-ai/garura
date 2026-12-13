#!/usr/bin/env python3
"""S12: a run of /learn-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class LearnWorkRun(ManifestCase, unittest.TestCase):
    command = "learn-work"
    pages_scenario = "S15"  # S15: the practice pages gathered for the run
    page_scenario = "S13"
    files = {"lessons-input.json": {"empty": False},
             "lessons.json": {"lessons": [{"id": "l1", "goes_to": "adr"}]}}


if __name__ == "__main__":
    unittest.main()
