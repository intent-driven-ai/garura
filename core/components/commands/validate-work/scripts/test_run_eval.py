#!/usr/bin/env python3
"""Tests of run_eval.py: the functional lens, with a tiny fake project and eval files."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_eval as re_  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import test_manifest_support as support  # noqa: E402

# the step library of the command line, from the tests' own fixture pages: Phoenix context is its only home
LIBRARY = os.path.join(support.fixture_pages(), "context", "standards", "schemas", "eval", "steps-command-line.yaml")

GREET = '''import json, sys
name = sys.argv[1] if len(sys.argv) > 1 else input()
if name == "":
    print("a name is needed"); sys.exit(2)
print("Hello, %s" % name)
json.dump({"greeted": name, "tags": ["a", "b"], "ok": True}, open("out.json", "w"))
'''


def feature(fid, body, kind="command-line"):
    return ("`@feature-%s`\n# Feature: %s — Greet a person\n\nWritten from the feature page "
            "`.garura/product/product/features/%s.md`. Surface kind: %s.\n\n%s" % (fid, fid, fid, kind, body))


PASSING = feature("fn-greet", '''## Background:
* Given [the output folder] is set up

`@criterion-1`
## Scenario: a person is greeted by name
* When I run [the greet command]
* Then the exit code is 0
* And the output contains "Hello, Ada"
* And the file "out.json" field "greeted" equals "Ada"
* And the file "out.json" field "tags" has 2 items
* And the file "out.json" field "ok" equals "true"

`@never-1`
## Scenario: no greeting without a name
* When I run "python3 greet.py" and answer ""
* Then the exit code is 2
* And the output does not contain "Hello"
* And the folder "out" holds 0 files

## Names

- `[the output folder]`: an empty folder for output
- `[the greet command]`: the command that greets Ada

## Lines covered

- `@criterion-1`: A person who gives a name is greeted by it.
- `@never-1`: The tool never greets without a name.
''')

FAILING = feature("fn-part", '''`@criterion-1`
## Scenario: says goodbye
* When I run "python3 greet.py Ada"
* Then the output contains "Goodbye"

`@criterion-2`
## Scenario: a step that is not in the library
* When I run "python3 greet.py Ada"
* Then the screen looks right
* And the file "marker.txt" holds "ran on"

`@criterion-3 @untestable`
## Scenario: greets in the person's language
* When I run "python3 greet.py Ada"
* Then the output contains "Hallo"

`@never-1`
## Scenario: uses a name with no value
* When I run [the unmapped command]
* Then the exit code is 0

## Names

- `[the unmapped command]`: a command nobody mapped

## Untestable

- `@criterion-3`: there is no translation service in the test project yet
- `@never-2`: the address book has no test account yet

## Lines covered

- `@criterion-1`: The tool says goodbye at the end.
- `@criterion-2`: The screen shows the greeting.
- `@criterion-3`: The greeting is in the person's language.
- `@never-1`: The tool never fails on a known command.
- `@never-2`: The tool never reads the address book.
''')


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.project = os.path.join(self.tmp, "project")
        os.makedirs(self.project)
        with open(os.path.join(self.project, "greet.py"), "w") as fh:
            fh.write(GREET)
        self.eval = os.path.join(self.project, ".garura", "project", "issues", "42", "evidence", "eval")
        os.makedirs(self.eval)
        self.names = os.path.join(self.tmp, "names.json")
        with open(self.names, "w") as fh:
            json.dump({"the output folder": "mkdir -p out", "the greet command": "python3 greet.py Ada"}, fh)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def add(self, name, text):
        with open(os.path.join(self.eval, name), "w") as fh:
            fh.write(text)

    def run_eval(self, *extra):
        out = os.path.join(self.tmp, "result.json")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = re_.main(["run", "--eval", self.eval, "--steps", LIBRARY, "--project", self.project,
                             "--names", self.names, "--timeout", "20", "--out", out] + list(extra))
        with open(out) as fh:
            return code, json.load(fh)

    def scenario(self, result, title_part):
        return next(s for s in result["scenarios"] if title_part in s["title"])


class TestFunctionalLens(Base):
    def test_S1_passes_only_when_every_scenario_passes_with_no_agent(self):
        self.add("fn-greet.feature", PASSING)
        code, result = self.run_eval()
        self.assertEqual((code, result["verdict"]), (0, "pass"), result)
        self.assertEqual(result["counts"], {"passed": 2, "failed": 0, "untestable": 0})

    def test_S1_one_failing_scenario_fails_the_lens(self):
        self.add("fn-greet.feature", PASSING)
        self.add("fn-part.feature", FAILING)
        code, result = self.run_eval()
        self.assertEqual((code, result["verdict"]), (1, "fail"))
        self.assertEqual(self.scenario(result, "says goodbye")["status"], "failed")

    def test_S16_on_must_never_only_those_scenarios_run_and_the_reason_says_so(self):
        """S16: a person who set must-never gets the never scenarios alone, and such a pass is named."""
        self.add("fn-greet.feature", PASSING)
        path = os.path.join(self.tmp, "depth.json")
        for value, passed, left in (("must-never", 1, ["fn-greet/criterion-1"]), ("all", 2, [])):
            with open(path, "w") as fh:
                json.dump({"depth": "light", "highest": "light", "parts": {"fn-greet": "light"}, "settings": {"checks.hidden-tests": {
                    "value": value, "now": value, "from": "you set it", "parts": {"fn-greet": value}}}}, fh)
            code, result = self.run_eval("--depth-file", path)
            self.assertEqual((code, result["counts"]["passed"], result["left_out"]), (0, passed, left), result)
            self.assertEqual("checks.hidden-tests is must-never" in result["reason"], value == "must-never")

    def test_S2_a_step_not_in_the_library_fails_and_is_never_improvised(self):
        self.add("fn-part.feature", FAILING)
        _code, result = self.run_eval("--in-place")
        sc = self.scenario(result, "not in the library")
        self.assertEqual(sc["status"], "failed")
        self.assertEqual(sc["failed_step"]["kind"], "not-in-library")
        self.assertEqual(sc["failed_step"]["n"], 2)
        # The step after it never ran: the file it would write is not there.
        self.assertFalse(os.path.exists(os.path.join(self.project, "marker.txt")))

    def test_S2_a_name_with_no_value_fails_its_scenario(self):
        self.add("fn-part.feature", FAILING)
        _code, result = self.run_eval()
        sc = self.scenario(result, "uses a name with no value")
        self.assertEqual(sc["status"], "failed")
        self.assertIn("[the unmapped command] has no value", sc["failed_step"]["seen"])

    def test_S2_a_surface_kind_with_no_library_fails(self):
        self.add("fn-web.feature", feature("fn-web", "`@criterion-1`\n## Scenario: x\n* When I run \"ls\"\n"
                                           "* Then the exit code is 0\n", kind="browser page"))
        code, result = self.run_eval()
        self.assertEqual((code, result["verdict"]), (1, "fail"))
        self.assertEqual(result["scenarios"][0]["failed_step"]["kind"], "no-runner")

    def test_S3_untestable_is_listed_and_never_counted_as_a_pass(self):
        only = feature("fn-part", "`@criterion-3 @untestable`\n## Scenario: greets in the person's language\n"
                       "* When I run \"python3 greet.py Ada\"\n* Then the output contains \"Hallo\"\n\n"
                       "## Untestable\n\n- `@criterion-3`: no translation service yet\n")
        self.add("fn-part.feature", only)
        code, result = self.run_eval()
        self.assertEqual((code, result["verdict"]), (1, "incomplete"))
        self.assertEqual(result["counts"]["passed"], 0)
        self.assertEqual(result["untestable"], [{"id": "fn-part/criterion-3", "reason": "no translation service yet"}])

    def test_S3_an_untestable_line_with_no_scenario_is_listed(self):
        self.add("fn-part.feature", FAILING)
        _code, result = self.run_eval()
        ids = [u["id"] for u in result["untestable"]]
        self.assertEqual(ids, ["fn-part/criterion-3", "fn-part/never-2"])
        self.assertEqual(result["counts"]["untestable"], 2)

    def test_S8_a_failure_names_its_criterion_and_step_in_plain_words_not_the_expected_text(self):
        self.add("fn-part.feature", FAILING)
        _code, result = self.run_eval()
        sc = self.scenario(result, "says goodbye")
        self.assertEqual(sc["criteria"], ["fn-part/criterion-1"])
        self.assertEqual(sc["lines"], ["The tool says goodbye at the end."])
        step = sc["failed_step"]
        self.assertEqual((step["n"], step["of"], step["step_id"]), (2, 2, "output-has"))
        self.assertIn("look for the text", step["plain"])
        self.assertIn("Hello, Ada", step["seen"])
        self.assertNotIn("Goodbye", step["seen"] + step["plain"])

    def test_S13_the_eval_runs_on_a_fresh_copy_and_leaves_the_project_as_it_was(self):
        self.add("fn-greet.feature", PASSING)
        before = sorted(os.listdir(self.project))
        self.run_eval()
        self.assertEqual(sorted(os.listdir(self.project)), before)
        self.assertFalse(os.path.exists(os.path.join(self.project, "out.json")))

    def test_no_eval_is_skipped_with_a_reason(self):
        code, result = self.run_eval()
        self.assertEqual((code, result["verdict"]), (1, "skipped"))
        self.assertIn("/shape-work", result["reason"])

    def test_names_lists_every_name_with_what_it_stands_for(self):
        self.add("fn-greet.feature", PASSING)
        buf = io.StringIO()
        with redirect_stdout(buf):
            re_.main(["names", "--eval", self.eval])
        self.assertEqual(json.loads(buf.getvalue())["names"], {
            "the output folder": "an empty folder for output",
            "the greet command": "the command that greets Ada"})


class TheStepLibraryIsFoundByScript(Base):
    """S2: no part of the command names the step library: the copy kept beside the eval, else the one the context holds."""

    def run_bare(self, *extra):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = re_.main(["run", "--eval", self.eval, "--project", self.project, "--names", self.names, "--timeout", "20"] + list(extra))
        return code, json.loads(buf.getvalue())

    def test_the_copy_kept_beside_the_eval_is_used(self):
        self.add("fn-greet.feature", PASSING)
        shutil.copy(LIBRARY, os.path.join(self.eval, "steps-command-line.yaml"))
        code, result = self.run_bare()
        self.assertEqual((code, result["verdict"]), (0, "pass"), result)

    def test_with_none_beside_it_the_script_asks_the_context_tool(self):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
        import test_manifest_support as support
        self.add("fn-greet.feature", PASSING)
        before = os.getcwd()
        os.chdir(self.project)
        self.addCleanup(os.chdir, before)
        support.lay_tool()
        code, result = self.run_bare("--issue-dir", ".garura/project/issues/42")
        self.assertEqual((code, result["verdict"]), (0, "pass"), result)

    def test_names_can_be_written_for_the_test_engineer_and_hold_no_step(self):
        self.add("fn-greet.feature", PASSING)
        out = os.path.join(self.tmp, "names-asked.json")
        with redirect_stdout(io.StringIO()):
            re_.main(["names", "--eval", self.eval, "--out", out])
        with open(out) as fh:
            text = fh.read()
        self.assertIn("the greet command", text)
        self.assertNotIn("Scenario", text)


class TestParts(unittest.TestCase):
    def test_S2_a_sentence_matches_exactly_one_library_step(self):
        lib = re_.load_libraries([LIBRARY])["command-line"]
        hit, why = re_.match_step(lib, "Then", 'the file "a.json" field "x" equals "1"')
        self.assertEqual(hit[0]["id"], "field-equals")
        hit, why = re_.match_step(lib, "Then", "the page looks right")
        self.assertIsNone(hit)
        self.assertIn("no sentence", why)

    def test_S1_parse_reads_tags_background_and_sections(self):
        parsed = re_.parse_eval(PASSING)
        self.assertEqual(parsed["kind"], "command-line")
        self.assertEqual(len(parsed["background"]), 1)
        self.assertEqual([s["tags"] for s in parsed["scenarios"]], [["@criterion-1"], ["@never-1"]])
        self.assertEqual(re_.feature_id("x.feature", parsed), "fn-greet")


class SeveralRepositories(unittest.TestCase):
    def test_S19_the_features_of_another_repository_are_not_run_here(self):
        """S19; the checkout of what landed is in _shared/test_code_apart.py."""
        plan = "# Plan: x\n\n## Task 1: a\n\n**Covers:** fn-send/criterion-1\n"
        place = mock.Mock(apart=True)
        files = ["fn-ask.feature", "fn-send.feature"]
        with mock.patch.object(re_.where, "parts", return_value={"api": {}, "web-app": {}}), mock.patch.object(re_.tasklist, "of_place", return_value=(plan, "")):
            self.assertEqual(re_.of_repository(mock.Mock(place=place), files), ["fn-send.feature"])
        with mock.patch.object(re_.where, "parts", return_value={"api": {}}):
            self.assertEqual(re_.of_repository(mock.Mock(place=place), files), files)


if __name__ == "__main__":
    unittest.main()
