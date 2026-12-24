#!/usr/bin/env python3
"""Every script that takes, writes or reads an issue, run with PAY-123 (#1203). test_issue_id.py holds the rule itself, and
test_issue_keys.py the flow; here is each place the reviewers found that no test would have missed.

    python3 test_keys_in_every_script.py
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_issue_keys as keys  # noqa: E402  (it puts the commands' scripts on the path)
for name in ("merge-work", "design-tech"):
    sys.path.append(os.path.join(HERE, "..", name, "scripts"))
import accept_findings  # noqa: E402
import approvals  # noqa: E402
import changelog  # noqa: E402
import check_task_plan  # noqa: E402
import collect_lessons_input as collect  # noqa: E402
import findings  # noqa: E402
import fix_run  # noqa: E402
import gather  # noqa: E402
import handoff  # noqa: E402
import issue_id  # noqa: E402
import left_behind  # noqa: E402
import lens_run  # noqa: E402
import lessons  # noqa: E402
import merge_findings  # noqa: E402
import merge_run  # noqa: E402
import places  # noqa: E402
import ready_check  # noqa: E402
import record_uat  # noqa: E402
import resolve_issue  # noqa: E402
import review_run  # noqa: E402
import reviewer_inputs  # noqa: E402
import rollback  # noqa: E402
import run_eval  # noqa: E402
import run_check  # noqa: E402
import self_review  # noqa: E402
import task_step  # noqa: E402
import test_jira_tracker  # noqa: E402
import test_merge_work as merging  # noqa: E402
import tracker  # noqa: E402
import verdict  # noqa: E402

KEY = "PAY-123"
FOLDER = ".garura/project/issues/" + KEY


def said(main, *argv, **more):
    """(the exit code, the last line of JSON a script printed)."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = main(list(argv), **more)
    text = out.getvalue().strip()
    return code, json.loads(text if "\n" in text else text.splitlines()[-1])


class Project(keys.Project):
    def commit(self, message, **files):
        for rel, text in files.items():
            self.write(rel.replace("__", "/"), text)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)


class CommandLines(Project):
    def test_resolve_issue(self):
        client = keys.Client()
        client.edit_issue_body = mock.Mock()
        with mock.patch.object(tracker, "has_remote", lambda *a, **k: False):
            code, out = said(resolve_issue.main, "resolve_issue.py", "resolve", "--issue", "pay-123", client=client)
        self.assertEqual((code, out["issue"]["number"], out["branch"]), (0, KEY, "feature/PAY-123-reset-link"))
        self.assertEqual(said(resolve_issue.main, "resolve_issue.py", "branch", "--number", KEY, "--title", "Reset link")[1], {"branch": "feature/PAY-123-reset-link"})
        code, out = said(resolve_issue.main, "resolve_issue.py", "mark-plan", "--issue", KEY, "--branch", "feature/PAY-123-reset-link", client=client)
        self.assertEqual((code, client.edit_issue_body.call_args[0][0]), (0, KEY))
        self.assertIn(FOLDER + "/specs/plan.md", client.edit_issue_body.call_args[0][1])

    def test_resolve_issue_commits_the_documents(self):
        self.on("feature/PAY-123-reset-link")
        self.write(".garura/product/product/README.md", "# The clinic\n")
        self.assertEqual(said(resolve_issue.main, "resolve_issue.py", "commit-docs", "--issue", KEY)[0], 0)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "docs: the product model and the design for PAY-123")

    def test_the_plans_guard_knows_its_own_issue(self):
        self.write(FOLDER + "/specs/plan.md", keys.PLAN)
        self.write(FOLDER + "/specs/todo.md", keys.TODO)
        got = [said(check_task_plan.main, "check_task_plan.py", "guard", "--tasks", FOLDER + "/specs", "--issue", i)[1] for i in (KEY, "PAY-12")]
        self.assertIn("same-issue", json.dumps(got[0]))
        self.assertIn("other-work-open", json.dumps(got[1]))

    def test_the_plans_check_wants_the_issue_it_was_asked_for(self):
        self.write(FOLDER + "/specs/plan.md", keys.PLAN)
        self.write(FOLDER + "/specs/todo.md", keys.TODO)
        self.write(".garura/product/product/_index.yaml", "features: []\n")
        def head(issue):
            _, out = said(check_task_plan.main, "check_task_plan.py", "check", "--product", ".garura/product/product", "--tasks", FOLDER + "/specs", "--issue", issue)
            return [e for e in out["errors"] if "Issue:" in e]
        self.assertEqual(head(KEY), [])
        self.assertEqual(len(head("PAY-12")), 1)
        self.assertIn("does not start with 'Issue: PAY-12'", head("PAY-12")[0])
        self.assertEqual(check_task_plan.issue_number(FOLDER), KEY)

    def test_the_sign_off_and_the_lessons(self):
        code, out = said(record_uat.main, "--issue", KEY, "--issue-dir", FOLDER, "--words", "signed off, I tried the link", "--by", "Dana", "--despite", "none",
                         "--dry-run", run=lambda argv: (0, "[]", ""))
        self.assertEqual(code, 0)
        self.assertTrue(out["body"].startswith("## UAT signed off for PAY-123\n"))
        self.commit("fix: the link expires (PAY-123)", a="1\n")
        _, out = said(collect.main, "--issue", KEY, "--issue-dir", FOLDER, run=self.run_)
        self.assertTrue(out["ok"], out)
        with open(FOLDER + "/context/learn-work/lessons-input.json", encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["home"], KEY)

    @staticmethod
    def run_(argv):
        return (0, "[]", "") if argv[0] == "gh" else tracker.default_run(argv)


class Agents(Project):
    def test_the_brief_of_every_agent_names_the_issue(self):
        """Each command's manifest: whoever it starts is told the commands with --issue PAY-123, and no # before it."""
        started = 0
        for command in ("design-tech", "shape-work", "build-work", "review-work", "learn-work"):
            run = run_check.Run(command, FOLDER)
            run.data = {"started": 1, "depth": None}
            for step in run.manifest()["steps"]:
                if not step.get("agent"):
                    continue
                text = handoff.words(run, step["agent"], step.get("job"))
                text = "\n".join(text) if isinstance(text, list) else str(text)
                self.assertIn("--issue PAY-123 ", text, (command, step["agent"]))
                self.assertNotIn("#PAY", text)
                started += 1
        self.assertGreater(started, 5)

    def test_the_hidden_evals_steps_are_asked_for_the_issue(self):
        with mock.patch.object(gather, "ask", return_value={"missing": ["x"]}) as ask:
            run_eval.libraries(mock.Mock(steps=None, eval="no-such-folder", issue_dir=FOLDER, project=self.root))
        self.assertEqual(ask.call_args[0][2]["issue"], KEY)

    def test_the_scan_asks_the_context_for_the_issue(self):
        with mock.patch.object(gather, "ask", return_value={"missing": ["x"]}) as ask, self.assertRaises(RuntimeError):
            reviewer_inputs.scan(FOLDER, "out")
        self.assertEqual(ask.call_args[0][2]["issue"], KEY)


class Commits(Project):
    def test_a_task_ends_with_one_line_for_its_issue(self):
        self.write(FOLDER + "/specs/plan.md", keys.PLAN)
        self.write(FOLDER + "/specs/todo.md", keys.TODO + "- [ ] Task 2: Say so\n")
        self.commit("chore: start")
        step = task_step.Step(FOLDER, False, FOLDER + "/specs/todo.md", FOLDER + "/specs/plan.md") if hasattr(task_step, "Step") else None
        step = step or next(v for v in vars(task_step).values() if isinstance(v, type) and hasattr(v, "commit"))(FOLDER, False, FOLDER + "/specs/todo.md", FOLDER + "/specs/plan.md")
        for task, message in (("1", "feat: expire the link"), ("2", "feat: say so\n\nIssue: PAY-123")):
            self.write("src/%s.py" % task, "x = 1\n")
            step.commit(task, message, ["src/%s.py" % task, FOLDER + "/specs/todo.md"])
            body = self.git("log", "-1", "--format=%B")
            self.assertEqual((body.count("Issue:"), body.splitlines()[-1]), (1, "Issue: PAY-123"), body)

    def test_the_self_review_wants_the_key_in_each_commit(self):
        base = self.git("rev-parse", "HEAD")
        self.write(FOLDER + "/specs/plan.md", keys.PLAN)
        self.commit("feat(link): expire it (PAY-123)", src__a="1\n")
        self.assertIn("naming PAY-123", str(self_review.review(".", base, FOLDER + "/specs/plan.md", KEY)))
        self.commit("feat(link): say so", src__b="1\n")
        self.assertIn("or PAY-123", str(self_review.review(".", base, FOLDER + "/specs/plan.md", KEY)))

    def test_a_tick_is_for_this_issue_and_not_a_longer_one(self):
        self.write("todo.md", "# Tasks\n\n- [ ] Task 1: Fix PAY-123\n- [ ] Task 2: Fix PAY-12\n")
        self.assertEqual(len(fix_run.tick(mock.Mock(todo="todo.md", issue="PAY-12"))["ticked"]), 1)
        with open("todo.md", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("- [ ] Task 1: Fix PAY-123", text)
        self.assertIn("- [x] Task 2: Fix PAY-12", text)

    def test_a_fixed_findings_commit_ends_with_the_key(self):
        def check(subject):
            start = self.git("rev-parse", "HEAD")
            self.commit(subject + "\n\nIssue: PAY-123", a__py=subject)
            return fix_run.check_commit(mock.Mock(repo=self.root, start_head=start, issue=KEY, finding="F3", tests=[], scope=["a/py"]))["problems"]
        self.assertEqual(check("fix(link): expire it (F3, PAY-123)"), [])
        self.assertIn("does not end with (F3, PAY-123)", check("fix(link): expire it (F3)")[0])

    def test_a_finding_named_with_its_issue(self):
        found = {"id": "F1", "severity": "Required", "file": "a.py", "line": 1, "what": "The link stays.", "fix": "Expire it."}
        data = {"findings": [found], "last_id": 1}
        body = "<!-- review-work:verdict %s -->\n\n## Review: changes requested\n\n%s" % (self.git("rev-parse", "HEAD"), findings.rr.pack("findings", data))
        request = dict(keys.pr(), comments=[{"author": "dana", "at": "2026-12-01T10:00:00Z", "body": body}], head_sha=self.git("rev-parse", "HEAD"))
        got = findings.pick(mock.Mock(typed="PAY-123 F1", issue=None, repo=self.root), keys.Client([request]))
        self.assertEqual((got["ok"], got["issue"], [f["id"] for f in got["findings"]]), (True, KEY, ["F1"]), got)


class Host(merging.FakeHost):
    """The host of the merge tests, with the pull request of a key; the issue lives on a tracker of its own."""

    def __init__(self, origin, scratch):
        super().__init__(origin, scratch)
        self.issues = {KEY: {"number": KEY, "title": "Reset link (SHA-256)", "state": "open", "body": ""}}

    def view_pr(self, ref=None):
        return dict(super().view_pr(ref), title="Reset link (PAY-123)", body="The link.\n\nIssue: PAY-123")

    def view_issue(self, number, comments=False):
        return self.issues.get(number)

    def close_issue(self, number, comment=None, reason="completed"):
        self.closed.append(number)
        self.issues[number]["state"] = "closed"

    def find_prs(self, issue=None, branch=None):
        return [self.view_pr()] if issue == KEY else []


class OneMerge(merging.Repo):
    def setUp(self):
        for where, value in ((merging, "fix/PAY-123-reset-link"),):
            patch = mock.patch.object(where, "BRANCH", value)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(merging, "FakeHost", Host)
        patch.start()
        self.addCleanup(patch.stop)
        super().setUp()
        merging.commit(self.repo, ".garura/core/config.yaml", keys.CONFIG, "chore: settings (PAY-123)")
        merging.write(self.repo, ".gitignore", ".garura/project/issues/*/context/\n")
        merging.write(self.repo, FOLDER + "/specs/plan.md", keys.PLAN)
        merging.write(self.repo, FOLDER + "/specs/todo.md", "# Tasks\n\n- [x] Task 1: Expire the link\n")
        merging.sh(self.repo, "git", "add", "-A")
        merging.sh(self.repo, "git", "commit", "-qm", "chore: plan (PAY-123)")
        self.push()

    def push(self):
        merging.sh(self.repo, "git", "push", "-q", "origin", merging.BRANCH)

    def log(self, fmt="%s"):
        return merging.sh(self.repo, "git", "log", "-1", "--format=" + fmt)

    def test_from_the_files_left_over_to_a_second_run(self):
        merging.write(self.repo, FOLDER + "/evidence/fix-work-20261201-1000.md", "# fix-work run\n")
        merging.write(self.repo, FOLDER + "/context/merge-work/left.json", json.dumps(left_behind.sort(self.repo, FOLDER, "main")))
        made = left_behind.commit_work(self.repo, FOLDER)
        self.assertTrue(made["ok"] and made["commits"], made)
        self.assertTrue(all(c["message"].endswith("(PAY-123)") for c in made["commits"]), made)

        with mock.patch.object(changelog, "project_style", lambda root: (changelog.style_of(None)[0], "default", [])):
            line = changelog.line(self.repo, FOLDER, self.host, "main")
        self.assertEqual((line["state"], line["line"]), ("written", "- Reset link (SHA-256) (PAY-123)"), line)
        merging.sh(self.repo, "git", "add", "-A")
        merging.sh(self.repo, "git", "commit", "-qm", "docs: the changelog line of the work (PAY-123)")
        self.push()

        self.host.approve()
        self.keep_check(issue=FOLDER)
        out = merge_run.merge(self.host, merging.BRANCH, "squash", KEY, self.repo, FOLDER, checked=self.checked(), yes=True)
        self.assertEqual((out["ok"], out["issue"], out["closed_by"]), (True, KEY, "merge-work"), out)
        self.assertEqual(self.host.closed, [KEY])
        with open(os.path.join(self.repo, out["rollback_plan"]), encoding="utf-8") as fh:
            self.assertIn(", issue PAY-123,", fh.read())
        kept = merge_run.record(self.repo, out["rollback_plan"], KEY)
        self.assertEqual((kept["ok"], self.log()), (True, "docs(runs): merge-work run for PAY-123"), kept)

        need = ready_check.need(mock.Mock(wraps=self.host, view_pr=lambda ref=None: self.host.view_pr() if ref == 7 else None), None, self.repo, FOLDER)
        self.assertEqual((need["already_merged"], need["pr"]), (True, 7))  # the branch is gone: the request is found by its issue
        again = merge_run.merge(self.host, 7, "squash", KEY, self.repo, FOLDER, checked=None, yes=True)
        self.assertEqual((again["already_merged"], again["closed_by"], len(self.host.merges)), (True, "host", 1), again)


    def page(self):
        """The page before the merge, as /merge-work writes it."""
        plan = merge_run.plan(self.host, merging.BRANCH, "squash", self.repo, FOLDER)
        merging.write(self.repo, FOLDER + "/context/merge-work/plan.json", json.dumps(plan))
        self.keep_check(issue=FOLDER)
        with open(os.path.join(self.repo, merge_run.page(self.repo, FOLDER)["draft"]), encoding="utf-8") as fh:
            return plan, fh.read()

    def with_jira(self, acli):
        config = tracker.read_config(os.path.join(self.repo, ".garura/core/config.yaml"), self.repo)
        client = tracker.Tracker(dict(config, issues={"site": "https://clinic.jira.example", "project": "PAY"}), run=acli)
        for verb in ("closing_says", "view_issue", "close_issue", "owed"):
            setattr(self.host, verb, getattr(client, verb))

    def test_the_page_names_the_move_only_where_a_write_is_shown_first(self):
        self.host.approve()
        self.assertNotIn("moves to", self.page()[1])
        self.with_jira(test_jira_tracker.MadeUpAcli())
        plan, page = self.page()
        self.assertIn("PAY-123 moves to Done", page)
        self.assertEqual(page.count("signed-in && acli jira workitem"), 2)
        self.assertFalse(any("PAY-123" in n for n in plan["notes"]))

    def test_the_page_can_be_approved(self):
        """The whole way of the stop: the page is checked, shown, and the yes is kept, at each value of evidence."""
        self.host.approve()
        self.with_jira(test_jira_tracker.MadeUpAcli())
        _, draft = self.page()
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        for evidence in ("off", "summary"):
            merging.write(self.repo, ".garura/core/config.yaml", keys.CONFIG + "evidence: %s\n" % evidence)
            started = run_check.start(run_check.Run("merge-work", FOLDER), new=True)
            self.assertTrue(started["ok"], started)
            self.page()
            for script, more in (("stop_page.py", ["--draft", FOLDER + "/context/merge-work/stop-draft.md"]), ("run_check.py", ["--answer", "yes, merge it"])):
                argv = [sys.executable, os.path.join(HERE, script)] + (["stop"] if script == "run_check.py" else []) + ["--command", "merge-work", "--issue-dir", FOLDER] + more
                ran = subprocess.run(argv, cwd=self.repo, capture_output=True, text=True)
                self.assertEqual(ran.returncode, 0, (evidence, script, ran.stdout[-900:], ran.stderr[-300:]))
        approve = draft.split("## What you approve")[1].split("\n## ")[0]
        self.assertIn("PAY-123 moves to Done", approve)
        self.assertNotIn("acli", approve)

    def test_the_merge_stands_and_is_on_record_when_the_tracker_fails_after_it(self):
        self.host.approve()
        acli = test_jira_tracker.MadeUpAcli()
        acli.fails = {"auth": (1, "", "unauthorized")}
        self.with_jira(acli)
        plan, page = self.page()
        self.assertIn("PAY-123 will stay open after the merge", page)
        self.assertTrue(any("will stay open" in n for n in plan["notes"]))
        write = merging.write
        write(self.repo, ".garura/core/config.yaml", keys.CONFIG)
        code, out = said(merge_run.main, "merge", "--pr", merging.BRANCH, "--issue", KEY, "--issue-dir", FOLDER, "--repo", self.repo, client=self.host)
        self.assertEqual((out["merged"], out["closed_by"], out["ok"]), (True, None, False), out)
        self.assertRegex(" ".join(out["problems"]), "Issue PAY-123 is still open: Jira did not accept your sign-in")
        with open(os.path.join(self.repo, FOLDER, approvals.FILE), encoding="utf-8") as fh:
            self.assertIn("merge it", fh.read())
        write(self.repo, FOLDER + "/context/merge-work/merge.json", json.dumps(out))
        self.assertEqual(merge_run.close(self.host, self.repo, FOLDER, KEY)["closed_by"], None)


class Lessons(Project):
    PAGE = ("---\ntitle: \"Expire a link (PAY-123)\"\nconditions:\n  part: sign-in\nprovenance: learned:PAY-123\n---\n# Expire a link\n\n## Recommendation\n"
            "Read the name as UTF-8, as seen in PAY-123.\n\n## Rationale\nIt stayed in PAY-123, and hashing with SHA-256 was fine.\n")

    def test_what_goes_to_phoenix_context_loses_the_projects_key_and_no_other_word(self):
        rule = lessons.rule_of("standards/links.md", self.PAGE)
        self.assertNotIn("PAY", json.dumps({k: v for k, v in rule.items() if k != "page"}))
        self.assertIn("UTF-8", rule["do"])
        self.assertIn("SHA-256", rule["because"])

    def test_the_context_is_asked_about_the_lessons_of_the_issue(self):
        run, asked = run_check.Run("learn-work", FOLDER), []
        data = {"lessons": [{"id": "L1", "goes_to": "context", "rule": "When x, do y, because z.", "evidence": [], "context": {"shelf": "standards", "title": "t", "draft": self.PAGE}}]}
        def ask(root, command, request):
            asked.append((command, request))
            return {"held": []} if command == "have" else {"answers": [], "cost": {}}
        with mock.patch.object(gather, "ask", ask), mock.patch.object(handoff, "read", lambda r: {"forms": []}), mock.patch.object(handoff, "profile", lambda r: "a clinic"):
            lessons.by_the_tool(FOLDER, run, {"home": KEY, "issues": [KEY, "PAY-9"], "evidence": []}, data)
        self.assertEqual([r["issue"] for _, r in asked], [KEY, KEY])
        self.assertIn("work of PAY-123, PAY-9 this", asked[1][1]["work"])
        self.assertEqual(asked[1][1]["lessons"][0]["seen_on"], [KEY])

    def test_a_lesson_is_written_for_the_issue(self):
        for name in ("lessons-input.json", "lessons.json", "judged.json"):
            self.write(lessons.file_in(FOLDER, name), json.dumps({"home": KEY, "lessons": []}))
        with mock.patch.object(lessons, "write_context") as write, mock.patch.object(lessons, "check", lambda *a: []), mock.patch.object(lessons, "stopped_here", lambda d: None):
            lessons.write_run(FOLDER, "tool")
        self.assertEqual(write.call_args[0][3], KEY)


class Pages(Project):
    def test_the_verdict_goes_to_the_issue_when_no_request_is_open(self):
        client = mock.Mock(waits=None)
        client.view_pr.return_value = None
        client.comment_issue.return_value = (0, "", "")
        got = verdict.post(client, "the verdict", KEY, "fix/PAY-123-x", "off")
        self.assertEqual((got["posted"], got["on"], got["number"]), (True, "issue", KEY))
        client.comment_issue.assert_called_once_with(KEY, "the verdict")

    def test_each_page_and_record_names_the_key_without_a_sign(self):
        texts = {}
        with open(accept_findings.write_record(FOLDER, KEY, "x"), encoding="utf-8") as fh:
            texts["accepted"] = fh.read()
        with open(approvals.add(FOLDER, {"at": "2026-12-01T10:00:00Z", "command": "shape-work", "by": "Dana", "words": "yes"}), encoding="utf-8") as fh:
            texts["approvals"] = fh.read()
        f = {"base": "main", "signs": ["x"], "flags": [], "time": None}
        with mock.patch.object(rollback, "steps", lambda *a: ["x"]):
            texts["rollback"] = rollback.render(f, {"issue": KEY, "merge_id": None}, "t", 7)
        found = {"id": "F1", "severity": "Required", "file": "a.py", "line": 1, "what": "x", "fix": "y", "sources": merge_findings.SOURCE_ORDER[:1]}
        texts["review"] = merge_findings.comment("a" * 40, "changes_requested", [found], "m", issue=KEY)
        self.write(FOLDER + "/context/review-work/review.json", json.dumps({"verdict": "approve", "findings": [], "reasons": []}))
        self.write(FOLDER + "/context/validate-work/verdict.json", json.dumps({"overall": "pass", "lenses": []}))
        for name, module in (("review page", review_run), ("verdict page", lens_run)):
            with open(module.page(FOLDER, KEY)["draft"], encoding="utf-8") as fh:
                texts[name] = fh.read()
        run = run_check.Run("build-work", FOLDER)
        run.data = {"started": 1}
        with open(run_check.write_summary(run, "Built it.", {"ok": True, "leaks": {"checked": True}}, {"raised": [], "depth": "standard"}), encoding="utf-8") as fh:
            texts["summary"] = fh.read()
        for name, text in texts.items():
            self.assertIn(KEY, text, name)
            self.assertNotIn("#" + KEY, text, name)

    def test_the_commits_of_the_records(self):
        self.on("fix/PAY-123-x")
        for module, word in ((lens_run, "validate-work"), (review_run, "review-work")):
            self.write(FOLDER + "/evidence/%s-1.md" % word, "x\n")
            module.keep(FOLDER, KEY)
            self.assertEqual(self.git("log", "-1", "--format=%s"), "docs(runs): %s run for PAY-123" % word)
        self.write(FOLDER + "/review/accepted.md", "x\n")
        accept_findings.commit(".", FOLDER + "/review/accepted.md", KEY, ["F1"])
        self.assertEqual(self.git("log", "-1", "--format=%s"), "docs(runs): F1 accepted, still owed for PAY-123")


class NoScriptAssumesANumber(unittest.TestCase):
    """Read from the scripts themselves, so a message or an option added later is held to the rule too."""
    # what a # before a number may still stand for: a pull request, a part of a page, a colour; and the local tracker's own numbers
    OTHER = re.compile(r'[Pp]ull request|pull_requests|"\(#%d\)" % n in x')
    OWN_NUMBERS = ("local_tracker.py", "issue_id.py", "build_screens.py", "check_ux_design.py")

    def lines(self):
        for at, _, names in os.walk(os.path.join(HERE, "..")):
            for name in names:
                if name.endswith(".py") and not name.startswith("test_") and name not in self.OWN_NUMBERS:
                    with open(os.path.join(at, name), encoding="utf-8") as fh:
                        for n, line in enumerate(fh, 1):
                            yield "%s:%d" % (name, n), line.rstrip()

    def test_no_message_puts_a_sign_before_an_issue(self):
        found = ["%s %s" % (at, line.strip()) for at, line in self.lines() if re.search(r"#%[sd]", line) and not self.OTHER.search(line)]
        self.assertEqual(found, [])

    def test_every_issue_option_reads_a_number_or_a_key(self):
        found = ["%s %s" % (at, line.strip()) for at, line in self.lines()
                 if re.search(r"""add_argument\(["']--issue["']""", line) and not re.search(r"type=(?:issue_id\.(?:argument|typed_text)|(?:wl\.)?an_issue\b)", line)]
        self.assertEqual(found, [])


class WhatIsMeant(Project):
    """Two cases a reviewer asked about."""

    def test_a_key_in_lower_case_counts_only_where_a_person_types_it(self):
        ids = issue_id.of(self.root)
        self.assertEqual((ids.value("pay-123"), ids.typed("pay-123 the link")), (KEY, KEY))
        # the tracker links a branch and a commit by the key in capitals, and `pay-2-people` is a plain name
        self.assertEqual((ids.in_branch("fix/pay-123-x"), ids.on_line("Issue: pay-123"), ids.named("pay-123")), (None, None, []))
        self.assertTrue(places.issue_dir("pay-123").endswith("/PAY-123"))

    def test_a_host_named_for_the_issues_too_keeps_its_numbers(self):
        self.write(".garura/core/config.yaml", "tracker:\n  platform: github\n  issues: github\ngithub:\n  owner: acme\n  name: clinic\n  project: PAY\n")
        self.assertIsNone(issue_id.of(self.root).project)
        self.assertEqual(tracker.read_config()["work"]["platform"], "github")


if __name__ == "__main__":
    unittest.main()
