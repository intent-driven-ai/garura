#!/usr/bin/env python3
"""Check that a command still covers every scenario of its intent (command standard, rule 1).

Usage:
    python3 check_command.py <command-folder>

The command folder holds SKILL.md, reference/ice.md and, when it has any, scripts/ and tests/.

What it checks, for each scenario in reference/ice.md:
  (a) a step of the command covers it: the scenario's id, or its first five words, appears in
      SKILL.md;
  (b) a test checks it: the id, or the first five words, appears in a test file, that is, a
      test_*.py under scripts/, or any file under tests/ (or test/).

It prints one line of JSON and exits 0 when every scenario is covered, 1 when one is not or the
intent cannot be read:
    {"ok": true, "scenarios": ["S1", "S2"], "uncovered_in_skill": [], "uncovered_in_tests": []}

The scenario id convention
--------------------------
Write each scenario in ice.md as one line, with its id first:

    - Scenario: S1 — a task with a failing test ends with the test passing

Then name the id in the step that covers it ("... (S1)") and in the test that checks it
(a test name, a comment or a docstring that says "S1"). An id is "S" and a number; it must
stand on its own, so "S1" is not found inside "S10". A scenario line with no id is numbered
in order of appearance (the third scenario is S3); its first five words are the safer match.
The first five words are compared in lower case, with punctuation taken out.

Python 3, standard library only.
"""

import json
import os
import re
import sys

SCENARIO_LINE = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?Scenario(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*)$")
SCENARIO_ID = re.compile(r"^(S\d+)\b\s*(?:[—–:.)-]+\s*)?(.*)$")
TEST_DIRS = ("tests", "test")
SKIP_DIRS = {"__pycache__", "node_modules"}


def scenarios(ice_text):
    """Each scenario as {"id", "text", "written"} in the order of ice.md."""
    found = []
    for line in ice_text.splitlines():
        m = SCENARIO_LINE.match(line)
        if not m:
            continue
        rest = m.group(1).strip()
        idm = SCENARIO_ID.match(rest)
        number = len(found) + 1
        if idm:
            found.append({"id": idm.group(1), "text": idm.group(2).strip(), "written": True})
        else:
            found.append({"id": "S%d" % number, "text": rest, "written": False})
    return found


def words(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).split()


def first_words(text, n=5):
    return " ".join(words(text)[:n])


def mentions(haystack, scenario):
    """True when the text names the scenario's id or holds its first five words."""
    if re.search(r"(?<![A-Za-z0-9])%s(?![0-9])" % re.escape(scenario["id"]), haystack):
        return True
    phrase = first_words(scenario["text"])
    if not phrase:
        return False
    return (" %s " % phrase) in (" %s " % " ".join(words(haystack)))


def test_files(folder):
    """test_*.py under scripts/, and every file under tests/ or test/."""
    out = []
    scripts = os.path.join(folder, "scripts")
    for root, dirs, files in os.walk(scripts):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        out.extend(os.path.join(root, f) for f in files if f.startswith("test_") and f.endswith(".py"))
    for name in TEST_DIRS:
        for root, dirs, files in os.walk(os.path.join(folder, name)):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            out.extend(os.path.join(root, f) for f in files)
    return sorted(out)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def check(folder):
    """The result for one command folder, as a dict."""
    ice = os.path.join(folder, "reference", "ice.md")
    skill = os.path.join(folder, "SKILL.md")
    for path, what in ((ice, "reference/ice.md"), (skill, "SKILL.md")):
        if not os.path.isfile(path):
            return {"ok": False, "error": "no %s in %s" % (what, folder),
                    "scenarios": [], "uncovered_in_skill": [], "uncovered_in_tests": []}
    found = scenarios(read(ice))
    if not found:
        return {"ok": False, "error": "reference/ice.md holds no 'Scenario:' line",
                "scenarios": [], "uncovered_in_skill": [], "uncovered_in_tests": []}
    skill_text = read(skill)
    tests_text = "\n".join(read(f) for f in test_files(folder))
    in_skill = [s["id"] for s in found if not mentions(skill_text, s)]
    in_tests = [s["id"] for s in found if not mentions(tests_text, s)]
    return {
        "ok": not in_skill and not in_tests,
        "scenarios": [s["id"] for s in found],
        "uncovered_in_skill": in_skill,
        "uncovered_in_tests": in_tests,
    }


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: check_command.py <command-folder>\n")
        return 2
    result = check(argv[1])
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
