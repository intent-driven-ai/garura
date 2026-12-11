"""Tests for the /build-work scripts (#1074). Run from this folder or the repo root:
    python3 -m unittest test_build_work
    python3 -m unittest core/components/plays/build-work/scripts/test_build_work.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
PLANS = os.path.join(FIX, "plans")
ISSUES = os.path.join(FIX, "issues.json")
SPINE = os.path.join(FIX, "spine.yaml")
PLAN_TOOL = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "tools", "plan", "plan.py"))

CONFIG = """\
platform: github
trackers:
  work:
    platform: github
    owner: example-org
    name: example-repo
gates:
  default: on
  classes:
    standard: on
  plays:
    build-work: {gate}
build-work:
  design-style: mermaid
  sample-code: {sample}
"""


def run(script, *args, cwd=None):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script), *args],
                          capture_output=True, text=True, cwd=cwd)
    return proc.returncode, proc.stdout, proc.stderr


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(textwrap.dedent(text) if isinstance(text, str) else json.dumps(text, indent=2))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=Tester", "-c", "user.email=t@example.com",
                           *args], capture_output=True, text=True, check=True).stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.w = os.path.join(self.tmp, "W")
        self.config = os.path.join(self.tmp, "config.yaml")
        self.set_config()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def set_config(self, gate="on", sample="off"):
        write(self.config, CONFIG.format(gate=gate, sample=sample))

    def find(self, item_id):
        return run("find_item.py", "--plans-dir", PLANS, "--id", str(item_id),
                   "--out", os.path.join(self.w, "item.json"), "--plan-tool", PLAN_TOOL)

    def gather(self, item_id, issues=ISSUES):
        code, _, err = self.find(item_id)
        self.assertEqual(code, 0, err)
        return run("gather_tree.py", "--item", os.path.join(self.w, "item.json"), "--plans-dir", PLANS,
                   "--config", self.config, "--out-dir", self.w, "--issues-json", issues,
                   "--spine", SPINE, "--plan-tool", PLAN_TOOL)

    def check_tree(self):
        return run("check_tree.py", "--tree", os.path.join(self.w, "tree.json"), "--plans-dir", PLANS,
                   "--parts", os.path.join(self.w, "parts"), "--out",
                   os.path.join(self.w, "tree-check.json"), "--plan-tool", PLAN_TOOL)


class FindItem(Base):
    def test_found_story(self):
        code, out, _ = self.find(102)
        item = load(os.path.join(self.w, "item.json"))
        self.assertEqual(code, 0)
        self.assertEqual((item["found"], item["plan_id"], item["kind"]), (True, "788", "story"))
        self.assertTrue(item["plan_file"].endswith("788.yaml"))

    def test_unknown_id_stops(self):
        code, _, _ = self.find(999)
        item = load(os.path.join(self.w, "item.json"))
        self.assertEqual(code, 1)
        self.assertFalse(item["found"])
        self.assertEqual(item["error"], "no plan holds #999")

    def test_plan_tool_missing(self):
        code, out, _ = run("find_item.py", "--plans-dir", PLANS, "--id", "102", "--out",
                           os.path.join(self.w, "item.json"), "--plan-tool", "/nowhere/plan.py")
        self.assertEqual(code, 2)
        self.assertIn("not installed", out)


class GatherAndCheckTree(Base):
    def test_epic_tree_is_exactly_the_plan_tree(self):
        code, _, err = self.gather(100)
        self.assertEqual(code, 0, err)
        tree = load(os.path.join(self.w, "tree.json"))
        self.assertEqual([i["id"] for i in tree["items"]], ["100", "101", "102", "103", "104", "105"])
        self.assertEqual({i["id"]: i["parent"] for i in tree["items"]}["103"], "102")
        self.assertEqual(tree["items"][0]["tracker_state"], "open")
        code, _, _ = self.check_tree()
        self.assertEqual(code, 0)
        self.assertTrue(load(os.path.join(self.w, "tree-check.json"))["ok"])

    def test_parts_split(self):
        self.gather(100)
        builder = read(os.path.join(self.w, "parts", "builder", "102.md"))
        tests = read(os.path.join(self.w, "parts", "tests", "102.md"))
        self.assertIn("Show each free slot", builder)
        self.assertIn("Never read: saved card data", builder)
        self.assertNotIn("three free slots", builder)
        self.assertIn("three free slots", tests)
        self.assertNotIn("Show each free slot", tests)
        bug = read(os.path.join(self.w, "parts", "builder", "105.md"))
        self.assertNotIn("no longer shows", bug)
        feature = read(os.path.join(self.w, "parts", "builder", "101.md"))
        self.assertNotIn("Written from", feature)
        self.assertNotIn("confirmation page", feature)
        self.assertTrue(os.path.isfile(os.path.join(self.w, "parts", "tests", "101.md")))
        snap = load(os.path.join(self.w, "tracker-snapshot.json"))
        self.assertEqual(len(snap["items"]), 6)

    def test_slice_json(self):
        self.gather(100)
        slices = load(os.path.join(self.w, "slice.json"))["slices"]
        self.assertEqual(slices, [{"id": "sl-self-booking", "slug": "self-booking", "title": "self-booking",
                                   "surface": "web", "home_plan": "788", "stories": ["102", "104"]}])

    def test_slice_from_the_feature_above_a_story(self):
        self.gather(104)
        slices = load(os.path.join(self.w, "slice.json"))["slices"]
        self.assertEqual([(s["id"], s["stories"]) for s in slices], [("sl-self-booking", ["104"])])

    def test_story_with_no_expectations_is_a_problem(self):
        data = load(ISSUES)
        for it in data["issues"]:
            if it["number"] == 104:
                it["body"] = "## Goals\n- Book it.\n"
        alt = os.path.join(self.tmp, "issues.json")
        write(alt, data)
        code, _, _ = self.gather(104, issues=alt)
        self.assertEqual(code, 1)
        self.assertIn("no Expectations heading", load(os.path.join(self.w, "tree.json"))["problems"][0])

    def test_item_from_outside_fails(self):
        self.gather(100)
        tree = load(os.path.join(self.w, "tree.json"))
        tree["items"].append({"id": "201", "kind": "story", "title": "x", "status": "Not Started",
                              "parent": "200", "tracker_state": "open"})
        write(os.path.join(self.w, "tree.json"), tree)
        write(os.path.join(self.w, "parts", "builder", "201.md"), "# 201\n")
        code, _, _ = self.check_tree()
        self.assertEqual(code, 1)
        self.assertTrue(any("#201" in p for p in load(os.path.join(self.w, "tree-check.json"))["problems"]))

    def test_missing_item_fails(self):
        self.gather(100)
        tree = load(os.path.join(self.w, "tree.json"))
        tree["items"] = [i for i in tree["items"] if i["id"] != "105"]
        write(os.path.join(self.w, "tree.json"), tree)
        self.assertEqual(self.check_tree()[0], 1)

    def test_builder_part_naming_evals_or_expectations_fails(self):
        self.gather(100)
        write(os.path.join(self.w, "parts", "builder", "103.md"),
              "# 103\nSee .garura/project/plans/788/evals/x.md\n\nExpectations:\n- it works\n")
        self.check_tree()
        problems = load(os.path.join(self.w, "tree-check.json"))["problems"]
        self.assertTrue(any("Expectations section" in p for p in problems))
        self.assertTrue(any("evals folder" in p for p in problems))


class CheckContext(Base):
    def setUp(self):
        super().setUp()
        self.gather(102)
        self.ctx = os.path.join(self.w, "context")

    def check(self):
        code, _, _ = run("check_context.py", "--context-dir", self.ctx, "--parts",
                         os.path.join(self.w, "parts", "builder"), "--out",
                         os.path.join(self.w, "context-check.json"),
                         "--tree", os.path.join(self.w, "tree.json"))
        return code, load(os.path.join(self.w, "context-check.json"))["problems"]

    def test_sourced_and_open_parts_pass(self):
        write(os.path.join(self.ctx, "102.md"), """\
            ### the slot rules
            Source: project:src/slots.py:10-40
            A slot is free when no booking holds it.

            ### the booking table
            Open: no tier answers; memory update mu-12 raised
            """)
        code, problems = self.check()
        self.assertEqual((code, problems), (0, []))

    def test_open_part_with_a_default_and_never_read_fail(self):
        write(os.path.join(self.ctx, "102.md"), """\
            ### the slot rules
            Source: garura:knowledge/slots.md:1-5
            Source: phoenix:knowledge/slots.md:1-5

            ### the booking table
            Open: no tier answers; memory update mu-12 raised
            Assume one table per clinic.

            ### cards
            Source: project:src/saved card data.py:1-2
            """)
        code, problems = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("2 Source or Open" in p for p in problems))
        self.assertTrue(any("open but holds other text" in p for p in problems))
        self.assertTrue(any("Never read" in p for p in problems))

    def test_story_with_no_context_fails(self):
        os.makedirs(self.ctx, exist_ok=True)
        code, problems = self.check()
        self.assertEqual(code, 1)
        self.assertIn("Story #102 has no context file.", problems)


DESIGN_OK = """\
## 102 — Show the free slots of a day
### Technical
```mermaid
flowchart LR
  Page --> SlotService
```
### Surface
A day picker and a list of slots. When the patient picks a day, the list shows.
### Choices
- One query per day — source: project:src/slots.py:1-9 — other ways weighed: a cache
### Gaps
none

## 103 — Index the slots table by day
### Technical
```mermaid
flowchart LR
  Migration --> SlotsTable
```
### Surface
No surface: a change to the database only.
### Choices
- An index on day — source: garura:standards/db.md:3-4 — other ways weighed: none
### Gaps
none
"""


class CheckDesign(Base):
    def setUp(self):
        super().setUp()
        self.gather(102)
        self.design = os.path.join(self.w, "design.md")

    def check(self, text):
        write(self.design, text)
        code, _, _ = run("check_design.py", "--design", self.design, "--tree",
                         os.path.join(self.w, "tree.json"), "--config", self.config, "--out",
                         os.path.join(self.w, "design-check.json"))
        return code, load(os.path.join(self.w, "design-check.json"))["problems"]

    def test_good_design_passes(self):
        self.assertEqual(self.check(DESIGN_OK), (0, []))

    def test_missing_diagram_source_and_item_fail(self):
        bad = DESIGN_OK.replace("```mermaid\nflowchart LR\n  Page", "```text\nflowchart LR\n  Page")
        bad = bad.replace("— source: project:src/slots.py:1-9 ", "")
        bad = bad.split("## 103")[0] + "## 201 — Not in the tree\n### Technical\n"
        code, problems = self.check(bad)
        self.assertEqual(code, 1)
        self.assertTrue(any("no ```mermaid diagram" in p for p in problems))
        self.assertTrue(any("names no source" in p for p in problems))
        self.assertTrue(any("#103" in p and "no design section" in p for p in problems))
        self.assertTrue(any("#201" in p and "not in the tree" in p for p in problems))

    def test_gherkin_lines_and_sample_code_fail(self):
        bad = DESIGN_OK + "\n### Sample code\n```python\nx = 1\n```\n- Given a day\nThen it shows\n"
        bad = bad.replace("none\n\n## 103", "none\n### Sample code\n```python\nx = 1\n```\n- Given a day\n\n## 103")
        code, problems = self.check(bad)
        self.assertEqual(code, 1)
        self.assertTrue(any("sample code" in p for p in problems))
        self.assertTrue(any("Gherkin line: - Given a day" in p for p in problems))

    def test_sample_code_allowed_when_setting_on(self):
        self.set_config(sample="on")
        text = DESIGN_OK.replace("### Gaps\nnone\n\n## 103",
                                 "### Gaps\nnone\n### Sample code\n```python\nx = 1\n```\n\n## 103")
        self.assertEqual(self.check(text), (0, []))


class DesignGate(Base):
    def resolve(self, skip="false", by=None):
        out = os.path.join(self.w, "design-gate.json")
        args = ["resolve", "--config", self.config, "--skip-arg", skip, "--out", out]
        if by:
            args += ["--by", by]
        self.assertEqual(run("design_gate.py", *args)[0], 0)
        return out

    def test_waiting_then_sent_back_then_confirmed(self):
        out = self.resolve()
        self.assertEqual((load(out)["state"], load(out)["settled"]), ("waiting", False))
        run("design_gate.py", "record", "--gate", out, "--answer", "sent_back", "--by", "the technical lead",
            "--note", "draw the cache")
        self.assertFalse(load(out)["settled"])
        run("design_gate.py", "record", "--gate", out, "--answer", "confirmed", "--by", "the technical lead")
        gate = load(out)
        self.assertTrue(gate["settled"])
        self.assertEqual(gate["confirmed_at"], gate["answers"][-1]["at"])
        self.assertEqual(len(gate["answers"]), 2)

    def test_skip_by_key_is_recorded(self):
        gate = load(self.resolve(skip="true", by="the technical lead"))
        self.assertEqual((gate["state"], gate["settled"], gate["confirmed"]), ("skipped_by_key", True, False))
        self.assertEqual(gate["skipped_by"], "the technical lead")
        self.assertIn("not confirmed", gate["note"])

    def test_off_setting_skips(self):
        self.set_config(gate="off")
        gate = load(self.resolve())
        self.assertEqual((gate["state"], gate["settled"]), ("skipped_by_config", True))

    def test_pinned_ignores_the_key(self):
        self.set_config(gate="pinned")
        gate = load(self.resolve(skip="true"))
        self.assertEqual((gate["state"], gate["settled"]), ("waiting", False))

    def test_departure_is_recorded(self):
        dep = os.path.join(self.w, "build", "departure-1.json")
        write(dep, {"what": "add a field to the slot", "why": "the interface cannot carry it",
                    "design_section": "102"})
        lst = os.path.join(self.w, "departures.json")
        code, _, _ = run("design_gate.py", "record", "--list", lst, "--departure", dep,
                         "--answer", "accepted", "--by", "the technical lead")
        self.assertEqual(code, 0)
        d = load(lst)["departures"][0]
        self.assertEqual((d["answer"], d["departure"]["design_section"]), ("accepted", "102"))
        write(dep, {"what": "x"})
        self.assertEqual(run("design_gate.py", "record", "--list", lst, "--departure", dep,
                             "--answer", "accepted", "--by", "x")[0], 2)


class RunCheckAndCheckTests(Base):
    """A small git project with one earlier test and two new tests for story 102."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        shutil.copy(os.path.join(FIX, "fake_runner.py"), self.repo)
        write(os.path.join(self.repo, "src", "app.py"), "x = 1\n")
        write(os.path.join(self.repo, "tests", "test_old.py"), "old\n")
        self.outcomes({"old::works": "pass"})
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "start")
        self.w = os.path.join(self.repo, ".garura", "project", "issues", "1", "context", "build-work")
        self.harness = os.path.join(self.w, "harness.json")
        self.check_dir = os.path.join(self.w, "check")
        write(os.path.join(self.w, "parts", "tests", "102.md"),
              "Expectations:\n- Three free slots show.\n- No free slot says so.\n")
        self.set_harness(tests=[])

    def set_harness(self, tests, no_test=None):
        write(self.harness, {
            "test_command": "python3 fake_runner.py out/report.xml",
            "report": {"format": "junit-xml", "path": "out/report.xml"}, "cwd": ".",
            "test_files": ["tests/test_slots.py"],
            "tests": tests, "no_test": no_test or []})

    def outcomes(self, data):
        os.makedirs(os.path.join(self.repo, "out"), exist_ok=True)
        write(os.path.join(self.repo, "outcomes.json"), data)
        # outcomes.json and out/ stand for the test tool's own state, not code
        write(os.path.join(self.repo, ".gitignore"), "outcomes.json\nout/\n")

    TESTS = [{"id": "slots::three", "file": "tests/test_slots.py", "covers": "102", "expectation": 1,
              "expected_result": "three slots show"},
             {"id": "slots::none", "file": "tests/test_slots.py", "covers": "102", "expectation": 2,
              "expected_result": "an empty day says so"}]

    def check_run(self, kind):
        return run("run_check.py", "--harness", self.harness, "--run", kind, "--out-dir",
                   self.check_dir, "--repo", self.repo, cwd=self.repo)

    def check_tests(self):
        out = os.path.join(self.w, "test-check.json")
        code, _, _ = run("check_tests.py", "--harness", self.harness, "--parts",
                         os.path.join(self.w, "parts", "tests"), "--check-dir", self.check_dir,
                         "--out", out, cwd=self.repo)
        return code, load(out)["problems"]

    def write_tests(self):
        write(os.path.join(self.repo, "tests", "test_slots.py"), "def test_three(): ...\n")
        self.set_harness(self.TESTS)

    def red(self):
        self.assertEqual(self.check_run("baseline")[0], 0)
        self.write_tests()
        self.outcomes({"old::works": "pass", "slots::three": "fail", "slots::none": "fail"})
        self.assertEqual(self.check_run("first")[0], 0)

    def green(self):
        write(os.path.join(self.repo, "src", "app.py"), "x = 2\n")
        self.outcomes({"old::works": "pass", "slots::three": "pass", "slots::none": "fail"})
        self.check_run("again")
        self.outcomes({"old::works": "pass", "slots::three": "pass", "slots::none": "pass"})
        self.check_run("last")
        self.check_run("tidy")

    def test_full_red_green_tidy_passes(self):
        self.red()
        first = load(os.path.join(self.check_dir, "run-1.json"))
        self.assertEqual(first["results"]["slots::three"], "fail")
        self.assertEqual(first["dirty_code_files"], [])
        self.assertEqual(load(os.path.join(self.check_dir, "sent-back.json"))["tests"], [])
        self.assertEqual(load(os.path.join(self.w, "failing.json"))["still_failing"],
                         ["three slots show", "an empty day says so"])
        self.green()
        again = load(os.path.join(self.check_dir, "run-2.json"))
        self.assertEqual(again["dirty_code_files"], ["src/app.py"])
        self.assertEqual(load(os.path.join(self.w, "failing.json"))["still_failing"], [])
        base = load(os.path.join(self.check_dir, "baseline.json"))
        self.assertEqual(base["results"], {"old::works": "pass"})
        self.assertEqual(self.check_tests(), (0, []))

    def test_failing_names_hold_no_test_id(self):
        self.red()
        text = read(os.path.join(self.w, "failing.json"))
        self.assertNotIn("slots::", text)
        self.assertNotIn("test_slots", text)

    def test_test_passing_at_first_is_sent_back(self):
        self.check_run("baseline")
        self.write_tests()
        self.outcomes({"old::works": "pass", "slots::three": "pass", "slots::none": "error"})
        self.check_run("first")
        sent = load(os.path.join(self.check_dir, "sent-back.json"))["tests"]
        self.assertEqual([(s["id"], s["result"]) for s in sent], [("slots::three", "pass"), ("slots::none", "error")])
        self.green()
        code, problems = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("first run, slots::three is pass" in p for p in problems))

    def test_code_before_red_fails(self):
        self.check_run("baseline")
        write(os.path.join(self.repo, "src", "app.py"), "x = 3\n")  # code first
        self.write_tests()
        self.outcomes({"old::works": "pass", "slots::three": "fail", "slots::none": "fail"})
        self.check_run("first")
        self.green()
        code, problems = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("code written before every test failed" in p for p in problems))

    def test_changed_test_file_fails(self):
        self.red()
        write(os.path.join(self.repo, "tests", "test_slots.py"), "def test_three(): pass  # weakened\n")
        self.green()
        code, problems = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("tests/test_slots.py changed" in p for p in problems))

    def test_earlier_test_broken_and_no_tidy_fail(self):
        self.red()
        write(os.path.join(self.repo, "src", "app.py"), "x = 2\n")
        self.outcomes({"old::works": "fail", "slots::three": "pass", "slots::none": "pass"})
        self.check_run("last")
        code, problems = self.check_tests()
        self.assertEqual(code, 1)
        self.assertTrue(any("earlier test old::works is fail" in p for p in problems))
        self.assertIn("There is no tidy run.", problems)

    def test_expectation_with_no_test_fails_and_no_test_line_passes(self):
        self.red()
        self.green()
        self.set_harness(self.TESTS[:1])
        code, problems = self.check_tests()
        self.assertEqual(code, 1)
        self.assertIn("Expectation 2 of story #102 has no test and no line that says why.", problems)
        self.set_harness(self.TESTS[:1], no_test=[{"story": "102", "expectation": 2,
                                                   "why": "the empty day is a design-only state"}])
        self.assertEqual(self.check_tests()[0], 0)

    def test_no_report_is_recorded(self):
        self.check_run("baseline")
        self.write_tests()
        self.outcomes({"no_report": True})
        code, _, _ = self.check_run("first")
        self.assertEqual(code, 1)
        rec = load(os.path.join(self.check_dir, "run-1.json"))
        self.assertEqual(rec["results"], {"slots::three": "missing", "slots::none": "missing"})


class CheckBuilderInputs(Base):
    def setUp(self):
        super().setUp()
        self.gather(102)
        self.harness = os.path.join(self.w, "harness.json")
        write(self.harness, {"test_command": "x", "report": {"format": "junit-xml", "path": "r.xml"},
                             "cwd": ".", "test_files": ["tests/test_slots.py"],
                             "tests": [{"id": "slots::three", "file": "tests/test_slots.py", "covers": "102",
                                        "expectation": 1, "expected_result": "three slots show"}],
                             "no_test": []})
        write(os.path.join(self.w, "design.md"), DESIGN_OK)
        os.makedirs(os.path.join(self.w, "context"), exist_ok=True)
        write(os.path.join(self.w, "failing.json"), {"still_failing": ["three slots show"]})

    def contract(self, **extra):
        inputs = {"design": os.path.join(self.w, "design.md"),
                  "builder_parts": os.path.join(self.w, "parts", "builder"),
                  "context": os.path.join(self.w, "context"),
                  "still_failing": os.path.join(self.w, "failing.json")}
        inputs.update(extra.pop("inputs", {}))
        data = {"task": "Build the work from the design.", "inputs": inputs,
                "outputs": {"report": os.path.join(self.w, "build", "report-1.json"),
                            "departure": os.path.join(self.w, "build", "departure-1.json")}}
        data.update(extra)
        write(os.path.join(self.w, "contracts", "builder-1.json"), data)
        code, _, _ = run("check_builder_inputs.py", "--contracts", os.path.join(self.w, "contracts"),
                         "--harness", self.harness, "--out", os.path.join(self.w, "bi.json"))
        return code, load(os.path.join(self.w, "bi.json"))["problems"]

    def test_clean_contract_with_patterns_passes(self):
        self.assertEqual(self.contract(avoid_paths=["tests/**", "**/test_*.py"]), (0, []))

    def test_contract_naming_test_parts_fails(self):
        code, problems = self.contract(inputs={"extra": os.path.join(self.w, "parts", "tests")})
        self.assertEqual(code, 1)
        self.assertTrue(any("the test writer's part" in p for p in problems))

    def test_contract_naming_evals_and_hidden_file_fails(self):
        code, problems = self.contract(inputs={"x": ".garura/project/plans/788/evals/self-booking/failure-and-recovery.md"})
        self.assertEqual(code, 1)
        self.assertTrue(any("evals folder" in p for p in problems))
        self.assertTrue(any("failure-and-recovery" in p for p in problems))

    def test_avoid_paths_with_an_exact_test_file_fails(self):
        code, problems = self.contract(avoid_paths=["tests/**", "tests/test_slots.py"])
        self.assertEqual(code, 1)
        self.assertTrue(any("avoid_paths lists the test file" in p for p in problems))

    def test_design_holding_a_test_id_fails(self):
        write(os.path.join(self.w, "design.md"), DESIGN_OK + "\nSee slots::three\n")
        code, problems = self.contract()
        self.assertEqual(code, 1)
        self.assertTrue(any("test id slots::three" in p for p in problems))


class CheckSessionReads(Base):
    def setUp(self):
        super().setUp()
        self.harness = os.path.join(self.w, "harness.json")
        write(self.harness, {"test_files": ["tests/test_slots.py"], "tests": []})
        self.ledger_dir = os.path.join(self.tmp, "projects")
        self.ledger = os.path.join(self.ledger_dir, "sess-1.jsonl")
        self.stamp = os.path.join(self.tmp, "stamp.json")

    @staticmethod
    def line(tool, inp, ts="2026-12-11T10:00:00Z"):
        return json.dumps({"type": "assistant", "timestamp": ts, "message": {"content": [
            {"type": "tool_use", "name": tool, "input": inp}]}}) + "\n"

    def check(self):
        out = os.path.join(self.w, "session-reads.json")
        code, _, _ = run("check_session_reads.py", "--stamp", self.stamp, "--harness", self.harness,
                         "--plans-dir", ".garura/project/plans/", "--out", out)
        return code, load(out)

    def test_read_of_evals_is_flagged_and_does_not_stop(self):
        old = self.line("Read", {"file_path": ".garura/project/plans/788/evals/old.md"})
        write(self.ledger, old)
        write(self.stamp, {"ledger_resolved": True, "session_id": "sess-1", "ledger_file": self.ledger,
                           "start_offset": len(old.encode()), "started_at": "2026-12-11T09:00:00Z"})
        with open(self.ledger, "a") as fh:
            fh.write(self.line("Read", {"file_path": ".garura/project/plans/788/evals/eval.788.md"}))
            fh.write(self.line("Bash", {"command": "cat src/app.py"}))
        code, rep = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(len(rep["flags"]), 1)  # the read before the run began is not counted
        self.assertIn("plans/788/evals", rep["flags"][0]["path"])
        self.assertIn("cannot tell", rep["note"])

    def test_builder_subagent_reads_only(self):
        write(self.ledger, self.line("Read", {"file_path": "src/app.py"}))
        sub = os.path.join(self.ledger_dir, "sess-1", "subagents")
        write(os.path.join(sub, "agent-b.meta.json"), {"agentType": "code-builder"})
        write(os.path.join(sub, "agent-b.jsonl"), self.line("Bash", {"command": "cat tests/test_slots.py"}))
        write(os.path.join(sub, "agent-t.meta.json"), {"agentType": "test-engineer"})
        write(os.path.join(sub, "agent-t.jsonl"), self.line("Read", {"file_path": "tests/test_slots.py"}))
        write(self.stamp, {"ledger_file": self.ledger, "start_offset": 0,
                           "started_at": "2026-12-11T09:00:00Z"})
        code, rep = self.check()
        self.assertEqual(code, 0)
        self.assertEqual([(f["path"], f["agent"]) for f in rep["flags"]], [("tests/test_slots.py", "agent-b")])

    def test_clean_session_has_no_flag(self):
        write(self.ledger, self.line("Read", {"file_path": "src/app.py"}))
        write(self.stamp, {"ledger_file": self.ledger, "start_offset": 0})
        code, rep = self.check()
        self.assertEqual((code, rep["flags"]), (0, []))

    def test_no_ledger(self):
        write(self.stamp, {"ledger_resolved": False, "ledger_file": None})
        code, rep = self.check()
        self.assertEqual((code, rep["ledger"], rep["flags"]), (0, None, []))


GUIDE = """\
# Self-booking

Surface: web
How to reach it: open /book on the clinic site.

## 102 — Show the free slots of a day
1. Open /book.
2. Pick a day in the day picker.

## 104 — Book the slot the patient picks
- Press Book next to a slot.
"""


class CheckGuide(Base):
    def setUp(self):
        super().setUp()
        self.gather(100)
        self.plans = os.path.join(self.tmp, "plans")
        self.guide = os.path.join(self.plans, "788", "guides", "self-booking.md")

    def check(self, text, guide=None):
        guide = guide or self.guide
        write(guide, text)
        out = os.path.join(self.w, "guide-check.json")
        code, _, _ = run("check_guide.py", "--guide", guide, "--tree", os.path.join(self.w, "tree.json"),
                         "--slice", os.path.join(self.w, "slice.json"), "--plans-dir", self.plans + "/",
                         "--out", out)
        return code, load(out)["problems"]

    def test_good_guide_passes(self):
        self.assertEqual(self.check(GUIDE), (0, []))

    def test_should_in_a_sentence_is_fine(self):
        self.assertEqual(self.check(GUIDE + "\nThe slot should turn grey when you book it.\n")[0], 0)

    def test_missing_steps_results_and_gherkin_fail(self):
        bad = GUIDE.split("## 104")[0] + "Expected result: the slot is booked.\n3 passed, 0 failed\nThen the slot is booked\n"
        code, problems = self.check(bad)
        self.assertEqual(code, 1)
        self.assertTrue(any("#104" in p for p in problems))
        self.assertTrue(any("expected result" in p for p in problems))
        self.assertTrue(any("pass/fail count" in p for p in problems))
        self.assertTrue(any("Gherkin line" in p for p in problems))

    def test_guide_in_the_wrong_place_fails(self):
        code, problems = self.check(GUIDE, os.path.join(self.plans, "788", "evals", "self-booking.md"))
        self.assertEqual(code, 1)
        self.assertTrue(any("evals folder" in p for p in problems))
        self.assertTrue(any("not at the slice's place" in p for p in problems))

    def test_guide_kept_twice_fails(self):
        write(os.path.join(self.plans, "900", "guides", "copy.md"), "# Self-booking\n")
        code, problems = self.check(GUIDE)
        self.assertEqual(code, 1)
        self.assertTrue(any("kept twice" in p for p in problems))


class CheckGuard(Base):
    def setUp(self):
        super().setUp()
        self.gather(102)
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        write(os.path.join(self.repo, "a.txt"), "a\n")
        write(os.path.join(self.repo, ".garura", "project", "plans", "788.yaml"), "id: 788\n")
        write(os.path.join(self.repo, ".garura", "product", "product-os", "page.md"), "# Page\n")
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "start")
        self.head = git(self.repo, "rev-parse", "HEAD")

    def check(self, issues=ISSUES):
        out = os.path.join(self.w, "guard-report.json")
        code, _, _ = run("check_guard.py", "--snapshot", os.path.join(self.w, "tracker-snapshot.json"),
                         "--config", self.config, "--start-head", self.head, "--out", out,
                         "--repo", self.repo, "--issues-json", issues)
        return code, load(out)

    def test_untouched_run_and_a_guide_change_pass(self):
        write(os.path.join(self.repo, "src", "app.py"), "x = 1\n")
        write(os.path.join(self.repo, ".garura", "project", "plans", "788", "guides", "self-booking.md"), "# G\n")
        code, rep = self.check()
        self.assertEqual((code, rep["problems"]), (0, []))
        self.assertEqual([c["path"] for c in rep["changed"]],
                         [".garura/project/plans/788/guides/self-booking.md"])

    def test_plan_file_change_fails(self):
        write(os.path.join(self.repo, ".garura", "project", "plans", "788.yaml"), "id: 788\nstatus: Done\n")
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("changed .garura/project/plans/788.yaml" in p for p in rep["problems"]))

    def test_model_page_change_fails(self):
        os.remove(os.path.join(self.repo, ".garura", "product", "product-os", "page.md"))
        write(os.path.join(self.repo, ".garura", "product", "product-os", "new.md"), "# New\n")
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("removed .garura/product/product-os/page.md" in p for p in rep["problems"]))
        self.assertTrue(any("added .garura/product/product-os/new.md" in p for p in rep["problems"]))

    def test_commit_fails(self):
        write(os.path.join(self.repo, "b.txt"), "b\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "a commit")
        code, rep = self.check()
        self.assertEqual(code, 1)
        self.assertTrue(any("made a commit" in p for p in rep["problems"]))

    def test_changed_issue_fails(self):
        data = load(ISSUES)
        for it in data["issues"]:
            if it["number"] == 103:
                it["state"] = "closed"
                it["body"] = "changed"
        alt = os.path.join(self.tmp, "issues2.json")
        write(alt, data)
        code, rep = self.check(alt)
        self.assertEqual(code, 1)
        self.assertTrue(any("state of #103" in p for p in rep["problems"]))
        self.assertTrue(any("text of #103" in p for p in rep["problems"]))


class CopiedScripts(unittest.TestCase):
    def test_shared_scripts_are_unchanged_copies(self):
        main = os.path.join(HERE, "..", "..", "build-play", "references")
        for name in ("preflight.py", "session_stamp.py", "check_stop_condition.py",
                     "platform_adapter.py"):
            with open(os.path.join(HERE, name), "rb") as a, open(os.path.join(main, name), "rb") as b:
                self.assertEqual(a.read(), b.read(), name)


if __name__ == "__main__":
    unittest.main()
