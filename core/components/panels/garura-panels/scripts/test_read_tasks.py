#!/usr/bin/env python3
"""Tests for read_tasks.py: what the executor panel shows of an issue, from the files its commands leave (the scenarios X2 to X23 of ../ice.md).

    python3 test_read_tasks.py
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = os.path.join(HERE, "..", "..", "..", "commands")
sys.path[:0] = [HERE, os.path.join(COMMANDS, "_shared"), os.path.join(COMMANDS, "view-work", "scripts")]
import read_tasks as rt  # noqa: E402

CONFIG = "tracker:\n  platform: local\n"
PLAN = """# Plan: Patients cancel visits

Source spec: .garura/product/product/clinic
Issue: #14

""" + "".join("""## Task %d: %s

**Delivers:** %s
**Covers:** fn-cancel-visit/criterion-%d
**Depends on:** %s
**Size:** %s
**Risk:** low

""" % (n, title, "a patient can " + title.lower(), n, n - 1 or "none", size)
    for n, (title, size) in enumerate([("Store the visits", "S"), ("List the visits", "S"), ("Open a visit", "XS"), ("Pick a reason", "S"), ("Cancel a visit", "M"),
                                       ("Free the slot again", "M"), ("Tell the front desk", "S"), ("Tell the patient", "S"), ("Undo it", "XS"), ("Count them", "S"), ("Show the count", "M")], 1)) + "## Checkpoint: after tasks 1-11\n- [ ] The tests pass\n"


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = os.path.realpath(os.path.join(self.dir.name, "clinic"))
        self.profile = os.path.join(self.dir.name, "profile")
        env = mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": self.profile, "GIT_CONFIG_GLOBAL": "/dev/null"})
        env.start()
        self.addCleanup(env.stop)
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "dev@example.com")
        self.git("config", "user.name", "dev")
        self.write(".garura/core/config.yaml", CONFIG)
        self.write(".garura/product/product/clinic/_index.yaml", "nodes: []\n")
        self.git("add", ".")
        self.git("commit", "-qm", "start")
        self.now = time.time()
        for memory in (rt.places._git_branch, rt.places.settings.config_of, rt.rc.depths.feature_risks):
            memory.cache_clear()
        self.I = ".garura/project/issues/14/"

    def git(self, *args):
        subprocess.run(["git", "-C", self.root] + list(args), check=True, capture_output=True)

    def write(self, path, text, ago=None):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text if isinstance(text, str) else json.dumps(text))
        if ago is not None:
            os.utime(full, (self.now - ago, self.now - ago))
        return full

    # what a command leaves

    def run_of(self, command, ago=600, session="me", closed=False, **more):
        data = {"command": command, "started": self.now - ago, "since": 0, "sessions": [session], "stops": [], "skips": [], "ticked": [], **more}
        if closed:
            data["closed"] = self.now - ago + 300
        self.write(self.I + "context/%s/run.json" % command, data)
        self.write(self.I + "checkpoint/%s.json" % command, {"step": "done" if closed else "started"})

    def left(self, command, name, what, ago=100):
        return self.write(self.I + "context/%s/%s" % (command, name), what, ago)

    def page(self, command, text, place="", ago=60):
        base = "%s/" % place if place else ""
        self.left(command, base + "stop.md", text, ago)
        self.left(command, base + "stop.json", {"ok": True, "sha256": rt.stop_page.digest(text)}, ago)
        return rt.stop_page.digest(text)

    def forms(self, command, *forms):
        self.left(command, "handoffs.json", {"forms": [dict({"status": "done", "n": n, "at": self.now - 90}, **f) for n, f in enumerate(forms, 1)], "settled": [], "pages": [], "corrections": []})

    def approve(self, command, ago):
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(self.now - ago))
        path = os.path.join(self.root, self.I, "evidence/approvals.md")
        old = rt.read_text(path) or "# Approvals: #14\n\n"
        self.write(self.I + "evidence/approvals.md", old + '- %s, /%s, the owner: "yes"\n' % (at, command))

    def plan(self, done=0):
        self.write(self.I + "specs/plan.md", PLAN)
        titles = re.findall(r"## (Task \d+: .+)", PLAN)
        self.write(self.I + "specs/todo.md", "".join("- [%s] %s\n" % ("x" if n < done else " ", t) for n, t in enumerate(titles)) + "- [ ] Checkpoint: after tasks 1-11\n")

    def tracker(self, issue=14, **says):
        self.write(".garura/project/issues/%s/checkpoint/executor.json" % issue,
                   {"issue": str(issue), "tasks": {}, "tracker": dict({"at": self.now, "title": "Patients cancel visits online", "kind": "feature", "state": "open", "pr": None, "validate": None, "learned": False}, **says)})

    # what the panel reads

    def call(self, do="read", *more, session="me"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rt.main([do, "--root", self.root, "--project", self.root, "--session", session, *more])
        said = json.loads(out.getvalue())
        self.assertEqual(code == 0, said["ok"], said)
        return said

    def look(self, *more, issue="14"):
        self.said = self.call("read", *(["--issue", issue] if issue else []), *more)["issues"][0]
        return self.said

    def phase(self, name):
        return next(p for p in self.said["phases"] if p["name"] == name)

    def states(self):
        return {p["name"]: p["state"] for p in self.said["phases"]}

    def task(self, name):
        found = [t for p in self.said["phases"] for t in p["tasks"] if t["name"].startswith(name)]
        self.assertEqual(len(found), 1, "%s: %s" % (name, [t["name"] for p in self.said["phases"] for t in p["tasks"]]))
        return found[0]


class WherePhasesStand(Case):
    def test_an_approved_spec_and_no_design(self):
        """X6, X14."""
        self.tracker()
        self.approve("specify-product", 500)
        self.look()
        self.assertEqual(self.states(), {"Product": "done", "Spec": "done", "Design": "doing", "Code": "planned", "Validate": "planned", "Run": "planned"})
        self.assertEqual((self.said["now"], self.said["next"]["command"]), ("design", "/design-ux #14"))
        self.assertEqual({t["state"] for t in self.phase("Design")["tasks"]}, {"planned"})
        self.assertIn("Your yes to the design", [t["name"] for t in self.phase("Design")["tasks"]])

    def test_a_bug_skips_spec_and_design_and_starts_in_code(self):
        """X5."""
        self.tracker(kind="bug", title="Reminder sent twice")
        self.look()
        self.assertEqual((self.states()["Product"], self.states()["Spec"], self.states()["Design"]), ("done", "none", "none"))
        self.assertEqual((self.said["now"], self.said["next"]["command"]), ("code", "/fix-work #14"))
        names = [t["name"] for t in self.phase("Code")["tasks"]]
        self.assertEqual(names[:7], ["Keep the report word for word", "Find the cause", "Your yes to the analysis", "Write the failing test", "Fix the cause", "Check that only the fix changed", "Check the quality bar"])
        self.assertIn("Commit the test and the fix", names)
        self.assertEqual(self.task("Fix the cause")["who"], "the code builder")
        self.assertNotIn("Split the work into tasks", names)

    def test_a_fix_that_finds_a_new_need_goes_back_to_spec_and_one_that_needs_a_design_to_design(self):
        self.tracker(kind="bug", title="Cancelling a missing visit says nothing")
        self.run_of("fix-work")
        self.left("fix-work", "report.md", "it says nothing", 590)
        self.left("fix-work", "analysis.json", {"outcome": "new_need", "new_need": "Cancelling a visit that is not there says so.", "stop": None})
        self.look()
        self.assertEqual((self.said["now"], self.said["next"]["command"], self.states()["Spec"], self.states()["Design"], self.states()["Code"], self.phase("Code")["done"] > 0), ("spec", "/specify-product #14", "doing", "none", "planned", True))
        self.assertEqual((self.task("Find the cause")["state"], self.task("Find the cause")["detail"]), ("done", "It is a new need, not a defect: Cancelling a visit that is not there says so."))
        self.approve("specify-product", 5)
        self.assertEqual(self.look()["next"]["command"], "/fix-work #14")
        self.run_of("fix-work", ago=2)
        self.left("fix-work", "analysis.json", {"outcome": "needs_design", "stop": {"reason": "Visits have no id.", "question": "?"}}, 0)
        self.look()
        self.assertEqual((self.said["now"], self.said["next"]["command"]), ("design", "/design-tech #14"))
        self.left("fix-work", "analysis.json", {"outcome": "needs_decision", "stop": {"reason": "r", "question": "May a past visit be cancelled?"}}, 0)
        self.look()
        self.assertEqual((self.task("Find the cause")["state"], self.task("Find the cause")["question"], self.said["now"]), ("yours", "May a past visit be cancelled?", "code"))

    def test_a_fix_that_is_committed_goes_on_to_the_merge(self):
        self.tracker(kind="bug", title="Reminder sent twice")
        self.run_of("fix-work", closed=True)
        self.assertEqual(self.look()["next"], {"command": "/merge-work #14", "why": "the fix is committed and has not landed"})

    def test_a_new_feature_starts_in_product(self):
        self.tracker()
        self.look()
        self.assertEqual((self.said["now"], self.said["named_by"], self.said["next"]["command"], self.said["is_clear"]), ("product", "kind", "/specify-product #14", False))

    def test_the_next_command_follows_the_work(self):
        """X6: the next phase's command until there is a plan, then the one /view-work names."""
        self.tracker()
        for command, following in (("specify-product", "/design-ux #14"), ("design-ux", "/design-tech #14"), ("design-tech", "/shape-work #14")):
            self.approve(command, 500)
            self.assertEqual(self.look()["next"]["command"], following)
        self.plan(done=4)
        self.assertEqual(self.look()["next"]["command"], "/build-work #14")
        self.plan(done=11)
        self.assertEqual(self.look()["next"]["command"], "/merge-work #14")
        self.tracker(pr={"number": 9, "state": "merged", "review": "approved"})
        self.assertEqual(self.look()["next"]["command"], "/validate-work #14")

    def test_a_merged_pull_request_ends_code_and_names_the_tick_nobody_made(self):
        """X11."""
        self.tracker(pr={"number": 9, "state": "merged", "review": "approved"})
        self.plan(done=11)
        self.look()
        self.assertEqual(self.states()["Code"], "done")
        self.assertEqual((self.task("Checkpoint")["state"], self.task("Checkpoint")["detail"]), ("out", "never ticked"))

    def test_a_phase_without_a_record_before_a_done_one_is_skipped(self):
        self.tracker(pr={"number": 9, "state": "merged", "review": "approved"})
        self.look()
        self.assertEqual((self.states()["Spec"], self.states()["Design"], self.states()["Code"], self.said["now"]), ("skipped", "skipped", "done", "validate"))

    def test_a_changed_spec_asks_to_check_design_and_code_again_until_they_were_approved_again(self):
        """X10."""
        self.tracker()
        for command, ago in (("specify-product", 900), ("design-ux", 800), ("design-tech", 700), ("shape-work", 600)):
            self.approve(command, ago)
        self.plan(done=4)
        self.look()
        self.assertEqual(self.states()["Design"], "done")
        self.approve("specify-product", 300)
        self.look()
        self.assertEqual((self.states()["Design"], self.states()["Code"]), ("again", "again"))
        self.assertEqual(self.task("Your yes to the plan")["state"], "again")
        for command, ago in (("design-ux", 200), ("design-tech", 150), ("shape-work", 100)):
            self.approve(command, ago)
        self.assertEqual((self.look() and self.states()["Design"], self.task("Your yes to the plan")["state"]), ("done", "done"))

    def test_another_issue_that_has_to_land_first_is_named(self):
        self.tracker()
        self.write(os.path.join(self.profile, "work-tracker", re.sub(r"[^A-Za-z0-9]+", "-", self.root) + ".json"), {"under": {"14": "12"}, "why": {"14": "it is built on its code"}})
        self.look()
        self.assertEqual(self.task("Cut the branch")["detail"], "Needs #12 on main: it is built on its code")
        self.assertEqual((self.states()["Code"], self.task("Cut the branch")["state"], self.task("Cut the branch")["waits"]), ("held", "held", ["#12"]))
        self.write(os.path.join(self.profile, "work-tracker", re.sub(r"[^A-Za-z0-9]+", "-", self.root) + ".json"), {"under": {"14": "12"}, "project": "/another/clinic"})
        self.assertEqual(self.look() and self.task("Cut the branch")["state"], "planned")


class ARunThatGoesOn(Case):
    def spec(self, **more):
        self.tracker()
        self.run_of("specify-product", **more)
        self.left("specify-product", "input/statement.md", "words", 590)
        self.write(".garura/product/product/clinic/care/cancel.md", "# Feature: Cancel\n", 100)

    def test_a_typed_command_shows_in_its_phase_at_once(self):
        """X4."""
        self.tracker()
        self.approve("specify-product", 900)
        self.run_of("design-tech", ago=1)
        self.look("--busy")
        self.assertEqual((self.said["now"], self.said["named_by"], self.said["running"], self.said["next"]), ("design", "work", "/design-tech", None))
        self.assertEqual(self.task("Write the technical design")["state"], "doing")

    def test_a_half_written_spec_is_not_done_while_its_agent_runs_or_has_not_handed_in(self):
        """X9."""
        self.spec()
        self.look("--agents", "product-manager")
        self.assertEqual((self.task("Write the needs")["state"], self.task("Write the needs")["who"]), ("doing", "the product manager"))
        self.forms("specify-product", {"role": "product-manager", "job": "write", "status": "needs-person"})
        self.assertEqual(self.look("--busy") and self.task("Write the needs")["state"], "doing")
        self.forms("specify-product", {"role": "product-manager", "job": "write"})
        self.look("--agents", "fresh-eyes-reviewer")
        self.assertEqual((self.task("Write the needs")["state"], self.task("Fresh eyes compare")["state"], self.phase("Spec")["done"]), ("done", "doing", 1))

    def test_a_reviewer_of_a_running_command_is_that_commands_task(self):
        """X30."""
        self.spec()
        self.forms("specify-product", {"role": "product-manager", "job": "write"})
        self.look("--agents", "fresh-eyes-reviewer")
        self.assertNotIn("hand/review-", json.dumps(self.said))
        self.look("--agents", "code-reviewer")  # one the command has no step for was started beside it
        self.assertEqual(self.task("Review: code reviewer")["state"], "doing")

    def test_a_page_that_waits_holds_the_later_tasks_until_it_is_answered(self):
        """X8."""
        self.spec()
        self.forms("specify-product", {"role": "product-manager", "job": "write"}, {"role": "fresh-eyes-reviewer", "job": "review"})
        self.left("specify-product", "handed-in/fresh-eyes-reviewer-1.json", {}, 80)
        digest = self.page("specify-product", "# Approve: Patients cancel visits\n\n## Open questions\n### Q3: May a patient cancel on the day itself?\n")
        stop = os.path.join(self.root, self.I, "context/specify-product/stop.json")
        os.rename(stop, stop + ".not-yet")
        self.look("--busy")
        self.assertEqual((self.task("Your yes to the model")["state"], self.task("Your yes to the model")["who"]), ("doing", "Claude prepares it"))
        os.rename(stop + ".not-yet", stop)
        self.look()
        yes = self.task("Your yes to the model")
        self.assertEqual((yes["state"], yes["question"]), ("yours", "May a patient cancel on the day itself?"))
        self.assertEqual((self.states()["Spec"], self.phase("Spec")["yours"]), ("yours", 1))
        self.run_of("specify-product", stops=[{"stop": "human.specify-product", "at": self.now - 30, "answer": "yes", "page": digest}])
        self.look("--busy")
        self.assertEqual(self.task("Your yes to the model")["state"], "done")

    def test_one_yes_confirms_the_features_too_so_no_task_asks_for_them(self):
        """#1283."""
        self.spec()
        self.look("--busy")
        names = [t["name"] for t in self.phase("Spec")["tasks"]]
        self.assertEqual(("Your yes to the model" in names, "Your yes to the features" in names), (True, False))

    def test_from_code_the_page_of_a_capabilitys_features_is_a_task(self):
        self.spec()
        self.forms("specify-product", {"role": "product-manager", "job": "write"})
        self.page("specify-product", "# Approve: the features of Day list\n\nF1: show the doctor\n", "features-day-list")
        self.look()
        names = [t["name"] for t in self.phase("Spec")["tasks"]]
        self.assertEqual(names[-1], "Your yes: the features of Day list")
        self.assertEqual((self.phase("Spec")["tasks"][-1]["state"], self.phase("Spec")["tasks"][-1]["question"]), ("yours", "The page in the chat waits for your answer."))

    def test_what_fresh_eyes_found_is_a_task_until_it_is_put_right(self):
        self.spec()
        found = {"role": "fresh-eyes-reviewer", "job": "review", "findings": [{"what": "a"}, {"what": "b"}]}
        self.forms("specify-product", {"role": "product-manager", "job": "write"}, found)
        self.left("specify-product", "handed-in/fresh-eyes-reviewer-1.json", {}, 80)
        with mock.patch.object(rt.Part, "job_now", lambda part, role: "fix"):
            self.look("--agents", "product-manager")
        self.assertEqual((self.task("Write the needs")["state"], self.task("Put right what fresh eyes found (2)")["state"]), ("done", "doing"))
        self.forms("specify-product", {"role": "product-manager", "job": "write"}, found, {"role": "product-manager", "job": "fix"})
        self.assertEqual(self.look("--busy") and self.task("Put right")["state"], "done")

    def test_a_design_that_waits_on_open_areas_names_them(self):
        """X12."""
        self.tracker()
        self.run_of("design-tech")
        self.forms("design-tech", {"role": "tech-lead", "job": "design", "status": "needs-person", "page": "choices", "ask": [{"area": "data"}, {"area": "sign-in"}, {"area": "hosting"}]})
        self.page("design-tech", "# Settle these\n\n### Q1: Where does the data live?\n### Q2: Who may sign in?\n### Q3: Where does it run?\n", "choices")
        self.look()
        self.assertEqual((self.task("Settle what is still open: data, sign-in, hosting")["state"], self.task("Write the technical design")["state"]), ("yours", "later"))

    def test_an_idle_run_waits_for_the_person_and_one_of_another_session_does_not(self):
        self.spec()
        self.look()
        self.assertEqual((self.task("Write the needs")["state"], self.said["running"]), ("yours", "/specify-product"))
        self.spec(session="somebody else")
        self.look("--busy")
        self.assertEqual((self.task("Write the needs")["state"], self.said["running"]), ("planned", ""))

    def test_a_step_the_command_gained_shows_in_its_own_words(self):
        """X13."""
        real = rt.rc.Run.manifest

        def gained(run):
            data = real(run)
            if run.command == "design-tech":
                data["steps"].insert(1, {"id": "costs", "says": "the running costs are worked out", "outputs": ["<W>/costs.json"]})
            return data
        self.tracker()
        self.run_of("design-tech")
        with mock.patch.object(rt.rc.Run, "manifest", gained):
            self.look("--busy")
        self.assertEqual(self.task("the running costs are worked out")["state"], "doing")

    def test_at_light_nothing_shows_that_light_leaves_out(self):
        """X7."""
        self.tracker()
        self.run_of("specify-product", depth="light")
        self.look("--busy")
        names = [t["name"] for p in self.said["phases"] for t in p["tasks"]]
        self.assertFalse([n for n in names if n.startswith("Fresh eyes")], names)

    def test_what_a_person_switched_off_is_named_as_left_out(self):
        self.write(".garura/core/config.yaml", CONFIG + "human:\n  design-tech: off\n")
        self.tracker()
        self.run_of("design-tech")
        self.look("--busy")
        self.assertEqual((self.task("Your yes to the design")["state"], self.task("Your yes to the design")["detail"]), ("out", "this stop is off in the project's settings"))

    def test_garuras_own_housekeeping_shows_only_when_it_fails(self):
        self.tracker()
        self.run_of("design-tech")
        self.look("--busy")
        names = [t["name"] for t in self.phase("Design")["tasks"]]
        self.assertFalse([n for n in names if "fingerprint" in n or "run record" in n or "passes the check" in n])
        self.left("design-tech", "check.json", {"ok": False}, 20)
        self.look("--busy")
        self.assertEqual(self.task("the design passes the check")["detail"], "this check failed, and is being put right")


class TasksOfThePlan(Case):
    def test_eleven_tasks_with_four_done(self):
        """X15."""
        self.tracker()
        self.plan(done=4)
        self.run_of("build-work", ticked=["1", "2", "3", "4"])
        self.write(self.I + "checkpoint/build-work-task.json", {"task": "5"})
        self.left("build-work", "task-5/red.json", {"ok": True}, 20)
        self.look("--agents", "code-builder")
        self.assertEqual(self.phase("Code")["note"], "Build: 4 of 11 done, left: 3 M, 3 S, 1 XS")
        five = self.task("5 Cancel a visit")
        self.assertEqual((five["state"], five["size"], five["delivers"], five["parts"]), ("doing", "M", "a patient can cancel a visit", [["tests", True], ["code", False], ["commit", False]]))
        self.assertEqual((self.task("6 Free")["state"], self.task("6 Free")["waits"], self.task("Tests and quality bar")["state"]), ("planned", ["task 5"], "planned"))

    def test_a_builder_whose_tries_ran_out_waits_for_the_person(self):
        self.tracker()
        self.plan(done=4)
        self.run_of("build-work", ticked=["1", "2", "3", "4"])
        self.write(self.I + "checkpoint/build-work-task.json", {"task": "5"})
        self.left("build-work", "task-5/green.json", {"ok": False, "stop_and_ask": True}, 20)
        self.look()
        self.assertEqual((self.task("5 Cancel")["state"], self.task("6 Free")["state"]), ("yours", "later"))
        self.assertIn("tries ran out", self.task("5 Cancel")["question"])

    def test_a_finding_that_must_be_fixed_is_a_task(self):
        """X16."""
        self.tracker()
        self.plan(done=11)
        self.run_of("review-work", closed=True)
        self.left("review-work", "review.json", {"findings": [{"id": "F1", "label": "Required", "what": "Two patients can take one slot", "fix": "Lock it"},
                                                             {"id": "F2", "label": "Nit", "what": "A typo"}, {"id": "F3", "label": "Critical", "what": "Anybody can cancel", "accepted": True}]})
        self.look()
        self.assertEqual((self.task("Fix F1: Two patients can take one slot")["state"], self.task("Fix F3")["state"]), ("planned", "out"))
        self.assertFalse([t for t in self.phase("Code")["tasks"] if "F2" in t["name"]])

    def test_the_hidden_eval_is_never_opened(self):
        """X17: only that it was written, and that it passed, may show."""
        self.tracker()
        self.plan(done=1)
        secret = self.write(self.I + "evidence/eval/fn-cancel-visit.feature", "Scenario: the zebra is counted")
        self.run_of("shape-work", closed=True)
        opened, real = [], open

        def watched(path, *args, **kw):
            opened.append(str(path))
            return real(path, *args, **kw)
        with mock.patch("builtins.open", watched):
            self.look("--busy")
        self.assertFalse([p for p in opened if "evidence/eval" in p])
        self.assertNotIn("zebra", json.dumps(self.said))
        self.assertEqual(self.task("Write the hidden tests")["state"], "done")
        self.assertTrue(os.path.exists(secret))


class WorkByHand(Case):
    def claude(self, *tasks, session="me"):
        for n, (subject, status) in enumerate(tasks, 1):
            self.write(os.path.join(self.profile, "tasks", session, "%d.json" % n), {"id": str(n), "subject": subject, "status": status})

    def test_claude_names_the_phase_of_a_bug_it_designs_and_its_tasks_show_there(self):
        """X18, X20."""
        self.tracker(kind="bug", title="Reminder sent twice")
        self.claude(("Compare two ways", "completed"), ("Draw the flow", "in_progress"))
        self.call("phase", "--issue", "14", "--name", "Design")
        self.look("--busy")
        self.assertEqual((self.said["now"], self.said["named_by"], self.states()["Design"]), ("design", "claude", "doing"))
        self.assertEqual([(t["name"], t["state"]) for t in self.phase("Design")["tasks"]], [("Compare two ways", "done"), ("Draw the flow", "doing")])

    def test_a_review_no_command_started_is_a_task_until_its_reviewer_ends(self):
        """X30."""
        self.tracker()
        self.call("phase", "--issue", "14", "--name", "Code")
        self.look("--agents", "code-reviewer", "code-builder")
        mine = lambda: [(t["name"], t["state"], t["part"]) for t in self.phase("Code")["tasks"] if t["id"].startswith("hand/review-")]  # noqa: E731
        self.assertEqual(mine(), [("Review: code reviewer", "doing", "Review")])
        began = self.task("Review: code reviewer")["since"]
        self.look("--agents", "code-reviewer")
        self.assertEqual(self.task("Review: code reviewer")["since"], began)
        self.look()
        self.assertEqual(mine(), [("Review: code reviewer", "done", "Review")])
        self.look("--agents", "code-reviewer")  # what was put right is looked at again
        self.assertEqual(mine(), [("Review: code reviewer", "doing", "Review")])
        self.assertGreater(self.task("Review: code reviewer")["since"], began)

    def test_another_sessions_tasks_never_show(self):
        self.claude(("Somebody else's work", "in_progress"), session="another")
        self.assertEqual(self.call("read")["loose"], [])
        self.tracker()
        self.look()
        self.assertNotIn("Somebody else's work", json.dumps(self.said))
        self.assertEqual(self.call("read", session="")["loose"], [])

    def test_a_finished_task_stays_when_claude_drops_it(self):
        self.tracker()
        self.claude(("Compare two ways", "completed"))
        self.call("phase", "--issue", "14", "--name", "design")
        self.look()
        os.remove(os.path.join(self.profile, "tasks", "me", "1.json"))
        self.assertEqual(self.look() and self.task("Compare two ways")["state"], "done")

    def test_claudes_tasks_are_not_taken_while_a_command_runs(self):
        self.tracker()
        self.run_of("design-tech")
        self.claude(("Something of its own", "in_progress"))
        self.look("--busy")
        self.assertNotIn("Something of its own", json.dumps(self.said))

    def test_the_person_names_the_phase_and_it_stays_until_a_later_command_runs(self):
        """X21."""
        self.tracker()
        self.approve("specify-product", 900)
        self.plan(done=1)
        self.assertEqual(self.look()["now"], "code")
        self.call("phase", "--issue", "14", "--name", "design", "--by", "person")
        self.assertEqual((self.look()["now"], self.said["named_by"]), ("design", "person"))
        self.assertIn("It stays", self.call("phase", "--issue", "14", "--name", "code")["plain"])
        self.run_of("shape-work", ago=-1)
        self.assertEqual(self.look("--busy")["now"], "code")
        self.run_of("shape-work", ago=-1, closed=True)
        self.assertEqual((self.look()["now"], self.said["named_by"]), ("code", "work"))

    def test_a_word_that_is_no_phase_is_refused_with_the_phases(self):
        self.tracker()
        self.assertEqual(self.call("phase", "--issue", "14", "--name", "testing", "--by", "person")["plain"], '"testing" is no phase. The phases are Product, Spec, Design, Code, Validate, Run.')

    def test_with_no_issue_the_sessions_own_work_shows_and_nothing_is_kept(self):
        """X3."""
        self.claude(("Try the idea", "in_progress"))
        said = self.call("read")
        self.assertEqual((said["issues"], [t["name"] for t in said["loose"]]), ([], ["Try the idea"]))
        self.assertFalse(os.path.exists(os.path.join(self.root, ".garura/project")))

    def test_the_person_says_when_it_is_shipped(self):
        self.tracker()
        self.call("shipped", "--issue", "14")
        self.assertEqual(self.look() and self.task("Ship it")["state"], "done")


class WhatIsKept(Case):
    def files(self):
        out = {}
        for at, _dirs, names in os.walk(self.root):
            for name in names:
                path = os.path.join(at, name)
                if "/.git/" not in path and not path.endswith("executor.json"):
                    out[path] = (os.path.getmtime(path), open(path, "rb").read())
        return out

    def test_a_look_changes_no_file_but_the_panels_own(self):
        """X2."""
        self.tracker()
        self.plan(done=4)
        for command in ("specify-product", "design-tech", "shape-work", "build-work"):
            self.run_of(command, closed=command != "build-work")
        before = self.files()
        self.look("--busy", "--agents", "code-builder")
        self.assertEqual(self.files(), before)

    def test_tasks_and_times_outlive_the_folder_the_work_was_done_in(self):
        """X19."""
        self.tracker()
        self.run_of("design-tech", closed=True)
        self.write(".garura/product/arch/clinic/DESIGN.md", "# Design", 400)
        self.look()
        done = {t["name"]: t.get("ended") for t in self.phase("Design")["tasks"] if t["state"] == "done"}
        self.assertIn("Write the technical design", done)
        subprocess.run(["rm", "-rf", os.path.join(self.root, self.I, "context")], check=True)
        self.look()
        self.assertEqual({t["name"]: t.get("ended") for t in self.phase("Design")["tasks"] if t["state"] == "done"}, done)

    def test_a_task_keeps_when_it_began(self):
        self.tracker()
        self.run_of("design-tech")
        first = self.look("--busy") and self.task("Write the technical design")["since"]
        time.sleep(0.02)
        self.assertEqual(self.look("--busy") and self.task("Write the technical design")["since"], first)

    def test_the_orchestrator_finds_the_phase_and_the_count_in_the_notes(self):
        self.tracker()
        self.approve("specify-product", 500)
        self.look()
        kept = json.load(open(os.path.join(self.root, self.I, "checkpoint/executor.json"), encoding="utf-8"))
        self.assertEqual((kept["summary"]["phase"], kept["summary"]["done"], kept["summary"]["yours"]), ("Design", 0, 0))


class WhichIssue(Case):
    def numbers(self, *more):
        return [i["number"] for i in self.call("read", *more)["issues"]]

    def test_the_number_given_then_the_running_command_then_the_name_then_the_branch(self):
        """X22: a session may have several issues."""
        self.git("checkout", "-qb", "feature/21-x")
        self.assertEqual(self.numbers(), ["21"])
        self.assertEqual(self.numbers("--named", "#17 #19: Book a visit"), ["17", "19"])
        self.assertEqual(self.numbers("--named", "Book a visit (#17), not #19"), ["17"])
        self.assertEqual(self.numbers("--named", "ADR-081: the panels"), ["21"])
        self.run_of("design-tech")
        self.assertEqual(self.numbers("--named", "Something (#17)"), ["14"])
        self.assertEqual(self.numbers("--issue", "#30"), ["30"])

    def test_in_a_project_with_keys_only_its_own_keys_are_issues(self):
        with mock.patch.object(rt.issue_id, "of", lambda root=".": rt.issue_id.Ids("PAY")):
            for named, found in (("PAY-123: support for jira", ["PAY-123"]), ("PAY-7 PAY-9: book", ["PAY-7", "PAY-9"]), ("ADR-081 and #4", [])):
                self.assertEqual(rt.issues_of(self.root, "me", named, []), found)

    def test_an_issue_that_is_not_there_is_said_with_the_setting_and_keeps_nothing(self):
        """X23."""
        for _ in range(2):  # as the panel does: it reads, asks the tracker, and reads again
            self.look()
            said = self.call("ask", "--issue", "14")["issues"][0]
            self.assertEqual(said["problem"], "#14 was not found in the files of this repository, where this project's setting says its issues are.")
        self.assertFalse(os.path.exists(os.path.join(self.root, ".garura/project")))
        made = rt.tracker.Tracker(rt.tracker.read_config(os.path.join(self.root, ".garura/core/config.yaml"), self.root)).create_issue("The first one", "x")
        self.assertEqual(made["number"], 1)

    def test_what_the_tracker_says_of_a_bug_and_of_a_merged_request(self):
        client = rt.tracker.Tracker(rt.tracker.read_config(os.path.join(self.root, ".garura/core/config.yaml"), self.root))
        number = str(client.create_issue("Reminder sent twice", "x", "Bug")["number"])
        self.call("ask", "--issue", number)
        self.look(issue=number)
        self.assertEqual((self.said["title"], self.said["kind"], self.said["now"], self.said["next"]["command"]), ("Reminder sent twice", "bug", "code", "/fix-work #" + number))
        merged = {"number": 9, "state": "merged", "review": "approved", "url": "u", "head_sha": "a", "comments": []}
        with mock.patch.object(rt.view, "find_pr", lambda *a: merged):
            self.call("ask", "--issue", number)
        self.look(issue=number)
        self.assertEqual((self.states()["Code"], self.said["next"]["command"]), ("done", "/validate-work #" + number))

    def test_the_tracker_is_only_read(self):
        asked = []

        class Watched(rt.tracker.Tracker):
            def __getattribute__(self, name):
                found = super().__getattribute__(name)
                if not name.startswith("_") and callable(found) and name != "run":
                    asked.append(name)
                return found
        self.write(self.I + "issue.md", "")
        with mock.patch.object(rt.tracker, "Tracker", Watched):
            self.call("ask", "--issue", "14")
            Watched(rt.tracker.read_config(os.path.join(self.root, ".garura/core/config.yaml"), self.root)).create_issue("One", "x")
            number = str(max(int(n) for n in os.listdir(os.path.join(self.root, ".garura/project/issues")) if n.isdigit()))
            asked.clear()
            self.call("ask", "--issue", number)
        self.assertLessEqual({"view_issue"}, set(asked))
        self.assertLessEqual(set(asked), {"view_issue", "view_pr", "find_prs", "list_issues"})

    def test_nothing_is_written_through_a_link(self):
        theirs = self.write("precious", "precious")
        self.tracker()
        os.symlink(theirs, os.path.join(self.root, self.I, "checkpoint/executor.json.tmp"))
        self.look()
        self.assertEqual(rt.read_text(theirs), "precious")

    def test_what_was_read_stays_when_the_tracker_cannot_be_reached(self):
        self.tracker()
        with mock.patch.object(rt.tracker.Tracker, "view_issue", side_effect=rt.tracker.HostError("no network")):
            self.call("ask", "--issue", "14")
        self.look()
        self.assertEqual((self.said["title"], "no network" in self.said["problem"]), ("Patients cancel visits online", True))


class ThePhasesFile(unittest.TestCase):
    def test_every_name_in_it_is_a_step_its_command_still_has(self):
        conf = rt.yaml.safe_load(rt.read_text(rt.PHASES))
        for command, part in conf["commands"].items():
            steps = rt.yaml.safe_load(rt.read_text(os.path.join(COMMANDS, command, "reference", "run.yaml")))
            there = {s["id"] for s in rt.rc.all_steps(steps)}
            self.assertEqual((set(part["steps"]) | set(part.get("quiet") or []) | set(part.get("usual") or [])) - there, set(), command)

    def test_every_scenario_of_the_panel_has_a_test(self):
        ice = rt.read_text(os.path.join(HERE, "..", "ice.md"))
        tests = "".join(rt.read_text(p) for p in rt.glob.glob(os.path.join(HERE, "test_*.py")) + rt.glob.glob(os.path.join(HERE, "..", "hooks", "*.test.tsx")))
        ids = re.findall(r"(?m)^- Scenario: (X\d+) ", ice)
        self.assertGreater(len(ids), 20)
        self.assertEqual([i for i in ids if not re.search(r"\b%s\b" % i, tests)], [])


if __name__ == "__main__":
    unittest.main()
