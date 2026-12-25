#!/usr/bin/env python3
"""One issue in two repositories: what each script promises a session that works in one of them (#1206). No git and no host is asked: the
home is a folder of files, and each script is asked the one thing that would go wrong without it. The whole runs are in test_code_apart.py.

    python3 test_apart_promises.py
"""
import argparse
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE] + [os.path.join(HERE, "..", c, "scripts") for c in (
    "build-work", "review-work", "merge-work", "validate-work", "learn-work", "shape-work", "view-work", "design-tech")]
import depth  # noqa: E402
import doubt  # noqa: E402
import pick_tests  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
import where  # noqa: E402
import check_task_plan  # noqa: E402
import check_tech_design  # noqa: E402
import collect_lessons_input  # noqa: E402
import left_behind  # noqa: E402
import lens_plan  # noqa: E402
import lens_run  # noqa: E402
import merge_run  # noqa: E402
import outside_checks  # noqa: E402
import pr_body  # noqa: E402
import ready_check  # noqa: E402
import record_uat  # noqa: E402
import resolve_issue  # noqa: E402
import review_run  # noqa: E402
import reviewer_inputs  # noqa: E402
import run_checks  # noqa: E402
import run_eval  # noqa: E402
import task_step  # noqa: E402
import verdict  # noqa: E402
import view  # noqa: E402

I = ".garura/project/issues/PAY-1"
CONFIG = """tracker:
  platform: github
  issues: jira
jira:
  site: https://shop.atlassian.net
  project: PAY
code:
  api:
    path: ../api
    remote: https://github.com/shop/api.git
    platform: github
    base: main
  web-app:
    path: ../web-app
    remote: https://github.com/shop/web-app.git
    platform: github
    base: main
"""
PLAN = """# Plan: Reset a password

Issue: PAY-1

## Task 1: Keep the token

**Repository:** api
**Covers:** fn-reset/criterion-1
**Depends on:** none

## Checkpoint: the api

**Repository:** api

## Task 2: Ask for the link

**Repository:** web-app
**Covers:** fn-ask/criterion-1
**Depends on:** 1

## Checkpoint: the web app

**Repository:** web-app
"""
TODO = "# Tasks\n\n- [x] Task 1: Keep the token\n- [x] Checkpoint: the api\n- [ ] Task 2: Ask for the link\n- [ ] Checkpoint: the web app\n"
DESIGN = "# Design\n\n## Tests\n\nTest command: `false`\nTest command (api): `run-the-api`\nBuild command: none - nothing is built\n"


class Two(unittest.TestCase):
    """The session works in api; the issue needs web-app too."""

    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        for patch in (mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "s1", "HOME": self.home}),):
            patch.start()
            self.addCleanup(patch.stop)
        self.write(".garura/core/config.yaml", CONFIG)
        self.write(I + "/specs/plan.md", PLAN)
        self.write(I + "/specs/todo.md", TODO)
        self.write(I + "/checkpoint/code.json", json.dumps({"sessions": {"s1": {"repository": "api", "at": "2026-12-25"}}}))
        for name in ("api", "web-app"):
            self.write(I + "/evidence/code/%s.json" % name, json.dumps({"repository": name}))
        self.write(".garura/product/arch/DESIGN.md", DESIGN)
        stood = os.getcwd()
        os.chdir(self.home)
        self.addCleanup(os.chdir, stood)
        here = mock.patch.object(where, "_check_team", return_value="origin")  # no clone is there, and none is asked for
        here.start()
        self.addCleanup(here.stop)
        entry = where.entries(where.setting("."), ".")["api"]
        self.place = where.Place(self.home, os.path.join(self.home, "copy"), I, "api", entry, "s1")
        os.makedirs(self.place.code)
        self.code = where.Code(self.place.code)
        self.code.home, self.code.place = self.home, self.place

    def write(self, rel, text):
        path = os.path.join(self.home, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def said(self, call, *args, **more):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = call(*args, **more)
        return code, json.loads(out.getvalue().strip().splitlines()[-1])


class Files(Two):
    def test_two_sessions_on_one_issue_never_write_one_file(self):
        for made in (review_run.work_of(I), lens_run.work_of(I), merge_run.work_file(I, "x.json"), left_behind.shelf(I), stop_page.folder_of("build-work", I),
                     where.mine(I + "/checkpoint/executor.json"), where.mine(I + "/" + merge_run.plans.FILE), where.mine(I + "/checkpoint/validate-work.json")):
            self.assertIn("@api", str(made))
        self.write(I + "/context/build-work@api/task-1/approach.md", "## Approach\nx\n")
        with mock.patch.object(doubt.tasklist, "read", side_effect=OSError("asked")) as asked, contextlib.suppress(OSError):
            doubt.brief("build-work", I, "1")
        self.assertIn("build-work@api", asked.call_args[0][0])

    def test_a_working_folder_of_a_repository_is_neither_committed_nor_given_to_a_reviewer(self):
        self.assertTrue(left_behind.LOCAL.match(I + "/context/build-work@api/x"))
        self.assertTrue(reviewer_inputs.FORBIDDEN.search(I + "/context/review-work@api/code.json"))

    def test_what_is_committed_in_the_home_is_garuras_and_holds_no_secret(self):
        with mock.patch.object(where, "commit_home") as made:
            code, said = self.said(where.main, ["commit", "--issue-dir", I, "--files", "src/a.ts"])
            self.assertEqual((code, "no file of Garura" in said["plain"]), (1, True))
            with mock.patch.object(where.secret_check, "refusal", return_value="a secret"):
                self.assertEqual(self.said(where.main, ["commit", "--issue-dir", I])[0], 1)
            self.assertFalse(made.called)

    def test_a_task_never_commits_a_file_of_garura_into_the_teams_repository(self):
        step = task_step.Step(I, False, None, None, self.place)
        with mock.patch.object(task_step.stage_task, "git") as git, self.assertRaises(task_step.Stop) as stopped:
            step.commit_apart("1", "feat: x", [".garura/x.md", step.todo])
        self.assertIn("files of Garura", str(stopped.exception))
        self.assertFalse(git.called)


class Own(Two):
    """A session answers for the tasks of its repository alone."""

    def test_open_tasks_ticks_risks_and_checkpoints_are_those_of_the_repository(self):
        self.assertEqual(ready_check.open_tasks(I + "/specs/todo.md", self.code), [])
        self.assertEqual(len(ready_check.open_tasks(I + "/specs/todo.md", ".")), 2)
        self.write(I + "/specs/todo.md", TODO.replace("[ ]", "[x]"))
        self.assertEqual(run_check.ticked(".", I, "api"), ["1", "checkpoint-1"])
        self.assertEqual(list(depth.task_risks(".", I, "api")), ["1"])
        self.assertEqual(outside_checks.since_checkpoint(place=self.place), ["1"])

    def test_the_hidden_eval_is_that_of_the_features_its_tasks_cover(self):
        args = argparse.Namespace(place=self.place)
        self.assertEqual(run_eval.of_repository(args, ["fn-reset.feature", "fn-ask.feature"]), ["fn-reset.feature"])

    def test_its_own_test_command_runs_and_in_its_own_folder(self):
        design = ".garura/product/arch/DESIGN.md"
        self.assertEqual(run_checks.commands_from_design(design, "api")[0], "run-the-api")
        self.assertEqual(pick_tests.test_command(".", design, None, "api"), "run-the-api")
        self.assertEqual(lens_plan.own_tests(design, "api")["command"], "run-the-api")
        with mock.patch.object(pick_tests, "test_command", side_effect=RuntimeError("asked")) as asked, contextlib.suppress(RuntimeError):
            pick_tests.pick(self.code, "main", design=design, home=self.home)
        self.assertEqual(asked.call_args[0][3], "api")
        with mock.patch.object(outside_checks, "command_of", return_value="tsc"), mock.patch.object(outside_checks.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="", stderr="")) as ran:
            outside_checks.run_row({"dimension": "types"}, "main", {}, 5, cwd=self.code)
        self.assertEqual(ran.call_args[1]["cwd"], self.code)


class Issue(Two):
    """The issue is done when every repository it needs has landed."""

    def test_a_request_and_a_merge_close_the_issue_only_after_the_last_one(self):
        named = "Issue: PAY-1"
        with mock.patch.object(pr_body.issue_name, "closing", side_effect=lambda *a: "Closes it") as closes:
            self.assertEqual(pr_body.ending("PAY-1", ".", self.place), ["", named, ""])
            self.assertFalse(closes.called)
            self.assertEqual(merge_run.other_repositories(self.code), ["web-app"])
            self.write(I + "/evidence/code/web-app.json", json.dumps({"repository": "web-app", "landed": {"merge": "1" * 40}}))
            self.assertEqual(pr_body.ending("PAY-1", ".", self.place), ["", "Closes it", ""])
        self.assertEqual(merge_run.other_repositories(self.code), [])

    def test_the_sign_off_rests_on_every_repository_and_its_verdict_is_read(self):
        for name, said in (("api", "pass"), ("web-app", "fail")):
            self.write(I + "/checkpoint/validate-work@%s.json" % name, json.dumps({"overall": said}))
        self.assertEqual(record_uat.last_verdict(I)["overall"], "fail")
        for pattern in (record_uat.QA_HEAD, view.QA_HEAD):
            self.assertEqual(pattern.search("## QA verdict for api: fail").group(1), "fail")
            self.assertEqual(pattern.search("## QA verdict for PAY-1: pass").group(1), "pass")

    def test_a_verdict_goes_on_the_request_of_its_repository(self):
        self.write("comment.md", "## QA verdict for PAY-1: pass\n")
        with mock.patch.object(verdict.where, "of_run", return_value=self.place), mock.patch.object(verdict.where, "request_of", return_value={"number": 7, "state": "open"}), \
                mock.patch.object(verdict, "post", return_value={"ok": True}) as post:
            self.said(verdict.main, ["post", "--comment", "comment.md", "--issue", "PAY-1", "--issue-dir", I, "--branch", "x", "--stop", "off"])
        self.assertEqual((post.call_args[0][3], post.call_args[0][6]), (None, 7))

    def test_the_lessons_take_an_issue_and_never_a_range(self):
        code, said = self.said(collect_lessons_input.main, ["--commits", "a..b"])
        self.assertNotEqual((code, said["ok"]), (0, True))


class Plan(Two):
    """S24 of /shape-work."""

    def test_the_plan_stays_in_the_home_and_no_branch_is_cut_there(self):
        with mock.patch.object(resolve_issue, "switch") as switch, mock.patch.object(resolve_issue, "docs_apart", return_value={"ok": True}) as docs:
            _, said = self.said(resolve_issue.main, ["x", "switch", "--branch", "feature/PAY-1-x"])
            self.assertEqual((said["action"], switch.called), ("home", False))
            self.said(resolve_issue.main, ["x", "commit-docs", "--issue", "PAY-1"])
            self.assertTrue(docs.called)

    def test_the_check_of_a_plan_asks_each_task_for_its_repository(self):
        self.write(".garura/product/product/_index.yaml", "features: []\n")
        with mock.patch.object(check_task_plan, "check_repositories", side_effect=RuntimeError("asked")):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), self.assertRaisesRegex(RuntimeError, "asked"):
                check_task_plan.check(argparse.Namespace(tasks=I + "/specs", issue="PAY-1", product=".garura/product/product", eval=None, steps=None, constraints=None, depth_file=None, snapshot=None))

    def test_a_design_may_give_each_repository_a_command_of_its_own(self):
        self.write("design/DESIGN.md", "# D\n\n## Tests\n\nTest command (api): `a`\nBuild command (api): `b`\nTest files run apart (api): yes\n")
        with mock.patch.object(check_tech_design.code_folders, "clones", return_value={}):
            os.makedirs("product", exist_ok=True)
            errors = check_tech_design.check("product", "design")["errors"]
        self.assertFalse([e for e in errors if "test command" in str(e) or "build command" in str(e) or "run apart" in str(e)], errors)


if __name__ == "__main__":
    unittest.main()
