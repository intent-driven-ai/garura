#!/usr/bin/env python3
"""The agents' briefs: what is refused, what is written, and that a changed brief is found.

    python3 test_agent_brief.py
"""
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
from test_manifest_support import Project, call, write  # noqa: E402

AGENTS = os.path.join(HERE, "..", "..", "agents")


class Briefs(unittest.TestCase):
    def setUp(self):
        self.p = Project("build-work")
        self.addCleanup(self.p.close)
        self.i, self.w = self.p.issue, self.p.work

    def brief(self, agent, *more, run=None):
        return call(agent_brief.main, ["--agent", agent, "--run", run or self.w] + list(more))

    def refused(self, agent, path, *more):
        code, out = self.brief(agent, "--input", "it=" + path, *more)
        self.assertEqual((code, out["ok"]), (1, False), (agent, path))
        self.assertFalse(os.path.exists(os.path.join(self.w, "briefs")))
        return out["refused"][0]["why"]

    def test_every_agent_file_has_its_limits_and_every_limit_its_agent(self):
        names = {f[:-3] for f in os.listdir(AGENTS) if f.endswith(".md")}
        self.assertEqual(names, set(agent_brief.read_limits()["agents"]))

    def test_a_brief_holds_the_inputs_the_words_and_the_one_sentence_to_say(self):
        write("ask.md", "Compare the two.\n")
        code, out = self.brief("fresh-eyes-reviewer", "--input", "the work=design", "--input", "the contract=product", "--text", "ask.md")
        self.assertEqual(code, 0, out)
        self.assertEqual(out["prompt"], "Read %s and do what it says." % out["brief"])
        self.assertTrue(out["brief"].endswith("/briefs/fresh-eyes-reviewer-1.md"))
        with open(out["brief"], encoding="utf-8") as fh:
            text = fh.read()
        for part in ("- the work: `design`", "- the contract: `product`", "Compare the two.", "the hidden eval of the work"):
            self.assertIn(part, text)
        self.assertRegex(text, r"\nHash: sha256:[0-9a-f]{64}\n")
        self.assertTrue(self.brief("fresh-eyes-reviewer")[1]["brief"].endswith("-2.md"))

    def test_the_hidden_eval_is_refused_for_every_agent(self):
        write(self.i + "/eval/fn-book.feature", "Scenario: x\n")
        for agent in agent_brief.read_limits()["agents"]:
            self.assertIn("the hidden eval", self.refused(agent, self.i + "/eval/fn-book.feature"))
            self.assertIn("the hidden eval", self.refused(agent, self.i + "/eval"))

    def test_the_builder_gets_no_test_and_no_folder_that_holds_one(self):
        write("web/book.spec.js", "x\n")
        write("pkg/book_test.go", "x\n")
        for path in ("tests/test_book.py", "tests", "web/book.spec.js", "web", "pkg/book_test.go"):
            self.assertIn("test files", self.refused("code-builder", path))
        self.assertEqual(self.brief("code-builder", "--input", "the design=design/DESIGN.md")[0], 0)

    def test_light_work_lets_the_builder_see_the_tests_and_nothing_else_does(self):
        def decide(level):
            write(self.w + "/depth.json", {"command": "build-work", "depth": "light", "highest": level, "parts": {"2": level}})
        decide("light")
        code, out = self.brief("code-builder", "--task", "2", "--input", "the tests=tests")
        self.assertEqual(code, 0, out)
        brief = agent_brief.read_brief(out["brief"])
        self.assertTrue(brief["light"])
        self.assertEqual(brief["problems"], [])
        self.assertIn("tests/test_book.py", brief["text"])  # the task keeps its test paths
        self.assertIsNone(brief["limits"].why(self.w + "/task-2/red.json"))
        write(self.i + "/eval/fn-book.feature", "x\n")
        self.assertIn("hidden eval", self.brief("code-builder", "--task", "2", "--input", "x=" + self.i + "/eval")[1]["refused"][0]["why"])
        decide("standard")
        self.assertIn("test files", self.brief("code-builder", "--task", "2", "--input", "x=tests")[1]["refused"][0]["why"])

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
        write(self.i + "/runs/build-work-1.md", "x\n")
        for agent in ("code-reviewer", "coverage-reviewer", "security-auditor", "performance-auditor",
                      "accessibility-auditor", "fresh-eyes-reviewer"):
            self.assertIn("answers of other agents", self.refused(agent, review + "security.json"))
            self.assertIn("run records", self.refused(agent, self.i + "/runs/build-work-1.md"))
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
            self.assertIn("\nFor: task 2\n", texts[agent])
            self.assertIn("src/book.py", texts[agent])
        self.assertNotIn("test_book", texts["code-builder"])
        self.assertIn("[a test file]", texts["code-builder"])
        self.assertIn("tests/test_book.py", texts["test-engineer"])

    def test_the_plain_line_of_a_check_goes_in(self):
        write(self.w + "/red.json", {"ok": True, "plain": "Still failing: book a visit."})
        code, out = self.brief("code-builder", "--plain", self.w + "/red.json")
        self.assertEqual(code, 0, out)
        with open(out["brief"], encoding="utf-8") as fh:
            self.assertIn("Still failing: book a visit.", fh.read())

    def test_a_brief_changed_by_hand_is_found(self):
        path = self.brief("code-builder", "--input", "the design=design/DESIGN.md")[1]["brief"]
        self.assertEqual(call(agent_brief.main, ["--check", path])[0], 0)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        write(path, text.replace("- the design: `design/DESIGN.md`", "- the design: `tests/test_book.py`"))
        code, out = call(agent_brief.main, ["--check", path])
        self.assertEqual(code, 1)
        self.assertIn("changed after", out["problems"][0])
        self.assertIn("tests/test_book.py", out["problems"][1])
        # a new hash over the forged words does not help: the inputs are checked again
        forged = re.sub(r"(?m)^Hash: .*\n", "", text.replace("design/DESIGN.md", "tests/test_book.py"))
        write(path, forged.replace("\nAgent:", "\nHash: sha256:%s\nAgent:" % agent_brief.digest(forged), 1))
        self.assertEqual(len(call(agent_brief.main, ["--check", path])[1]["problems"]), 1)

    def test_bad_calls_never_write(self):
        self.assertEqual(self.brief("nobody")[0], 2)
        self.assertEqual(self.brief("code-builder", "--input", "no path")[0], 2)
        self.assertIn("does not exist", self.refused("code-builder", "design/none.md"))


class Patterns(unittest.TestCase):
    def test_the_test_paths_follow_the_floor_guard(self):
        import floor_guard
        data = agent_brief.read_limits()
        for path in ("tests/a.py", "src/test_a.py", "a/b_test.go", "web/a.test.ts", "a.spec.js", "src/test/java/ATest.java",
                     "src/latest.py", "src/contest/a.py", "docs/testing.md", "src/a.py"):
            self.assertEqual(agent_brief.is_test(path, data), floor_guard.is_test(path), path)


if __name__ == "__main__":
    unittest.main()
