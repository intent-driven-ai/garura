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
sys.path[:0] = [HERE, os.path.join(COMMANDS, "fix-work", "scripts"), os.path.join(COMMANDS, "review-work", "scripts"), os.path.join(COMMANDS, "merge-work", "scripts")]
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
REMOTE = subprocess.run(["git", "remote"], capture_output=True, text=True).stdout.split()[0]
branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
def sha(b): return subprocess.run(["git", "ls-remote", REMOTE, "refs/heads/" + b], capture_output=True, text=True).stdout[:40]
out, code = "", 0
if argv[:2] == ["mr", "create"]:
    n = len(data["mrs"]) + 1
    data["mrs"].append({"iid": n, "repo": repo, "title": opt("--title"), "description": opt("--description"), "state": "opened", "source_branch": branch,
                        "target_branch": opt("--target-branch"), "web_url": "https://gitlab.example.com/shop/%%s/-/merge_requests/%%d" %% (repo, n), "source_project_id": 1, "target_project_id": 1})
    out = data["mrs"][-1]["web_url"]
elif argv[:2] == ["mr", "view"]:
    ref = argv[2] if len(argv) > 2 and not argv[2].startswith("-") else branch
    found = [m for m in data["mrs"] if m["repo"] == repo and ref in (str(m["iid"]), m["source_branch"])]
    found = [m for m in found if m["state"] == "opened"] or found
    if found: out = json.dumps(dict({"sha": sha(found[-1]["source_branch"]), "detailed_merge_status": "mergeable"}, **found[-1]))
    else: sys.stderr.write("no open merge request available for %%s" %% ref); code = 1
elif argv[:2] == ["mr", "merge"]:
    m = [m for m in data["mrs"] if m["repo"] == repo and argv[2] in (str(m["iid"]), m["source_branch"])][-1]
    bare = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    git = lambda *a, **k: subprocess.run(["git", "-C", bare, *a], capture_output=True, text=True, **k).stdout.strip()
    tree = git("merge-tree", "--write-tree", m["target_branch"], m["source_branch"]).splitlines()[0]
    m["sha"], m["merge_commit_sha"], m["state"] = sha(m["source_branch"]), git("commit-tree", tree, "-p", m["target_branch"], "-m", m["title"]), "merged"
    m["squash_commit_sha"] = m["merge_commit_sha"]
    git("update-ref", "refs/heads/" + m["target_branch"], m["merge_commit_sha"])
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
        return json.loads((done.stdout.strip() or self.fail(done.stderr[-1500:])).splitlines()[-1])

    def glab(self):
        with open(self.kept, encoding="utf-8") as fh:
            return json.load(fh)

    def fixed(self, session, issue, repository):
        """/fix-work from the words typed to the commit, by its scripts."""
        folder, work = ".garura/project/issues/%s" % issue, ".garura/project/issues/%s/context/fix-work@%s" % (issue, repository)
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
            "scope": [{"file": "src/link.py", "change": "give it an hour"}], "sources": ["src/link.py:1"], "title": "a link ends", "approve": "A reset link ends after an hour.", "assumptions": [],
            "expectations": [{"id": "E1", "says": "A link of two hours is refused."}], "history": {"not_found": "It never ended."}, "approach": {"says": "It gets an age."}}))
        self.script(session, "_shared/analysis.py", "page", "--command", "fix-work", "--issue-dir", folder)
        self.script(session, "_shared/run_check.py", "stop", "--command", "fix-work", "--issue-dir", folder, "--answer", "yes, approved", "--code", repository)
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
                    "--work", work, "--tests-snapshot", work + "/tests-snapshot.json", "--out", work + "/checks/scope.json")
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

    def test_two_sessions_on_one_issue_keep_their_own_files_and_the_issue_waits_for_both(self):
        self.fixed("s1", "PAY-123", "web-app")
        self.fixed("s2", "PAY-123", "api")
        folder = os.path.join(self.home, ".garura/project/issues/PAY-123")
        self.assertEqual(sorted(n for n in os.listdir(os.path.join(folder, "context")) if n.startswith("fix-work")), ["fix-work@api", "fix-work@web-app"])
        self.assertEqual(sorted(n for n in os.listdir(os.path.join(folder, "checkpoint")) if n.startswith("fix-work")), ["fix-work@api.json", "fix-work@web-app.json"])
        self.assertEqual(self.script("s1", "_shared/where.py", "show", "--issue-dir", ".garura/project/issues/PAY-123")["waits"], ["api", "web-app"])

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
        folder, work = ".garura/project/issues/%s" % issue, ".garura/project/issues/%s/context/review-work@%s" % (issue, repository)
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
        self.assertIn("Next: /merge-work PAY-123, because the review approved the pull request.", view)
        self.assertIn("Tasks: none, because a fix has no plan.", view)
        self.assertIn("api: on fix/PAY-130", self.run_in("s9", "view-work/scripts/view.py", "current", "--issue", "PAY-130").stdout)
        self.assertIn("This session works on no issue yet", self.run_in("s9", "view-work/scripts/view.py", "current").stdout)
        # a finding typed afterwards is looked for on the request the home remembers
        self.assertIn("leaves nothing", self.script("s1", "fix-work/scripts/findings.py", "pick", "--typed", "fix it")["plain"])


class Merge(Review):
    """S21 of merge-work: with the code in a repository of its own."""

    def test_two_fixes_go_from_the_report_to_an_open_reviewed_request_on_the_host_of_each_repository(self):
        """Run once, in Review."""

    def merged(self, session, issue, folder, notes=()):
        """/merge-work of a reviewed fix, by its scripts."""
        work = folder + "/context/merge-work@web-app"
        began = self.script(session, "_shared/run_check.py", "start", "--command", "merge-work", "--issue", issue)
        self.assertEqual(began["repository"], "web-app")
        line = self.script(session, "merge-work/scripts/changelog.py", "line", "--issue-dir", folder)
        self.assertEqual((line["state"], line["why"]), ("none", "web-app keeps no changelog"))
        left = self.script(session, "merge-work/scripts/left_behind.py", "sort", "--issue-dir", folder, "--out", work + "/left.json")
        self.assertEqual((left["unsure"], sorted(left["work"])), ([], sorted(notes)))
        if left["work"]:
            self.script(session, "merge-work/scripts/left_behind.py", "commit", "--issue-dir", folder)
        self.script(session, "merge-work/scripts/left_behind.py", "check", "--issue-dir", folder, "--out", work + "/clean.json")
        need = self.script(session, "merge-work/scripts/ready_check.py", "need", "--issue-dir", folder, "--out", work + "/need.json")
        self.assertEqual(need["review"], False, need)
        pr = str(need["pr"])
        ready = self.script(session, "merge-work/scripts/ready_check.py", "check", "--pr", pr, "--issue-dir", folder, "--out", work + "/ready.json")
        self.assertTrue(ready["ready"], ready)
        plan = self.script(session, "merge-work/scripts/merge_run.py", "plan", "--pr", pr, "--issue-dir", folder)
        self.write(self.home, work + "/plan.json", json.dumps(plan))
        self.script(session, "merge-work/scripts/merge_run.py", "page", "--issue-dir", folder)
        with open(os.path.join(self.home, work, "stop-draft.md"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("lands on main of web-app as a squash merge", page)
        self.assertIn("with the copy it was built in", page)
        refused = self.script(session, "merge-work/scripts/merge_run.py", "merge", "--pr", pr, "--issue", issue, "--issue-dir", folder, want=1)
        self.assertIn("the person has not said yes", refused["plain"])  # and the real merge is with their yes
        with open(os.path.join(self.home, work, "run.json"), encoding="utf-8") as fh:
            run = json.load(fh)
        self.write(self.home, work + "/run.json", json.dumps(dict(run, stops=[{"answer": "yes, merge it", "by": "Dana", "on": "2026-12-25", "at": "2026-12-25T10:00:00"}])))
        done = self.script(session, "merge-work/scripts/merge_run.py", "merge", "--pr", pr, "--issue", issue, "--issue-dir", folder, want=1)  # Jira cannot be read here
        self.write(self.home, work + "/merge.json", json.dumps(done))
        self.assertTrue(done["merged"], done)
        self.assertTrue(done["remote_deleted"], done)
        return done

    def test_a_reviewed_fix_lands_its_copy_goes_and_the_work_can_go_on_later(self):
        folder, clone = ".garura/project/issues/PAY-123", os.path.join(self.top, "web-app")
        copy, _ = self.fixed("s1", "PAY-123", "web-app")
        self.reviewed("s1", "PAY-123", "web-app", copy)
        self.write(self.home, folder + "/evidence/later.md", "a note\n")
        self.write(self.home, "somebody-elses.md", "x\n")  # other work of the home is no business of this run
        done = self.merged("s1", "PAY-123", folder, [folder + "/evidence/later.md"])
        record = self.script("s1", "_shared/where.py", "show", "--issue-dir", folder)
        self.assertEqual((record["landed"]["merge"], record["landed"]["head"], record["waits"]), (done["merge_id"], self.git(copy, "rev-parse", "HEAD"), []))
        # the issue could not be closed, so the copy waits for the next run
        kept = self.script("s1", "merge-work/scripts/merge_run.py", "clear", "--issue-dir", folder, want=1)
        self.assertIn("stays until PAY-123 is closed", kept["plain"])
        self.write(self.home, folder + "/context/merge-work@web-app/merge.json", json.dumps(dict(done, closed_by="host")))
        self.write(self.home, folder + "/evidence/merge-work-20261225-1000.md", "# /merge-work\n")
        said = self.script("s1", "merge-work/scripts/merge_run.py", "record", "--issue-dir", folder, "--record", folder + "/evidence/merge-work-20261225-1000.md", "--issue", "PAY-123")
        self.assertTrue(said["ok"], said)
        gone = self.script("s1", "merge-work/scripts/merge_run.py", "clear", "--issue-dir", folder)
        self.assertTrue(gone["cleared"], gone)
        self.assertFalse(os.path.exists(copy))
        self.assertEqual(self.git(clone, "branch", "--format=%(refname:short)"), "main")
        self.assertEqual(self.git(clone, "status", "--porcelain", "--branch"), "## main...origin/main [behind 1]")  # its own branch was not moved
        self.assertNotIn(".garura", self.git(clone, "log", "--all", "--name-only", "--format="))
        self.assertEqual(self.git(self.home, "status", "--porcelain"), "?? somebody-elses.md")
        plan = [n["body"] for n in self.glab()["notes"] if "Rollback plan" in n["body"]]
        self.assertEqual(len(plan), 1)
        self.assertIn("In your clone of web-app, go to the newest base", plan[0])
        again = self.script("s1", "_shared/run_check.py", "start", "--command", "merge-work", "--issue", "PAY-123", want=2)
        self.assertIn("has landed, and its copy is gone", again["plain"])
        # the defect comes back: the same issue opens again on a new branch, from the base that holds the first fix
        cut = self.script("s1", "fix-work/scripts/fix_run.py", "branch", "--issue", "PAY-123", "--title", "The reset link never expires", "--cut", "--code", "web-app")
        self.assertEqual(cut["start_head"], done["merge_id"])
        now = self.script("s1", "_shared/where.py", "show", "--issue-dir", folder)
        self.assertEqual((now["landed"], now["request"], now["waits"], now["start"]), (None, None, ["web-app"], done["merge_id"]))
        self.assertEqual((now["landed_before"][0]["merge"], now["landed_before"][0]["request"]["number"]), (done["merge_id"], done["pr"]))
        # the host still shows the old request for a branch of that name: it is no landing of the new work
        self.write(copy, "src/link.py", "def lasts():\n    return 3\n")
        self.git(copy, "commit", "-qam", "fix: again")
        need = self.script("s1", "merge-work/scripts/ready_check.py", "need", "--issue-dir", folder)
        self.assertEqual((need["already_merged"], need["review"], need["pr"]), (False, True, None))
        for call in (["merge-work/scripts/ready_check.py", "check"], ["merge-work/scripts/merge_run.py", "merge"]):
            self.assertIn("landed other work", self.script("s1", *call, "--pr", str(done["pr"]), "--issue-dir", folder, want=2)["cannot_run"])
        self.assertEqual(self.script("s1", "_shared/where.py", "show", "--issue-dir", folder)["waits"], ["web-app"])


PLAN = """# Plan: A person resets a password

Source spec: .garura/product/product/
Issue: PAY-200

## Overview
A person asks for a link in the app, and the api sends it.

## Task 1: Send the link

**Delivers:** the api sends a link.
**Covers:** fn-reset/criterion-1
**Files likely touched:** src/link.py, tests/test_link.py
**Check:**
- [ ] Tests pass
**Depends on:** none
**Repository:** api

## Checkpoint: the api

- [ ] Tests pass
**Repository:** api

## Task 2: Ask for the link

**Delivers:** the app asks for it.
**Covers:** fn-reset/criterion-2
**Files likely touched:** src/link.py, tests/test_link.py
**Check:**
- [ ] Tests pass
**Depends on:** 1
**Repository:** web-app

## Checkpoint: the app

- [ ] Tests pass
**Repository:** web-app
"""
TODO = "# Tasks\n\n- [ ] Task 1: Send the link\n- [ ] Checkpoint: the api\n- [ ] Task 2: Ask for the link\n- [ ] Checkpoint: the app\n"


class Several(Team):
    """S24 of /shape-work, S20 of /build-work: one issue in two repositories, each with a session of its own."""

    def setUp(self):
        super().setUp()
        self.folder = ".garura/project/issues/PAY-200"
        self.write(self.home, self.folder + "/specs/plan.md", PLAN)
        self.write(self.home, self.folder + "/specs/todo.md", TODO)
        self.write(self.home, "somebody-elses.md", "x\n")
        self.assertTrue(self.script("p", "_shared/where.py", "commit", "--issue-dir", self.folder, "--message", "chore(plan): tasks for PAY-200")["committed"])
        done = self.run_in("p", "shape-work/scripts/resolve_issue.py", "mark-plan", "--issue", "PAY-200")  # Jira cannot be read here, and the record is kept first
        self.assertTrue(os.path.isfile(os.path.join(self.home, self.folder, "evidence/code/api.json")), done.stdout + done.stderr)

    def step(self, session, verb, *more, want=0):
        return self.script(session, "build-work/scripts/task_step.py", verb, "--issue-dir", self.folder, *more, want=want)

    def build(self, session, repository, task):
        """One task from its beginning to its commit, with the proofs its agents leave."""
        began = self.step(session, "begin", "--code", repository)
        self.assertEqual((began["next"]["id"], began["repository"]), (task, repository))
        copy, work = os.path.join(self.home, began["code"]), os.path.join(self.folder, "context/build-work@%s/task-%s" % (repository, task))
        self.write(copy, "tests/test_link.py", TEST)
        self.write(copy, "src/link.py", "def lasts():\n    return 1\n")
        for name in ("red", "green", "outside"):
            self.write(self.home, work + "/%s.json" % name, json.dumps({"ok": True, "tests_unchanged": True, "test_files": {"tests/test_link.py": "x"}}))
        return copy, self.step(session, "finish", "--task", task, "--message", "feat(link): a person gets a link", "--not-risky", "no secret is touched")

    def test_each_session_builds_its_own_tasks_and_waits_for_the_other_where_it_rests_on_it(self):
        self.assertIn("Which code repository", self.step("w", "begin", want=1)["plain"])
        waits = self.step("w", "begin", "--code", "web-app")
        self.assertEqual((waits["next"], waits["plain"]), (None, "Nothing can start: 2 waits on 1 of api."))
        self.assertFalse(os.path.isdir(os.path.join(self.home, ".garura/copies/PAY-200/web-app")))
        self.script("a", "_shared/run_check.py", "start", "--command", "build-work", "--issue-dir", self.folder, "--code", "api")
        api, done = self.build("a", "api", "1")
        self.assertEqual((done["committed"]["files"], done["open_left"]), (["src/link.py", "tests/test_link.py", self.folder + "/specs/todo.md"], 1), done)
        self.assertEqual(self.git(api, "log", "-1", "--format=%s|%(trailers:key=Issue,separator=%x20)").split("|"), ["feat(link): a person gets a link", "Issue: PAY-200"])
        self.assertEqual(self.git(api, "branch", "--show-current"), "feature/PAY-200-a-person-resets-a-password")
        self.assertEqual(self.git(api, "show", "--name-only", "--format=", "HEAD").split(), ["src/link.py", "tests/test_link.py"])
        self.assertEqual(self.git(self.home, "log", "-1", "--format=%s"), "chore(tasks): task 1 is done in api for PAY-200")
        self.script("w", "_shared/run_check.py", "start", "--command", "build-work", "--issue-dir", self.folder, "--code", "web-app")
        web, _ = self.build("w", "web-app", "2")
        self.assertNotEqual(api, web)
        self.assertEqual(self.git(self.home, "status", "--porcelain"), "?? somebody-elses.md")
        # a review, a landing and the view are each of one repository
        self.script("a", "_shared/where.py", "show", "--issue-dir", self.folder)
        ready = self.script("a", "review-work/scripts/precheck.py", "--issue-dir", self.folder, want=1)
        self.assertEqual((ready["tasks"], ready["open_tasks"]), (2, ["checkpoint-1"]))
        self.write(self.home, self.folder + "/specs/todo.md", TODO.replace("[ ] Checkpoint: the api", "[x] Checkpoint: the api").replace("[ ] Task 1", "[x] Task 1"))
        body = self.script("a", "review-work/scripts/pr_body.py", "--issue", "PAY-200", "--out", self.folder + "/context/build-work@api/body.md")
        self.assertEqual((body["tasks"], body["criteria"]), (["1", "checkpoint-1"], ["fn-reset/criterion-1"]))
        view = self.run_in("a", "view-work/scripts/view.py", "current").stdout
        for line in ("  - api: on feature/PAY-200-a-person-resets-a-password, not landed yet", "  - web-app: on feature/PAY-200-a-person-resets-a-password, 2 of its tasks open, not landed yet",
                     "PAY-200 --code api, because", "Task 2: Ask for the link (web-app)"):
            self.assertIn(line, view)

    def test_a_build_that_broke_off_goes_on_and_a_tick_the_home_refused_is_made_later(self):
        begun = self.step("a", "begin", "--code", "api")
        copy, work = os.path.join(self.home, begun["code"]), self.folder + "/context/build-work@api/task-1"
        self.write(copy, "src/link.py", "def lasts():\n    return 1\n")  # the session closed while its builder wrote
        self.assertTrue(self.script("a", "_shared/run_check.py", "start", "--command", "build-work", "--issue-dir", self.folder, "--code", "api")["ok"])
        self.assertTrue(self.step("a", "begin")["resumed"])
        for name in ("red", "green", "outside"):
            self.write(self.home, work + "/%s.json" % name, json.dumps({"ok": True, "tests_unchanged": True, "test_files": {}}))
        hook = os.path.join(self.home, ".git/hooks/pre-commit")
        self.write(self.home, ".git/hooks/pre-commit", "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        finish = ["finish", "--task", "1", "--message", "feat(link): a person gets a link", "--not-risky", "no secret is touched"]
        said = self.step("a", *finish, want=1)["plain"]
        self.assertIn("The code of task 1 is committed in api, and its tick is not.", said)
        with open(os.path.join(self.home, self.folder, "specs/todo.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), TODO)
        os.remove(hook)
        again = self.step("a", "begin")
        self.assertEqual((again["next"]["id"], again["code_committed"]), ("1", True))
        self.assertTrue(self.step("a", *finish)["ok"])
        self.assertEqual(self.git(copy, "rev-list", "--count", "main..HEAD"), "1")
        # a run of the second repository answers for its own tick alone
        self.script("w", "_shared/run_check.py", "start", "--command", "build-work", "--issue-dir", self.folder, "--code", "web-app")
        self.build("w", "web-app", "2")
        at, wrong = self.own_commit("w", "2")
        self.assertEqual((bool(at), wrong), (True, None))

    def own_commit(self, session, task):
        code = "import json, sys; sys.path.insert(0, %r); import run_check as rc; r = rc.Run('build-work', %r); c = next(v for v in vars(rc).values() if hasattr(v, 'own_commit')); "\
               "o = c.__new__(c); o.run = r; print(json.dumps(o.own_commit(%r)))" % (HERE, self.folder, task)
        done = subprocess.run([sys.executable, "-c", code], cwd=self.home, capture_output=True, text=True, env=dict(self.env, CLAUDE_CODE_SESSION_ID=session))
        self.assertEqual(done.returncode, 0, done.stderr[-800:])
        return json.loads(done.stdout)

    def test_what_landed_is_laid_out_to_be_checked_and_taken_away_again(self):
        self.script("a", "_shared/run_check.py", "start", "--command", "build-work", "--issue-dir", self.folder, "--code", "api")
        copy, _ = self.build("a", "api", "1")
        head = self.git(copy, "rev-parse", "HEAD")
        self.git(copy, "push", "-q", "origin", "HEAD:main")
        place = where.find(self.home, self.folder, where.setting(self.home), "api", "a")
        where.keep(place, landed={"head": head, "merge": head})
        where.clear(place)
        self.write(self.home, ".garura/product/arch/DESIGN.md", "## Tests\nTest command: `false`\nTest command (api): `python3 tests/test_link.py`\n")
        laid = self.script("a", "validate-work/scripts/lens_run.py", "checkout", "--issue-dir", self.folder)
        self.assertEqual((laid["repository"], laid["head"]), ("api", head))
        brief = self.script("a", "_shared/agent_brief.py", "--agent", "security-auditor", "--job", "audit", "--run", self.folder + "/context/validate-work", "--say", "check it")
        with open(os.path.join(self.home, brief["brief"]), encoding="utf-8") as fh:
            self.assertIn("What this work reads and checks is in `.garura/copies/PAY-200/api@landed/`", fh.read())
        plan = {"lenses": [{"lens": "own-tests", "run": True, "command": "python3 tests/test_link.py"}]}
        self.write(self.home, self.folder + "/context/validate-work@api/lens-plan.json", json.dumps(plan))
        own = self.script("a", "validate-work/scripts/own_tests.py", "--plan", self.folder + "/context/validate-work/lens-plan.json", "--out", self.folder + "/context/validate-work/own.json", "--issue-dir", self.folder)
        self.assertEqual((own["verdict"], own["passed"]), ("pass", 1))
        self.script("a", "validate-work/scripts/lens_run.py", "keep", "--issue-dir", self.folder, "--issue", "PAY-200")
        self.assertFalse(os.path.exists(os.path.join(self.home, laid["code"])))
        got = self.script("l", "learn-work/scripts/collect_lessons_input.py", "--issue", "PAY-200", "--issue-dir", self.folder)
        with open(os.path.join(self.home, self.folder, "context/learn-work/lessons-input.json"), encoding="utf-8") as fh:
            facts = json.load(fh)
        self.assertEqual([e["text"] for e in facts["evidence"] if e["kind"] == "commit"], ["feat(link): a person gets a link"], got)
        self.assertEqual(facts["finished"], [])  # web-app still waits, so /learn-work leaves no mark (#1303)
        with open(os.path.join(self.home, self.folder, "context/learn-work/change.diff"), encoding="utf-8") as fh:
            self.assertIn("# api\ndiff --git a/", fh.read())
        self.assertIn("Nothing of web-app has landed yet.", facts["problems"])


class Landing(Team):
    """What stands between a finished fix and its merge, in a repository whose remote is not called origin."""

    def setUp(self):
        super().setUp()
        self.clone, self.folder = os.path.join(self.top, "web-app"), ".garura/project/issues/PAY-123"
        self.write(self.clone, "CHANGELOG.md", "# Changelog\n\n## [Unreleased]\n")
        self.git(self.clone, "add", ".")
        self.git(self.clone, "commit", "-q", "-m", "docs: a changelog")
        self.git(self.clone, "push", "-q")
        self.git(self.clone, "remote", "rename", "origin", "upstream")
        self.copy, _ = self.fixed("s1", "PAY-123", "web-app")

    def left(self, verb, *more, want=0):
        return self.script("s1", "merge-work/scripts/left_behind.py", verb, "--issue-dir", self.folder, *more, want=want)

    def test_the_teams_changelog_gets_its_line_and_each_file_goes_where_it_belongs(self):
        self.write(self.home, self.folder + "/context/merge-work@web-app/x", "x\n")
        said = self.script("s1", "merge-work/scripts/changelog.py", "line", "--issue-dir", self.folder, "--base", "main")
        self.assertEqual((said["state"], said["line"].endswith("(PAY-123)")), ("written", True), said)
        self.write(self.copy, "src/link.py", "def lasts():\n    return 1  # one hour\n")
        self.write(self.copy, "scratch.txt", "mine\n")
        self.write(self.home, self.folder + "/evidence/note.md", "a note\n")
        sorted_ = self.left("sort", "--out", self.folder + "/context/merge-work@web-app/left.json")
        self.assertEqual(sorted(sorted_["work"]), [self.folder + "/evidence/note.md", "CHANGELOG.md", "src/link.py"])
        self.assertEqual([u["file"] for u in sorted_["unsure"]], ["scratch.txt"])
        self.left("commit")
        self.left("aside", "--files", "scratch.txt")
        self.assertTrue(self.left("check")["ok"])
        self.assertFalse(os.path.exists(os.path.join(self.copy, "scratch.txt")))
        self.assertTrue(self.left("back")["ok"])
        self.assertTrue(os.path.exists(os.path.join(self.copy, "scratch.txt")))
        self.assertEqual(self.git(self.copy, "log", "--format=%s", "-2").splitlines(), ["fix: the rest of the work's code (PAY-123)", "docs: the changelog of the work (PAY-123)"])
        self.assertIn("docs(runs): the run records (PAY-123)", self.git(self.home, "log", "--format=%s", "-1"))
        self.assertEqual(self.git(self.copy, "log", "-3", "--name-only", "--format=", "--", ".garura"), "")
        kept = self.script("s1", "_shared/where.py", "show", "--issue-dir", self.folder)
        self.assertEqual((len(kept["commits"]), self.git(self.home, "status", "--porcelain")), (3, ""))
        self.assertIn(self.git(self.copy, "rev-parse", "HEAD"), kept["commits"])

    def test_a_changelog_that_leads_elsewhere_is_never_written(self):
        os.remove(os.path.join(self.copy, "CHANGELOG.md"))
        os.symlink("../../../core/config.yaml", os.path.join(self.copy, "CHANGELOG.md"))
        self.assertIn("a link to another file", self.script("s1", "merge-work/scripts/changelog.py", "line", "--issue-dir", self.folder, "--base", "main", want=1)["plain"])

    def test_a_secret_in_the_copy_stops_and_a_change_nobody_here_made_does_too(self):
        self.write(self.copy, ".env", "TOKEN=abc\n")
        self.assertEqual([s["file"] for s in self.left("sort", want=1)["secret"]], [".env"])
        self.assertIn("changes this work did not make: .env", self.script("s1", "_shared/run_check.py", "start", "--command", "merge-work", "--issue", "PAY-123", want=2)["plain"])

    def test_a_base_that_moved_on_is_brought_in_and_pushed_to_the_right_remote(self):
        self.git(self.copy, "push", "-q", "upstream", "HEAD")
        subprocess.run(["glab", "mr", "create", "--title", "x", "--description", "y", "--target-branch", "main"], cwd=self.copy, env=self.env, check=True, capture_output=True)
        self.write(self.clone, "README.md", "newer\n")
        self.git(self.clone, "commit", "-qam", "docs: newer")
        self.git(self.clone, "push", "-q", "upstream", "main")
        check = self.script("s1", "merge-work/scripts/ready_check.py", "check", "--pr", "1", "--issue-dir", self.folder, want=1)
        self.assertTrue(check["behind"])
        self.assertTrue(self.script("s1", "merge-work/scripts/ready_check.py", "update", "--pr", "1", "--issue-dir", self.folder)["updated"])
        self.assertEqual(self.git(self.copy, "ls-remote", "upstream", "refs/heads/fix/PAY-123-the-reset-link-never-expires")[:40], self.git(self.copy, "rev-parse", "HEAD"))
        self.assertFalse(self.script("s1", "merge-work/scripts/ready_check.py", "check", "--pr", "1", "--issue-dir", self.folder, want=1)["behind"])


class Accepted(unittest.TestCase):
    def test_what_was_accepted_in_one_repository_says_nothing_of_a_request_with_the_same_number_in_another(self):
        import review_record as rr
        text = "\n".join(rr.pack("accepted", {"pr": 1, "at": "2026-12-2%d" % n, "by": "Dana", "why": "x", "repository": name, "findings": [{"id": "F1", "what": "x", "file": "a", "line": 1}]})
                         for n, name in enumerate(("web-app", "api")))
        self.assertEqual([a["repository"] for a in rr.acceptances(text=text, repository="api")], ["api"])
        self.assertEqual(rr.standing(rr.acceptances(text=text.split("\n")[0], repository="api"), 1), {})
        self.assertEqual([rr.owed_line(r).split(",")[0] for r in rr.owed(rr.acceptances(text=text))], ["F1 in web-app", "F1 in api"])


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
        ns = argparse.Namespace(home=self.root, issue_dir=".garura/project/issues/12", place=where.Place(self.root, self.root))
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
