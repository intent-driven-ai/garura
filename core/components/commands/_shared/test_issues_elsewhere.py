#!/usr/bin/env python3
"""Tests of a project that keeps its issues on one tracker and its pull requests on another (#1203): the setting, the client
that serves both, and what each command's script says when a write waits for a yes. A made-up acli stands in for the real one.

    python3 test_issues_elsewhere.py
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for name in ("shape-work", "fix-work", "merge-work", "learn-work", "validate-work"):
    sys.path.append(os.path.join(HERE, "..", name, "scripts"))
import fix_run  # noqa: E402
import merge_run  # noqa: E402
import record_uat  # noqa: E402
import resolve_issue  # noqa: E402
import settings  # noqa: E402
import tracker  # noqa: E402
import verdict  # noqa: E402
from test_jira_tracker import SITE, MadeUpAcli  # noqa: E402

CONFIG = ("tracker:\n  platform: github\n  issues: jira\ngithub:\n  owner: acme\n  name: clinic\n"
          "jira:\n  site: https://%s\n  project: PAY\n" % SITE)


class Project(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        subprocess.run(["git", "init", "-q"], check=True)
        self.config(CONFIG)
        self.acli, self.host = MadeUpAcli(), []

    def config(self, text):
        os.makedirs(".garura/core", exist_ok=True)
        with open(".garura/core/config.yaml", "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_(self, argv):
        if argv[0] in ("gh", "glab"):
            self.host.append(argv)
            return 0, "https://github.com/acme/clinic/pull/7\n" if "create" in argv else "[]", ""
        return self.acli(argv)

    def client(self):
        return tracker.Tracker(tracker.read_config(), run=self.run_)

    def send(self, waits):
        for line in waits["send"]:
            self.acli.line(line, self.root)


class Setting(Project):
    def test_issues_and_pull_requests_each_have_their_own_place(self):
        c = tracker.read_config()
        self.assertEqual((c["platform"], c["work"]["platform"]), ("github", "jira"))

    def test_without_the_line_both_are_on_the_platform(self):
        for word in ("local", "github", "gitlab"):
            self.config("tracker:\n  platform: %s\n" % word)
            self.assertEqual(tracker.read_config()["work"]["platform"], word)
            self.config("tracker:\n  platform: %s\n  issues: %s\n" % (word, word))
            self.assertEqual(tracker.read_config()["work"]["platform"], word)

    def test_what_the_setting_cannot_be(self):
        for word in ("trello", "gitlab", "local"):
            self.config("tracker:\n  platform: github\n  issues: %s\n" % word)
            with self.assertRaisesRegex(ValueError, "tracker.issues is %s, and it can be github, jira, ado or linear" % word):
                tracker.read_config()

    def test_a_wrong_project_key_is_one_plain_line_and_no_crash(self):
        self.config(CONFIG.replace("project: PAY", "project: PAY.*"))
        with self.assertRaisesRegex(ValueError, "jira.project is PAY.*, and it must be letters, digits and _"):
            tracker.read_config()
        import places
        self.assertTrue(places.issue_dir().endswith("_unfiled"))

    def test_a_tracker_not_built_yet_stops_its_issues_and_not_the_pull_requests(self):
        self.config("tracker:\n  platform: github\n  issues: linear\n")
        with self.assertRaisesRegex(tracker.HostError, "The linear tracker is not built yet"):
            self.client().list_issues()
        self.assertEqual(self.client().find_prs(branch="x"), [])

    def test_a_tracker_of_issues_only_is_no_place_for_pull_requests(self):
        self.config("tracker:\n  platform: jira\n")
        for verb in (lambda c: c.list_issues(), lambda c: c.view_pr("x")):
            with self.assertRaisesRegex(tracker.HostError, "jira keeps issues and no pull requests: set tracker.issues to jira, and tracker.platform to"):
                verb(self.client())
        self.assertEqual(self.acli.seen, [])


class Client(Project):
    def test_issues_come_from_one_and_pull_requests_from_the_other(self):
        self.acli.add("The link never expires")
        c = self.client()
        self.assertEqual([i["number"] for i in c.list_issues()], ["PAY-1"])
        self.assertEqual(c.view_issue("pay-1")["title"], "The link never expires")
        self.assertEqual(c.open_pr("fix/PAY-1-x", "main", "t (PAY-1)", "Issue: PAY-1")["number"], 7)
        self.assertEqual({a[0] for a in self.host}, {"gh"})
        self.assertFalse(any("issue" in a for a in self.host))

    def test_the_host_is_asked_as_it_was(self):
        self.client().open_pr(None, "main", "t", "b")
        self.assertNotIn("-R", self.host[0])

    def test_a_write_is_a_host_error_that_says_what_waits(self):
        with self.assertRaises(tracker.Waiting) as caught:
            self.client().create_issue("t", "b", "Bug")
        self.assertIsInstance(caught.exception, tracker.HostError)
        waits = caught.exception.waits()
        self.assertEqual(sorted(waits), ["ask", "page", "send"])
        self.assertTrue(waits["ask"])

    def test_a_team_may_turn_the_question_off_and_the_line_is_still_run_in_sight(self):
        self.config(CONFIG + "human:\n  tracker-writes: off\n")
        with self.assertRaises(tracker.Waiting) as caught:
            self.client().create_issue("t", "b")
        self.assertFalse(caught.exception.waits()["ask"])
        self.assertEqual(self.acli.writes(), [])

    def test_the_description_is_never_rewritten(self):
        self.acli.add("a")
        with self.assertRaises(tracker.Unsupported):
            self.client().edit_issue_body("PAY-1", "x")

    def test_the_panels_two_questions(self):
        self.acli.add("Done long ago", status="Done", at="2026-12-02T10:00:00.000+0530")
        self.acli.add("Open")
        rows = [{"number": 57, "title": "Reset link (PAY-1) (#56)", "body": "Issue: PAY-2\n\nReads UTF-8, as #9 did.", "url": "u", "mergedAt": "2026-12-03T00:00:00Z"}]
        run = lambda argv: (0, json.dumps(rows), "") if argv[:3] == ["gh", "pr", "list"] else self.run_(argv)  # noqa: E731
        client = tracker.Tracker(tracker.read_config(), run=run)
        got = client.latest()
        self.assertEqual([i["number"] for i in got["open"]], ["PAY-2"])
        self.assertEqual([(d["kind"], d["number"], d["names"], d["at"]) for d in got["done"]],
                         [("pull request", 57, ["PAY-1", "PAY-2"], "2026-12-03T00:00:00Z"), ("issue", "PAY-1", [], "2026-12-02T04:30:00Z")])
        self.assertEqual(client.author_of("PAY-2"), {"by": "Sam", "member": None})
        self.assertFalse(any(a[:2] == ["gh", "issue"] for a in self.host))

    def test_a_team_on_gitlab_keeps_its_issues_in_jira_too(self):
        self.config(CONFIG.replace("platform: github", "platform: gitlab").replace("github:", "gitlab:"))
        self.acli.add("a")
        c = self.client()
        self.assertEqual([i["number"] for i in c.list_issues()], ["PAY-1"])
        self.assertEqual(c.find_prs(issue="PAY-1"), [])
        self.assertEqual({a[0] for a in self.host}, {"glab"})

    def test_the_first_half_of_a_line_stops_the_second_on_another_site(self):
        def check():
            with contextlib.redirect_stdout(io.StringIO()):
                return tracker.main(["signed-in"], run=self.run_)
        self.assertEqual(check(), 0)
        self.acli.site = "other.jira.example"
        self.assertEqual(check(), 1)
        self.config("tracker:\n  platform: github\n")
        self.assertEqual(check(), 1)

    def test_a_skill_reads_the_same_answer(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tracker.main(["create-issue", "--title", "t", "--body", "b"], run=self.run_)
        said = json.loads(out.getvalue())
        self.assertEqual((code, said["ok"], len(said["waits"]["send"])), (1, False, 1))

    def test_the_one_who_approved_is_still_the_hosts_name(self):
        self.client().me()
        self.assertEqual(self.host[0][:3], ["gh", "api", "user"])


class Commands(Project):
    """Each script says what waits, and once the line ran, the same script goes on."""

    def test_fix_work_files_a_bug(self):
        args = mock.Mock(title="The link stays", body="It stays", analysis=None)
        first = fix_run.file_issue(args, self.client())
        self.assertEqual((first["ok"], len(first["waits"]["send"])), (False, 1))
        self.send(first["waits"])
        self.assertEqual(fix_run.file_issue(args, self.client())["issue"]["number"], "PAY-1")
        self.assertEqual(len(self.acli.issues), 1)

    def test_shape_work_opens_the_issue_and_links_the_plan(self):
        first = resolve_issue.resolve(self.client(), title="Reset link", summary="The link.")
        self.assertEqual((first["ok"], first["action"]), (False, "waits"))
        self.send(first["waits"])
        made = resolve_issue.resolve(self.client(), title="Reset link", summary="The link.")
        self.assertEqual((made["action"], made["branch"]), ("created", "feature/PAY-1-reset-link"))
        link = "[plan](https://git.example.com/plan.md)"
        first = resolve_issue.mark_plan(self.client(), "PAY-1", link)
        self.assertEqual((first["ok"], first["action"]), (False, "waits"))
        self.send(first["waits"])
        self.assertEqual(resolve_issue.mark_plan(self.client(), "PAY-1", link), {"ok": True, "action": "unchanged"})
        self.assertEqual(len(self.acli.issues["PAY-1"]["comments"]), 1)

    def test_validate_work_posts_on_the_issue(self):
        self.acli.add("a")
        post = lambda: verdict.post(verdict.AdapterClient(tracker.read_config(), run=self.run_), "## QA verdict for PAY-1: pass\n", "PAY-1", None, "off")  # noqa: E731
        first = post()
        self.assertEqual((first["ok"], first["posted"], len(first["waits"]["send"])), (False, False, 1))
        self.send(first["waits"])
        self.assertEqual((post()["posted"], post()["number"]), (True, "PAY-1"))

    def test_merge_work_says_what_the_yes_will_do_and_then_moves_the_issue(self):
        self.acli.add("a")
        said, can = self.client().closing_says("PAY-1", "Landed on main in <the merge commit> (merge-work).")
        first = merge_run.close_issue(self.client(), "PAY-1", "abc", "main")
        self.assertEqual((first["closed_by"], len(first["waits"]["send"])), (None, 2))
        self.assertEqual(can, first["waits"]["send"])  # the page shows the very lines that run
        for words in ("https://" + SITE, "PAY-1 moves to Done", "Landed on main in <the merge commit>"):
            self.assertIn(words, said)
        self.send(first["waits"])
        self.assertEqual(merge_run.close_issue(self.client(), "PAY-1", "abc", "main")["closed_by"], "host")
        self.assertEqual(self.acli.issues["PAY-1"]["status"], "Done")

    def test_merge_work_finishes_the_issue_after_the_lines_ran(self):
        self.acli.add("a")
        folder = ".garura/project/issues/PAY-1"
        waits = merge_run.close_issue(self.client(), "PAY-1", "abc", "main")
        merge_run.write(merge_run.work_file(folder, "merge.json"), json.dumps(dict(waits, merged=True, ok=True, merge_id="abc", base="main", problems=[])))
        refused = merge_run.close(self.client(), ".", folder, "PAY-1")
        self.assertEqual((refused["ok"], len(refused["waits"]["send"])), (False, 2))
        self.send(refused["waits"])
        self.assertIn("Issue PAY-1 is still open:", refused["problems"][0])  # and it stays so after a no
        done = merge_run.close(self.client(), ".", folder, "PAY-1")
        self.assertEqual((done["ok"], done["closed_by"], done["problems"], "waits" in done, "note" in done), (True, "merge-work", [], False, False))
        with open(merge_run.work_file(folder, "merge.json"), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), done)

    def test_merge_work_names_a_comment_jira_did_not_take(self):
        self.acli.add("a")
        folder = ".garura/project/issues/PAY-1"
        waits = merge_run.close_issue(self.client(), "PAY-1", "abc", "main")
        merge_run.write(merge_run.work_file(folder, "merge.json"), json.dumps(dict(waits, merged=True, ok=True, merge_id="abc", base="main", problems=[])))
        self.acli.printed = ("403 Forbidden", False)
        self.acli.line(waits["waits"]["send"][0], self.root)
        self.acli.printed = None
        self.acli.line(waits["waits"]["send"][1], self.root)
        done = merge_run.close(self.client(), ".", folder, "PAY-1")
        self.assertEqual((done["ok"], done["closed_by"], len(done["problems"])), (False, "merge-work", 1), done)
        self.assertIn("still owed, because Jira did not take it", done["problems"][0])

    def test_merge_work_names_both_when_both_are_refused(self):
        self.acli.add("a")
        folder = ".garura/project/issues/PAY-1"
        waits = merge_run.close_issue(self.client(), "PAY-1", "abc", "main")
        merge_run.write(merge_run.work_file(folder, "merge.json"), json.dumps(dict(waits, merged=True, ok=True, merge_id="abc", base="main", problems=[])))
        self.acli.printed = ("403 Forbidden", False)
        self.send(waits["waits"])
        done = merge_run.close(self.client(), ".", folder, "PAY-1")
        self.assertEqual(len(done["problems"]), 2, done)
        self.assertIn("is still open", done["problems"][0])
        self.assertIn("The comment on PAY-1 is still owed", done["problems"][1])

    def test_merge_work_never_fails_because_the_tracker_does(self):
        self.acli.add("a")
        for fails in ({"auth": (1, "", "unauthorized")}, {"workitem view": (1, "", "dial tcp: i/o timeout")}):
            self.acli.fails = fails
            got = merge_run.close_issue(self.client(), "PAY-1", "abc", "main")
            self.assertEqual((got["issue"], got["closed_by"]), ("PAY-1", None))
            self.assertTrue(got["note"])
        self.acli.fails = {"auth": (1, "", "unauthorized")}
        said, can = self.client().closing_says("PAY-1", "x")
        self.assertFalse(can)
        self.assertRegex(said, "PAY-1 will stay open after the merge: Jira did not accept your sign-in")

    def test_the_link_to_the_plan_is_left_once_however_often_the_work_is_planned(self):
        self.acli.add("a")
        link = "[plan](https://git.example.com/plan.md)"
        self.send(resolve_issue.mark_plan(self.client(), "PAY-1", link)["waits"])
        self.acli.say("PAY-1", "Thanks", who="Sam")
        self.assertEqual([resolve_issue.mark_plan(self.client(), "PAY-1", link)["ok"] for _ in range(3)], [True] * 3)

    def test_learn_work_signs_off_once_though_the_clock_moves_on(self):
        self.acli.add("a")
        def record():
            return record_uat.record(mock.Mock(words="signed off, I tried the link", by="Dana", checked=None, despite="none", time=None, issue="PAY-1",
                                               issue_dir=".garura/project/issues/PAY-1", dry_run=False, input=None), self.client())
        with mock.patch.object(record_uat.datetime, "datetime", mock.Mock(wraps=record_uat.datetime.datetime)) as clock:
            clock.now.side_effect = [mock.Mock(strftime=lambda f, n=n: "2026-12-24T10:0%dZ" % n) for n in range(9)]
            first = record()
            self.assertEqual((first["ok"], len(first["waits"]["send"])), (False, 1))
            self.send(first["waits"])
            self.assertTrue(record()["posted"])
        self.assertEqual(len(self.acli.issues["PAY-1"]["comments"]), 1)


class Texts(unittest.TestCase):
    def test_no_command_skill_or_agent_names_the_tracker(self):
        def read(path):
            with open(path, encoding="utf-8") as fh:
                return fh.read()
        found = []
        top = os.path.join(HERE, "..", "..")
        for folder in ("commands", "skills", "agents"):
            for at, _, names in os.walk(os.path.join(top, folder)):
                found += [n for n in names if n.endswith((".md", ".yaml")) and
                          re.search(r"(?i)\b(jira|acli)\b", read(os.path.join(at, n)))]
        self.assertEqual(found, [])

    def test_each_command_that_writes_to_the_tracker_says_what_to_do_when_a_write_waits(self):
        for name in ("shape-work", "fix-work", "merge-work", "learn-work", "validate-work"):
            with open(os.path.join(HERE, "..", name, "SKILL.md"), encoding="utf-8") as fh:
                self.assertIn("_shared/sending-to-the-tracker.md", fh.read(), name)


if __name__ == "__main__":
    unittest.main()
