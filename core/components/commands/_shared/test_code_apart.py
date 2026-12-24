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

HERE = os.path.dirname(os.path.abspath(__file__))
COMMANDS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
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
        self.env = dict(os.environ, CLAUDE_CONFIG_DIR=os.path.join(self.top, "claude"), PATH=os.path.join(self.top, "bin") + os.pathsep + os.environ["PATH"], **WHO)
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
        self.write(copy, "src/link.py", "def lasts():\n    return 1\n")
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
        self.assertEqual(self.script("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", "sounds good", want=1)["needs"], "setup-yes")
        # the set-up left a file git does not ignore: the fix does not start on it, and says so
        said = self.script("s1", "fix-work/scripts/fix_run.py", *cut, "--setup-yes", "yes, run it", want=1)
        self.assertIn("ready", said["plain"])


if __name__ == "__main__":
    unittest.main()
