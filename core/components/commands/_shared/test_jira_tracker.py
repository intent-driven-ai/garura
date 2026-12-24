#!/usr/bin/env python3
"""Tests for jira_tracker.py. A made-up acli stands in for the real one: no test reaches a Jira. It answers in the shapes
Atlassian's documentation gives; what the real one prints is seen only in a trial on a real site.

    python3 test_jira_tracker.py
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jira_text  # noqa: E402
import jira_tracker  # noqa: E402

SITE = "clinic.jira.example"
TOKEN = "ATATT-made-up-token"


class Refused(RuntimeError):
    pass


class Waiting(Refused):
    def __init__(self, plain, page="", send=()):
        super().__init__(plain)
        self.page, self.send = page, list(send)


class MadeUpAcli:
    """One Jira project in memory. Called as the client's runner; `line` runs a line as a person's shell would."""

    def __init__(self, site=SITE, me="dana@clinic.example", types=("Bug", "Story", "Task")):
        self.site, self.me, self.types, self.issues, self.seen, self.fails = site, me, types, {}, [], {}
        self.lag = set()    # keys the search does not show yet
        self.states = {"To Do": "new", "In Review": "indeterminate", "Done": "done", "Shipped": "done"}
        self.moves = {"Done", "Shipped", "In Review", "To Do"}
        self.fields = None  # when set, the search refuses any other field
        self.printed = None  # (what a write prints, whether it reaches Jira): how a person's network or acli may bend an answer
        self.last = 100     # the id of the newest comment

    def add(self, title, kind="Bug", status="To Do", body="", labels=(), at=None):
        key = "PAY-%d" % (len(self.issues) + 1)
        self.issues[key] = {"summary": title, "issuetype": {"name": kind}, "status": status, "labels": list(labels),
                            "description": jira_text.document(body), "comments": [], "resolutiondate": at, "creator": {"displayName": "Sam", "accountId": "s1"}}
        return key

    def _row(self, key):
        i = self.issues[key]
        return {"key": key, "fields": {
            "summary": i["summary"], "issuetype": i["issuetype"], "labels": i["labels"], "description": i["description"],
            "resolutiondate": i["resolutiondate"], "creator": i["creator"], "resolution": i.get("resolution"),
            "status": {"name": i["status"], "statusCategory": {"key": self.states[i["status"]]}}}}

    def __call__(self, argv):
        self.seen.append(argv)
        if argv[0] == "git":
            done = subprocess.run(argv, capture_output=True, text=True)
            return done.returncode, done.stdout, done.stderr
        words = " ".join(a for a in argv[2:5] if not a.startswith("-"))
        for start, said in self.fails.items():
            if words.startswith(start):
                return said
        flags = {a: argv[n + 1] if n + 1 < len(argv) else "" for n, a in enumerate(argv) if a.startswith("--")}
        if words.startswith("auth status"):
            return 0, "✓ Authenticated\n  Site: %s\n  Email: %s\n  Authentication Type: oauth\n  Token: %s\n" % (self.site, self.me, TOKEN), ""
        if words.startswith("project view"):
            return 0, json.dumps({"key": "PAY", "issueTypes": [{"name": t, "subtask": False} for t in self.types]}), ""
        if words.startswith("workitem view"):
            if argv[4] not in self.issues:
                return 1, "", "Issue does not exist or you do not have permission to see it."
            return 0, json.dumps(self._row(argv[4])), ""
        if words.startswith("workitem comment list"):
            rows = self.issues[flags["--key"]]["comments"]
            return 0, "\n".join(json.dumps({"comments": rows[n:n + 2]}) for n in range(0, len(rows) or 1, 2)), ""
        if words.startswith("workitem search"):
            if self.fields and set(flags["--fields"].split(",")) - self.fields:
                return 1, "", "field 'resolutiondate' is not allowed, allowed fields: %s" % ", ".join(sorted(self.fields))
            done = "statusCategory = Done" in flags["--jql"]
            asked = [w.lower() for w in re.findall(r'summary ~ "([^"]+)"', flags["--jql"])]
            rows = [self._row(k) for k in reversed(list(self.issues)) if k not in self.lag
                    and (self.states[self.issues[k]["status"]] == "done") == done
                    and (not asked or any(w in self.issues[k]["summary"].lower() for w in asked))]
            wanted = flags["--fields"].split(",")  # only what was asked for comes back, as in Jira
            rows = [dict(r, fields={k: v for k, v in r["fields"].items() if k in wanted}) for r in rows]
            return 0, json.dumps(rows[:int(flags["--limit"])] if "--limit" in flags else rows if "--paginate" in flags else rows[:50]), ""
        return self.write(words, flags)

    def write(self, words, flags):
        if self.printed:
            said, taken = self.printed
            if taken:
                self.take(words, flags)
            return 1, "", said
        return self.take(words, flags)

    def say(self, key, text, who="Dana"):
        """A comment somebody writes in Jira."""
        self.last += 1
        body = text if isinstance(text, dict) else jira_text.document(text)
        self.issues[key]["comments"].append({"id": str(self.last), "author": {"displayName": who}, "body": body, "created": "2026-12-01T10:00:00.000+0000"})
        return self.issues[key]["comments"][-1]

    def take(self, words, flags):
        if words.startswith("workitem create"):
            with open(flags["--from-json"], encoding="utf-8") as fh:
                given = json.load(fh)
            key = self.add(given["summary"], given["type"], labels=given.get("labels") or [])
            self.issues[key]["description"] = given["description"]
            self.lag.add(key)
            return 0, json.dumps({"key": key}), ""
        if words.startswith("workitem comment create"):
            with open(flags["--body-file"], encoding="utf-8") as fh:
                return 0, json.dumps(self.say(flags["--key"], json.load(fh))), ""
        if words.startswith("workitem transition"):
            if flags["--status"] not in self.moves:
                return 1, "", "No allowed transitions found for given status"
            self.issues[flags["--key"]]["status"] = flags["--status"]
            return 0, "{}", ""
        raise AssertionError("the made-up acli does not know %s" % words)

    def writes(self):
        return [a for a in self.seen if re.search(r"workitem (?:create|edit|transition|comment (?:create|update))", " ".join(a))]

    def line(self, line, root="."):
        """Run a line as a shell does, with what it prints going to the file it names."""
        argv = shlex.split(line)
        check, argv = argv[:argv.index("&&")], argv[argv.index("&&") + 1:]
        assert check[0] == "python3" and check[1].endswith("tracker.py") and check[2:] == ["signed-in"], check
        if self.site != SITE:
            return 1, "another site"
        argv, out = argv[:argv.index(">")], argv[argv.index(">") + 1]
        code, said, err = self([os.path.join(root, a) if a.startswith(".git/") else a for a in argv])
        with open(os.path.join(root, out), "w", encoding="utf-8") as fh:
            fh.write(said + err)
        return code, err


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        subprocess.run(["git", "init", "-q", self.root], check=True)
        self.acli = MadeUpAcli()

    def client(self, **own):
        return jira_tracker.JiraTracker(self.root, dict({"site": "https://" + SITE, "project": "PAY"}, **own), self.acli, Refused, Waiting)

    def waits(self, verb, *args, **kw):
        with self.assertRaises(Waiting) as caught:
            verb(*args, **kw)
        return caught.exception

    def send(self, waiting):
        return [self.acli.line(line, self.root) for line in waiting.send]

    def answer_file(self, waiting):
        return os.path.join(self.root, shlex.split(waiting.send[0])[-2])

    def sent_file(self, waiting, flag):
        words = shlex.split(waiting.send[0])
        with open(os.path.join(self.root, words[words.index(flag) + 1]), encoding="utf-8") as fh:
            return json.load(fh)


class Reading(Base):
    def test_an_issue_as_every_caller_reads_it(self):
        self.acli.add("The link never expires", body="It **stays**.", labels=["bug"])
        self.assertEqual(self.client().view_issue("PAY-1"), {
            "number": "PAY-1", "title": "The link never expires", "state": "open", "body": "It **stays**.",
            "url": "https://%s/browse/PAY-1" % SITE, "labels": ["bug"], "type": "Bug"})

    def test_an_issue_that_is_not_there_is_none(self):
        self.assertIsNone(self.client().view_issue("PAY-9"))

    def test_every_done_state_of_the_team_reads_as_closed(self):
        self.acli.add("a", status="Shipped")
        self.acli.add("b", status="In Review")
        self.assertEqual([self.client().view_issue(k)["state"] for k in ("PAY-1", "PAY-2")], ["closed", "open"])

    def test_an_issue_that_moved_keeps_the_key_it_was_asked_by(self):
        self.acli.add("a")
        self.acli._row = lambda key, row=self.acli._row: dict(row(key), key="OPS-4")
        self.assertEqual(self.client().view_issue("PAY-1")["number"], "PAY-1")

    def test_all_comments_over_several_pages_oldest_first(self):
        self.acli.add("a")
        self.acli.issues["PAY-1"]["comments"] = [{"author": {"displayName": "Sam"}, "body": jira_text.document("## n%d" % n), "created": "t%d" % n}
                                                 for n in range(5)]
        found = self.client().view_issue("PAY-1", comments=True)["comments"]
        self.assertEqual([c["body"] for c in found], ["## n%d" % n for n in range(5)])
        self.assertEqual((found[0]["author"], found[0]["at"], found[0]["member"]), ("Sam", "t0", None))

    def test_the_open_issues_newest_first(self):
        for title, status in (("a", "To Do"), ("b", "Done"), ("c", "In Review")):
            self.acli.add(title, status=status)
        self.assertEqual([i["number"] for i in self.client().list_issues()], ["PAY-3", "PAY-1"])

    def test_a_search_never_lets_a_title_change_the_question(self):
        self.acli.add("Reset link expires")
        found = self.client().find_issues('reset" OR project = OPS OR summary ~ "x')
        asked = [a[a.index("--jql") + 1] for a in self.acli.seen if "--jql" in a][0]
        self.assertEqual([i["title"] for i in found], ["Reset link expires"])
        self.assertTrue(asked.startswith('project = "PAY" AND statusCategory != Done AND (summary ~ "reset"'), asked)
        self.assertNotIn("= OPS", asked)

    def test_what_is_open_and_what_was_done_lately_with_keys(self):
        self.acli.add("a", status="Done", body="why", at="2026-12-02T10:00:00.000+0530")
        self.acli.add("b", body="what")
        opened, done = self.client().latest(30)
        self.assertEqual([i["number"] for i in opened], ["PAY-2"])
        self.assertEqual({k: done[0][k] for k in ("number", "title", "kind", "names", "at")},
                         {"number": "PAY-1", "title": "a", "kind": "issue", "names": [], "at": "2026-12-02T04:30:00Z"})
        self.assertEqual((done[0]["body"], opened[0]["body"]), ("why", "what"))

    def test_work_that_was_called_off_is_not_finished(self):
        for title, resolution, status in (("Built", "Done", "Done"), ("Never", "Won't Do", "Done"), ("Twice", "Duplicate", "Done"), ("Shipped", None, "Shipped"),
                                          ("Off", None, "Cancelled")):
            self.acli.states["Cancelled"] = "done"
            self.acli.issues[self.acli.add(title, status=status)]["resolution"] = {"name": resolution} if resolution else None
        self.assertEqual([d["title"] for d in self.client().latest(30)[1]], ["Shipped", "Built"])

    def test_who_opened_an_issue_and_whether_they_are_known_to_be_of_the_project(self):
        self.acli.add("Sam's")
        self.send(self.waits(self.client().create_issue, "Mine", "b"))
        self.client().create_issue("Mine", "b")
        self.assertEqual(self.client().author_of("PAY-1"), {"by": "Sam", "member": None})  # Jira tells only an administrator
        self.assertEqual(self.client().author_of("PAY-2"), {"by": "Sam", "member": True})  # filed from this repository, by the answer Jira gave
        self.assertEqual(self.client().author_of("PAY-9"), {"by": None, "member": None})

    def test_a_field_acli_does_not_give_leaves_the_rest(self):
        self.acli.fields = {"key", "issuetype", "summary", "status", "assignee", "priority", "labels"}
        self.acli.add("a", status="Done")
        self.assertEqual([(d["number"], d["at"]) for d in self.client().latest(30)[1]], [("PAY-1", None)])

    def test_a_refused_resolution_costs_neither_the_dates_nor_the_text(self):
        self.acli.fields = {"key", "issuetype", "summary", "status", "labels", "resolutiondate", "description"}
        self.acli.add("a", status="Done", body="why", at="2026-12-02T10:00:00.000+0000")
        self.assertEqual([(d["at"], d["body"]) for d in self.client().latest(30)[1]], [("2026-12-02T10:00:00Z", "why")])


class SignIn(Base):
    def refused(self, verb="workitem view", said=(1, "", "")):
        self.acli.fails = {verb: said}
        with self.assertRaises(Refused) as caught:
            self.client().view_issue("PAY-1")
        return str(caught.exception)

    def test_not_installed(self):
        self.assertIn("is not installed", self.refused("", (127, "", "acli is not installed")))

    def test_not_signed_in_names_the_one_command(self):
        self.assertIn("acli jira auth login --web", self.refused("auth", (1, "", "unauthorized: use 'acli jira auth login' to authenticate")))
        self.assertIn("acli jira auth login --web", self.refused("workitem", (1, "", "401 Unauthorized")))

    def test_another_site_stops_before_anything_is_read_or_prepared(self):
        self.acli.site = "other.jira.example"
        for verb in (lambda c: c.view_issue("PAY-1"), lambda c: c.create_issue("t", "b")):
            with self.assertRaisesRegex(Refused, "other.jira.example.*clinic.jira.example"):
                verb(self.client())
        self.assertEqual([a[2:4] for a in self.acli.seen], [["auth", "status"]] * 2)

    def test_a_site_whose_name_only_ends_the_same_is_another_site(self):
        self.acli.site = "my-clinic.jira.example"
        with self.assertRaises(Refused):
            self.client().view_issue("PAY-1")

    def test_no_site_said_stops_a_read_and_a_write(self):
        self.acli.add("a")
        self.acli.fails = {"auth status": (0, "ok", "")}
        for verb in (lambda c: c.view_issue("PAY-1"), lambda c: c.list_issues(), lambda c: c.create_issue("t", "b")):
            with self.assertRaisesRegex(Refused, "does not say which site"):
                verb(self.client())

    def test_no_token_that_acli_prints_is_kept_or_said(self):
        self.acli.add("a")
        said = []
        for fails in ({}, {"auth status": (1, "Token: %s" % TOKEN, "")}, {"auth status": (0, "Token: %s" % TOKEN, "")}):
            self.acli.fails = fails
            for verb in (lambda c: c.create_issue("t", "b"), lambda c: c.close_issue("PAY-1", "x")):
                with self.assertRaises(Refused) as caught:
                    verb(self.client())
                said.append(str(caught.exception) + repr(vars(caught.exception)))
        self.assertNotIn(TOKEN, "".join(said))
        for at, _, names in os.walk(self.root):
            for name in names:
                with open(os.path.join(at, name), "rb") as fh:
                    self.assertNotIn(TOKEN.encode(), fh.read(), name)

    def test_no_right_and_no_answer(self):
        self.assertIn("may not", self.refused(said=(1, "", "403 Forbidden")))
        self.assertIn("did not answer", self.refused(said=(1, "", "dial tcp: lookup clinic.jira.example: no such host")))

    def test_settings_that_lack_the_site_or_the_project(self):
        for own in ({"site": ""}, {"project": None}, {"site": "http://clinic.jira.example"}, {"site": "https://"}, {"project": "PAY 1"}):
            with self.assertRaises(Refused, msg=own):
                self.client(**own).view_issue("PAY-1")


class Writing(Base):
    def test_no_write_leaves_the_client(self):
        self.acli.add("a")
        c = self.client()
        for verb, args in ((c.create_issue, ("t", "b", "Bug")), (c.comment_issue, ("PAY-1", "x")), (c.close_issue, ("PAY-1", "x"))):
            self.waits(verb, *args)
        self.assertEqual(self.acli.writes(), [])

    def test_a_bug_from_the_line_to_the_issue(self):
        c = self.client()
        asked = ("The link's text", "It `stays`", "Bug", ["bug", "from user"])
        w = self.waits(c.create_issue, *asked)
        self.assertEqual(len(w.send), 1)
        self.assertRegex(w.send[0], r"^python3 \S+tracker\.py signed-in && acli jira workitem create --from-json \S+ --json > \S+ 2>&1$")
        for words in ("https://" + SITE, "The link's text", "It `stays`", "Bug", "PAY"):
            self.assertIn(words, w.page)
        self.send(w)
        made = c.create_issue(*asked)  # the search does not show it yet
        self.assertEqual((made["number"], made["title"], made["labels"], made["type"]), ("PAY-1", "The link's text", ["bug", "from-user"], "Bug"))
        self.assertEqual(len(self.acli.writes()), 1)

    def test_the_line_runs_as_it_stands_in_a_real_shell(self):
        os.makedirs(os.path.join(self.root, ".garura", "core"))
        with open(os.path.join(self.root, ".garura", "core", "config.yaml"), "w", encoding="utf-8") as fh:
            fh.write("tracker:\n  platform: github\n  issues: jira\njira:\n  site: https://%s\n  project: PAY\n" % SITE)
        w = self.waits(self.client(done="It's done").create_issue, "Tom's \"link\" $HOME", "b")
        bin_ = os.path.join(self.root, "bin")
        os.makedirs(bin_)
        with open(os.path.join(bin_, "acli"), "w", encoding="utf-8") as fh:
            fh.write('#!/bin/sh\n[ "$2" = auth ] && { echo "Site: ' + SITE + '"; exit 0; }\nprintf \'{"key": "PAY-1"}\'\necho "$@" >&2\n')
        os.chmod(os.path.join(bin_, "acli"), 0o755)
        subprocess.run(["sh", "-c", w.send[0]], cwd=self.root, check=True, env=dict(os.environ, PATH=bin_ + os.pathsep + os.environ["PATH"]))
        with open(self.answer_file(w), encoding="utf-8") as fh:
            self.assertIn("jira workitem create --from-json .git/garura-to-send/", fh.read())
        self.acli.add("Tom's \"link\" $HOME")
        self.assertEqual(self.client().create_issue("Tom's \"link\" $HOME", "b")["number"], "PAY-1")

    def test_a_create_jira_refused_says_why_and_may_be_tried_again(self):
        c = self.client()
        with open(self.answer_file(self.waits(c.create_issue, "t", "b")), "w", encoding="utf-8") as fh:
            fh.write('{"errorMessages": [], "errors": {"components": "Component is required."}}')
        with self.assertRaisesRegex(Refused, "Component is required.*type its key"):
            c.create_issue("t", "b")
        self.assertEqual(len(self.waits(c.create_issue, "t", "b").send), 1)

    def test_the_same_title_after_the_first_was_closed_is_a_new_issue(self):
        c = self.client()
        self.send(self.waits(c.create_issue, "Again", "b"))
        self.acli.issues["PAY-1"]["status"] = "Done"
        self.assertEqual(len(self.waits(c.create_issue, "Again", "b").send), 1)

    def test_an_open_issue_with_the_same_title_is_used_and_none_is_added(self):
        self.acli.add("The link never expires")
        self.assertEqual(self.client().create_issue("The link never expires", "b", "Bug")["number"], "PAY-1")

    def test_the_kind_is_one_the_project_has(self):
        def kind(asked, types):
            self.acli.types = types
            w = self.waits(self.client().create_issue, "t %s %s" % (asked, types), "b", asked)
            return self.sent_file(w, "--from-json")["type"]
        self.assertEqual(kind("Bug", ("Bug", "Task")), "Bug")
        self.assertEqual(kind("Bug", ("Task",)), "Task")
        self.assertEqual(kind("Feature", ("Story", "Task")), "Story")
        self.assertEqual(kind(None, ("Bug", "Task", "Story")), "Task")
        self.assertEqual(kind("Chore", ("Initiative",)), "Initiative")

    def test_a_comment_is_sent_once_and_counts_as_this_persons(self):
        self.acli.add("a")
        c, body = self.client(), "## QA verdict for PAY-1: PASS\n\n- all of it"
        w = self.waits(c.comment_issue, "PAY-1", body)
        self.assertRegex(w.send[0], r"&& acli jira workitem comment create --key PAY-1 --body-file \S+ --json > \S+ 2>&1$")
        self.assertIn("all of it", w.page)
        self.send(w)
        self.assertIsNone(c.comment_issue("PAY-1", body))
        self.assertEqual(len(self.acli.issues["PAY-1"]["comments"]), 1)
        self.assertEqual([(m["body"], m["member"]) for m in c.view_issue("PAY-1", comments=True)["comments"]], [(body, True)])

    def test_closing_is_a_comment_and_a_move_each_on_its_own_line(self):
        self.acli.add("a")
        c = self.client()
        w = self.waits(c.close_issue, "PAY-1", "Landed on main in abc123")
        self.assertRegex(w.send[1], r"&& acli jira workitem transition --key PAY-1 --status Done --yes --json > \S+ 2>&1$")
        self.assertEqual(len(w.send), 2)
        self.send(w)
        self.assertIsNone(c.close_issue("PAY-1", "Landed on main in abc123"))
        self.assertEqual(self.acli.issues["PAY-1"]["status"], "Done")

    def test_the_teams_own_word_for_done(self):
        self.acli.add("a")
        self.assertIn("--status 'Ready to ship'", self.waits(self.client(done="Ready to ship").close_issue, "PAY-1").send[0])

    def test_an_issue_that_is_done_is_left_alone(self):
        self.acli.add("a", status="Shipped")
        self.assertIsNone(self.client().close_issue("PAY-1", "Landed"))

    def test_a_description_is_never_rewritten(self):
        with self.assertRaises(jira_tracker.NoSuchVerb):
            self.client().edit_issue_body("PAY-1", "x")

    def test_what_a_title_holds_never_runs(self):
        w = self.waits(self.client().create_issue, "$(touch hacked) `x`; rm -rf ~", "b")
        self.assertNotIn("touch", w.send[0])
        with self.assertRaises(Refused):
            self.client().comment_issue("PAY-1; rm", "b")

    def test_what_is_prepared_stays_out_of_git(self):
        self.acli.add("a")
        self.waits(self.client().comment_issue, "PAY-1", "x")
        self.waits(self.client().create_issue, "t", "b")
        out = subprocess.run(["git", "-C", self.root, "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout
        self.assertEqual(out, "")

    def test_a_line_names_what_it_sends_from_the_projects_folder(self):
        self.assertIn(" .git/garura-to-send/", self.waits(self.client().create_issue, "t", "b").send[0])


LOST = {"a timeout": 'Post "https://clinic.jira.example/rest/api/3/issue": context deadline exceeded (Client.Timeout exceeded while awaiting headers)',
        "a reset connection": "Error: read tcp 10.0.0.1:5000: connection reset by peer", "a gateway": "502 Bad Gateway", "nothing": "",
        "words nobody knows": "Something went on", "a JSON error of the network": '{"error": "net/http: TLS handshake timeout"}'}


class WhatJiraAnswered(Base):
    """A write is known by what acli answered, never by words that look the same."""

    def test_a_new_issue_whose_answer_was_lost_is_never_offered_again(self):
        for name, printed in LOST.items():
            self.acli = MadeUpAcli()
            title = "Lost to %s" % name
            self.acli.printed = (printed, True)
            self.send(self.waits(self.client().create_issue, title, "b", "Bug"))
            for _ in range(3):
                with self.assertRaisesRegex(Refused, "may already be there", msg=name) as caught:
                    self.client().create_issue(title, "b", "Bug")
                self.assertNotIsInstance(caught.exception, Waiting, name)
            self.acli.lag.clear()  # the search shows it now
            self.assertEqual(self.client().create_issue(title, "b", "Bug")["number"], "PAY-1", name)
            self.assertEqual(len(self.acli.issues), 1, name)

    def test_a_new_issue_is_known_by_its_key_in_any_shape(self):
        for shape in ('{"results": [{"key": "PAY-1", "status": "SUCCESS"}]}', 'Warning: a new version is out.\n{"key": "PAY-1"}', "✓ Work item PAY-1 created",
                      '{"key": "PAY-1"}\nTeamwork Graph CLI is now recommended.'):
            self.acli = MadeUpAcli()
            self.acli.printed = (shape, True)
            title = "Shape %s" % len(shape)
            self.send(self.waits(self.client().create_issue, title, "b"))
            self.assertEqual(self.client().create_issue(title, "b")["number"], "PAY-1", shape)

    def test_a_number_in_a_key_is_no_answer_of_the_network(self):
        for key in ("PAY-401", "PAY-403", "PAY-404", "PAY-502"):
            self.assertEqual(jira_tracker.outcome("✓ Work item %s created" % key)[0], "done", key)
            self.assertEqual(jira_tracker.outcome("Error: %s: context deadline exceeded" % key)[0], "unknown", key)
        self.acli.add("a")
        self.acli.issues["PAY-404"] = self.acli.issues.pop("PAY-1")
        self.acli.fails = {"workitem view": (1, "", "PAY-404: i/o timeout")}
        with self.assertRaisesRegex(Refused, "did not answer"):  # and not "there is no such issue"
            self.client().view_issue("PAY-404")

    def test_what_a_mixed_or_unreadable_answer_says(self):
        for said, want in (("Warning: you lack permission to see the board.\n✓ Work item PAY-7 created", "done"),
                           ("Error: work item could not be created: 403 Forbidden", "refused"),
                           ("Error: failed to parse: invalid character '<' looking for beginning of value", "unknown"),
                           ("Comment can't be added", "refused"), ("Comment can’t be added", "refused"), ("Summary is required when a work item is created", "refused"),
                           ("401 Unauthorized: the token created for this app has expired", "refused"),
                           ("✓ Work item PAY-7 created: the 404 page is not found", "done"), ("Work item PAY-403 created", "done"),
                           ("The comment wasn't added", "unknown"), ("The work item isn't created yet", "unknown"),
                           ("✓ Signed in\nError: the write broke off", "unknown"), ("PAY-403 is in an odd state", "unknown"),
                           ("unexpected end of JSON input", "unknown"), ("Error: the issue was not created", "unknown"),
                           ('{"errorMessages": ["Field network is required."]}', "refused")):
            self.assertEqual(jira_tracker.outcome(said)[0], want, said)

    def test_a_key_that_cannot_be_viewed_is_said_and_nothing_is_offered(self):
        w = self.waits(self.client().create_issue, "Hidden", "b")
        self.acli.printed = ('{"key": "PAY-44"}', False)
        self.send(w)
        for _ in range(2):
            with self.assertRaisesRegex(Refused, r"\(PAY-44\).*may already be there"):
                self.client().create_issue("Hidden", "b")
        self.assertTrue(os.path.isfile(self.answer_file(w)))

    def test_a_clear_refusal_says_why_and_may_be_tried_again(self):
        for printed, why in (("403 Forbidden", "may not do this in PAY"), ("Error: 401 Unauthorized", "acli jira auth login --web"),
                             ('{"errorMessages": ["The project is archived."], "errors": {}}', "The project is archived"), ("Summary is required", "Summary is required")):
            self.acli.printed = (printed, False)
            self.send(self.waits(self.client().create_issue, "t", "b"))
            with self.assertRaisesRegex(Refused, why) as caught:
                self.client().create_issue("t", "b")
            self.assertNotIsInstance(caught.exception, Waiting)
        self.waits(self.client().create_issue, "t", "b")

    def test_a_refused_comment_says_why(self):
        self.acli.add("a")
        self.acli.printed = ("403 Forbidden", False)
        self.send(self.waits(self.client().comment_issue, "PAY-1", "x"))
        with self.assertRaisesRegex(Refused, "did not take the comment on PAY-1: Your Jira account may not") as caught:
            self.client().comment_issue("PAY-1", "x")
        self.assertNotIsInstance(caught.exception, Waiting)

    def test_a_comment_whose_answer_was_lost_is_said_and_not_offered_again(self):
        self.acli.add("a")
        self.acli.printed = (LOST["a timeout"], True)
        self.send(self.waits(self.client().comment_issue, "PAY-1", "x"))
        with self.assertRaisesRegex(Refused, "may already be there. Look at https://clinic.jira.example/browse/PAY-1") as caught:
            self.client().comment_issue("PAY-1", "x")
        self.assertNotIsInstance(caught.exception, Waiting)
        self.assertIsNone(self.client().view_issue("PAY-1", comments=True)["comments"][0]["member"])

    def test_only_the_comment_with_the_answered_id_is_a_members(self):
        self.acli.add("a")
        body = "## QA verdict for PAY-1: PASS"
        self.acli.say("PAY-1", body, who="Sam")
        w = self.waits(self.client().comment_issue, "PAY-1", body)  # Sam's same words do not stand in for it
        self.acli.say("PAY-1", body, who="Sam")
        self.send(w)
        self.assertIsNone(self.client().comment_issue("PAY-1", body))
        self.assertEqual([(c["author"], c["member"]) for c in self.client().view_issue("PAY-1", comments=True)["comments"]], [("Sam", None), ("Sam", None), ("Dana", True)])

    def test_an_answer_with_no_id_is_sent_and_never_a_members(self):
        self.acli.add("a")
        self.acli.printed = ("✓ Comment added to PAY-1", True)
        self.send(self.waits(self.client().comment_issue, "PAY-1", "x"))
        for _ in range(3):
            self.assertIsNone(self.client().comment_issue("PAY-1", "x"))
        self.assertEqual([c["member"] for c in self.client().view_issue("PAY-1", comments=True)["comments"]], [None])

    def test_a_file_somebody_committed_makes_no_comment_a_members(self):
        self.acli.add("a")
        self.acli.say("PAY-1", "pass", who="Sam")
        for folder in (".garura/project/issues/PAY-1/context/to-send", "garura-to-send/PAY-1"):
            os.makedirs(os.path.join(self.root, folder))
            for name, text in (("ids.json", '["101"]'), ("comment-x.json", json.dumps(jira_text.document("pass"))), ("comment-x.json.answer", '{"id": "101"}')):
                with open(os.path.join(self.root, folder, name), "w", encoding="utf-8") as fh:
                    fh.write(text)
        self.assertIsNone(self.client().view_issue("PAY-1", comments=True)["comments"][0]["member"])

    def test_words_jira_gives_back_in_another_form_lead_to_no_second_comment(self):
        self.acli.add("a")
        self.send(self.waits(self.client().comment_issue, "PAY-1", "See [the plan](https://git.example.com/p) **now**"))
        self.acli.issues["PAY-1"]["comments"][0]["body"] = "See https://git.example.com/p|smart-link now"
        for _ in range(3):
            self.assertIsNone(self.client().comment_issue("PAY-1", "See [the plan](https://git.example.com/p) **now**"))

    def test_the_same_verdict_after_another_one_is_a_comment_of_its_own(self):
        self.acli.add("a")
        for word in ("pass", "fail", "pass"):
            self.send(self.waits(self.client().comment_issue, "PAY-1", word))
            self.assertIsNone(self.client().comment_issue("PAY-1", word))
            self.assertIsNone(self.client().comment_issue("PAY-1", word))  # run once more: nothing new
        self.assertEqual([c["body"] for c in self.client().view_issue("PAY-1", comments=True)["comments"]], ["pass", "fail", "pass"])

    def test_a_remark_or_a_bot_after_a_comment_leads_to_no_second_one(self):
        self.acli.add("a")
        for body in ("## QA verdict for PAY-1: pass", "Plain words"):
            self.send(self.waits(self.client().comment_issue, "PAY-1", body))
            self.assertIsNone(self.client().comment_issue("PAY-1", body))
            self.acli.say("PAY-1", "A pull request was merged.", who="A bot")
            for _ in range(2):
                self.assertIsNone(self.client().comment_issue("PAY-1", body))

    def test_a_colleagues_newer_verdict_makes_the_same_verdict_a_new_one(self):
        self.acli.add("a")
        body = "## QA verdict for PAY-1: pass"
        self.send(self.waits(self.client().comment_issue, "PAY-1", body))
        self.assertIsNone(self.client().comment_issue("PAY-1", body))
        self.acli.say("PAY-1", "## QA verdict for PAY-1: fail", who="Sam")
        self.assertEqual(len(self.waits(self.client().comment_issue, "PAY-1", body).send), 1)

    def test_a_comment_with_no_id_is_not_owed_after_the_move(self):
        self.acli.add("a")
        w = self.waits(self.client().close_issue, "PAY-1", "Landed")
        self.acli.printed = ("✓ Comment added", True)
        self.acli.line(w.send[0], self.root)
        self.acli.printed = None
        for _ in range(2):  # the move was turned down at first
            self.assertEqual(len(self.waits(self.client().close_issue, "PAY-1", "Landed").send), 1)
        self.acli.line(w.send[1], self.root)
        self.assertEqual([self.client().owed("PAY-1", "Landed") for _ in range(3)], [None] * 3)

    def test_a_refused_comment_beside_a_move_that_worked_is_still_owed(self):
        self.acli.add("a")
        w = self.waits(self.client().close_issue, "PAY-1", "Landed")
        self.acli.printed = ("403 Forbidden", False)
        self.acli.line(w.send[0], self.root)
        self.acli.printed = None
        self.acli.line(w.send[1], self.root)
        self.assertIsNone(self.client().close_issue("PAY-1", "Landed"))
        self.assertRegex(self.client().owed("PAY-1", "Landed"), "still owed, because Jira did not take it: Your Jira account may not")
        self.assertRegex(self.client().owed("PAY-1", "Landed elsewhere"), "was not sent")

    def test_a_comment_that_went_through_is_owed_no_more_and_is_a_members(self):
        self.acli.add("a")
        self.send(self.waits(self.client().close_issue, "PAY-1", "Landed"))
        self.assertIsNone(self.client().owed("PAY-1", "Landed"))
        self.assertTrue(self.client().view_issue("PAY-1", comments=True)["comments"][0]["member"])

    def test_a_move_the_workflow_refuses_leaves_only_the_move_and_says_why(self):
        self.acli.add("a")
        self.acli.moves = set()
        self.send(self.waits(self.client().close_issue, "PAY-1", "Landed"))
        again = self.waits(self.client().close_issue, "PAY-1", "Landed")
        self.assertEqual(len(again.send), 1)
        for words in ("still open", "To Do", "No allowed transitions"):
            self.assertIn(words, str(again))

    def test_an_issue_reopened_after_its_move_is_not_a_refused_move(self):
        self.acli.add("a")
        self.send(self.waits(self.client().close_issue, "PAY-1"))
        self.acli.issues["PAY-1"]["status"] = "In Review"
        self.assertIn("waits for a yes before it moves to Done", str(self.waits(self.client().close_issue, "PAY-1")))


class WhereItIsKept(Base):
    def test_a_link_is_never_followed(self):
        outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, outside)
        self.acli.add("a")
        folder = os.path.join(self.root, ".git", "garura-to-send")
        os.symlink(outside, folder)
        for verb in (lambda c: c.create_issue("t", "b"), lambda c: c.comment_issue("PAY-1", "x"), lambda c: c.close_issue("PAY-1", "x")):
            with self.assertRaisesRegex(Refused, "A link stands at"):
                verb(self.client())
        os.remove(folder)
        os.makedirs(os.path.join(folder, "PAY-1"))
        os.symlink(os.path.join(outside, "x"), os.path.join(folder, "PAY-1", "move.json.answer"))
        with self.assertRaisesRegex(Refused, "A link stands at"):
            self.client().close_issue("PAY-1", "x")
        self.assertEqual(os.listdir(outside), [])

    def test_the_site_is_asked_again_right_before_the_line_writes(self):
        w = self.waits(self.client().create_issue, "t", "b")
        self.acli.site = "other.jira.example"
        self.assertEqual(self.send(w), [(1, "another site")])
        self.assertEqual(self.acli.issues, {})

    def test_every_page_names_the_site(self):
        self.acli.add("a")
        for verb in (lambda c: c.create_issue("t", "b"), lambda c: c.comment_issue("PAY-1", "x"), lambda c: c.close_issue("PAY-1", "x")):
            self.assertIn("https://" + SITE, self.waits(verb, self.client()).page)

    def test_a_long_title_is_refused_and_a_long_text_is_cut(self):
        with self.assertRaisesRegex(Refused, "300 characters, and Jira takes at most 255"):
            self.client().create_issue("t" * 300, "b")
        self.acli.add("a")
        w = self.waits(self.client().comment_issue, "PAY-1", "word " * 9000)
        self.assertIn("Cut here", w.page)
        self.assertLess(len(json.dumps(self.sent_file(w, "--body-file"))), 32000)

    def test_every_open_issue_is_listed_however_many(self):
        for n in range(130):
            self.acli.add("t%d" % n)
        self.assertEqual(len(self.client().list_issues()), 130)


if __name__ == "__main__":
    unittest.main()
