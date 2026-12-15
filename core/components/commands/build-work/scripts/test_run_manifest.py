#!/usr/bin/env python3
"""S13: a run of /build-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
from test_manifest_support import ManifestCase, Project, write  # noqa: E402


class BuildWorkRun(ManifestCase, unittest.TestCase):
    command = "build-work"
    pages_scenario = "S16"  # S16: the practice pages gathered for the run
    page_scenario = "S15"
    depth_scenario = "S14"
    settings = {"build-work": "on"}
    status = {"mode": "auto"}
    not_here = ("tasks", "doubt", "second-doubt", "risky-yes")  # no task of this plan is risky; RiskyTaskRun has one
    files = {"green.json": {"ok": True, "tests_unchanged": True}}

    def test_a_run_that_finished_no_task_closes_as_incomplete(self):
        p = self.project()
        p.put(p.issue + "/evidence/build-work-1.md")
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("tasks", [m["step"] for m in out["missing"]])

    def test_two_tasks_in_one_commit_are_named(self):
        p = self.project()
        p.do_all(leave_out="commit")
        with open(p.issue + "/specs/todo.md", encoding="utf-8") as fh:
            todo = fh.read().replace("- [ ]", "- [x]")
        p.put(p.issue + "/specs/todo.md", todo)
        p.commit("feat: both", p.now())
        _, out = p.check()
        self.assertIn("one commit ticks it together", " ".join(m["what"] for m in out["missing"]))

    def test_a_light_run_starts_no_agent_and_its_record_says_one_session_wrote_both(self):
        """S14"""
        p = self.project("light")
        p.do_all()
        self.assertEqual({a["agentType"] for a in p.started()}, {"context-gatherer"})  # only the one that gathers the pages
        record = p.issue + "/evidence/build-work-a.md"
        code, out = p.check("--record", record)
        self.assertEqual(code, 0, out)
        with open(record, encoding="utf-8") as fh:
            self.assertIn("the tests and the code are written in one session, the command's own", fh.read())

    def test_at_light_the_code_never_comes_before_the_red_and_the_tests_never_change_after_it(self):
        """S3, S14"""
        p = self.project("light")
        p.do_all()
        green, red = p.work + "/task-2/green.json", p.work + "/task-2/red.json"
        p.put(green, {"ok": True}, os.path.getmtime(green))
        self.assertIn("does not say tests_unchanged", p.check()[1]["missing"][0]["what"])
        p.put(green, {"ok": True, "tests_unchanged": True}, os.path.getmtime(red) - 30)
        self.assertIn("light-green", [o["step"] for o in p.check()[1]["out_of_order"]])

    def test_a_light_task_begun_and_not_finished_is_named(self):
        p = self.project("light")
        p.do_all(leave_out="commit")
        _, out = p.check()
        self.assertTrue([m for m in out["missing"] if m["step"] == "commit" and "task 2" in m["says"]])

    def test_light_tasks_are_checked_in_the_order_they_were_built(self):
        """S2: dependency order is not always the order of the list."""
        p = self.project("light")
        steps = p.run.manifest()["steps"]
        write(p.run.status_file, p.status)
        for item in steps:
            for task in ("2", "1") if "for_each" in item else (None,):
                for step in item.get("steps", [item]):
                    p.do_step(step, task)
        code, out = p.check()
        self.assertEqual(code, 0, out)

    def test_the_command_reads_the_shared_pages_once_for_a_light_run(self):
        """S14"""
        skill = self.skill()
        for words in ("Start no agent and write no brief", "read once for the whole run", "Open none of these again", "--since-red <T>/red.json"):
            self.assertIn(words, skill)


class RiskyTaskRun(unittest.TestCase):
    """S17: a task that deletes something has its doubt and the person's yes before its first test."""

    def project(self, level="standard"):
        p = Project("build-work", {"build-work": "on"}, {"mode": "auto"}, BuildWorkRun.files, level=level)
        self.addCleanup(p.close)
        with open(p.issue + "/specs/plan.md", encoding="utf-8") as fh:
            plan = fh.read()
        write(p.issue + "/specs/plan.md", plan.replace("Task 2: Book a visit", "Task 2: Delete a visit"))
        p.start()
        return p

    def doubted(self, p):
        return [a["agentType"] for a in p.started()].count("fresh-eyes-reviewer")

    def test_S17_the_risky_task_alone_is_doubted_and_the_run_closes_as_done(self):
        p = self.project()
        p.do_all()
        code, out = p.check()
        self.assertEqual((code, self.doubted(p)), (0, 1), out)
        with open(p.issue + "/evidence/approvals.md", encoding="utf-8") as fh:
            self.assertIn('/build-work, test, for task 2: "yes, approved"', fh.read())

    def test_S17_without_the_doubt_no_yes_is_recorded_and_without_the_yes_the_run_is_incomplete(self):
        p = self.project()
        self.assertIn("doubt.md", run_check.record_beside(p.run, "yes, approved", "2")["plain"])
        p.do_all(leave_out="risky-yes")
        _, out = p.check()
        self.assertEqual([(m["step"], "task 2" in m["says"]) for m in out["missing"]], [("risky-yes", True)])
        self.assertFalse(run_check.record_beside(p.run, "sounds good", "2")["ok"])

    def test_S17_at_deep_two_new_reviewers_doubt_it_one_after_the_other_and_one_yes_follows(self):
        p = self.project("deep")
        p.do_all()
        code, out = p.check()
        self.assertEqual((code, self.doubted(p)), (0, 2), out)
        with open(p.issue + "/evidence/approvals.md", encoding="utf-8") as fh:
            self.assertEqual(fh.read().count("for task 2"), 1)
        os.remove(p.work + "/task-2/doubt-2.md")
        self.assertIn("second-doubt", [m["step"] for m in p.check()[1]["missing"]])

    def test_S17_the_yes_comes_before_the_code_and_holds_for_the_page_that_was_shown(self):
        p = self.project()
        p.do_all()
        answer, red = p.work + "/task-2/answer.json", p.work + "/task-2/red.json"
        late = os.path.getmtime(red) + 300
        os.utime(answer, (late, late))
        self.assertIn("red", [o["step"] for o in p.check()[1]["out_of_order"]])
        with open(p.work + "/task-2/stop.md", "a", encoding="utf-8") as fh:
            fh.write("More.\n")
        self.assertIn("risky-yes", [m["step"] for m in p.check()[1]["missing"]])

    def test_S17_words_that_do_not_mean_it_need_no_doubt(self):
        p = self.project()
        p.put(p.work + "/task-2/risk.json", {"touches": False, "words": ["delete"], "why": "it removes a button"}, p.began + 6000)
        p.do_all()
        self.assertEqual((p.check()[0], self.doubted(p)), (0, 0))

    def test_S17_at_light_nothing_is_doubted_and_the_run_says_so(self):
        p = self.project("light")
        p.do_all()
        code, out = p.check()
        self.assertEqual((code, self.doubted(p)), (0, 0), out)
        self.assertIn("nobody doubts the approach to risky work before its code", out["depth"])

    def test_S17_a_new_run_starts_without_the_yes_of_an_earlier_one(self):
        p = self.project()
        p.do_all()
        self.assertTrue(os.path.exists(p.work + "/task-2/answer.json"))
        run_check.start(p.run, p.projects, new=True)
        self.assertFalse(os.path.exists(p.work + "/task-2/answer.json"))


if __name__ == "__main__":
    unittest.main()
