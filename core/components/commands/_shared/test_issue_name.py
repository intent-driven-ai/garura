#!/usr/bin/env python3
"""A commit or a request names an issue only by an id that means the same where it stands (#1207).

    python3 test_issue_name.py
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
COMMANDS = os.path.join(HERE, "..")
for folder in ("_shared", "fix-work/scripts", "build-work/scripts", "review-work/scripts", "merge-work/scripts", "shape-work/scripts", "learn-work/scripts",
               "validate-work/scripts"):
    sys.path.insert(0, os.path.join(COMMANDS, folder))
import accept_findings  # noqa: E402
import changelog  # noqa: E402
import collect_lessons_input  # noqa: E402
import fix_run  # noqa: E402
import issue_name  # noqa: E402
import left_behind  # noqa: E402
import lens_run  # noqa: E402
import merge_run  # noqa: E402
import pr_body  # noqa: E402
import resolve_issue  # noqa: E402
import review_record  # noqa: E402
import review_run  # noqa: E402
import where  # noqa: E402

LOCAL = "tracker:\n  platform: local\n"
GITHUB = "tracker:\n  platform: github\ngithub:\n  owner: acme\n  name: clinic\n"
JIRA = "tracker:\n  platform: gitlab\n  issues: jira\ngitlab:\n  owner: acme\n  name: clinic\njira:\n  project: PAY\n"
WHO = {"GIT_AUTHOR_NAME": "Dana", "GIT_AUTHOR_EMAIL": "dana@example.com", "GIT_COMMITTER_NAME": "Dana", "GIT_COMMITTER_EMAIL": "dana@example.com"}
PLAN = "# Plan: Reset link\n\nSource spec: x\nIssue: %s\n\n## Overview\n\nThe link.\n\n## Task 1: Expire it\n\n**Covers:** setup\n"
TODO = "# Tasks\n\n- [x] Task 1: Expire it\n"


def entry(remote=None, platform="gitlab"):
    return dict({"path": "../web", "platform": platform}, **({"remote": remote} if remote else {}))


class Project(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        patch = mock.patch.dict(os.environ, WHO)
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(os.chdir, os.getcwd())
        self.git("init", "-q", "-b", "main")
        self.write("README.md", "x\n")
        self.write(".gitignore", "context/\ncheckpoint/\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "chore: start")
        os.chdir(self.root)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def set(self, config, remote=None):
        self.write(".garura/core/config.yaml", config)
        self.git("add", ".garura/core")
        self.git("commit", "-q", "-m", "chore: settings")
        if remote:
            self.git("remote", "add", "origin", remote)

    def subject(self, n=1):
        return self.git("log", "-1", "--format=%s", "HEAD~%d" % (n - 1))

    def message(self):
        return self.git("log", "-1", "--format=%B")


class TheRule(Project):
    def test_in_one_folder(self):
        for config, remote, issue, said in ((GITHUB, "https://github.com/acme/clinic.git", 12, "#12"), (GITHUB, None, "12", "#12"),
                                            (JIRA, "https://gitlab.com/acme/clinic.git", "PAY-123", "PAY-123"),
                                            (LOCAL, None, 12, "#12"), (LOCAL, "https://github.com/acme/clinic.git", 12, ""), ("", "https://github.com/acme/clinic.git", 12, "")):
            subprocess.run(["git", "-C", self.root, "remote", "remove", "origin"], capture_output=True)
            self.write(".garura/core/config.yaml", config)
            if remote:
                self.git("remote", "add", "origin", remote)
            self.assertEqual(issue_name.said(issue, self.root), said, (config, remote))

    def test_with_the_code_apart(self):
        for config, code, issue, said in ((GITHUB, entry("git@github.com:acme/clinic.git", "github"), 12, "#12"), (GITHUB, entry("https://github.com/acme/web.git", "github"), 12, ""),
                                          (GITHUB, entry("https://gitlab.com/acme/clinic.git"), 12, ""), (JIRA, entry("https://gitlab.com/shop/web.git"), "PAY-123", "PAY-123"),
                                          (LOCAL, entry("https://gitlab.com/shop/web.git"), 12, ""), (LOCAL, entry(None, "local"), 12, "#12")):
            self.write(".garura/core/config.yaml", config)
            place = where.Place(self.root, "/copy", ".garura/project/issues/%s" % issue, "web", code)
            self.assertEqual(issue_name.said(issue, self.root, place), said, (config, code))

    def test_work_with_no_issue_names_none(self):
        for nothing in (None, "", "_unfiled"):
            self.assertEqual(issue_name.said(nothing, self.root), "")

    def test_the_line_the_closing_and_the_tail_are_empty_together(self):
        self.write(".garura/core/config.yaml", LOCAL)
        self.assertEqual((issue_name.line(12, self.root), issue_name.closing(12, self.root), issue_name.tail(12, self.root), issue_name.run_of(12, self.root)),
                         ("Issue: #12", "Closes #12", " (#12)", " for #12"))
        self.git("remote", "add", "origin", "https://github.com/acme/clinic.git")
        self.assertEqual({issue_name.line(12, self.root), issue_name.closing(12, self.root), issue_name.tail(12, self.root), issue_name.run_of(12, self.root)}, {""})


class EveryWriter(Project):
    """Local issues and a git host: no commit, title or request holds a number. The branch keeps it: Garura finds the issue by it."""

    def setUp(self):
        super().setUp()
        self.set(LOCAL, "https://github.com/acme/clinic.git")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("switch", "-q", "-c", "feature/12-reset-link")
        self.dir = ".garura/project/issues/12"

    def test_a_fix(self):
        start = self.git("rev-parse", "HEAD")
        self.write("src/a.py", "x\n")
        self.write("tests/test_a.py", "x\n")
        fix_run.main(["commit", "--issue", "12", "--subject", "fix(a): it holds", "--body", "Shown first.", "--files", "src/a.py", "tests/test_a.py"])
        self.assertEqual(self.message(), "fix(a): it holds\n\nShown first.")
        check = ["check-commit", "--start-head", start, "--issue", "12", "--tests", "tests/test_a.py", "--scope", "src/a.py"]
        self.assertEqual(fix_run.main(check), 0)
        self.assertEqual(fix_run.main(check + ["--finding", "F3"]), 1)
        self.git("commit", "-q", "--amend", "-m", "fix(a): it holds (F3)")
        self.assertEqual(fix_run.main(check + ["--finding", "F3"]), 0)

        def git(*args):
            return 0, self.git(*args)
        self.assertEqual(list(review_record.fixed_since(git, start)), ["F3"])

    def test_the_documents_and_the_records(self):
        self.write(".garura/product/product/clinic/README.md", "x\n")
        self.assertTrue(resolve_issue.commit_docs(self.root, 12)["ok"])
        self.assertEqual(self.subject(), "docs: the product model and the design")
        self.write(self.dir + "/evidence/review-work-20261224-1000.md", "x\n")
        with mock.patch.object(review_run, "pusher", return_value=os.devnull):
            review_run.keep(self.dir, 12)
        self.assertEqual(self.subject(), "docs(runs): review-work run")
        self.write(self.dir + "/evidence/validate-work-20261224-1000.md", "x\n")
        lens_run.keep(self.dir, 12)
        self.assertEqual(self.subject(), "docs(runs): validate-work run")
        self.write(self.dir + "/evidence/merge-work-20261224-1000.md", "x\n")
        merge_run.record(self.root, self.dir + "/evidence/merge-work-20261224-1000.md", 12)
        self.assertEqual(self.subject(), "docs(runs): merge-work run")

    def test_what_was_left_behind_and_the_changelog(self):
        self.assertEqual(left_behind.message({"kind": "plan"}, "", "feat", {}), "docs(plan): the plan and the task list")
        style = {"line": "{words} ({ref})"}
        self.assertEqual(changelog.shaped(style, "Book visits", ""), "- Book visits")
        self.assertEqual(changelog.shaped(style, "Book visits", "#12"), "- Book visits (#12)")
        self.assertEqual(changelog.shaped({"line": "{ref}: {words}"}, "Book visits", ""), "- Book visits")

    def test_a_request(self):
        self.write("plan.md", PLAN % "#12")
        self.write("todo.md", TODO)
        with mock.patch("sys.stdout") as out:
            self.assertEqual(pr_body.main(["--plan", "plan.md", "--todo", "todo.md", "--issue", "12", "--out", "body.md"]), 0)
        said = json.loads("".join(c.args[0] for c in out.write.call_args_list))
        self.assertEqual(said["title"], "Reset link")
        with open("body.md", encoding="utf-8") as fh:
            self.assertNotIn("#12", fh.read())

    def test_no_script_writes_an_id_into_a_commit_or_a_request_by_itself(self):
        """A new writer asks issue_name: `shown` beside a commit, or `closing`, stands nowhere else."""
        found = []
        for folder, _, files in os.walk(COMMANDS):
            for name in files:
                if name.endswith(".py") and not name.startswith("test_") and name not in ("issue_id.py", "issue_name.py"):
                    with open(os.path.join(folder, name), encoding="utf-8") as fh:
                        for n, text in enumerate(fh, 1):
                            if "issue_id.closing(" in text or "issue_id.shown(" in text and ("\"commit\"" in text or "docs(" in text):
                                found.append("%s:%d" % (name, n))
        self.assertEqual(found, [])


class FoundAgain(Project):
    def test_the_commits_of_an_issue_are_found_by_the_record_when_they_name_none(self):
        self.set(LOCAL, "https://github.com/acme/clinic.git")
        self.write("a.py", "x\n")
        self.git("add", "a.py")
        self.git("commit", "-q", "-m", "Reset link")
        mine = self.git("rev-parse", "HEAD")
        self.git("commit", "-q", "--allow-empty", "-m", "Somebody's own work (#12)")  # the host's 12, not Garura's
        folder = ".garura/project/issues/12"
        where.landed_here(self.root, folder, 12, mine)
        found = collect_lessons_input.Collector(self.root, None).commits_of_issue(12)
        self.assertEqual([c["sha"] for c in found], [mine])

    def test_older_work_with_no_record_is_found_by_its_titles_as_before(self):
        self.set(LOCAL, "https://github.com/acme/clinic.git")
        self.git("commit", "-q", "--allow-empty", "-m", "feat: older (#12)")
        self.assertEqual(len(collect_lessons_input.Collector(self.root, None).commits_of_issue(12)), 1)

    def test_where_a_commit_names_its_issue_nothing_is_kept(self):
        self.set(GITHUB, "https://github.com/acme/clinic.git")
        self.assertIsNone(where.landed_here(self.root, ".garura/project/issues/12", 12, "1" * 40))
        self.assertFalse(os.path.exists(os.path.join(self.root, ".garura/project/issues/12")))


if __name__ == "__main__":
    unittest.main()
