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

    def add(self, title, kind="Bug", status="To Do", body="", labels=(), at=None):
        key = "PAY-%d" % (len(self.issues) + 1)
        self.issues[key] = {"summary": title, "issuetype": {"name": kind}, "status": status, "labels": list(labels),
                            "description": jira_text.document(body), "comments": [], "resolutiondate": at}
        return key

    def _row(self, key):
        i = self.issues[key]
        return {"key": key, "fields": {
            "summary": i["summary"], "issuetype": i["issuetype"], "labels": i["labels"], "description": i["description"],
            "resolutiondate": i["resolutiondate"],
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
            return 0, "✓ Authenticated\n  Site: %s\n  Email: %s\n  Authentication Type: oauth\n" % (self.site, self.me), ""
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
            return 0, json.dumps(rows[:int(flags["--limit"])]), ""
        return self.write(words, flags)

    def write(self, words, flags):
        if words.startswith("workitem create"):
            with open(flags["--from-json"], encoding="utf-8") as fh:
                given = json.load(fh)
            key = self.add(given["summary"], given["type"], labels=given.get("labels") or [])
            self.issues[key]["description"] = given["description"]
            self.lag.add(key)
            return 0, json.dumps({"key": key}), ""
        if words.startswith("workitem comment create"):
            with open(flags["--body-file"], encoding="utf-8") as fh:
                self.issues[flags["--key"]]["comments"].append({"author": {"displayName": "Dana"}, "body": json.load(fh),
                                                                "created": "2026-12-01T10:00:00.000+0000"})
            return 0, "{}", ""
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
        argv, out = argv[:argv.index(">")], argv[argv.index(">") + 1]
        code, said, err = self([os.path.join(root, a) if a.startswith(".garura/") else a for a in argv])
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
        self.acli.add("a", status="Done", body="why", at="2026-12-02T10:00:00.000+0000")
        self.acli.add("b")
        opened, done = self.client().latest(30)
        self.assertEqual([i["number"] for i in opened], ["PAY-2"])
        self.assertEqual({k: done[0][k] for k in ("number", "title", "kind", "names", "at")},
                         {"number": "PAY-1", "title": "a", "kind": "issue", "names": [], "at": "2026-12-02T10:00:00.000+0000"})

    def test_a_field_acli_does_not_give_leaves_the_rest(self):
        self.acli.fields = {"key", "issuetype", "summary", "status", "assignee", "priority", "labels"}
        self.acli.add("a", status="Done")
        self.assertEqual([(d["number"], d["at"]) for d in self.client().latest(30)[1]], [("PAY-1", None)])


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

    def test_no_site_said_lets_a_read_go_on_and_no_write(self):
        self.acli.add("a")
        self.acli.fails = {"auth status": (0, "ok", "")}
        self.assertEqual(self.client().view_issue("PAY-1")["title"], "a")
        with self.assertRaisesRegex(Refused, "does not say which site"):
            self.client().create_issue("t", "b")

    def test_no_right_and_no_answer(self):
        self.assertIn("may not", self.refused(said=(1, "", "403 Forbidden")))
        self.assertIn("did not answer", self.refused(said=(1, "", "dial tcp: lookup clinic.jira.example: no such host")))

    def test_settings_that_lack_the_site_or_the_project(self):
        for own in ({"site": ""}, {"project": None}, {"site": "http://clinic.jira.example"}, {"site": "https://"}, {"project": "PAY 1"}):
            with self.assertRaises(Refused, msg=own):
                self.client(**own).view_issue("PAY-1")

    def test_who_is_signed_in(self):
        self.assertEqual(self.client().me(), "dana@clinic.example")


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
        self.assertTrue(w.send[0].startswith("acli jira workitem create --from-json "), w.send)
        for words in ("The link's text", "It `stays`", "Bug", "PAY"):
            self.assertIn(words, w.page)
        self.send(w)
        made = c.create_issue(*asked)  # the search does not show it yet
        self.assertEqual((made["number"], made["title"], made["labels"], made["type"]), ("PAY-1", "The link's text", ["bug", "from-user"], "Bug"))
        self.assertEqual(len(self.acli.writes()), 1)

    def test_the_line_runs_as_it_stands_in_a_real_shell(self):
        w = self.waits(self.client(done="It's done").create_issue, "Tom's \"link\" $HOME", "b")
        bin_ = os.path.join(self.root, "bin")
        os.makedirs(bin_)
        with open(os.path.join(bin_, "acli"), "w", encoding="utf-8") as fh:
            fh.write('#!/bin/sh\nprintf \'{"key": "PAY-1"}\'\necho "$@" >&2\n')
        os.chmod(os.path.join(bin_, "acli"), 0o755)
        subprocess.run(["sh", "-c", w.send[0]], cwd=self.root, check=True, env=dict(os.environ, PATH=bin_ + os.pathsep + os.environ["PATH"]))
        with open(self.answer_file(w), encoding="utf-8") as fh:
            self.assertIn("jira workitem create --from-json .garura/", fh.read())
        self.acli.add("Tom's \"link\" $HOME")
        self.assertEqual(self.client().create_issue("Tom's \"link\" $HOME", "b")["number"], "PAY-1")

    def test_an_answer_that_was_lost_is_looked_up_and_never_sent_again(self):
        c = self.client()
        w = self.waits(c.create_issue, "Lost", "b", "Bug")
        self.send(w)
        open(self.answer_file(w), "w").close()
        with self.assertRaisesRegex(Refused, "may already be there") as caught:
            c.create_issue("Lost", "b", "Bug")
        self.assertNotIsInstance(caught.exception, Waiting)
        self.acli.lag.clear()
        self.assertEqual(c.create_issue("Lost", "b", "Bug")["number"], "PAY-1")

    def test_a_lost_answer_is_asked_again_once_the_search_has_caught_up(self):
        c = self.client()
        out = self.answer_file(self.waits(c.create_issue, "Never arrived", "b"))
        open(out, "w").close()
        os.utime(out, (1, 1))
        self.assertEqual(len(self.waits(c.create_issue, "Never arrived", "b").send), 1)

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
            with open(os.path.join(self.root, shlex.split(w.send[0])[5]), encoding="utf-8") as fh:
                return json.load(fh)["type"]
        self.assertEqual(kind("Bug", ("Bug", "Task")), "Bug")
        self.assertEqual(kind("Bug", ("Task",)), "Task")
        self.assertEqual(kind("Feature", ("Story", "Task")), "Story")
        self.assertEqual(kind(None, ("Bug", "Task", "Story")), "Task")
        self.assertEqual(kind("Chore", ("Initiative",)), "Initiative")

    def test_a_comment_is_sent_once_and_counts_as_this_persons(self):
        self.acli.add("a")
        c, body = self.client(), "## QA verdict for PAY-1: PASS\n\n- all of it"
        w = self.waits(c.comment_issue, "PAY-1", body)
        self.assertRegex(w.send[0], r"^acli jira workitem comment create --key PAY-1 --body-file \S+ --json > \S+ 2>&1$")
        self.assertIn("all of it", w.page)
        self.send(w)
        self.assertIsNone(c.comment_issue("PAY-1", body))
        self.assertEqual(len(self.acli.issues["PAY-1"]["comments"]), 1)
        self.assertEqual([(m["body"], m["member"]) for m in c.view_issue("PAY-1", comments=True)["comments"]], [(body, True)])

    def test_another_persons_comment_never_counts_as_a_members(self):
        self.acli.add("a")
        self.acli.issues["PAY-1"]["comments"] = [{"author": {"displayName": "Sam"}, "body": "## QA verdict for PAY-1: PASS", "created": "t"}]
        self.assertIsNone(self.client().view_issue("PAY-1", comments=True)["comments"][0]["member"])

    def test_a_comment_that_was_only_prepared_never_counts(self):
        self.acli.add("a")
        self.waits(self.client().comment_issue, "PAY-1", "## QA verdict for PAY-1: PASS")
        self.acli.issues["PAY-1"]["comments"] = [{"author": {"displayName": "Sam"}, "body": "## QA verdict for PAY-1: PASS", "created": "t"}]
        self.assertIsNone(self.client().view_issue("PAY-1", comments=True)["comments"][0]["member"])

    def test_closing_is_a_comment_and_a_move_each_on_its_own_line(self):
        self.acli.add("a")
        c = self.client()
        w = self.waits(c.close_issue, "PAY-1", "Landed on main in abc123")
        self.assertRegex(w.send[1], r"^acli jira workitem transition --key PAY-1 --status Done --yes --json > \S+ 2>&1$")
        self.assertEqual(len(w.send), 2)
        self.send(w)
        self.assertIsNone(c.close_issue("PAY-1", "Landed on main in abc123"))
        self.assertEqual(self.acli.issues["PAY-1"]["status"], "Done")

    def test_the_teams_own_word_for_done(self):
        self.acli.add("a")
        self.assertIn("--status 'Ready to ship'", self.waits(self.client(done="Ready to ship").close_issue, "PAY-1").send[0])

    def test_a_move_the_workflow_refuses_leaves_only_the_move(self):
        self.acli.add("a")
        self.acli.moves = set()
        c = self.client()
        sent = self.send(self.waits(c.close_issue, "PAY-1", "Landed"))
        self.assertEqual([code for code, _ in sent], [0, 1])
        again = self.waits(c.close_issue, "PAY-1", "Landed")
        self.assertEqual(len(again.send), 1)
        self.assertIn("still open", str(again))
        self.assertIn("No allowed transitions", str(again))
        self.assertIn("To Do", str(again))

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

    def test_a_line_names_no_path_of_this_machine(self):
        self.assertNotIn(self.root, self.waits(self.client().create_issue, "t", "b").send[0])


if __name__ == "__main__":
    unittest.main()
