#!/usr/bin/env python3
"""S28: with the code in repositories of its own, one session has one issue in one repository.

    python3 test_apart.py
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import copies  # noqa: E402
import hand_out  # noqa: E402
import test_work_list as base  # noqa: E402

where = copies.where


class Apart(base.Project):
    """The home, and two clones of the team beside it with no host."""

    def setUp(self):
        super().setUp()
        for name in ("web-app", "api"):
            at = os.path.join(self.dir.name, name)
            subprocess.run(["git", "init", "-q", "-b", "main", at], check=True)
            for key, value in (("user.name", "Dev"), ("user.email", "dev@example.com")):
                subprocess.run(["git", "-C", at, "config", key, value], check=True)
            with open(os.path.join(at, "link.py"), "w", encoding="utf-8") as fh:
                fh.write("x = 1\n")
            subprocess.run(["git", "-C", at, "add", "."], check=True)
            subprocess.run(["git", "-C", at, "commit", "-qm", "start"], check=True)
        self.write(".garura/core/config.yaml", "tracker:\n  platform: local\ncode:\n  web-app:\n    path: ../web-app\n    platform: local\n    base: main\n"
                                               "  api:\n    path: ../api\n    platform: local\n    base: main\n")
        self.agreed = os.path.join(self.dir.name, "agreed.md")
        with open(self.agreed, "w", encoding="utf-8") as fh:
            fh.write("A link lasts an hour.")
        self.sessions, self.asked = [], []
        self.client = base.Client(others={str(n): base.issue(n, "Work %d" % n) for n in (17, 19)})

    def fake(self, argv, cwd):
        self.asked.append((argv, cwd))
        return (0, json.dumps(self.sessions), "") if "agents" in argv else (0, "  claude attach ab12  open it\n", "")

    def said(self, module, *argv, **more):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            module.main(["--project", self.root, *argv] if module is hand_out else [*argv, "--project", self.root], run=self.fake, **more)
        return json.loads(out.getvalue())

    def call(self, *issues, code="web-app", files=("link.py",)):
        return self.said(hand_out, "--issues", *map(str, issues), "--words", "Reset link", "--agreed", self.agreed, "--files", *files, *(["--code", code] if code else []),
                         client=self.client)

    def copy(self, issue, name, session="w1"):
        folder = ".garura/project/issues/%s" % issue
        return where.open_copy(where.find(self.root, folder, where.setting(self.root), name, session), "fix/%s-reset-link" % issue)

    def commit(self, place, text):
        with open(os.path.join(place.code, "link.py"), "w", encoding="utf-8") as fh:
            fh.write(text)
        subprocess.run(["git", "-C", place.code, "commit", "-qam", "work"], check=True)
        return subprocess.run(["git", "-C", place.code, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_a_session_is_named_by_its_issue_and_its_repository_and_starts_in_the_home(self):
        said = self.call(17)
        self.assertEqual((said["ok"], said["name"]), (True, "#17 web-app: Reset link"), said)
        argv, cwd = self.asked[-1]
        self.assertEqual(cwd, self.root)
        for words in ("Type `--code web-app` with the first command", "# Where the code is", "never in the team's own folder", "newest `main`"):
            self.assertIn(words, argv[-1])
        for words in ("Work without a plan is not taken", "Work without one: start the agents", "Work in a worktree of your own"):
            self.assertNotIn(words, argv[-1])
        self.assertNotRegex(argv[-1], r"\{\w+\}")

    def test_the_repository_is_asked_for_and_two_issues_never_share_a_session(self):
        self.assertIn("Which code repository", self.call(17, code=None)["plain"])
        self.assertIn("is not set under `code:`", self.call(17, code="shop")["plain"])
        self.assertIn("Start #17 and #19 one at a time", self.call(17, 19)["plain"])
        self.assertFalse([a for a, _ in self.asked if "--bg" in a])

    def test_an_issue_that_has_a_session_there_starts_nothing(self):
        self.sessions = [{"sessionId": "w1", "cwd": self.root, "name": "#17 web-app: Reset link"}]
        self.assertEqual(self.call(17)["plain"], '#17 is already at work in web-app in the session "#17 web-app: Reset link".')
        self.assertTrue(self.call(19)["ok"])
        self.copy(17, "web-app", "w1")
        self.assertEqual(self.call(17, code="api")["name"], "#17 api: Reset link")  # another repository of the issue is another session
        self.sessions = [{"sessionId": "w9", "cwd": self.root, "name": "#17"}]
        self.assertIn("already at work", self.call(17, code="api")["plain"])  # it does not say where it works
        self.copy(19, "web-app", "w2")
        self.sessions = [{"sessionId": "w2", "cwd": self.root, "name": "my own words"}]
        self.assertIn('already at work in web-app in the session "my own words"', self.call(19)["plain"])

    def test_only_work_in_the_same_repository_is_named(self):
        self.commit(self.copy(19, "web-app"), "x = 2\n")
        self.assertIn("changes the same files: link.py", self.call(17)["plain"])
        self.assertNotIn("the same files", self.call(17, code="api")["plain"])

    def test_a_copy_goes_with_its_session_once_its_work_landed(self):
        place = self.copy(17, "web-app")
        head = self.commit(place, "x = 2\n")
        self.sessions = [{"id": "ab12", "sessionId": "w1", "cwd": self.root, "name": "#17 web-app: Reset link"}]
        self.assertIn("has not landed", self.said(copies, "clear", "--session", "ab12", "--issues", "17")["plain"])
        subprocess.run(["git", "-C", place.team, "merge", "-q", "--squash", head], check=True, capture_output=True)
        subprocess.run(["git", "-C", place.team, "commit", "-qm", "squashed"], check=True)
        merge = subprocess.run(["git", "-C", place.team, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        where.keep(place, landed={"head": head, "merge": merge})
        self.assertTrue(self.said(copies, "clear", "--session", "ab12", "--issues", "17")["ok"])
        self.assertFalse(os.path.exists(place.copy))
        self.assertNotIn("fix/", subprocess.run(["git", "-C", place.team, "branch"], capture_output=True, text=True).stdout)

    def test_work_is_compared_with_the_base_the_host_holds(self):
        place = where.Place(self.root, "/x", ".garura/project/issues/17", "web-app", {"path": "../web-app", "platform": "github", "base": "main"})
        with base.mock.patch.object(where, "remote_of", return_value="upstream"), base.mock.patch.object(copies, "git", side_effect=lambda at, *a: "x" if a[-1] == "upstream/main" else None):
            self.assertEqual(copies.base_apart(place, "/x"), "upstream/main")
            place.entry["base"] = "main;ls"
            with self.assertRaises(where.Stop):
                copies.base_apart(place, "/x")

    def test_a_folder_that_is_no_copy_garura_made_is_named_and_left(self):
        os.makedirs(os.path.join(self.root, ".garura/copies/17/web-app"))
        self.assertIn("still has a folder in .garura/copies/17: web-app", self.said(copies, "clear", "--session", "ab12", "--issues", "17")["plain"])

    def test_the_panel_is_told_the_repositories(self):
        self.assertEqual(self.minute()["code"], ["api", "web-app"])


if __name__ == "__main__":
    unittest.main()
