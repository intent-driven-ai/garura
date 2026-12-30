#!/usr/bin/env python3
"""The agents' briefs: what is refused, what is written, and that a changed brief is found.

    python3 test_agent_brief.py
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import depth as depths  # noqa: E402
from test_manifest_support import Project, call, write  # noqa: E402

AGENTS = os.path.join(HERE, "..", "..", "agents")
ANY = "command: build-work\njobs: {any: [%s]}\n" % ", ".join(agent_brief.read_limits()["agents"])


class Briefs(unittest.TestCase):
    def setUp(self):
        self.p = Project("build-work")
        self.addCleanup(self.p.close)
        self.i, self.w = self.p.issue, self.p.work
        write(".garura/any.yaml", ANY)
        self.p.start()  # the pages the command must have are copied, as for every run

    def brief(self, agent, *more, run=None):
        """A brief for a job every agent may do; a test of the jobs names its own."""
        own = () if "--job" in more else ("--job", "any", "--manifest", ".garura/any.yaml")
        return call(agent_brief.main, ["--agent", agent, "--run", run or self.w] + list(own) + list(more))

    def label(self, out):
        with open(agent_brief.label_of(out["brief"]), encoding="utf-8") as fh:
            return json.load(fh)

    def refused(self, agent, path, *more):
        before = glob.glob(self.i + "/context/briefs/*/*")  # the gatherer's, which start writes
        code, out = self.brief(agent, "--input", "it=" + path, *more)
        self.assertEqual((code, out["ok"]), (1, False), (agent, path))
        self.assertEqual(glob.glob(self.i + "/context/briefs/*/*"), before)
        return out["refused"][0]["why"]

    def test_every_agent_file_has_its_limits_and_every_limit_its_agent(self):
        names = {f[:-3] for f in os.listdir(AGENTS) if f.endswith(".md")}
        self.assertEqual(names, set(agent_brief.read_limits()["agents"]))

    def test_a_brief_holds_the_inputs_the_words_and_the_one_sentence_to_say(self):
        write("ask.md", "Compare the two.\n")
        code, out = self.brief("fresh-eyes-reviewer", "--input", "the work=.garura/product/arch", "--input", "the contract=.garura/product/product", "--text", "ask.md")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["prompt"], "Read %s and do what it says." % out["brief"])
        self.assertTrue(out["brief"].endswith("/issues/9/context/briefs/build-work/fresh-eyes-reviewer-1.md"))
        with open(out["brief"], encoding="utf-8") as fh:
            text = fh.read()
        for part in ("- the work: `.garura/product/arch`", "- the contract: `.garura/product/product`", "Compare the two.", "the hidden eval of the work"):
            self.assertIn(part, text)
        self.assertTrue(self.brief("fresh-eyes-reviewer")[1]["brief"].endswith("-2.md"))

    def test_the_fresh_eyes_reviewer_gets_the_sources_of_the_screens_and_never_the_html(self):
        for path in (".garura/product/ux/index.html", ".garura/product/ux/screens/book.html", ".garura/product/ux/screens/book.md", ".garura/product/ux/DESIGN-SYSTEM.md"):
            write(path, "x\n")
        for given in (".garura/product", ".garura/product/ux"):
            paths = [i["path"] for i in self.label(self.brief("fresh-eyes-reviewer", "--input", "the work=" + given)[1])["inputs"]]
            self.assertEqual(paths, ([".garura/product/arch", ".garura/product/product"] if given == ".garura/product" else []) + [".garura/product/ux/DESIGN-SYSTEM.md", ".garura/product/ux/screens/book.md"])
        self.assertEqual([i["path"] for i in self.label(self.brief("accessibility-auditor", "--input", "it=.garura/product/ux")[1])["inputs"]], [".garura/product/ux"])
        self.assertEqual(depths.narrow({"risky": {"fn-x": "why"}}, ".garura/product/ux"), [".garura/product/ux/DESIGN-SYSTEM.md"])
        write(".garura/product/ux/screens/book.md", "Features: fn-x\n")
        self.assertIn(".garura/product/ux/screens/book.md", depths.narrow({"risky": {"fn-x": "why"}}, ".garura/product/ux"))

    def test_the_hidden_eval_is_refused_for_every_agent(self):
        write(self.i + "/evidence/eval/fn-book.feature", "Scenario: x\n")
        write(self.i + "/specs/plan.md", "# Plan\n")
        for agent in agent_brief.read_limits()["agents"]:
            if agent == "eval-engineer":  # the eval is its own work (shape-work); it is refused the plan instead
                self.assertIn("test files", self.refused(agent, self.i + "/specs/plan.md"))
                continue
            self.assertIn("the hidden eval", self.refused(agent, self.i + "/evidence/eval/fn-book.feature"))
            self.assertIn("the hidden eval", self.refused(agent, self.i + "/evidence/eval"))

    def test_the_builder_gets_no_test_and_no_folder_that_holds_one(self):
        write("web/book.spec.js", "x\n")
        write("pkg/book_test.go", "x\n")
        for path in ("tests/test_book.py", "tests", "web/book.spec.js", "web", "pkg/book_test.go"):
            self.assertIn("test files", self.refused("code-builder", path))
        self.assertEqual(self.brief("code-builder", "--input", "the design=.garura/product/arch/DESIGN.md")[0], 0)

    def test_light_work_starts_no_agent(self):
        def decide(level):
            write(self.w + "/depth.json", {"command": "build-work", "depth": "light", "highest": level, "parts": {"2": level}})
        decide("light")
        # at same no test writer and no separate builder start: one builder writes both, in its job tests-and-code (ADR 079)
        for agent, job in (("test-engineer", "tests"), ("code-builder", "code"), ("code-builder", "tidy")):
            code, out = self.brief(agent, "--job", job, "--task", "2")
            self.assertEqual(code, 1, job)
            self.assertIn("task 2 is built by one builder, its tests and its code, in the job tests-and-code (checks.test-writer is same for it)", out["plain"])
        code, out = self.brief("code-builder", "--job", "tests-and-code", "--task", "2", "--input", "x=tests")
        self.assertEqual(code, 0, out)  # the job tests-and-code has limits of its own: it writes the tests
        decide("standard")
        self.assertEqual(self.brief("code-builder", "--job", "tests-and-code", "--task", "2")[0], 1)
        self.assertIn("test files", self.brief("code-builder", "--job", "code", "--task", "2", "--input", "x=tests")[1]["refused"][0]["why"])
        self.assertEqual(self.brief("code-builder", "--job", "code", "--task", "2")[0], 0)

    def test_the_label_says_what_the_brief_is_for(self):
        write("ask.md", "Build it.\n")
        call_it = ("--job", "code", "--task", "2", "--input", "the design=.garura/product/arch/DESIGN.md", "--text", "ask.md")
        code, out = self.brief("code-builder", *call_it)
        self.assertEqual(code, 0, out)
        label = self.label(out)
        self.assertEqual([label[k] for k in ("agent", "job", "task", "round", "depth")], ["code-builder", "code", "2", 1, "standard"])
        self.assertEqual(label["inputs"], [{"is": "the design", "path": ".garura/product/arch/DESIGN.md"}])
        self.assertRegex(label["hash"], "^[0-9a-f]{64}$")
        self.assertEqual(self.label(self.brief("code-builder", *call_it)[1])["round"], 2)
        self.assertEqual(self.label(self.brief("code-builder", "--job", "tidy", "--task", "2")[1])["round"], 1)

    def test_only_a_job_of_the_commands_list_is_taken(self):
        for agent, more, says in (("code-builder", ("--job", "the tests and the code of task 2"), "--job is one of: tests, code, tidy, tests-and-code"),
                                  ("code-builder", ("--job", "tests", "--task", "2"), "is done by test-engineer"),
                                  ("code-builder", ("--job", "code"), "name it with --task")):
            code, out = self.brief(agent, *more)
            self.assertEqual(code, 2)
            self.assertIn(says, out["cannot_run"])
        self.assertEqual(call(agent_brief.main, ["--agent", "code-builder", "--run", self.w])[0], 2)
        self.assertEqual(self.brief("code-builder", run="somewhere")[0], 2)

    def test_the_test_writer_gets_neither_the_analysis_nor_the_fix(self):
        fix = self.i + "/context/fix-work/"
        for name in ("analysis.json", "parts/builder.md", "parts/tests.md"):
            write(fix + name, "x\n")
        for name in ("analysis.json", "parts/builder.md"):
            self.assertIn("working files", self.refused("test-engineer", fix + name))
        self.assertEqual(self.brief("test-engineer", "--input", "the defect=" + fix + "parts/tests.md")[0], 0)
        self.assertEqual(self.brief("code-builder", "--input", "the cause=" + fix + "parts/builder.md")[0], 0)

    def test_the_code_written_since_the_base_is_kept_from_the_test_writer(self):
        head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        write("src/book.py", "x = 2\n")
        write("src/new.py", "y = 1\n")
        write("tests/test_book.py", "changed\n")
        for path in ("src/book.py", "src/new.py"):
            self.assertIn("since the tests were asked for", self.refused("test-engineer", path, "--base", head))
        code, out = self.brief("test-engineer", "--input", "the tests=tests/test_book.py", "--base", head)
        self.assertEqual(code, 0, out)
        brief = agent_brief.read_brief(out["brief"])
        self.assertEqual(sorted(brief["limits"].denied), ["src/book.py", "src/new.py"])

    def test_no_reviewer_gets_the_findings_of_another_or_the_run_records(self):
        review = self.i + "/context/review-work/"
        write(review + "security.json", "{}")
        write(review + "inputs/change.diff", "diff\n")
        write(self.i + "/evidence/build-work-1.md", "x\n")
        for agent in ("code-reviewer", "coverage-reviewer", "security-auditor", "performance-auditor",
                      "accessibility-auditor", "fresh-eyes-reviewer"):
            self.assertIn("answers of other agents", self.refused(agent, review + "security.json"))
            self.assertIn("run records", self.refused(agent, self.i + "/evidence/build-work-1.md"))
        self.assertEqual(self.brief("code-reviewer", "--input", "the change=" + review + "inputs")[0], 0)

    def test_words_that_name_a_forbidden_path_are_refused(self):
        code, out = self.brief("code-builder", "--say", "Make tests/test_book.py pass.")
        self.assertEqual(code, 1)
        self.assertEqual(out["refused"][0]["what"], "tests/test_book.py")
        self.assertEqual(self.brief("code-builder", "--say", "Book a visit; read/write both work.")[0], 0)

    def test_the_task_reaches_the_builder_without_its_test_paths_and_the_test_writer_with_them(self):
        texts = {}
        for agent in ("code-builder", "test-engineer"):
            code, out = self.brief(agent, "--task", "2")
            self.assertEqual(code, 0, out)
            with open(out["brief"], encoding="utf-8") as fh:
                texts[agent] = fh.read()
            self.assertEqual(self.label(out)["task"], "2")
            self.assertIn("src/book.py", texts[agent])
        self.assertNotIn("test_book", texts["code-builder"])
        self.assertIn("[a test file]", texts["code-builder"])
        self.assertIn("tests/test_book.py", texts["test-engineer"])

    def test_S11_the_test_writer_brief_carries_the_test_level(self):
        """build-work S11: the brief of the job that writes a task's tests carries checks.test-level for the task."""
        for level, wanted, agent, job in (("standard", "unit", "test-engineer", "tests"), ("deep", "interface", "test-engineer", "tests"),
                                          ("light", "unit", "code-builder", "tests-and-code")):
            write(self.w + "/depth.json", {"command": "build-work", "depth": level, "highest": level, "parts": {"2": level}})
            code, out = self.brief(agent, "--job", job, "--task", "2")
            self.assertEqual(code, 0, out)
            self.assertEqual(self.label(out)["test_level"], wanted, level)
            with open(out["brief"], encoding="utf-8") as fh:
                self.assertIn("Test level: %s." % wanted, fh.read())
        write(self.w + "/depth.json", {"command": "build-work", "depth": "standard", "highest": "standard", "parts": {"2": "standard"}})
        self.assertNotIn("test_level", self.label(self.brief("code-builder", "--job", "code", "--task", "2")[1]))

    def test_the_plain_line_of_a_check_goes_in(self):
        write(self.w + "/red.json", {"ok": True, "plain": "Still failing: book a visit."})
        code, out = self.brief("code-builder", "--plain", self.w + "/red.json")
        self.assertEqual(code, 0, out)
        with open(out["brief"], encoding="utf-8") as fh:
            self.assertIn("Still failing: book a visit.", fh.read())

    def test_a_brief_or_a_label_changed_by_hand_is_found(self):
        out = self.brief("code-builder", "--input", "the design=.garura/product/arch/DESIGN.md")[1]
        path, side = out["brief"], agent_brief.label_of(out["brief"])
        check = lambda: call(agent_brief.main, ["--check", path])  # noqa: E731
        self.assertEqual(check()[0], 0)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        label = self.label(out)
        write(path, text + "The test checks x == 2.\n")
        self.assertIn("changed after", check()[1]["problems"][0])
        write(path, text)
        write(side, dict(label, task="3"))
        self.assertIn("changed after", check()[1]["problems"][0])
        # a new hash over a forged label does not help: the inputs are checked again
        forged = dict(label, inputs=[{"is": "the design", "path": "tests/test_book.py"}])
        write(side, dict(forged, hash=agent_brief.digest(forged, text)))
        code, out = check()
        self.assertEqual((code, len(out["problems"])), (1, 1))
        self.assertIn("tests/test_book.py", out["problems"][0])
        os.remove(side)
        self.assertEqual(check()[0], 1)

    def test_bad_calls_never_write(self):
        self.assertEqual(self.brief("nobody")[0], 2)
        self.assertEqual(self.brief("code-builder", "--input", "no path")[0], 2)
        self.assertIn("does not exist", self.refused("code-builder", ".garura/product/arch/none.md"))


class WhatIsTheirsAllTheSame(unittest.TestCase):
    """#1280: a brief that forbids the working files also names those the agent has to correct."""

    def test_defect_1280_the_product_managers_brief_names_the_analysis_it_corrects(self):
        root, run = tempfile.mkdtemp(), ".garura/project/issues/7/context/specify-product"
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        limits = agent_brief.Limits("product-manager", agent_brief.read_limits(), root)
        self.assertNotIn("analysis.json", " ".join(agent_brief.yours(limits, run, root)))
        os.makedirs(os.path.join(root, run))
        write(os.path.join(root, run, "analysis.json"), "{}")
        own = agent_brief.yours(limits, run, root)
        self.assertIn(run + "/analysis.json", own)
        label = {"agent": "product-manager", "job": "fix", "task": None, "round": 1, "inputs": [], "pages": []}
        after = agent_brief.compose(label, 1, limits, ["Fix it."], own).split("## Never open")[1]
        self.assertIn("These are yours all the same", after)
        self.assertIn("/analysis.json`", after)


class Patterns(unittest.TestCase):
    def test_the_test_paths_follow_the_floor_guard(self):
        import floor_guard
        data = agent_brief.read_limits()
        for path in ("tests/a.py", "src/test_a.py", "a/b_test.go", "web/a.test.ts", "a.spec.js", "src/test/java/ATest.java",
                     "src/latest.py", "src/contest/a.py", "docs/testing.md", "src/a.py"):
            self.assertEqual(agent_brief.is_test(path, data), floor_guard.is_test(path), path)


class OfOneRepository(unittest.TestCase):
    def test_the_walls_between_the_roles_hold_in_the_folder_of_each_repository(self):
        issue = ".garura/project/issues/12/context/"
        limits = {a: agent_brief.Limits(a, agent_brief.read_limits()) for a in ("code-builder", "test-engineer")}
        for name in ("fix-work", "fix-work@web-app"):
            self.assertIsNone(limits["code-builder"].why(issue + name + "/parts/builder.md"))
            self.assertIsNotNone(limits["code-builder"].why(issue + name + "/parts/tests.md"))
            self.assertIsNotNone(limits["test-engineer"].why(issue + name + "/parts/builder.md"))


if __name__ == "__main__":
    unittest.main()
