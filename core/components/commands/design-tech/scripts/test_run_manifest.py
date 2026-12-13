#!/usr/bin/env python3
"""S13: a run of /design-tech that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
from test_manifest_support import ManifestCase  # noqa: E402


class DesignTechRun(ManifestCase, unittest.TestCase):
    command = "design-tech"
    pages_scenario = "S16"  # S16: the practice pages gathered for the run
    page_scenario = "S15"
    depth_scenario = "S14"
    absent = ("CONSTRAINTS.md",)


if __name__ == "__main__":
    unittest.main()
