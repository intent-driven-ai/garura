#!/usr/bin/env python3
"""S11: a run of /review-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class ReviewWorkRun(ManifestCase, unittest.TestCase):
    command = "review-work"
    page_scenario = "S13"
    depth_scenario = "S12"


if __name__ == "__main__":
    unittest.main()
