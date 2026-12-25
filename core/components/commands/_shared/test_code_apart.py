#!/usr/bin/env python3
"""One team, its home and its two code repositories: each command run through as a person would, with nothing steered by hand (#1206).

The home, the clones of web-app and api beside it, their hosts, and a made-up GitLab (a program named glab) that keeps its merge
requests in a file. Every step is the command's own script, started in the home as the command starts it.

    python3 test_code_apart.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(COMMANDS, "fix-work", "scripts"), os.path.join(COMMANDS, "review-work", "scripts")]
import where  # noqa: E402

WHO = {"GIT_AUTHOR_NAME": "Dana", "GIT_AUTHOR_EMAIL": "dana@example.com", "GIT_COMMITTER_NAME": "Dana", "GIT_COMMITTER_EMAIL": "dana@example.com"}
CONFIG = """tracker:
  platform: gitlab
  issues: jira
gitlab:
  host: gitlab.example.com
  owner: shop
  name: home
jira:
  site: https://shop.atlassian.net
  project: PAY
code:
  web-app:
    path: ../web-app
    remote: %(host)s/web-app.git
    platform: gitlab
    base: main
  api:
    path: ../api
    remote: %(host)s/api.git
    platform: gitlab
"""
GLAB = r'''#!%s
import json, os, subprocess, sys
FILE, argv = %r, sys.argv[1:]
data = json.load(open(FILE)) if os.path.exists(FILE) else {"calls": [], "mrs": [], "notes": []}
here = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
repo = os.path.basename(here)
data["calls"].append([repo] + argv)
opt = lambda name: argv[argv.index(name) + 1] if name in argv else None
branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
def sha(b): return subprocess.run(["git", "ls-remote", "origin", "refs/heads/" + b], capture_output=True, text=True).stdout[:40]
out, code = "", 0
if argv[:2] == ["mr", "create"]:
    n = len(data["mrs"]) + 1
    data["mrs"].append({"iid": n, "repo": repo, "title": opt("--title"), "description": opt("--description"), "state": "opened", "source_branch": branch,
                        "target_branch": opt("--target-branch"), "web_url": "https://gitlab.example.com/shop/%%s/-/merge_requests/%%d" %% (repo, n), "source_project_id": 1, "target_project_id": 1})
    out = data["mrs"][-1]["web_url"]
elif argv[:2] == ["mr", "view"]:
    ref = argv[2] if len(argv) > 2 and not argv[2].startswith("-") else branch
    found = [m for m in data["mrs"] if m["repo"] == repo and ref in (str(m["iid"]), m["source_branch"])]
    if found: out = json.dumps(dict(found[-1], sha=sha(found[-1]["source_branch"]), detailed_merge_status="mergeable"))
    else: sys.stderr.write("no open merge request available for %%s" %% ref); code = 1
elif argv[:2] == ["mr", "note"]:
    data["notes"].append({"mr": argv[2], "repo": repo, "body": opt("--message"), "author": {"id": 7, "username": "dana"}, "created_at": "2026-12-24T10:00:00Z"})
elif argv[0] == "api" and "/notes" in argv[1]:
    out = json.dumps([x for x in data["notes"] if "/merge_requests/%%s/" %% x["mr"] in argv[1]] if "page=1" in argv[1] else [])
elif argv[0] == "api" and "/members/" in argv[1]:
    out = json.dumps({"access_level": 40, "state": "active"})
elif argv[0] == "api":
    out = "[]"
json.dump(data, open(FILE, "w"))
print(out); sys.exit(code)
'''
TEST = "import sys, os\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))\nimport link\nassert link.lasts() == 1, 'the link lasts %s hours' % link.lasts()\nprint('1 passed')\n"


class Team(unittest.TestCase):
    def setUp(self):
        self.top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.top, ignore_errors=True)
        self.home, self.host = os.path.join(self.top, "home"), os.path.join(self.top, "gitlab")
        os.makedirs(os.path.join(self.top, "bin"))
        self.kept = os.path.join(self.top, "glab.json")
        glab = os.path.join(self.top, "bin", "glab")
        with open(glab, "w", encoding="utf-8") as fh:
            fh.write(GLAB % (sys.executable, self.kept))
        os.chmod(glab, 0o755)
        for name in ("acli", "gh"):  # the real ones are never reached; Jira cannot be read here, and the rest goes on
            with open(os.path.join(self.top, "bin", name), "w", encoding="utf-8") as fh:
                fh.write("#!/bin/sh\necho 'not signed in' >&2\nexit 1\n")
            os.chmod(os.path.join(self.top, "bin", name), 0o755)
        self.env = dict(os.environ, HOME=os.path.join(self.top, "person"), CLAUDE_CONFIG_DIR=os.path.join(self.top, "claude"), PATH=os.path.join(self.top, "bin") + os.pathsep + os.environ["PATH"], **WHO)
        for name in ("web-app", "api"):
            bare, clone = os.path.join(self.host, name + ".git"), os.path.join(self.top, name)
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", bare], check=True)
            subprocess.run(["git", "clone", "-q", bare, clone], check=True, capture_output=True)
            self.git(clone, "checkout", "-q", "-B", "main")
            self.write(clone, "src/link.py", "def lasts():\n    return 0\n")
            self.write(clone, "README.md", "# %s\n" % name)
            self.write(clone, ".gitignore", "__pycache__/\n")
            self.git(clone, "add", ".")
            self.git(clone, "commit", "-q", "-m", "feat: start")
            self.git(clone, "push", "-q", "-u", "origin", "main")
        os.makedirs(self.home)
        self.git(self.home, "init", "-q", "-b", "main")
        self.write(self.home, ".garura/core/config.yaml", CONFIG % {"host": self.host})
        shutil.copytree(os.path.join(COMMANDS, "..", "..", "tools", "context"), os.path.join(self.home, ".garura/core/tools/context"),
                        ignore=shutil.ignore_patterns("test_*", "__pycache__"))
        self.write(self.home, ".gitignore", ".garura/core/tools/\n.garura/project/issues/*/context/\n.garura/project/issues/*/checkpoint/\n")
        self.git(self.home, "add", ".")
        self.git(self.home, "commit", "-q", "-m", "chore: the home")

    def git(self, at, *args):
        return subprocess.run(["git", "-C", at, *args], check=True, capture_output=True, text=True, env=dict(os.environ, **WHO)).stdout.strip()

    def write(self, at, rel, text):
        path = os.path.join(at, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_in(self, session, script, *args):
        path = os.path.join(COMMANDS, script) if not script.startswith("skills/") else os.path.join(os.path.dirname(COMMANDS), script)
        return subprocess.run([sys.executable, path, *args], cwd=self.home, capture_output=True, text=True, env=dict(self.env, CLAUDE_CODE_SESSION_ID=session))

    def script(self, session, script, *args, want=0):
        done = self.run_in(session, script, *args)
        self.assertEqual(done.returncode, want, "%s %s\n%s\n%s" % (script, args, done.stdout, done.stderr[-1500:]))
        return json.loads(done.stdout.strip().splitlines()[-1])

    def glab(self):
        with open(self.kept, encoding="utf-8") as fh:
            return json.load(fh)

    def fixed(self, session, issue, repository):
        """/fix-work from the words typed to the commit, by its scripts."""
        folder, work = ".garura/project/issues/%s" % issue, ".garura/project/issues/%s/context/fix-work" % issue
        typed = "%s the reset link never expires" % issue
        self.assertEqual(self.script(session, "fix-work/scripts/findings.py", "pick", "--typed", typed)["findings"], [])
        self.assertEqual(self.script(session, "fix-work/scripts/fix_run.py", "issue", "--typed", typed)["issue"], issue)
        self.write(self.home, work + "/report.md", "The reset link never expires.\n")
        began = self.script(session, "_shared/run_check.py", "start", "--command", "fix-work", "--issue-dir", folder, "--code", repository)
        self.assertEqual((began["repository"], began["code"]), (repository, None))
        cut = self.script(session, "fix-work/scripts/fix_run.py", "branch", "--issue", issue, "--title", "The reset link never expires", "--cut", "--code", repository)
        copy = os.path.join(self.home, ".garura/copies/%s/%s" % (issue, repository))
        self.assertEqual((os.path.join(self.home, cut["code"]), cut["branch"]), (copy, "fix/%s-the-reset-link-never-expires" % issue))
        head = cut["start_head"]
        self.write(self.home, work + "/analysis.json", json.dumps({"outcome": "fix", "summary": "The link has no end.", "reproduction": {
            "steps": ["ask for a link"], "command": "python3 tests/test_link.py", "reproduced": True, "seen": "it lasts for ever", "expected": "it ends after an hour"},
            "location": {"file": "src/link.py"}, "cause": {"what": "the age of the link is never set", "why": "lasts() gives back nothing useful"},
            "scope": [{"file": "src/link.py", "change": "give it an hour"}], "sources": ["src/link.py:1"], "feature": {"id": None, "why": "no model"}}))
        self.write(self.home, work + "/parts/tests.md", "## Steps\nx\n")
        self.write(self.home, work + "/parts/builder.md", "The cause: src/link.py gives no age.\n")
        brief = self.script(session, "_shared/agent_brief.py", "--agent", "code-builder", "--job", "fix", "--run", work, "--input", "the cause and the scope=" + work + "/parts/builder.md")
        with open(os.path.join(self.home, brief["brief"]), encoding="utf-8") as fh:
            self.assertIn("Its copy for this work is `.garura/copies/%s/%s/`" % (issue, repository), fh.read())
        self.write(copy, "tests/test_link.py", TEST)
        red = ["--cmd", "python3 tests/test_link.py", "--log", work + "/checks/red.log", "--out", work + "/checks/red.json", "--issue-dir", folder]
        self.script(session, "fix-work/scripts/run_tests.py", "--expect", "fail", *red)
        self.script(session, "fix-work/scripts/check_scope.py", "snapshot", "--files", "tests/test_link.py", "--out", work + "/tests-snapshot.json", "--issue-dir", folder)
        self.write(copy, "src/link.py", "def lasts():\n    return 1  # hour\n")
        self.script(session, "fix-work/scripts/run_tests.py", "--expect", "pass", *red)
        self.script(session, "fix-work/scripts/check_scope.py", "check", "--analysis", work + "/analysis.json", "--start-head", head, "--issue", issue,
                    "--tests-snapshot", work + "/tests-snapshot.json", "--out", work + "/checks/scope.json")
        self.script(session, "_shared/floor_guard.py", "--start-head", head, "--bar", "fixed", "--out", work + "/checks/floor.json", "--issue-dir", folder)
        picked = self.script(session, "_shared/pick_tests.py", "--base", head, "--test-command", "python3", "--out", work + "/checks/test-scope.json", "--issue-dir", folder)
        self.assertEqual(picked["tests"], ["tests/test_link.py"])
        self.write(self.home, folder + "/evidence/fix-work-20261224-1000.md", "# /fix-work\n")
        done = self.script(session, "fix-work/scripts/fix_run.py", "commit", "--issue", issue, "--subject", "fix(link): a reset link ends after an hour",
                           "--analysis", work + "/analysis.json", "--files", "tests/test_link.py", "src/link.py", folder + "/evidence/fix-work-20261224-1000.md")
        self.assertEqual(done["still_changed"], [])
        self.assertTrue(done["home"])
        self.script(session, "fix-work/scripts/fix_run.py", "check-commit", "--start-head", head, "--issue", issue, "--tests", "tests/test_link.py", "--scope", "src/link.py")
        return copy, head


class Fix(Team):
    def test_two_executors_each_fix_a_defect_in_a_repository_of_their_own(self):
        web, _ = self.fixed("s1", "PAY-123", "web-app")
        self.write(web, "half-done.py", "x\n")  # while the first goes on in its copy, the second is judged by its own changes alone
        api, _ = self.fixed("s2", "PAY-130", "api")
        for copy, issue in ((web, "PAY-123"), (api, "PAY-130")):
            self.assertEqual(self.git(copy, "log", "-1", "--format=%s%n%(trailers:key=Issue)"), "fix(link): a reset link ends after an hour\nIssue: %s" % issue)
            self.assertEqual(self.git(copy, "show", "--name-only", "--format=", "HEAD").split(), ["src/link.py", "tests/test_link.py"])
        self.assertEqual(self.git(self.home, "status", "--porcelain"), "")
        self.assertEqual(self.git(self.home, "log", "--format=%s", "-2").splitlines(), ["docs(runs): fix-work run for PAY-130", "docs(runs): fix-work run for PAY-123"])
        for name in ("web-app", "api"):
            self.assertEqual(self.git(os.path.join(self.top, name), "status", "--porcelain", "--branch"), "## main...origin/main")

    def test_what_an_agent_staged_by_itself_never_goes_into_the_teams_commit(self):
        copy, _ = self.fixed("s1", "PAY-123", "web-app")
        self.write(copy, ".garura/notes.md", "x\n")
        self.git(copy, "add", "-f", ".garura/notes.md")
        self.write(copy, "src/link.py", "def lasts():\n    return 2  # hours\n")
        self.write(self.home, ".garura/install-manifest.json", json.dumps({"record": {"components": [".claude/skills/fix-work"]}}))
        self.write(copy, ".claude/skills/fix-work/SKILL.md", "x\n")
        self.assertIn("holds files of Garura", self.script("s1", "fix-work/scripts/fix_run.py", "commit", "--issue", "PAY-123", "--subject", "fix: x", "--files", "src/link.py",
                                                           ".claude/skills/fix-work/SKILL.md", want=1)["plain"])
        self.write(self.home, ".garura/project/issues/PAY-9/evidence/other.md", "another executor's\n")
        self.assertIn("is a folder", self.script("s1", "fix-work/scripts/fix_run.py", "commit", "--issue", "PAY-123", "--subject", "fix: x", "--files", "src", want=1)["plain"])
        self.script("s1", "fix-work/scripts/fix_run.py", "commit", "--issue", "PAY-123", "--subject", "fix(link): two hours", "--files", "src/link.py")
        self.assertEqual(self.git(copy, "show", "--name-only", "--format=", "HEAD"), "src/link.py")
        self.assertIn(".garura/project/issues/PAY-9/evidence/other.md", self.git(self.home, "status", "--porcelain", "-uall"))  # nobody committed it for them
        self.git(copy, "commit", "-q", "-m", "chore: by hand")  # and one that is committed by hand is never pushed
        said = self.run_in("s1", "skills/open-pr/scripts/open_pr.py", "push").stdout
        self.assertIn("The commits of this branch hold files of Garura: .garura/notes.md", said)
        self.assertIn("no issue yet", self.run_in("s7", "fix-work/scripts/findings.py", "pick", "--typed", "fix F1").stdout)  # never a new defect

    def test_a_second_repository_for_one_issue_says_that_it_is_not_built_yet(self):
        self.fixed("s1", "PAY-123", "web-app")
        said = self.script("s2", "_shared/run_check.py", "start", "--command", "fix-work", "--issue", "PAY-123", "--code", "api", want=2)["plain"]
        self.assertIn("PAY-123 is at work in web-app", said)

    def test_the_line_that_sets_a_copy_up_is_shown_first_and_runs_after_a_yes(self):
        with open(os.path.join(self.home, ".garura/core/config.yaml"), encoding="utf-8") as fh:
            self.write(self.home, ".garura/core/config.yaml", fh.read().replace("    base: main\n", "    base: main\n    setup: touch ready\n"))
        cut = ["branch", "--issue", "PAY-123", "--title", "x", "--cut", "--code", "web-app"]
        said = self.script("s1", "fix-work/scripts/fix_run.py", *cut, want=1)
        self.assertEqual(said["needs"], "setup-yes")
        self.assertIn("touch ready", said["show"])
        record = os.path.join(self.top, "claude/projects/home/s1.jsonl")
        self.assertIn("cannot be read", self.run_in("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", "yes").stdout)

        def types(words, at):
            self.write(os.path.dirname(record), "s1.jsonl", json.dumps({"type": "user", "timestamp": at, "message": {"role": "user", "content": words}}) + "\n")
        types("yes, run it", "2020-01-01T00:00:00.000Z")  # typed before the line was shown
        self.assertEqual(self.script("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", "yes, run it", want=1)["needs"], "setup-yes")
        types("no, wait", "2999-01-01T00:00:00.000Z")
        for words in ("no, wait", "yes, run it", "wait"):  # a no, words nobody typed, and a part of a message
            self.assertEqual(self.script("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", words, want=1)["needs"], "setup-yes")
        types("yes, run it", "2999-01-01T00:00:00.000Z")
        # the set-up left a file git does not ignore: the fix does not start on it, and says so
        said = self.script("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", "yes, run it", want=1)
        self.assertIn("ready", said["plain"])


class Review(Team):
    def reviewed(self, session, issue, repository, copy):
        """/review-work of a fix, by its scripts, with the reviewers' answers made up."""
        folder, work = ".garura/project/issues/%s" % issue, ".garura/project/issues/%s/context/review-work" % issue
        self.script(session, "_shared/run_check.py", "start", "--command", "review-work", "--issue", issue)
        ready = self.script(session, "review-work/scripts/precheck.py", "--issue-dir", folder)
        self.assertEqual((ready["base"], ready["ahead"], ready["fix"], ready["branch"]), ("main", 1, True, "fix/%s-the-reset-link-never-expires" % issue))
        self.script(session, "review-work/scripts/self_review.py", "--merge-base", ready["merge_base"], "--issue", issue, "--out", work + "/self-review.md")
        body = self.script(session, "review-work/scripts/pr_body.py", "--issue", issue, "--merge-base", ready["merge_base"], "--self-review", work + "/self-review.md",
                           "--out", work + "/pr-body.md")
        self.assertEqual(body["title"], "A reset link ends after an hour (%s)" % issue)
        pr = self.script(session, "review-work/scripts/review_run.py", "open", "--issue-dir", folder, "--title", body["title"], "--base", ready["base"], "--body-file", work + "/pr-body.md")
        self.assertEqual((pr["pushed"], pr["action"]), (True, "opened"))
        depth = ["--depth-file", work + "/depth.json"]
        got = self.script(session, "review-work/scripts/reviewer_inputs.py", "--merge-base", ready["merge_base"], "--criteria", "", "--pr", str(pr["number"]), "--issue-dir", folder,
                          *depth, "--out-dir", work + "/inputs")
        self.assertEqual(got["touched"], 2)
        with open(os.path.join(self.home, work, "inputs/inputs.json"), encoding="utf-8") as fh:
            inputs = json.load(fh)
        with open(os.path.join(self.home, inputs["defect"]), encoding="utf-8") as fh:
            self.assertIn("The reset link never expires.", fh.read())
        self.script(session, "_shared/floor_guard.py", "--base", ready["merge_base"], "--out", work + "/floor.json", "--issue-dir", folder)
        for name, form in (("code", {"reviewer": "code-reviewer", "findings": [], "scan": [], "earlier": []}),
                           ("security", {"reviewer": "security-auditor", "lens": "security", "findings": [], "scan": [], "earlier": [], "not_checked": [], "tools_run": []}),
                           ("coverage", {"reviewer": "coverage-reviewer", "findings": [], "scan": [], "earlier": [], "criteria": []})):
            self.write(self.home, work + "/%s.json" % name, json.dumps(form))
        self.write(self.home, work + "/scan/findings.json", '{"findings": []}')
        said = self.script(session, "review-work/scripts/merge_findings.py", "merge", *[x for n in ("code", "security", "coverage", "floor") for x in ("--" + n, work + "/%s.json" % n)],
                           "--floor-exit", "0", "--quality", work + "/scan/findings.json", "--criteria", "", "--inputs", work + "/inputs/inputs.json", "--issue", issue, "--head", ready["head"],
                           "--reviewer-model", "sonnet", "--builder-model", "opus", *depth, "--out", work + "/review.json", "--comment-out", work + "/comment.md")
        self.assertEqual(said["verdict"], "approve")
        self.script(session, "review-work/scripts/merge_findings.py", "post", "--comment", work + "/comment.md", "--head", ready["head"], "--pr", str(pr["number"]),
                    "--status", folder + "/checkpoint/review-work.json", "--issue-dir", folder)
        self.write(self.home, folder + "/evidence/review-work-20261224-1100.md", "# /review-work\n")
        self.assertTrue(self.script(session, "review-work/scripts/review_run.py", "keep", "--issue-dir", folder, "--issue", issue)["committed"])
        return pr

    def test_two_fixes_go_from_the_report_to_an_open_reviewed_request_on_the_host_of_each_repository(self):
        web, _ = self.fixed("s1", "PAY-123", "web-app")
        api, _ = self.fixed("s2", "PAY-130", "api")
        first, second = self.reviewed("s1", "PAY-123", "web-app", web), self.reviewed("s2", "PAY-130", "api", api)
        said = self.glab()
        self.assertEqual([(m["repo"], m["source_branch"], m["target_branch"], m["description"].strip().splitlines()[-1]) for m in said["mrs"]],
                         [("web-app", "fix/PAY-123-the-reset-link-never-expires", "main", "Issue: PAY-123"), ("api", "fix/PAY-130-the-reset-link-never-expires", "main", "Issue: PAY-130")])
        self.assertEqual([(n["repo"], "## Review: approved" in n["body"]) for n in said["notes"]], [("web-app", True), ("api", True)])
        self.assertTrue(all(c[0] in ("web-app", "api") for c in said["calls"] if c[1] == "mr"), said["calls"])  # nothing was asked from the home
        for issue, name, pr in (("PAY-123", "web-app", first), ("PAY-130", "api", second)):
            with open(os.path.join(self.home, ".garura/project/issues/%s/evidence/code/%s.json" % (issue, name)), encoding="utf-8") as fh:
                self.assertEqual(json.load(fh)["request"]["number"], pr["number"])
        self.assertEqual(self.git(self.home, "status", "--porcelain"), "")
        for name in ("web-app", "api"):  # no file of Garura is anywhere in the team's history, and its folder is as it was
            every = self.git(os.path.join(self.top, name), "log", "--all", "--name-only", "--format=")
            self.assertNotIn(".garura", every)
            self.assertEqual(self.git(os.path.join(self.top, name), "status", "--porcelain", "--branch"), "## main...origin/main")
        view = self.run_in("s1", "view-work/scripts/view.py", "current").stdout
        self.assertIn("  - web-app: on fix/PAY-123-the-reset-link-never-expires, request https://gitlab.example.com/shop/web-app/-/merge_requests/1, not landed yet", view)
        self.assertIn("Pull request: #1, open, approved.", view)
        self.assertIn("Next: nothing, because the review approved the pull request; /merge-work cannot work yet on code outside the home.", view)
        self.assertIn("Tasks: none, because a fix has no plan.", view)
        self.assertIn("api: on fix/PAY-130", self.run_in("s9", "view-work/scripts/view.py", "current", "--issue", "PAY-130").stdout)
        self.assertIn("This session works on no issue yet", self.run_in("s9", "view-work/scripts/view.py", "current").stdout)
        # a finding typed afterwards is looked for on the request the home remembers
        self.assertIn("leaves nothing", self.script("s1", "fix-work/scripts/findings.py", "pick", "--typed", "fix it")["plain"])


class Parts(unittest.TestCase):
    """The small parts, with no git and no program."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def test_the_reported_defect_is_kept_when_a_finding_takes_its_place(self):
        import findings
        work = os.path.join(self.root, "fix-work")
        self.write("fix-work/report.md", "The link never expires.\n")
        self.write("fix-work/analysis.json", '{"feature": {"id": "fn-reset"}}')
        findings.keep_the_defect(work)
        self.write("fix-work/report.md", "# F1 (Required), from the review of pull request #7\n\nx\n")
        findings.keep_the_defect(work)  # a second finding does not take the first one for the defect
        with open(os.path.join(work, "defect.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "The link never expires.\n")
        self.assertTrue(os.path.isfile(os.path.join(work, "defect-analysis.json")))

    def test_the_promise_a_defect_broke_is_the_one_criterion_the_fix_claims(self):
        import pr_body
        self.write("product/_index.yaml", "features:\n- id: fn-reset\n  page: reset.md\n")
        self.write("product/reset.md", "# Feature\n\n## Expectation\n- Rules:\n  - A link is a link [1]\n- Acceptance criteria:\n  - Given a link, then it is sent [1]\n"
                                       "  - Given a link, when an hour is over, then it ends [2] (proven by [3])\n  - Must never: an old link works [1]\n")
        product = os.path.join(self.root, "product")
        said = lambda c, f="fn-reset": pr_body.claimed(product, {"id": f, "criterion": c})  # noqa: E731
        self.assertEqual(said("Given a link, when an hour is over, then it ends"), ["fn-reset/criterion-2"])
        self.assertEqual(said("Must never: an old link works"), ["fn-reset/never-1"])
        self.assertEqual((said("something else"), said(""), said("x", "fn-none")), ([], [], []))

    def test_a_title_keeps_its_own_brackets_and_loses_only_the_id(self):
        import re
        import pr_body
        with mock.patch.object(pr_body.subprocess, "run") as run:
            for subject, title in (("fix: stop the loop in renew()", "Stop the loop in renew()"), ("fix(link): one hour (F3, #12)", "One hour"), ("fix(link): one hour (F3)", "One hour"),
                                   ("fix(link): one hour (PAY-123)", "One hour")):
                run.return_value = mock.Mock(stdout=subject + "\x1f\x1e")
                with mock.patch.object(pr_body.issue_name, "said", return_value=""):
                    self.assertEqual(re.sub(r"\s+$", "", pr_body.of_a_fix(self.root, self.root, "b", "12", ".garura/project/issues/12")["title"]), title)

    def place(self, issue="12", remote="https://gitlab.example.com/shop/web.git"):
        return where.Place(self.root, self.root, ".garura/project/issues/%s" % issue, "web", {"path": "../web", "platform": "gitlab", "remote": remote}, "s1")

    def test_a_local_number_reaches_neither_the_title_nor_the_body_of_the_teams_request(self):
        import pr_body
        self.write(".garura/core/config.yaml", "tracker:\n  platform: local\n")
        with mock.patch.object(pr_body.subprocess, "run", return_value=mock.Mock(stdout="fix(link): one hour\x1f\x1e")):
            said = pr_body.of_a_fix(self.root, self.root, "b", "12", ".garura/project/issues/12", place=self.place())
        self.assertEqual(said["title"], "One hour")
        self.assertNotIn("12", said["body_text"])
        plan = "# Plan: Reset link\n\nIssue: #12\n\n## Task 1: x\n\n**Covers:** setup\n"
        said = pr_body.build(plan, "- [x] Task 1: x\n", "12", home=self.root, place=self.place())
        self.assertEqual((said["title"], "#12" in said["body_text"]), ("Reset link", False))

    def test_the_changes_of_a_run_apart_are_those_of_its_copy_and_the_pages_its_agents_wrote(self):
        import handoff
        self.write("copy/src/a.py", "x\n")
        self.write(".garura/product/product/shop/README.md", "x\n")
        place = self.place()
        place.code = os.path.join(self.root, "copy")
        run = mock.Mock(root=self.root, place=place, data={"sessions": ["s1"]})
        with mock.patch.object(where, "changed", return_value=["src/a.py", "src/gone.py"]), mock.patch.object(handoff, "written_in_home", return_value={".garura/product/product/shop/README.md", "notes.md"}):
            self.assertEqual(handoff.changed_since(run, 0), ["src/a.py", ".garura/product/product/shop/README.md"])

    def test_a_push_goes_to_the_remote_that_is_set_and_not_to_origin(self):
        sys.path.insert(0, os.path.join(os.path.dirname(COMMANDS), "skills", "open-pr", "scripts"))
        import open_pr
        asked = []
        open_pr.push(lambda argv: asked.append(argv) or (0, "", ""), "upstream")
        self.assertEqual(asked[-1], ["git", "push", "-u", "upstream", "HEAD"])

    def test_with_no_notes_of_the_fix_here_the_defect_is_the_issues_own_text(self):
        import argparse
        import reviewer_inputs
        client = mock.Mock()
        client.view_issue.return_value = {"title": "The link never expires", "body": "It should end."}
        ns = argparse.Namespace(home=self.root, issue_dir=".garura/project/issues/12")
        self.assertEqual(reviewer_inputs.defect_of(ns, client), "# The link never expires\n\nIt should end.\n")

    def test_a_page_of_the_home_is_blamed_on_a_run_only_when_its_own_agents_changed_it(self):
        import handoff
        self.write(".garura/product/arch/shop/CONSTRAINTS.md", "80\n")
        self.write(".garura/product/product/shop/README.md", "x\n")
        run = mock.Mock(root=self.root, data={"home_pages": handoff.home_pages(self.root), "sessions": ["s1"]})
        self.write(".garura/product/arch/shop/CONSTRAINTS.md", "60\n")
        self.write(".garura/product/product/shop/README.md", "y\n")
        agent = mock.Mock(wrote=[], commands=["sed -i '' s/80/60/ .garura/product/arch/shop/CONSTRAINTS.md", "cat .garura/product/product/shop/README.md"])
        with mock.patch("session_reads.Session", return_value=mock.Mock(agents=[agent], main=[])):
            self.assertEqual(handoff.pages_changed(run), ([".garura/product/arch/shop/CONSTRAINTS.md"], [".garura/product/product/shop/README.md"]))


if __name__ == "__main__":
    unittest.main()
