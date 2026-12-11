#!/usr/bin/env python3
"""
fake_runner.py — a stand-in test command for the /build-work script tests.

It reads outcomes.json ({"<suite>::<name>": "pass|fail|error|skipped"}) from the folder it runs
in and writes a JUnit XML report to the path given, as a project's own test tool would. With
"no_report": true in outcomes.json it writes nothing.

    python3 fake_runner.py <report path>
"""

import json
import sys
from xml.sax.saxutils import quoteattr

outcomes = json.load(open("outcomes.json", encoding="utf-8"))
if outcomes.pop("no_report", False):
    sys.exit(1)
cases = []
for tid, result in outcomes.items():
    suite, _, name = tid.partition("::")
    inner = {"fail": "<failure message='no'/>", "error": "<error message='broke'/>",
             "skipped": "<skipped/>"}.get(result, "")
    cases.append(f"<testcase classname={quoteattr(suite)} name={quoteattr(name)}>{inner}</testcase>")
xml = "<?xml version='1.0'?><testsuites><testsuite name='fake'>" + "".join(cases) + \
      "</testsuite></testsuites>"
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    fh.write(xml)
sys.exit(0 if all(v == "pass" for v in outcomes.values()) else 1)
