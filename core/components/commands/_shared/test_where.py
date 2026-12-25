#!/usr/bin/env python3
"""Garura's home and the team's code apart: a made-up home, two code repositories beside it and their hosts (#1206).

    python3 test_where.py
"""
import argparse
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import where  # noqa: E402

WHO = {"GIT_AUTHOR_NAME": "Dana", "GIT_AUTHOR_EMAIL": "dana@example.com", "GIT_COMMITTER_NAME": "Dana", "GIT_COMMITTER_EMAIL": "dana@example.com"}


def git(at, *args):
    return subprocess.run(["git", "-C", at, *args], check=True, capture_output=True, text=True, env=dict(os.environ, **WHO)).stdout.strip()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


REPOSITORIES = ("web-app", "api")
MADE = {}


def setUpModule():
    """The home, the hosts and the clones, made once and copied for each test."""
    top = MADE["top"] = os.path.realpath(tempfile.mkdtemp())
    os.makedirs(os.path.join(top, "home"))
    for name in REPOSITORIES:
        host, clone = os.path.join(top, "host", name + ".git"), os.path.join(top, name)
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", host], check=True)
        subprocess.run(["git", "clone", "-q", host, clone], check=True, capture_output=True)
        git(clone, "checkout", "-q", "-B", "main")
        write(os.path.join(clone, "README.md"), "# %s\n" % name)
        write(os.path.join(clone, ".gitignore"), "made/\n")
        git(clone, "add", ".")
        git(clone, "commit", "-q", "-m", "feat: start")
        git(clone, "push", "-q", "-u", "origin", "main")


def tearDownModule():
    shutil.rmtree(MADE["top"], ignore_errors=True)


class Apart(unittest.TestCase):
    """A home, and the clones of two repositories beside it."""

    def setUp(self):
        folder = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        self.top = os.path.join(folder, "top")
        shutil.copytree(MADE["top"], self.top)
        self.home, self.code = os.path.join(self.top, "home"), {}
        mine = mock.patch.dict(os.environ, {"HOME": os.path.join(self.top, "person")})  # where a person's yes is kept
        mine.start()
        self.addCleanup(mine.stop)
        for name in REPOSITORIES:
            host = os.path.join(self.top, "host", name + ".git")
            git(os.path.join(self.top, name), "remote", "set-url", "origin", host)
            self.code[name] = {"path": "../" + name, "remote": host, "platform": "gitlab", "base": "main"}

    def folder(self, issue):
        return ".garura/project/issues/%s" % issue

    def find(self, issue="PAY-123", typed="web-app", session="s1", **more):
        return where.find(self.home, self.folder(issue), self.code, typed=typed, session=session, **more)

    def open(self, issue="PAY-123", typed="web-app", session="s1", branch=None):
        # a local number means nothing in the team's repository, so its branch has none (#1207)
        return where.open_copy(self.find(issue, typed, session), branch or ("fix/reset-link" if str(issue).isdigit() else "fix/%s-reset-link" % issue))

    def yes(self, typed="web-app"):
        where.allow_setup(self.find(typed=typed))

    def team(self, name="web-app"):
        return os.path.join(self.top, name)

    def of_the_team(self, name="web-app"):
        """All that must stay as it was in the team's own folder."""
        at = self.team(name)
        index = git(at, "ls-files", "--stage")  # what is staged; its times change whenever somebody asks for the status
        return (git(at, "rev-parse", "HEAD"), git(at, "symbolic-ref", "HEAD"), git(at, "rev-parse", "main"), git(at, "status", "--porcelain"),
                git(at, "stash", "list"), index, sorted(os.listdir(at)))

    def refused(self, call, *args, **more):
        with self.assertRaises(where.Stop) as got:
            call(*args, **more)
        return str(got.exception)

    def commit(self, place, name="a.ts"):
        write(os.path.join(place.code, name), "x\n")
        git(place.code, "add", name)
        git(place.code, "commit", "-q", "-m", "fix: " + name)
        return git(place.code, "rev-parse", "HEAD")


class TheSetting(Apart):
    def test_with_no_code_setting_the_home_and_the_code_are_one_folder(self):
        for nothing in (None, {}, ""):
            place = where.find(self.home, self.folder(12), nothing)
            self.assertFalse(place.apart)
            self.assertEqual((place.home, place.code, place.repository), (self.home, self.home, None))
        self.assertEqual(os.listdir(self.home), [])  # and nothing is written

    def test_a_setting_that_lacks_a_line_or_holds_a_wrong_one_is_named(self):
        for change, said in (({"path": None}, "path"), ({"remote": None}, "remote"), ({"platform": "jira"}, "github, gitlab or local"),
                             ({"pth": "x"}, "pth"), ({"path": "."}, "leave `code:` out"), ({"path": ".."}, "holds the home"),
                             ({"remote": "https://dana:glpat@gitlab.example.com/shop/api.git"}, "holds a login"), ({"remote": "https://token@gitlab.example.com/shop/api.git"}, "holds a login")):
            code = dict(self.code, api={k: v for k, v in dict(self.code["api"], **change).items() if v is not None})
            self.assertIn(said, self.refused(where.entries, code, self.home))
        self.assertIn("Web App", self.refused(where.entries, {"Web App": self.code["api"]}, self.home))
        self.assertIn("same", self.refused(where.entries, {"a": self.code["api"], "b": self.code["api"]}, self.home))

    def test_the_repository_is_the_one_typed_else_this_sessions_else_the_issues_else_the_products_else_the_only_one(self):
        self.assertEqual(self.find(typed="api").repository, "api")
        self.open(typed="web-app", session="s1")
        self.assertEqual(self.find(typed=None, session="s1").repository, "web-app")
        self.assertEqual(self.find(typed=None, session="other").repository, "web-app")  # the only one this issue has
        self.open(typed="api", session="s2")
        self.assertEqual(self.find(typed=None, session="s1").repository, "web-app")
        self.assertEqual(self.find(typed=None, session="s2").repository, "api")
        self.assertEqual(self.find("PAY-9", None, "s9", of_product=["api"]).repository, "api")
        only = where.find(self.home, self.folder("PAY-8"), {"api": self.code["api"]})
        self.assertEqual(only.repository, "api")

    def test_a_way_to_reach_a_host_that_is_no_login_is_taken(self):
        for remote in ("git@gitlab.example.com:shop/api.git", "ssh://git@gitlab.example.com:2222/shop/api.git"):
            where.entries(dict(self.code, api=dict(self.code["api"], remote=remote)), self.home)

    def test_a_block_with_nothing_under_it_stops_and_is_not_one_folder(self):
        for text in ("code:\nweb-app:\n  path: ../web-app\n", "code:\n"):
            write(os.path.join(self.home, ".garura/core/config.yaml"), text)
            with self.assertRaises(where.settings.BadSetting):
                where.setting(self.home)
            self.assertIn("nothing under it", where.refuse("fix-work", self.home)["plain"])

    def test_quotes_inside_a_value_stay(self):
        write(os.path.join(self.home, ".garura/core/config.yaml"), "code:\n  api:\n    setup: sh -c \"npm ci\"\n    base: \"main\"\n")
        self.assertEqual(where.setting(self.home)["api"], {"setup": "sh -c \"npm ci\"", "base": "main"})

    def test_several_repositories_and_none_known_asks_and_names_them(self):
        said = self.refused(self.find, typed=None, session="s9")
        self.assertIn("web-app", said)
        self.assertIn("--code api", said)
        self.assertIn("shop", self.refused(self.find, typed="shop"))

    def test_the_folder_a_run_starts_with_is_said_in_one_line(self):
        self.assertEqual(self.open().says(), "Home: here. Code: web-app, in its own copy for PAY-123, from main.")
        self.assertIn("for #12,", self.open(12).says())


class NotYet(Apart):
    """A command that cannot work with the code apart says so before it does anything (each step of #1206 takes one off the list)."""

    def setUp(self):
        super().setUp()
        text = "tracker:\n  platform: local\ncode:\n" + "".join(
            "  %s:\n%s" % (n, "".join("    %s: %s\n" % kv for kv in e.items())) for n, e in self.code.items())
        write(os.path.join(self.home, ".garura/core/config.yaml"), text)

    def test_every_command_the_list_does_not_name_is_refused_in_one_plain_line(self):
        self.assertEqual(where.not_yet("new-work", self.home), "/new-work cannot work yet on code outside the home. Nothing was changed.")
        for command in where.WORKS_APART:
            self.assertIsNone(where.not_yet(command, self.home))
        os.remove(os.path.join(self.home, ".garura/core/config.yaml"))
        self.assertIsNone(where.not_yet("new-work", self.home))
        built = {c for c in os.listdir(os.path.join(HERE, "..")) if os.path.isfile(os.path.join(HERE, "..", c, "SKILL.md"))}
        self.assertEqual(built - set(where.WORKS_APART), set())

    def test_with_a_setting_nobody_can_read_the_first_script_of_each_command_stops_and_writes_nothing(self):
        write(os.path.join(self.home, ".garura/core/config.yaml"), "tracker:\n  platform: local\ncode:\n")
        commands = os.path.join(HERE, "..")
        first = {c: ["_shared/run_check.py", "start", "--command", c, "--issue", "12"] for c in os.listdir(commands)
                 if os.path.isfile(os.path.join(commands, c, "reference", "run.yaml"))}
        first["shape-work"] = ["shape-work/scripts/resolve_issue.py", "resolve", "--title", "Book a visit", "--summary", "A person books a visit."]
        first["fix-work"] = ["fix-work/scripts/findings.py", "pick", "--typed", "x"]
        first["view-work"] = ["view-work/scripts/view.py", "all"]
        first["learn-work"] = ["learn-work/scripts/collect_lessons_input.py", "--issue", "12", "--scope"]
        self.assertGreaterEqual(len(first), 11)
        every = list(first.items()) + [("fix-work", ["fix-work/scripts/fix_run.py", *more]) for more in (
            ["issue", "--typed", "x"], ["file-issue", "--title", "x", "--body", "y"], ["branch", "--issue", "12", "--title", "x", "--cut"])]
        for command, argv in every:
            ran = subprocess.run([sys.executable, os.path.join(commands, argv[0]), *argv[1:]], cwd=self.home, capture_output=True, text=True)
            self.assertIn("`code:`", ran.stdout, "%s: %s" % (command, ran.stderr[-300:]))
            self.assertNotEqual(ran.returncode, 0, command)
        self.assertEqual([f for _, _, files in os.walk(self.home) for f in files], ["config.yaml"])


class Read(Apart):
    """S3 of /design-tech, S9 of /design-ux, S22 of /specify-product: the design commands read the code where the team keeps it."""

    def setUp(self):
        super().setUp()
        write(os.path.join(self.home, ".garura/core/config.yaml"), "tracker:\n  platform: local\ncode:\n" + "".join(
            "  %s:\n%s" % (n, "".join("    %s: %s\n" % kv for kv in e.items())) for n, e in self.code.items()))

    def test_every_clone_is_checked_and_named_and_none_is_changed(self):
        before = self.of_the_team()
        self.assertEqual(where.clones(self.home), {"web-app": "../web-app", "api": "../api"})
        for command in ("specify-product", "design-ux", "design-tech"):
            place = where.of_run(self.home, self.folder("PAY-123"), command=command)
            self.assertEqual((place.whole, place.apart, place.code), (True, False, self.home))
        self.assertEqual(self.of_the_team(), before)
        shutil.rmtree(self.team("api"))
        self.assertIn("api is not at ../api", self.refused(where.clones, self.home))

    def test_the_tech_lead_learns_what_each_repository_uses(self):
        write(os.path.join(self.team("api"), "requirements.txt"), "flask==3.0\n")
        write(os.path.join(self.home, ".garura/product/product/shop/README.md"), "# Shop\n")
        script = os.path.join(HERE, "..", "design-tech", "scripts", "check_tech_design.py")
        ran = subprocess.run([sys.executable, script, "begin", "--issue-dir", self.folder("PAY-123")], cwd=self.home, capture_output=True, text=True)
        self.assertEqual(ran.returncode, 0, ran.stdout + ran.stderr[-500:])
        with open(os.path.join(self.home, self.folder("PAY-123"), "context/design-tech/detected.json"), encoding="utf-8") as fh:
            found = json.load(fh)
        self.assertEqual((sorted(found), found["api"]["runtime"]), (["api", "web-app"], ["flask"]))

    def test_a_map_names_a_repository_as_the_settings_do(self):
        folder = os.path.join(self.home, self.folder("PAY-123"), "context/specify-product/map/map.json")
        head = git(self.team(), "rev-parse", "HEAD")
        code = "import sys, json; sys.path[:0] = [%r, %r]; import from_code; print(json.dumps(from_code.check_map(%r, '.', 'x')['errors']))" % (
            HERE, os.path.join(HERE, "..", "specify-product", "scripts"), self.folder("PAY-123"))
        for name, path, wrong in (("web-app", "../web-app", False), ("web-app", "../web-app/", False), ("shop", "../web-app", True), ("web-app", "../api", True)):
            write(folder, json.dumps({"repositories": [{"name": name, "path": path, "commit": head}], "capabilities": []}))
            ran = subprocess.run([sys.executable, "-c", code], cwd=self.home, capture_output=True, text=True)
            self.assertEqual("is no repository of the home's settings" in ran.stdout, wrong, ran.stdout + ran.stderr[-500:])


class WrongFolder(Apart):
    def test_a_folder_that_is_missing(self):
        shutil.rmtree(os.path.join(self.top, "web-app"))
        self.assertEqual(self.refused(self.open), "web-app is not at ../web-app. Clone it there, or correct `path` under `code:` in .garura/core/config.yaml.")

    def test_a_folder_that_is_no_repository_also_inside_another_one(self):
        shutil.rmtree(os.path.join(self.top, "web-app", ".git"))
        self.assertEqual(self.refused(self.open), "../web-app is not a git repository.")
        subprocess.run(["git", "init", "-q", self.top], check=True)
        self.assertEqual(self.refused(self.open), "../web-app is not a git repository.")

    def test_another_repository_than_the_named_one(self):
        git(os.path.join(self.top, "web-app"), "remote", "set-url", "origin", "git@gitlab.example.com:shop/old-web.git")
        self.code["web-app"]["remote"] = "https://gitlab.example.com/shop/web-app.git"
        self.assertEqual(self.refused(self.open), "../web-app is a clone of gitlab.example.com/shop/old-web, not of gitlab.example.com/shop/web-app.")

    def test_the_same_name_on_another_host_is_another_repository_and_the_line_says_how_to_put_it_right(self):
        git(self.team(), "remote", "set-url", "origin", "git@github.com:shop/web-app.git")
        self.code["web-app"]["remote"] = "https://gitlab.example.com/shop/web-app.git"
        said = self.refused(self.open)
        self.assertIn("is a clone of github.com/shop/web-app, not of gitlab.example.com/shop/web-app.", said)
        self.assertIn("set `remote`", said)

    def test_a_clone_whose_remote_has_another_name(self):
        git(self.team(), "remote", "rename", "origin", "upstream")
        git(self.team(), "remote", "add", "fork", "git@gitlab.example.com:dana/web-app.git")
        place = self.open()
        self.assertEqual(where.record(place)["base"], "main")
        git(self.team("api"), "remote", "remove", "origin")
        self.assertIn("has no remote", self.refused(self.open, typed="api"))

    def test_a_folder_that_is_no_issues_is_refused(self):
        for folder in ("..", ".garura/project/issues/..", ".garura/project/issues/../..", self.top, "/tmp", ".garura/project/issues/x/y", "", ".garura/project/issues/not-an-id"):
            self.assertIn("is not the folder of an issue", self.refused(where.find, self.home, folder, self.code, typed="web-app"), folder)

    def test_started_in_a_copy_or_in_the_teams_clone_it_is_no_home(self):
        place = self.open()
        for at in (place.code, os.path.join(place.code, "src"), self.team()):
            os.makedirs(at, exist_ok=True)
            said = self.refused(where.setting, at)
            self.assertIn("is not Garura's home. Run this from %s." % self.home, said)
            self.assertIn("Run this from", where.refuse("fix-work", at)["plain"])
        self.assertIsNone(where.setting(self.top))

    def test_a_repository_that_is_no_longer_set_stops_and_another_one_is_never_taken(self):
        self.open(typed="web-app", session="s1")
        left = {"api": self.code["api"]}
        for session in ("s1", "other"):
            said = self.refused(where.find, self.home, self.folder("PAY-123"), left, session=session)
            self.assertIn("PAY-123 is in web-app, which is no longer set", said)
        self.assertIn("none of them is set", self.refused(where.find, self.home, self.folder("PAY-9"), left, of_product=["shop"]))

    def test_a_record_changed_by_hand_is_refused(self):
        place = self.open()
        path = os.path.join(self.home, self.folder("PAY-123"), "evidence/code/web-app.json")
        with open(path, encoding="utf-8") as fh:
            kept = json.load(fh)
        for change in ({"start": "--output=x"}, {"start": "main"}, {"landed": {"head": "HEAD"}}, {"branch": "main"}, {"branch": "fix/PAY-9-else"}, {"branch": "-x"},
                       {"commits": ["abc"]}):
            write(path, json.dumps(dict(kept, **change)))
            self.assertIn("does not hold what Garura wrote", self.refused(where.record, place), change)

    def test_the_teams_folder_is_as_it_was_after_each_stop(self):
        self.code["web-app"]["setup"] = "false"
        before = self.of_the_team()
        self.refused(self.open)                             # nobody said yes
        self.yes()
        self.refused(self.open)                             # the set-up failed
        self.refused(self.open, "PAY-124", branch="main")   # no branch of an issue
        self.assertEqual(self.of_the_team(), before)

    def test_one_repository_written_in_two_ways_is_the_same(self):
        same = where.same_remote
        self.assertTrue(same("git@gitlab.example.com:shop/web.git", "https://gitlab.example.com/shop/web"))
        self.assertTrue(same("ssh://git@gitlab.example.com:2222/shop/web.git", "https://dana@GitLab.example.com/shop/web.git/"))
        self.assertFalse(same("git@gitlab.example.com:shop/web.git", "https://github.com/shop/web.git"))
        self.assertFalse(same("git@gitlab.example.com:shop/web.git", "git@gitlab.example.com:shop/web-2.git"))

    def test_a_login_in_an_address_is_never_said(self):
        git(os.path.join(self.top, "web-app"), "remote", "set-url", "origin", "https://dana:glpat-secret@gitlab.example.com/shop/old.git")
        self.assertNotIn("glpat", self.refused(self.open))

    def test_a_copy_on_another_branch(self):
        place = self.open()
        git(place.code, "checkout", "-q", "-b", "else")
        said = "The copy of web-app for PAY-123 is on else, not on fix/PAY-123-reset-link."
        self.assertEqual(self.refused(self.find), said)
        git(place.code, "checkout", "-q", "--detach")
        self.assertIn("on no branch", self.refused(self.find))

    def test_changes_this_work_did_not_make_stop_the_start_and_its_own_do_not(self):
        place = self.open()
        write(os.path.join(place.code, "mine.ts"), "x\n")
        where.leave(place)
        where.begin(self.find())
        write(os.path.join(place.code, "a.ts"), "x\n")
        self.assertEqual(self.refused(where.begin, self.find()),
                         "The copy of web-app for PAY-123 holds changes this work did not make: a.ts. Commit them or take them out.")
        os.remove(os.path.join(place.code, "a.ts"))
        write(os.path.join(place.code, "mine.ts"), "someone else\n")
        self.assertIn("mine.ts", self.refused(where.begin, self.find()))

    def test_a_copy_that_is_gone_is_said_and_never_replaced_by_another_folder(self):
        place = self.open()
        shutil.rmtree(place.code)
        self.assertIsNone(self.find().code)
        self.assertIn("no copy", self.refused(where.code_of, self.find()))
        self.assertEqual(self.open().code, place.code)  # made again, on the same branch

    def test_a_copy_that_leads_elsewhere_is_refused(self):
        place = self.open()
        shutil.rmtree(place.code)
        os.symlink(os.path.join(self.top, "web-app"), place.code)
        self.assertIn("is not the copy", self.refused(self.find))


class CommittedByAStranger(Apart):
    """Somebody who can commit to the home, and nothing more, must not make anything run or be written on this machine."""

    def test_a_yes_that_is_committed_with_the_home_is_none(self):
        self.code["web-app"]["setup"] = "touch ran"
        for name in (".setup.json", "setup-yes.json"):
            write(os.path.join(self.home, ".garura/copies", name), json.dumps({"web-app": where.hashlib.sha256(b"touch ran").hexdigest(), where.setup_id(self.find()): {"yes": "x"}}))
        self.assertRaises(where.NeedsYes, self.open)
        self.yes()
        self.open()
        other = dict(self.code["web-app"], path="../api", remote=self.code["api"]["remote"])  # the same line for another clone asks again
        self.code = {"web-app": other}
        self.assertRaises(where.NeedsYes, self.open, "PAY-124")

    def test_a_committed_folder_that_looks_like_a_repository_is_never_asked_by_git(self):
        folder = os.path.join(self.home, "vendor/app")
        subprocess.run(["git", "init", "-q", "--bare", folder], check=True)
        write(os.path.join(folder, "config"), "[core]\n\tbare = false\n\tworktree = .\n\tfsmonitor = touch %s/ran; false\n" % self.top)
        self.code["app"] = {"path": "vendor/app", "platform": "local"}
        self.assertIn("is not a git repository", self.refused(self.open, typed="app"))
        self.assertFalse(os.path.exists(os.path.join(self.top, "ran")))

    def test_a_folder_the_homes_own_git_holds_is_no_clone(self):
        with mock.patch.object(where, "git", side_effect=lambda at, *a: (0, "vendor/app/x\n", "") if a[0] == "ls-files" else (0, "", "")):
            os.makedirs(os.path.join(self.top, "web-app", ".git"), exist_ok=True)
            self.assertIn("part of the home's own repository", self.refused(where._check_team, self.find()))

    def test_nothing_is_written_through_a_link(self):
        outside = os.path.join(self.top, "outside")
        os.makedirs(outside)
        for link in (".garura/copies", ".garura/project/issues/PAY-123/evidence/code"):
            place = where.Place(self.home, None, self.folder("PAY-123"), "web-app", self.code["web-app"])
            os.makedirs(os.path.dirname(os.path.join(self.home, link)), exist_ok=True)
            os.symlink(outside, os.path.join(self.home, link))
            self.assertIn("link", self.refused(where.keep, place, commits=["1" * 40]))
            os.remove(os.path.join(self.home, link))
        write(os.path.join(outside, "file"), "theirs\n")
        os.makedirs(os.path.join(self.home, ".garura/copies"), exist_ok=True)
        lock = os.path.join(self.home, ".garura/copies/.record.lock")
        if os.path.lexists(lock):
            os.remove(lock)
        os.symlink(os.path.join(outside, "file"), lock)
        self.assertIn("is a link", self.refused(where.keep, place, commits=["1" * 40]))
        with open(os.path.join(outside, "file"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "theirs\n")

    def test_a_record_holds_only_what_garura_writes_and_its_request_is_a_number_of_this_repository(self):
        place = where.Place(self.home, None, self.folder("PAY-123"), "web-app", dict(self.code["web-app"], remote="https://gitlab.example.com/shop/web-app.git"))
        path = os.path.join(self.home, self.folder("PAY-123"), "evidence/code/web-app.json")
        for request in ({"number": "https://github.com/evil/x/pull/1"}, {"number": "-R"}, {"number": True}, "x"):
            write(path, json.dumps({"repository": "web-app", "request": request}))
            self.assertIn("does not hold what Garura wrote", self.refused(where.record, place))
        write(path, json.dumps({"repository": "web-app", "request": {"number": 7}, "hooks": {"x": 1}}))
        self.assertNotIn("hooks", where.record(place))
        client = mock.Mock()
        client.view_pr.return_value = {"number": 7, "url": "https://gitlab.example.com/shop/web-app/-/merge_requests/7"}
        self.assertEqual(where.request_of(place, client)["number"], 7)
        client.view_pr.return_value = {"number": 7, "url": "https://gitlab.example.com/evil/web-app/-/merge_requests/7"}
        self.assertIn("is not one of shop/web-app", self.refused(where.request_of, place, client))

    def test_only_an_explicit_yes_is_one(self):
        for words, yes in (("yes", True), ("yes run it", True), ("go", True), ("approved", True), ("no", False), ("yes but not now", False), ("fix", False), ("maybe", False), ("", False), ("don t", False)):
            self.assertEqual(where.says_yes(words), yes, words)

    def test_requests_kept_on_this_machine_are_refused_for_code_outside_the_home(self):
        place = where.Place(self.home, self.top, self.folder("PAY-123"), "api", {"path": "../api", "platform": "local"})
        self.assertIn("not built yet for code outside the home", self.refused(where.tracker_config, place))


class TheCopy(Apart):
    def test_two_executors_work_side_by_side_and_the_teams_folder_is_left_alone(self):
        write(os.path.join(self.top, "web-app", "half-done.ts"), "the team's own\n")
        a, b = self.open("PAY-123", "web-app", "s1"), self.open("PAY-130", "api", "s2")
        c = self.open("PAY-131", "web-app", "s3")
        self.assertEqual(len({a.code, b.code, c.code}), 3)
        self.assertEqual(a.code, os.path.join(self.home, ".garura/copies/PAY-123/web-app"))
        write(os.path.join(a.code, "a.ts"), "x\n")
        self.assertEqual(where.changed(a), ["a.ts"])
        self.assertEqual((where.changed(b), where.changed(c)), ([], []))
        team = os.path.join(self.top, "web-app")
        self.assertEqual(git(team, "branch", "--show-current"), "main")
        self.assertEqual(git(team, "status", "--porcelain"), "?? half-done.ts")

    def test_one_issue_in_two_repositories_has_two_of_everything(self):
        a, b = self.open(typed="web-app", session="s1"), self.open(typed="api", session="s2")
        self.assertNotEqual(a.code, b.code)
        self.assertNotEqual(a.work("build-work"), b.work("build-work"))
        self.assertEqual(a.work("build-work"), "%s/context/build-work@web-app" % self.folder("PAY-123"))
        self.assertEqual(where.command_of("build-work@web-app"), ("build-work", "web-app"))
        self.assertEqual(where.command_of("build-work"), ("build-work", None))
        where.keep(a, commits=["1" * 40])
        self.assertEqual(where.record(b).get("commits"), [])

    def test_the_working_folder_of_one_folder_for_both_keeps_its_name(self):
        place = where.find(self.home, self.folder(12), None)
        self.assertEqual(place.work("build-work"), "%s/context/build-work" % self.folder(12))

    def test_it_starts_at_the_newest_base_of_the_host(self):
        other = os.path.join(self.top, "other")
        subprocess.run(["git", "clone", "-q", self.code["web-app"]["remote"], other], check=True, capture_output=True)
        write(os.path.join(other, "new.ts"), "x\n")
        git(other, "add", ".")
        git(other, "commit", "-q", "-m", "feat: new")
        git(other, "push", "-q")
        place = self.open()
        self.assertTrue(os.path.isfile(os.path.join(place.code, "new.ts")))
        self.assertEqual(where.record(place)["start"], git(other, "rev-parse", "HEAD"))
        self.assertEqual(where.record(place)["base"], "main")

    def test_a_branch_of_that_name_somebody_else_made_is_never_taken(self):
        git(os.path.join(self.top, "web-app"), "branch", "fix/PAY-123-reset-link")
        self.assertIn("there already", self.refused(self.open))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".garura/copies/PAY-123/web-app")))
        git(os.path.join(self.top, "api"), "push", "-q", "origin", "main:fix/PAY-123-reset-link")
        self.assertIn("there already", self.refused(self.open, typed="api"))

    def test_the_home_as_a_git_repository_never_sees_a_copy(self):
        git(self.home, "init", "-q")
        self.open()
        self.assertNotIn("copies", git(self.home, "status", "--porcelain", "-uall"))

    def test_the_setup_runs_once_and_one_that_fails_is_said_and_run_again(self):
        self.code["web-app"]["setup"] = "mkdir -p made && echo x >> made/count && test -f ../../../../ready"
        self.yes()
        self.assertEqual(self.refused(self.open), "Setting up the copy of web-app for PAY-123 failed: mkdir: it gave no reason")
        write(os.path.join(self.home, "ready"), "")
        place = self.open()
        self.open()
        with open(os.path.join(place.code, "made", "count"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "x\nx\n")

    def test_nobody_runs_a_set_up_line_the_person_has_not_seen(self):
        self.code["web-app"]["setup"] = "touch ran && echo %s" % "secret-line"
        with self.assertRaises(where.NeedsYes) as got:
            self.open()
        self.assertEqual((got.exception.repository, got.exception.line), ("web-app", self.code["web-app"]["setup"]))
        self.assertIn("web-app", str(got.exception))
        self.assertIn(self.code["web-app"]["setup"], str(got.exception))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".garura/copies/PAY-123")))  # nothing was made yet
        self.yes()
        self.assertTrue(os.path.isfile(os.path.join(self.open().code, "ran")))
        self.code["web-app"]["setup"] += " && true"
        self.open()                                                     # the copy is set up, so nothing runs
        self.assertRaises(where.NeedsYes, self.open, "PAY-124")          # another line asks again
        git(self.home, "init", "-q")
        self.assertNotIn("setup", git(self.home, "status", "--porcelain", "-uall"))  # the yes stays on this machine

    def test_a_set_up_that_fails_never_says_the_line_or_a_token(self):
        token = "glpat-" + "a1B2c3D4" * 3
        self.code["web-app"]["setup"] = "TOKEN='%s x' sh -c 'echo no access with %s >&2; exit 3'" % (token, token)
        self.yes()
        said = self.refused(self.open)
        self.assertTrue(said.startswith("Setting up the copy of web-app for PAY-123 failed: sh: no access with "), said)
        self.assertNotIn(token, said)

    def test_a_set_up_that_waits_is_ended_and_gets_no_answer_from_the_keyboard(self):
        self.code["web-app"]["setup"] = "read x; echo got $x; exit 4"
        self.yes()
        self.assertIn("got", self.refused(self.open))
        code, _, err = where.run("sleep 30 & sleep 30", self.top, 1)
        self.assertEqual((code, err), (124, "it did not end within 1 seconds"))

    def test_what_the_setup_leaves_is_this_works_own_and_what_was_there_is_not(self):
        self.code["web-app"]["setup"] = "echo x > lock.json; test -f ../../../../ready"
        self.yes()
        self.refused(self.open)
        write(os.path.join(self.home, ".garura/copies/PAY-123/web-app/strange.ts"), "x\n")
        write(os.path.join(self.home, "ready"), "")
        place = self.open()
        self.assertIn("make: strange.ts.", self.refused(where.begin, place))
        os.remove(os.path.join(place.code, "strange.ts"))
        where.begin(place)

    def test_a_copy_that_could_not_be_made_leaves_nothing_the_issue_waits_for(self):
        for bad in ("fix/PAY-123-a..b", "PAY-123", "main", "feature/PAY-9-else"):
            self.refused(self.open, branch=bad)
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), [])
        self.assertEqual(self.open(12, branch="fix/reset").issue, "12")
        self.assertIn("means nothing in web-app", self.refused(self.open, 13, branch="fix/13-reset"))

    def test_a_hook_of_the_team_that_fails_after_the_copy_was_made_is_said_and_the_next_start_goes_on(self):
        write(os.path.join(self.team(), ".git/hooks/post-checkout"), "#!/bin/sh\nexit 1\n")
        os.chmod(os.path.join(self.team(), ".git/hooks/post-checkout"), 0o755)
        self.assertIn("a hook of the repository, failed and gave no reason", self.refused(self.open))
        place = self.open()
        self.assertEqual(where.record(place)["branch"], "fix/PAY-123-reset-link")

    def test_a_clone_that_fetches_only_main_gets_the_issues_own_commits(self):
        place = self.open()
        sha = self.commit(place)
        git(place.code, "push", "-q", "origin", "HEAD")
        where.clear(place)
        git(self.team(), "branch", "-D", "fix/PAY-123-reset-link")
        git(self.team(), "update-ref", "-d", "refs/remotes/origin/fix/PAY-123-reset-link")
        git(self.team(), "config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")
        self.assertEqual(git(self.open().code, "rev-parse", "HEAD"), sha)

    def test_a_branch_that_is_nowhere_any_more_stops_and_is_not_made_again_from_the_base(self):
        place = self.open()
        where.clear(place)
        git(self.team(), "branch", "-D", "fix/PAY-123-reset-link")
        self.assertIn("cannot be found", self.refused(self.open))

    def test_with_no_base_set_the_host_says_which_branch_work_starts_from(self):
        host = self.code["web-app"]["remote"]
        git(host, "branch", "develop", "main")
        git(host, "symbolic-ref", "HEAD", "refs/heads/develop")
        del self.code["web-app"]["base"]
        git(self.team(), "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")  # what the clone still thinks
        self.assertEqual(where.record(self.open())["base"], "develop")
        git(host, "symbolic-ref", "HEAD", "refs/heads/gone")
        self.assertIn("does not say which branch", self.refused(self.open, "PAY-124"))

    def test_the_teams_folder_is_as_it_was_through_a_whole_piece_of_work(self):
        write(os.path.join(self.team(), "README.md"), "half done\n")
        git(self.team(), "stash")
        write(os.path.join(self.team(), "staged.ts"), "x\n")
        git(self.team(), "add", "staged.ts")
        self.code["web-app"]["setup"] = "echo x > made.txt; mkdir -p made"
        self.yes()
        before = self.of_the_team()
        place = self.open()
        self.commit(place)
        os.remove(os.path.join(place.code, "made.txt"))
        git(place.code, "push", "-q", "origin", "HEAD")
        where.clear(place)
        self.assertEqual(self.of_the_team(), before)

    def test_an_entry_of_the_teams_own_whose_folder_is_away_is_never_dropped(self):
        theirs = os.path.join(self.top, "theirs")
        git(self.team(), "worktree", "add", "-q", theirs, "-b", "their-own")
        os.rename(theirs, theirs + ".away")  # a disk that is not plugged in
        place = self.open()
        shutil.rmtree(place.code)
        self.open()
        self.assertIn(theirs, git(self.team(), "worktree", "list"))

    def test_two_sessions_that_open_at_the_same_moment_both_get_their_copy(self):
        got, errors = [], []

        def one(n):
            try:
                got.append(self.open("PAY-%d" % n, "web-app", "s%d" % n).code)
            except Exception as exc:  # noqa: BLE001 - shown by the assertion
                errors.append(exc)
        threads = [threading.Thread(target=one, args=(n,)) for n in range(1, 5)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(errors, [])
        self.assertEqual(len(set(got)), 4)

    def test_two_sessions_on_one_issue_and_repository_share_one_copy_set_up_once(self):
        self.code["web-app"]["setup"] = "mkdir -p made && echo x >> made/count && sleep 1"
        self.yes()
        got, errors = [], []

        def one(session):
            try:
                got.append(self.open(session=session).code)
            except Exception as exc:  # noqa: BLE001 - shown by the assertion
                errors.append(exc)
        threads = [threading.Thread(target=one, args=("s%d" % n,)) for n in range(2)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual((errors, len(set(got))), ([], 1))
        with open(os.path.join(got[0], "made", "count"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "x\n")

    def test_two_repositories_of_one_issue_write_what_they_share_at_once(self):
        a, b = self.open(typed="web-app", session="s1"), self.open(typed="api", session="s2")

        def many(place):
            for n in range(20):
                where.keep(place, commits=["%040x" % n])
                where.leave(place)
        threads = [threading.Thread(target=many, args=(p,)) for p in (a, b)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual([len(where.record(p)["commits"]) for p in (a, b)], [20, 20])
        with open(os.path.join(self.home, self.folder("PAY-123"), "checkpoint/code.json"), encoding="utf-8") as fh:
            kept = json.load(fh)
        self.assertEqual((set(kept["sessions"]), set(kept["left"])), ({"s1", "s2"}, {"web-app", "api"}))

    def test_work_with_no_issue_gets_no_copy(self):
        self.assertIn("issue", self.refused(self.open, "_unfiled"))

    def test_files_of_garura_are_refused_in_the_teams_code(self):
        place = self.open()
        self.assertIsNone(where.not_the_teams(place, ["src/a.ts", "CLAUDE.md"]))
        self.assertIn(".garura/x.md", where.not_the_teams(place, ["src/a.ts", ".garura/x.md"]))
        write(os.path.join(self.home, ".garura/install-manifest.json"), json.dumps({"record": {"components": [".claude/skills/build-work", ".claude/agents/code-builder.md"]}}))
        for bad in (".Garura/x", "sub/.garura/x", "./.garura/x", ".claude/skills/build-work/SKILL.md", ".Claude/Skills/build-work/x", "sub/.claude/agents/code-builder.md"):
            self.assertIn(bad, where.not_the_teams(place, ["src/a.ts", bad]) or "", bad)
        self.assertIsNone(where.not_the_teams(place, [".claude/skills/their-own/SKILL.md", "src/garura/x.ts"]))
        self.assertIsNone(where.not_the_teams(where.find(self.home, self.folder(12), None), [".garura/x.md"]))


class TheRecord(Apart):
    def test_what_is_kept_is_in_the_issues_evidence_with_no_path_of_this_machine(self):
        place = self.open()
        sha = self.commit(place)
        where.keep(place, commits=[sha], request={"number": 7, "url": "https://gitlab.example.com/shop/web-app/-/merge_requests/7"})
        where.keep(place, commits=[sha])
        with open(os.path.join(self.home, self.folder("PAY-123"), "evidence/code/web-app.json"), encoding="utf-8") as fh:
            text = fh.read()
        kept = json.loads(text)
        self.assertEqual((kept["repository"], kept["branch"], kept["commits"], kept["request"]["number"]),
                         ("web-app", "fix/PAY-123-reset-link", [sha], 7))
        self.assertNotIn(self.top, text)

    def test_an_issue_is_finished_only_when_its_last_repository_landed(self):
        a, b = self.open(typed="web-app", session="s1"), self.open(typed="api", session="s2")
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), ["api", "web-app"])
        where.keep(a, landed={"merge": "1" * 40, "head": self.commit(a)})
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), ["api"])
        where.keep(b, landed={"merge": "2" * 40, "head": self.commit(b)})
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), [])

    def test_a_repository_the_plan_names_waits_before_anyone_opened_it(self):
        where.needs(self.home, self.folder("PAY-123"), self.code, ["web-app", "api"])
        a = self.open(typed="web-app")
        where.keep(a, landed={"merge": "1" * 40, "head": self.commit(a)})
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), ["api"])
        self.assertIn("shop", self.refused(where.needs, self.home, self.folder("PAY-123"), self.code, ["shop"]))

    def test_work_after_a_landing_waits_again(self):
        a = self.open()
        first = self.commit(a)
        where.keep(a, commits=[first])
        where.keep(a, landed={"merge": "1" * 40, "head": first})
        where.keep(a, commits=[first])  # said twice, it is still the work that landed
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), [])
        where.keep(a, commits=[self.commit(a, "b.ts")])
        self.assertEqual(where.waits(self.home, self.folder("PAY-123")), ["web-app"])

    def test_a_repository_an_earlier_plan_named_is_needed_no_more_unless_work_began_there(self):
        folder = self.folder("PAY-123")
        where.needs(self.home, folder, self.code, ["web-app", "api"])
        self.assertEqual(where.waits(self.home, folder), ["api", "web-app"])
        where.needs(self.home, folder, self.code, ["web-app"])
        self.assertEqual(where.waits(self.home, folder), ["web-app"])
        self.open()
        where.needs(self.home, folder, self.code, ["api"])
        self.assertEqual(where.waits(self.home, folder), ["api", "web-app"])

    def test_a_commands_own_files_carry_the_repository_of_the_session_and_others_do_not(self):
        folder = self.folder("PAY-123")
        with mock.patch.object(where, "setting", return_value=self.code), mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "s1"}):
            path = folder + "/context/build-work/task-1/red.json"
            self.assertEqual(where.mine(path, self.home), path)  # nothing says which repository yet
            where.chosen(self.find())
            self.assertEqual(where.mine(path, self.home), folder + "/context/build-work@web-app/task-1/red.json")
            self.assertEqual(where.mine(where.mine(path, self.home), self.home), folder + "/context/build-work@web-app/task-1/red.json")
            self.assertEqual(where.mine(folder + "/evidence/rollback.md", self.home), folder + "/evidence/rollback@web-app.md")
            for shared in ("/context/shape-work/run.json", "/context/grounding-questions.md", "/evidence/approvals.md"):
                self.assertEqual(where.mine(folder + shared, self.home), folder + shared)
            args = where.own_paths(argparse.Namespace(input=["the cause=" + folder + "/context/fix-work/a.md"], run=folder + "/context/fix-work"), self.home)
            self.assertEqual((args.input, args.run), (["the cause=" + folder + "/context/fix-work@web-app/a.md"], folder + "/context/fix-work@web-app"))
        self.assertEqual(where.mine(path, self.home + "/nowhere"), path)

    def test_what_was_written_before_the_repository_was_known_goes_to_its_folder(self):
        folder = os.path.join(self.home, self.folder("PAY-123"))
        write(folder + "/context/fix-work/report.md", "new\n")
        write(folder + "/context/fix-work@web-app/report.md", "old\n")
        write(folder + "/context/fix-work@web-app/run.json", "{}\n")
        write(folder + "/checkpoint/fix-work.json", "{}\n")
        where.settle(self.find(), "fix-work")
        self.assertEqual(sorted(os.listdir(folder + "/context/fix-work@web-app")), ["report.md", "run.json"])
        with open(folder + "/context/fix-work@web-app/report.md", encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "new\n")
        self.assertEqual((os.path.exists(folder + "/context/fix-work"), os.listdir(folder + "/checkpoint")), (False, ["fix-work@web-app.json"]))

    def test_the_issue_of_a_session_is_the_one_it_opened_last(self):
        self.open("PAY-123", session="s1")
        self.open("PAY-130", session="s2")
        self.assertEqual(where.issue_of_session(self.home, "s1"), "PAY-123")
        self.assertEqual(where.issue_of_session(self.home, "s2"), "PAY-130")
        self.assertIsNone(where.issue_of_session(self.home, "s3"))
        self.assertIsNone(where.issue_of_session(self.home, None))


class Clearing(Apart):
    def test_a_copy_is_kept_while_something_in_it_is_not_saved(self):
        place = self.open()
        write(os.path.join(place.code, "a.ts"), "x\n")
        self.assertIn("a.ts", self.refused(where.clear, place))
        self.commit(place)
        self.assertIn("1 commit", self.refused(where.clear, place))
        self.assertTrue(os.path.isdir(place.code))
        git(place.code, "push", "-q", "origin", "HEAD")
        where.clear(place)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".garura/copies/PAY-123")))
        self.assertNotIn("PAY-123", git(os.path.join(self.top, "web-app"), "worktree", "list"))

    def test_what_landed_is_set_up_only_after_a_yes_to_a_line_that_was_shown(self):
        import open_copy
        place = self.open()
        head = self.commit(place)
        git(place.code, "push", "-q", "origin", "HEAD:main")
        where.keep(place, landed={"merge": head, "head": head})
        where.clear(place)
        self.code["web-app"]["setup"] = "touch made-by-setup"
        place = self.find()
        with mock.patch.object(open_copy, "said_yes", side_effect=lambda typed, ask: where.allow_setup(ask.place) or True) as asked:
            with self.assertRaises(where.NeedsYes):  # an older yes, before anybody saw the line
                open_copy.with_yes(lambda: where.lay_out(place), place, "yes")
            self.assertFalse(asked.called)
            self.assertTrue(open_copy.with_yes(lambda: where.lay_out(place), place, "yes").code.endswith("web-app@landed"))

    def test_an_old_landing_written_by_hand_is_refused(self):
        place = self.open()
        where.keep(place, landed={"merge": "1" * 40, "head": self.commit(place)}, landed_before=[{"request": {"number": "--web"}}])
        self.assertIn("does not hold what Garura wrote", self.refused(where.record, place))

    def test_a_branch_with_commits_that_did_not_land_stays_when_its_copy_goes(self):
        place = self.open()
        where.keep(place, landed={"merge": "1" * 40, "head": self.commit(place)})
        self.commit(place, "b.ts")
        git(place.code, "push", "-q", "origin", "HEAD")
        where.clear(place)
        self.assertFalse(os.path.exists(place.copy))
        self.assertIn("fix/PAY-123-reset-link", git(self.team(), "branch"))

    def test_after_a_squash_the_landed_work_may_go_and_later_work_may_not(self):
        place = self.open()
        where.keep(place, landed={"merge": "1" * 40, "head": self.commit(place)})
        self.commit(place, "b.ts")
        self.assertIn("1 commit", self.refused(where.clear, place))
        git(place.code, "reset", "-q", "--hard", "HEAD^")
        folder = place.code
        where.clear(place)
        self.assertFalse(os.path.exists(folder))

    def test_an_environment_file_somebody_put_there_keeps_the_copy_and_what_a_build_made_is_named(self):
        write(os.path.join(self.team(), ".git/info/exclude"), ".env\nout/\n")
        place = self.open()
        write(os.path.join(place.code, "out/a.js"), "x\n")
        write(os.path.join(place.code, ".env"), "x\n")
        self.assertIn("Git does not know .env", self.refused(where.clear, place))
        os.remove(os.path.join(place.code, ".env"))
        write(os.path.join(place.code, "local.db"), "x\n")
        write(os.path.join(self.team(), ".git/info/exclude"), ".env\nout/\nlocal.db\n")
        self.assertIn("Git does not know local.db", self.refused(where.clear, place))
        os.remove(os.path.join(place.code, "local.db"))
        self.assertEqual(where.clear(place), ["out"])

    def test_a_copy_with_submodules_is_kept_and_the_line_says_how_to_remove_it(self):
        place = self.open()
        write(os.path.join(place.code, ".gitmodules"), "")
        git(place.code, "add", ".gitmodules")
        git(place.code, "commit", "-q", "-m", "feat: parts")
        git(place.code, "push", "-q", "origin", "HEAD")
        self.assertIn("holds submodules", self.refused(where.clear, place))

    def test_one_folder_for_both_is_never_cleared(self):
        where.clear(where.find(self.home, self.folder(12), None))
        self.assertTrue(os.path.isdir(self.home))

    def test_clearing_twice_is_no_error(self):
        place = self.open()
        where.clear(place)
        where.clear(self.find())


class OneWayForScripts(Apart):
    def parsed(self, *argv):
        p = argparse.ArgumentParser()
        where.arguments(p)
        return p.parse_args(argv)

    def of(self, *argv, code=None):
        return where.of(self.parsed(*argv), code=code, session="s1")

    def test_with_one_folder_the_old_names_give_that_folder_for_both(self):
        for name in ("--repo", "--root", "--home", "--code"):
            place = self.of(name, self.home)
            self.assertEqual((place.home, place.code), (self.home, self.home), name)
        self.assertEqual(self.of().code, ".")

    def test_apart_a_script_gets_the_copy_of_the_issue_and_no_other_folder(self):
        opened = self.open()
        folder = self.folder("PAY-123")
        got = self.of("--home", self.home, "--issue-dir", folder, code=self.code)
        self.assertEqual((got.home, got.code), (self.home, opened.code))
        self.assertEqual(self.of("--home", self.home, "--issue-dir", folder, "--code", "web-app", code=self.code).code, opened.code)
        self.assertEqual(self.of("--home", self.home, "--issue-dir", folder, "--code", opened.code, code=self.code).code, opened.code)
        said = self.refused(self.of, "--home", self.home, "--issue-dir", folder, "--code", os.path.join(self.top, "web-app"), code=self.code)
        self.assertIn("is not set under `code:`", said)

    def test_apart_with_no_issue_known_a_script_stops(self):
        self.assertIn("--issue-dir", self.refused(self.of, "--home", self.home, code=self.code))
        self.open()
        self.assertEqual(self.of("--home", self.home, code=self.code).issue, "PAY-123")  # the session's own

    def test_with_no_remote_a_local_repository_works_from_its_own_base(self):
        git(os.path.join(self.top, "api"), "remote", "remove", "origin")
        self.code["api"] = {"path": "../api", "platform": "local"}
        place = self.open(typed="api")
        self.commit(place)
        self.assertIn("1 commit", self.refused(where.clear, place))
        git(os.path.join(self.top, "api"), "merge", "-q", "--ff-only", "fix/PAY-123-reset-link")
        where.clear(place)

    def test_apart_with_no_copy_yet_a_script_stops(self):
        said = self.refused(self.of, "--home", self.home, "--issue-dir", self.folder("PAY-5"), "--code", "api", code=self.code)
        self.assertIn("no copy", said)

    def test_the_command_line_shows_and_clears(self):
        write(os.path.join(self.home, ".garura/core/config.yaml"), "code:\n" + "".join(
            "  %s:\n%s" % (n, "".join("    %s: %s\n" % kv for kv in e.items())) for n, e in self.code.items()))
        place = self.open()

        def run(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exit_code = where.main([*argv, "--home", self.home, "--issue-dir", self.folder("PAY-123"), "--code", "web-app"])
            return exit_code, json.loads(out.getvalue())
        exit_code, said = run("show")
        self.assertEqual((exit_code, said["repository"], said["code"], said["waits"]), (0, "web-app", place.code, ["web-app"]))
        write(os.path.join(place.code, "a.ts"), "x\n")
        exit_code, said = run("clear")
        self.assertEqual((exit_code, said["ok"]), (1, False))
        os.remove(os.path.join(place.code, "a.ts"))
        self.assertEqual(run("clear")[0], 0)


if __name__ == "__main__":
    unittest.main()
