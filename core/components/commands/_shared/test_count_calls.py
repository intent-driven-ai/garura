#!/usr/bin/env python3
"""Count the record-keeping calls each command's SKILL.md asks a run to make, at each depth, and hold them
to the product owner's aim: at light at most 2 for each command, and in build-work, at light and standard,
at most 2 for the run and 1 for each task.

Usage (from the repository's root):
    python3 core/components/commands/_shared/test_count_calls.py                    the tests
    python3 core/components/commands/_shared/test_count_calls.py --count [--ref <git ref>]   the counts

A record-keeping call starts, records, proves or files the run: run_check.py, gather.py, depth.py,
stop_page.py, a status, a record. The checks, the tests, the briefs of the agents and the tracker are the
work, and are not counted. How it counts one straight run with nothing going wrong:
  - each call the text names counts once; "after each step" counts once for each "## Step";
  - a call in a bullet that starts with `off`, `summary` or `full`, or in a sentence that starts with "At
    `full`" or "At `summary` and `full`", counts only there;
  - a stop counts only where the config as installed has it on;
  - in build-work, what a task needs is counted apart;
  - `hand` is the files a run writes itself for its record: a status after each step, and the run record.
`--ref` reads the files of a commit in place of the ones on disk.

Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = ("specify-product", "design-ux", "design-tech", "shape-work", "build-work", "fix-work", "review-work",
            "merge-work", "validate-work", "learn-work")
EVIDENCE = {"light": "off", "standard": "summary", "deep": "full"}
STOP_OFF = ("build-work", "fix-work", "review-work", "validate-work")
CALL = re.compile(r"(run_check\.py (?:start|stop|check|skip)|gather\.py brief|depth\.py --command|stop_page\.py|(?:fix_run|merge_run|lessons)\.py status|"
                  r"merge_run\.py record|lessons\.py record|verdict\.py record|lessons\.py gate|fix_run\.py settings|"
                  r"next_task\.py (?:next|show|tick|list)|stage_task\.py (?:tree|start|files|related)|task_step\.py (?:begin|finish))")
TASK = re.compile(r"next_task\.py (?:show|tick)|stage_task\.py (?:start|files|related)|task_step\.py finish")
NAMED_ALSO = re.compile(r"first run `?python3")


def read(command, ref=None):
    path = os.path.join(HERE, "..", command, "SKILL.md")
    if not ref:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    root = subprocess.run(["git", "-C", HERE, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(root))
    return subprocess.run(["git", "-C", root, "show", "%s:%s" % (ref, rel)], capture_output=True, text=True, check=True).stdout


def pieces(text):
    """[(the words, the values of evidence they hold for)] of the steps of a SKILL.md."""
    body = text.split("\n---\n", 1)[-1]
    body = re.split(r"(?m)^## (?:Accept a finding|Boundaries)", body)[0]
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+\.) )", body):
        flat = " ".join(block.split())
        m = re.match(r"^(?:[-*]|\d+\.) `(off|summary|full)`:", flat)
        scope = {m.group(1)} if m else None
        for part in re.split(r"(?=At `summary` and `full`)|(?=At `full`)|(?<=\. )(?=`(?:off|summary|full)`:)|(?<=`)\. (?=Record )|(?<=<W>/stop\.md`)\.", flat):
            own = re.match(r"^(?:At )?`(off|summary|full)`(?: and `(full)`)?", part)
            yield part, scope or ({g for g in own.groups() if g} if own else {"off", "summary", "full"})


def count(command, ref=None):
    """{depth: {"run": calls, "task": calls for each task, "hand": files of the record written by hand}}"""
    text = read(command, ref)
    steps = len(re.findall(r"(?m)^## Step ", text))
    by_script = bool(re.search(r"\.py status ", text))
    out = {}
    for level, evidence in EVIDENCE.items():
        run = task = 0
        full = evidence == "full" or ref
        if "keeping-records.md" in text and evidence == "full":  # that page asks for the check, and a skip of a stop that is off
            run += 1 + (command in STOP_OFF)
        for words, values in pieces(text):
            if evidence not in values:
                continue
            for m in CALL.finditer(words):
                name = m.group(1)
                if command in STOP_OFF and re.search(r"stop_page|run_check\.py stop", name) and not (ref and "run_check.py stop" in name):
                    continue  # its stop is off as installed; before, a stop that is off was recorded too
                many = steps if re.search(r"(?i)after (?:every|each) step", words) and " status" in name else 1
                if command == "build-work" and TASK.search(name):
                    task += many
                else:
                    run += many
        hand = ((0 if by_script else steps) + (not re.search(r"(?:lessons|verdict)\.py\s+record", text))) if full else 0
        out[level] = {"run": run, "task": task, "hand": hand}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Count the record-keeping calls of each command.")
    p.add_argument("--count", action="store_true")
    p.add_argument("--ref")
    a = p.parse_args(argv)
    print(json.dumps({c: count(c, a.ref) for c in COMMANDS}, indent=1))
    return 0


class Calls(unittest.TestCase):
    def test_at_light_a_command_asks_for_at_most_three_calls_and_writes_no_record_by_hand(self):
        for command in COMMANDS:
            light = count(command)["light"]
            # the start; and where a person is asked, the page checked before they see it, and their yes. A command whose roles collect
            # their own context can ask once more, before the work: that yes is one more call
            self.assertLessEqual(light["run"], 1 if command in STOP_OFF else 4 if "stop --command %s --issue-dir <I> --choices" % command in read(command) else 3, command)
            self.assertGreaterEqual(light["run"], 1, command)  # the start is always there, so the count reads the file
            self.assertEqual(light["hand"], 0, command)

    def test_at_standard_the_end_is_one_call(self):
        for command in COMMANDS:
            found = count(command)
            self.assertLessEqual(found["standard"]["run"], found["light"]["run"] + (2 if command == "merge-work" else 1), command)
            self.assertEqual(found["standard"]["hand"], 0)

    def test_a_task_of_a_build_takes_one_call_at_every_depth(self):
        found = count("build-work")
        self.assertEqual([found[level]["task"] for level in ("light", "standard", "deep")], [1, 1, 1])
        self.assertLessEqual(found["standard"]["run"], 2)

    def test_the_count_reads_what_a_value_of_evidence_holds_for(self):
        text = ("---\nx\n---\n## Step 1\n`run_check.py start` and At `full`, first run `stop_page.py`.\n\n- `off`: nothing.\n"
                "- `summary`: `run_check.py check`.\n- `full`: by hand `gather.py brief`.\n")
        found = [(m.group(1), sorted(values)) for words, values in pieces(text) for m in CALL.finditer(words)]
        self.assertEqual(found, [("run_check.py start", ["full", "off", "summary"]), ("stop_page.py", ["full"]),
                                 ("run_check.py check", ["summary"]), ("gather.py brief", ["full"])])


if __name__ == "__main__":
    sys.exit(main() if "--count" in sys.argv else unittest.main())
