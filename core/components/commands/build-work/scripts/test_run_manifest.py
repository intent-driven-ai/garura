#!/usr/bin/env python3
"""S13: a run of /build-work that skipped a step, or leaked an input, never closes as done. The tests
are the shared ones of _shared/test_manifest_support.py, run on this command's reference/run.yaml.

    python3 test_run_manifest.py
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import run_check  # noqa: E402
import stop_page
from test_manifest_support import APPROVED, DELETES, ManifestCase, Project, another_computer, call, write
from test_task_step import finish_task, risky_task


class BuildWorkRun(ManifestCase, unittest.TestCase):
    command = "build-work"
    pages_scenario = "S16"  # S16: each role asks for what it must know; no page is gathered for the run
    page_scenario = "S15"
    depth_scenario = "S14"
    settings = {"build-work": "on"}
    status = {"mode": "auto"}
    not_here = ("tasks", "approach", "doubt", "second-doubt", "risky-yes")  # no task of this plan is risky; RiskyTaskRun has one
    files = {"green.json": {"ok": True, "tests_unchanged": True}, "bar.json": {"ok": True, "scope": "full"}}

    def test_S10_with_the_test_scope_on_full_the_run_needs_the_whole_suite_after_the_last_task(self):
        """S10: at full (or with --rc) the checkpoint ran the whole suite; at changed the tests of what the work touched do."""
        p = self.project(config="evidence: full\nchecks:\n  test-scope: full\n")
        p.do_all()
        bar = p.work + "/bar.json"
        p.put(bar, {"ok": True, "scope": "changed"}, os.path.getmtime(bar))
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("full-suite", [m["step"] for m in out["missing"]])
        p.put(bar, {"ok": True, "scope": "full"}, os.path.getmtime(bar))
        self.assertEqual(p.check()[0], 0)
        p = self.project()
        p.do_all()
        p.put(p.work + "/bar.json", {"ok": True, "scope": "changed"}, os.path.getmtime(p.work + "/bar.json"))
        self.assertEqual(p.check()[0], 0)
        p.put(p.work + "/test-scope.json", {"ok": False}, os.path.getmtime(p.work + "/bar.json"))
        self.assertIn("bar", [m["step"] for m in p.check()[1]["missing"]])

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

    def test_a_light_run_starts_one_builder_and_no_test_writer_and_its_record_says_so(self):
        """S14: under the locked shape the command writes nothing; at same one builder writes the tests and the code."""
        p = self.project("light")
        p.do_all()
        self.assertEqual({a["agentType"] for a in p.started()}, {"code-builder"})
        record = p.issue + "/evidence/build-work-a.md"
        code, out = p.check("--record", record)
        self.assertEqual(code, 0, out)
        with open(record, encoding="utf-8") as fh:
            self.assertIn("one builder writes the tests and the code", fh.read())
        label = [b for b in p.started()]  # the builder of the task worked in the job tests-and-code, whose limits let it see tests
        import agent_brief
        briefs = sorted(glob.glob(os.path.join(agent_brief.folder_of(p.work), "code-builder-*.json")))
        jobs = {run_check.read_json(b)["job"] for b in briefs}
        self.assertEqual(jobs, {"setup", "tests-and-code"}, label)
        limits = agent_brief.read_brief(briefs[-1].replace(".json", ".md"))["limits"]
        self.assertIsNone(limits.why("tests/test_book.py"))  # job tests-and-code writes the tests
        self.assertIsNotNone(agent_brief.Limits("code-builder", agent_brief.read_limits(), job="code").why("tests/test_book.py"))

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

    def test_the_command_names_no_skill_and_no_page_and_starts_no_gatherer(self):
        """S14, S16: the command holds the workflow; the builder of job tests-and-code writes the tests first."""
        skill = self.skill()
        for words in ("job `tests-and-code`", "--since-red <T>/red.json", "No test writer starts", "No gatherer starts"):
            self.assertIn(words, skill)
        for words in ("author-failing-tests", "author-code", "commit-files", "<pages>", "context-gatherer"):
            self.assertNotIn(words, skill)
        with open(os.path.join(HERE, "..", "reference", "run.yaml"), encoding="utf-8") as fh:
            self.assertNotIn("context", run_check.yaml.safe_load(fh))

    def test_an_agent_that_never_asked_what_its_role_must_know_leaves_the_run_incomplete(self):
        """S16"""
        p = self.project()
        p.do_all()
        path, at = p.brief("code-builder", "checkpoint")
        p.agent("code-builder", "Read %s and do what it says." % path, [("Read", {"file_path": path})], at)
        p.hand_in("code-builder")
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn("the code-builder never asked what it must know", " ".join(m["what"] for m in out["missing"]))

    def test_an_agent_that_hands_nothing_in_leaves_the_run_incomplete(self):
        """S16"""
        p = self.project()
        p.do_all()
        path, at = p.brief("code-builder", "checkpoint")
        p.agent("code-builder", "Read %s and do what it says." % path, [("Read", {"file_path": path}), ("Bash", {"command": "python3 x/context.py have --role code-builder"})], at)
        _, out = p.check()
        self.assertIn("what the code-builder hands in (checkpoint)", " ".join(m["what"] for m in out["missing"]))


class WokenOrNew(unittest.TestCase):
    """S18: a task is one job of its builder. After each step in the middle of it the builder writes its handoff and hands in
    mid-job, and is woken while its own wake setting allows; the end of the task is done, and a builder that handed in done is
    never woken. One that needs a person writes its handoff first, and the command asks; what comes back names the files it wrote."""

    def project(self):
        p = Project("build-work", {"build-work": "on"}, {"mode": "one"}, BuildWorkRun.files)
        self.addCleanup(p.close)
        p.start()
        return p

    def hand_in(self, p, form):
        import handoff
        argv = ["hand-in", "--command", "build-work", "--issue-dir", p.issue, "--role", "code-builder", "--manifest", p.run.manifest_file]
        with unittest.mock.patch("sys.stdin", __import__("io").StringIO(__import__("json").dumps(form))):
            return call(handoff.main, argv)

    def test_S18_a_builder_mid_task_hands_in_mid_job_with_its_handoff_and_is_woken_while_it_holds_less_than_its_limit(self):
        import handoff
        p = self.project()
        for job in ("approach", "code"):
            p.brief("code-builder", job, "--task", "2")
            code, out = self.hand_in(p, {"status": "done", "says": "Booking works."})
            self.assertEqual(code, 1, job)  # a step in the middle of the task never ends the job
            self.assertIn("mid-job", out["plain"])
            code, out = self.hand_in(p, {"status": "mid-job", "says": "Booking works."})
            self.assertEqual(code, 1, job)  # and leaves its handoff first
            self.assertIn("handoff.md", out["plain"])
        p.put("src/book.py", "x = 2\n", __import__("time").time() + 5)
        write(p.work + "/code-builder/handoff.md", "Done: booking. Next: the tidy, once the tests pass.\n")
        for size, woken in ((1000, True), (700000, False), (None, False)):
            with self.subTest(size=size), unittest.mock.patch.object(handoff, "held", return_value=size):
                out = p.hand_in("code-builder", {"status": "mid-job", "says": "Booking works.", "notes": ["seen: an unused import"]})
                self.assertEqual((out["next"], out["wake"]), ("go-on", woken), out)
                self.assertTrue(out["handoff"].endswith("code-builder/handoff.md"))
                self.assertIn("src/book.py", out["changed"])
                self.assertEqual(out["notes"], ["seen: an unused import"])

    def test_S18_the_end_of_the_task_is_done_and_a_builder_that_handed_in_done_is_never_woken(self):
        import handoff
        p = self.project()
        p.brief("code-builder", "tidy", "--task", "2")
        write(p.work + "/code-builder/handoff.md", "Done: booking.\n")
        code, out = self.hand_in(p, {"status": "mid-job", "says": "Tidied."})
        self.assertEqual(code, 1)  # the tidy ends the task's job: it is done, never mid-job
        self.assertIn("`done`", out["plain"])
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            out = p.hand_in("code-builder", {"status": "done", "says": "Tidied."})
            self.assertEqual((out["next"], out["wake"]), ("go-on", False), out)
            self.assertFalse(handoff.may_wake(p.run, handoff.read(p.run), "code-builder"))

    def test_S18_the_tasks_commit_ends_every_job_of_it_so_the_next_task_starts_new_agents(self):
        import handoff
        p = self.project()
        p.brief("code-builder", "code", "--task", "2")
        write(p.work + "/code-builder/handoff.md", "Done: booking.\n")
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            self.assertTrue(p.hand_in("code-builder", {"status": "mid-job", "says": "Booking works."})["wake"])
            self.assertTrue(handoff.may_wake(p.run, handoff.read(p.run), "code-builder"))
            self.assertEqual(handoff.end_all(p.run), ["code-builder"])
            self.assertFalse(handoff.may_wake(p.run, handoff.read(p.run), "code-builder"))
        with open(os.path.join(HERE, "task_step.py"), encoding="utf-8") as fh:
            self.assertIn("handoff.end_all(", fh.read())  # finish ends them, after the commit

    def test_S18_each_brief_says_whether_its_step_ends_the_job(self):
        p = self.project()
        for job, says in (("code", "hand in `mid-job`, never `done`"), ("approach", "hand in `mid-job`, never `done`"),
                          ("tidy", "This step ends your job: hand in `done`")):
            path, _ = p.brief("code-builder", job, "--task", "2")
            with open(path, encoding="utf-8") as fh:
                self.assertIn(says, " ".join(fh.read().split()), job)

    def test_S18_one_that_needs_a_person_writes_its_handoff_first_and_the_command_asks(self):
        p = self.project()
        p.brief("code-builder", "code", "--task", "2")
        question = {"decides": "product", "question": "May a patient book two visits on one day?", "propose": "Yes, two at most",
                    "matters": "a second booking is refused otherwise", "example": "a gym, a salon", "rests_on": "the feature page"}
        form = {"status": "needs-person", "says": "The pages disagree.", "ask": [question]}
        import handoff
        argv = ["hand-in", "--command", "build-work", "--issue-dir", p.issue, "--role", "code-builder", "--manifest", p.run.manifest_file]
        with unittest.mock.patch("sys.stdin", __import__("io").StringIO(__import__("json").dumps(form))):
            code, out = call(handoff.main, argv)
        self.assertEqual(code, 1)
        self.assertIn("handoff.md", out["plain"])
        write(p.work + "/code-builder/handoff.md", "Done: read the pages. Next: the booking limit, once it is settled.\n")
        out = p.hand_in("code-builder", form)
        self.assertEqual((out["next"], out["ask"][0]["question"]), ("ask", question["question"]), out)
        self.assertTrue(out["handoff"].endswith("code-builder/handoff.md"))

    def test_S18_the_command_wakes_or_starts_new_and_passes_no_chat(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            skill = " ".join(fh.read().split())
        for words in ("SendMessage", "`wake` was true", "handoff.md", "A new task always starts new agents", "never the chat"):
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
            self.assertIn('/build-work, the product owner, for task 2: "yes, approved"', fh.read())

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

    def test_S17_the_builder_writes_the_approach_before_anyone_doubts_it(self):
        p = self.project()
        p.do_all(leave_out="approach")
        os.remove(p.work + "/task-2/approach.md") if os.path.exists(p.work + "/task-2/approach.md") else None
        _, out = p.check()
        self.assertIn("approach", [m["step"] for m in out["missing"]])
        self.assertIn("code-builder", [a["agentType"] for a in p.started()])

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

    def test_S17_a_new_run_keeps_the_yes_of_an_earlier_one_and_no_other_answer(self):
        p = risky_task(self)
        self.assertTrue(p.approve("2")["ok"])
        write(p.work + "/files/answer.json", {"words": "commit it"})
        p.again("--new")
        self.assertTrue(os.path.exists(p.work + "/task-2/answer.json"), "the new run took the yes away")
        self.assertFalse(os.path.exists(p.work + "/files/answer.json"))

    def test_S17_a_run_started_again_says_when_they_approved_it_and_asks_nothing_again(self):
        """fn-doubt-risky-approach criterion-5"""
        for before, config, more in (("broke off", "evidence: summary\n", []), ("closed", "evidence: summary\n", []),
                                     ("broke off", "evidence: summary\n", ["--new"]), ("broke off", "evidence: off\n", [])):
            with self.subTest(before=before, evidence=config.split()[1], more=more):
                p = risky_task(self, config=config)
                self.assertTrue(p.approve("2")["ok"])
                if before == "closed":
                    p.run.data["closed"] = p.began + 79000
                    p.run.save()
                self.assertRegex(p.again(*more), APPROVED + r"[^.\"]*\d")
                out = finish_task(p)
                self.assertTrue(out["ok"], out)
                p.close()

    def test_S17_a_start_names_no_yes_that_counts_no_more(self):
        """fn-doubt-risky-approach never-3, never-4"""
        p = risky_task(self)
        self.assertTrue(p.approve("2")["ok"])
        self.assertIn(APPROVED, p.again())
        p.approach(DELETES, "2")
        self.assertNotIn(APPROVED, p.again())
        p.close()
        p = risky_task(self)
        with another_computer():
            self.assertTrue(p.approve("2")["ok"])
        self.assertNotIn(APPROVED, p.again())

    def later(self, evidence="full", session=None, typed=None):
        """A run that got as far as the yes to task 2, and a later one that built the task and went on to the end."""
        p = Project("build-work", {"build-work": "on"}, {"mode": "auto"}, BuildWorkRun.files, level="standard", config="evidence: %s\n" % evidence)
        self.addCleanup(p.close)
        p.make_risky().start()
        write(p.run.status_file, p.status)
        stop, steps = p.run.manifest()["steps"][0], p.run.manifest()["steps"]
        loop = next(i["steps"] for i in steps if "for_each" in i)
        asked = ("approach", "doubt", "second-doubt", "risky-yes")
        p.do_step(stop)
        for step in loop:
            if step["id"] in asked[:-1]:
                p.do_step(step, "2")
        p.doubt_answer("2", "yes, that way", typed=typed)
        p.later_run(session)
        p.do_step(stop)
        for step in loop:
            if step["id"] not in asked:
                p.do_step(step, "2")
        for step in steps:
            if "for_each" not in step and step is not stop and step["id"] != "stop":
                p.do_step(step)
        return p, lambda: p.check(*(["--summary", "Task 2 is built."] if evidence == "summary" else []))

    def test_S17_a_later_run_that_goes_on_with_the_yes_closes_as_done(self):
        """fn-doubt-risky-approach criterion-5"""
        for evidence, session in (("summary", None), ("full", "0001-session")):  # in the same session of Claude Code, and in another one
            with self.subTest(evidence=evidence, session=session):
                p, check = self.later(evidence, session)
                p.show_page("2")
                p.change(p.place_of("2") + "/stop-draft.md", "by themselves", "on their own")
                call(stop_page.main, ["--command", "build-work", "--issue-dir", p.issue, "--draft", p.place_of("2") + "/stop-draft.md", "--doubt", "--task", "2"])
                code, out = check()
                self.assertEqual((code, out["missing"], out["out_of_order"]), (0, [], []), out["plain"])
                p.close()
        p, check = self.later(typed="no, not yet")
        self.assertIn("risky-yes", [m["step"] for m in check()[1]["missing"]])  # they never typed the yes the run recorded

    def test_S17_a_yes_no_record_shows_is_none_in_a_later_run(self):
        """fn-doubt-risky-approach never-3: any doubt means that the person is asked."""
        def no_record(p):
            os.remove(p.session)

        def by_hand(p, **changes):
            path = p.place_of("2") + "/answer.json"
            write(path, dict(run_check.read_json(path), **changes))

        def typed_before(p):
            p.records.insert(0, dict(p.records[-1], message={"role": "user", "content": "go"}))
            write(p.session, "".join(json.dumps(r) + "\n" for r in p.records))
            by_hand(p, words="go")

        def answers_another(p):
            p.records.insert(-1, dict(p.records[-1], message={"role": "user", "content": "no, not yet"}))
            write(p.session, "".join(json.dumps(r) + "\n" for r in p.records))

        for what, spoil in (("the words answer something asked later", answers_another), ("the record of the session is gone", no_record), ("it names no session", lambda p: by_hand(p, sessions=[])),
                            ("nobody typed it", lambda p: by_hand(p, words="yes, do it all")),
                            ("they typed more than it", lambda p: by_hand(p, words="approved")),
                            ("they typed it before the page", typed_before),
                            ("the page was never shown", lambda p: by_hand(p, shown="# Approve: x\n", page=stop_page.digest("# Approve: x\n"))),
                            ("the page is not the one answered", lambda p: by_hand(p, page="0"))):
            with self.subTest(what=what):
                p = risky_task(self)
                self.assertTrue(p.approve("2")["ok"])
                spoil(p)
                self.assertNotIn(APPROVED, p.again("--new"))
                self.assertFalse(finish_task(p)["ok"])
                p.close()

    def test_S17_a_changed_approach_ends_nothing_also_when_the_record_of_its_yes_is_gone(self):
        """fn-doubt-risky-approach never-4, with the check off"""
        p = risky_task(self, "light")
        self.assertTrue(p.approve("2")["ok"])
        os.remove(p.session)
        p.approach(DELETES, "2")
        self.assertNotIn(APPROVED, p.again("--new"))
        self.assertFalse(finish_task(p)["ok"])

    def test_S17_a_changed_approach_ends_nothing_on_another_computer_and_quotes_nothing_of_the_file(self):
        """fn-doubt-risky-approach never-4, with the check off"""
        p = risky_task(self, "light")
        with another_computer():
            self.assertTrue(p.approve("2")["ok"])
        p.approach(DELETES, "2")
        out = finish_task(p)
        self.assertFalse(out["ok"])
        self.assertIn("cannot be confirmed here", out["plain"])
        self.assertNotIn("row stays", out["plain"])

    def test_S17_the_look_at_an_unchanged_approach_still_holds_when_its_yes_cannot_be_proven(self):
        p = risky_task(self)
        self.assertTrue(p.approve("2")["ok"])
        os.remove(p.session)
        p.again("--new")
        p.show_page("2")
        out = p.say_yes("2")
        self.assertTrue(out["ok"], out)
        self.assertTrue(finish_task(p)["ok"])

    def test_S17_a_yes_counts_in_its_own_run_where_nothing_names_the_computer(self):
        p = risky_task(self)
        with unittest.mock.patch("doubt.computer", return_value=None):
            self.assertTrue(p.approve("2")["ok"])
            out = finish_task(p)
        self.assertTrue(out["ok"], out)

    def test_S17_a_yes_laid_there_after_the_start_meets_no_step_of_the_run(self):
        p, check = self.later()
        path = p.place_of("2") + "/answer.json"
        write(path, dict(run_check.read_json(path), sessions=[]))
        self.assertIn("no record shows that the person gave the earlier yes", check()[1]["plain"])


class TheTypedIssue(unittest.TestCase):
    """S19: a typed #n that differs from the issue in the branch's name stops the run before anything is read or written."""

    def repo(self, branch):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        subprocess.run(["git", "init", "-q", "-b", branch, root], check=True)
        return root

    def test_S19_a_typed_issue_that_differs_from_the_branch_stops(self):
        root, before = self.repo("feature/1163-split-tasks"), os.getcwd()
        os.chdir(root)
        try:  # the run's folders are never opened
            with unittest.mock.patch.object(run_check, "Run", side_effect=AssertionError("the run was read")):
                code, out = call(run_check.main, ["start", "--command", "build-work", "--issue", "1167"])
        finally:
            os.chdir(before)
        self.assertEqual(code, 1)
        self.assertEqual((out["ok"], out["next"], out["typed"], out["branch_issue"]), (False, "stop", 1167, 1163))
        self.assertIn("You typed #1167, but this branch, feature/1163-split-tasks, holds the work of #1163.", out["plain"])
        self.assertEqual(os.listdir(root), [".git"])  # nothing written

    def test_S19_on_the_default_branch_a_typed_issue_is_used(self):
        self.assertIsNone(run_check.other_issue("build-work", "1167", self.repo("main")))

    def test_S19_on_a_branch_with_no_number_a_typed_issue_is_used(self):
        self.assertIsNone(run_check.other_issue("build-work", "#1167", self.repo("spike/faster-search")))
        self.assertIsNone(run_check.other_issue("build-work", "1163", self.repo("feature/1163-split-tasks")))


if __name__ == "__main__":
    unittest.main()
