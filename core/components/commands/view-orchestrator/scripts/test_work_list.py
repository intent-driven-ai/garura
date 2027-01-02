#!/usr/bin/env python3
"""Tests for work_list.py: the list, the groups and their order, and what the panel shows once a minute.

    python3 test_work_list.py
"""
import contextlib
import datetime
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import work_list as wl  # noqa: E402

NOW = 1_800_000_000  # 2027-01-15
DAY = 86400


def at(days_ago):
    return datetime.datetime.fromtimestamp(NOW - days_ago * DAY, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def issue(n, title="An issue", body="", state="open"):
    return {"number": n, "title": title, "body": body, "state": state, "labels": [], "url": "", "type": None}


def done(n, title="Done", days=1, kind="issue", names=(), body=""):
    return {"number": n, "title": title, "kind": kind, "names": list(names), "at": at(days), "body": body, "url": ""}


class Client:
    issues_on = "github"

    def __init__(self, opened=(), finished=(), others=None, outsiders=()):
        self.opened, self.finished, self.others, self.outsiders, self.asked = list(opened), list(finished), others or {}, {str(n) for n in outsiders}, []

    def latest(self, limit):
        return {"open": self.opened, "done": self.finished}

    def view_issue(self, n):
        return self.others.get(str(n))

    def author_of(self, n):
        self.asked.append(str(n))
        return {"by": "a stranger" if str(n) in self.outsiders else "a maintainer", "member": str(n) not in self.outsiders}


class Project(unittest.TestCase):
    """A project with git, and a profile of its own, so no test reads the person's list."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = os.path.join(os.path.realpath(self.dir.name), "clinic")
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Dev")
        self.git("config", "user.email", "dev@example.com")
        before = {k: os.environ.get(k) for k in ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_SESSION_ID")}
        self.addCleanup(lambda: [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in before.items()])
        os.environ.update(CLAUDE_CONFIG_DIR=os.path.join(self.dir.name, "profile"), CLAUDE_CODE_SESSION_ID="me")
        self.base = wl.base_of(self.root)

    def git(self, *args, **env):
        subprocess.run(["git", "-C", self.root] + list(args), check=True, capture_output=True, env=dict(os.environ, **env))

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def run_it(self, *args, client=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = wl.main(["--project", self.root] + [str(a) for a in args], client=client)
        return code, out.getvalue()

    def ok(self, *args, **kw):
        code, said = self.run_it(*args, **kw)
        self.assertEqual(code, 0, said)
        return said

    def minute(self, *a, **kw):
        return json.loads(self.ok("minute", client=Client(*a, **kw)))

    def list(self):
        with open(self.base + ".json", encoding="utf-8") as fh:
            return json.load(fh)

    def model(self, **stages):
        lines = ["intents:", "- id: bi-1", "  title: Patients book without calling", "capabilities:", "- id: cap-booking", "features:"]
        for name, stage in stages.items():
            lines += ["- id: fn-%s" % name, "  stage: %s" % stage]
        self.write(".garura/product/product/clinic/_index.yaml", "\n".join(lines) + "\n")


class ANewProject(Project):
    """S1, S2: the panel fills itself before there is any list."""

    def test_open_and_finished_work_shows_with_no_list_and_nothing_is_asked(self):
        found = self.minute([issue(24, "The day list prints twice")], [done(14, "Visits can be cancelled")])
        self.assertEqual([i["number"] for i in found["open"]], [24])
        self.assertEqual([d["title"] for d in found["done"]], ["Visits can be cancelled"])
        self.assertEqual((found["ok"], found["drift"], found["notes"]), (True, [], []))
        self.assertFalse(os.path.exists(self.base + ".json"))

    def test_start_makes_the_list_once_and_says_whether_it_is_new(self):
        first, second = json.loads(self.ok("start")), json.loads(self.ok("start"))
        self.assertEqual((first["new"], second["new"], second["before"]), (True, False, None))
        self.assertEqual(self.list()["orchestrator"], "me")

    def test_start_names_the_session_that_had_the_list(self):
        self.ok("start")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "another"
        self.assertEqual(json.loads(self.ok("start"))["before"], "me")

    def test_a_change_before_start_says_what_to_do(self):
        code, said = self.run_it("put", "--issue", 1, "--in", "next", "--title", "A")
        self.assertEqual(code, 1)
        self.assertIn("run `start` first", said)


class TheListOfTheLocalOrchestrator(Project):
    """S3: a list that is there carries over as it is."""

    def test_it_is_read_and_not_changed_by_looking(self):
        os.makedirs(os.path.dirname(self.base))
        old = {"repo": "o/r", "orchestrator": "x", "next": ["Book a visit (#1)", "Not judged (#2)"], "later": ["Some day"], "done": ["A"],
               "rank": {"1": {"after": [], "hurts": "stops", "blast": "small"}}, "drift": ["Notes have no feature (#9)"]}
        with open(self.base + ".json", "w", encoding="utf-8") as fh:
            json.dump(old, fh)
        self.assertIn("1. no capability named: stops, small, can start now", self.ok("show"))
        found = self.minute([issue(1), issue(2)])
        self.assertEqual(found["drift"], [])  # nobody types a line of it
        self.assertEqual(self.list(), old)

    def test_a_list_that_is_not_json_is_left_alone(self):
        os.makedirs(os.path.dirname(self.base))
        with open(self.base + ".json", "w", encoding="utf-8") as fh:
            fh.write("{")
        self.assertEqual(self.run_it("order")[0], 1)
        with open(self.base + ".json", encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "{")


class TheOrder(Project):
    """S4, S5: the groups, and the first question that tells two of them apart."""

    def setUp(self):
        super().setUp()
        self.ok("start")

    def put(self, n, hurts="annoys", blast="small", home=None, *more):
        self.ok("put", "--issue", n, "--in", "next", "--title", "Work %d" % n, "--hurts", hurts, "--blast", blast,
                *(["--home"] + home if home else []), *more)

    def groups(self):
        return [g["issues"] for g in self.list()["groups"]]

    def test_what_can_start_stands_before_what_hurts_more_and_waits(self):
        self.put(1, "stops", "small", None, "--after", 9)
        self.put(2, "annoys")
        self.assertEqual(self.groups(), [["2"], ["1"]])

    def test_then_harm_then_size_then_age(self):
        self.put(5, "wastes")
        self.put(4, "promise", "medium")
        self.put(3, "promise", "small")
        self.put(2, "stops", "large")
        self.put(1, "wastes")
        self.assertEqual(self.groups(), [["2"], ["3"], ["4"], ["1"], ["5"]])

    def test_a_pinned_one_stands_first(self):
        self.put(1, "stops")
        self.put(2, "annoys", "large", None, "--pin")
        self.assertEqual(self.groups()[0], ["2"])

    def test_one_home_is_one_group_of_at_most_three_and_a_large_one_stands_alone(self):
        home = ["bi-1", "cap-booking"]
        for n in (1, 2, 3, 4):
            self.put(n, home=home)
        self.put(5, "stops", "large", home)
        self.put(6, home=["bi-1", "cap-billing"])
        self.assertEqual(self.groups(), [["5"], ["4"], ["6"], ["1", "2", "3"]])
        self.assertEqual([g["blast"] for g in self.list()["groups"]], ["large", "small", "small", "medium"])

    def test_a_group_hurts_as_its_worst_and_waits_for_all_of_it(self):
        home = ["bi-1", "cap-booking"]
        self.put(1, "annoys", home=home)
        self.put(2, "stops", "small", home, "--after", 9)
        only = self.list()["groups"][0]
        self.assertEqual((only["hurts"], only["after"]), ("stops", ["9"]))

    def test_an_issue_nobody_judged_stands_last(self):
        self.ok("put", "--issue", 7, "--in", "next", "--title", "New")
        self.put(8)
        self.assertEqual([wl.number(l) for l in self.list()["next"]], ["8", "7"])

    def test_the_persons_word_is_never_replaced_by_a_weaker_one(self):
        self.put(1, "annoys")
        self.ok("put", "--issue", 1, "--hurts", "stops", "--said-by", "person")
        self.ok("put", "--issue", 1, "--hurts", "annoys", "--said-by", "reporter")
        self.assertEqual(self.list()["rank"]["1"]["hurts"], "stops")

    def test_an_issue_stands_in_one_place(self):
        self.put(1)
        self.ok("put", "--issue", 1, "--in", "later", "--title", "Work 1")
        self.assertEqual((self.list()["next"], self.list()["later"], self.groups()), ([], ["Work 1 (#1)"], []))
        self.ok("out", "--issue", 1)
        self.assertEqual(self.list()["later"], [])

    def test_a_new_line_needs_words_and_a_home_needs_both_parts(self):
        self.assertEqual(self.run_it("put", "--issue", 1, "--in", "next")[0], 1)
        self.assertEqual(self.run_it("put", "--issue", 1, "--home", "cap-booking")[0], 1)


class TheProjectsOwnOrder(Project):
    """S23: a page of the project's context takes the place of Garura's order, whole or not at all."""

    PAGE = "---\nid: work-intelligence/next-work\n---\n\n# How this project orders its work\n\n## Topic\n- Not: a rule\n\n## Recommendation\nThe script follows this list:\n\n%s\n\n## Rationale\n- Nor: this\n"

    def setUp(self):
        super().setUp()
        self.ok("start")
        for n, hurts, blast, home in ((1, "annoys", "small", "cap-a"), (2, "stops", "large", "cap-a"), (3, "wastes", "small", "cap-b"), (4, "wastes", "small", "cap-b")):
            self.ok("put", "--issue", n, "--in", "next", "--title", "Work %d" % n, "--hurts", hurts, "--blast", blast, "--home", "bi-1", home)

    def rule(self, *lines):
        self.write(".garura/" + wl.RULE_PAGE, self.PAGE % "\n".join("- " + l for l in lines))
        real = {"text": wl.read_text(os.path.join(self.root, ".garura", wl.RULE_PAGE))}
        with mock.patch.object(wl.gather, "ask", lambda root, verb, request: real):
            said = self.ok("order")
            self.said = self.minute([issue(n) for n in (1, 2, 3, 4)])
        return [g["issues"] for g in self.list()["groups"]], said

    def test_without_a_page_garuras_order_holds(self):
        self.assertEqual([g["issues"] for g in self.list()["groups"]], [["2"], ["3", "4"], ["1"]])
        self.assertNotIn("order", self.list())

    def test_a_page_that_puts_the_oldest_first_is_followed(self):
        groups, said = self.rule("Order by: older first")
        self.assertEqual((groups, self.list()["order"], self.said["notes"]), ([["1"], ["2"], ["3", "4"]], "project", []))
        self.assertIn("In this project's own order.", said)

    def test_how_work_is_grouped_and_what_stands_alone_is_the_projects_too(self):
        self.assertEqual(self.rule("Group by: intent", "Most in a group: 4", "Alone: nothing", "Order by: older first")[0], [["1", "2", "3", "4"]])
        self.assertEqual(self.rule("Group by: nothing", "Order by: newer first")[0], [["4"], ["3"], ["2"], ["1"]])

    def test_a_projects_own_word_for_harm_comes_where_it_says(self):
        self.write(".garura/" + wl.RULE_PAGE, self.PAGE % "- Hurts, worst first: safety, stops, promise, wastes, annoys")
        real = {"text": wl.read_text(os.path.join(self.root, ".garura", wl.RULE_PAGE))}
        with mock.patch.object(wl.gather, "ask", lambda root, verb, request: real):
            self.ok("put", "--issue", 1, "--hurts", "safety", "--said-by", "person")
            self.assertEqual(self.list()["groups"][0]["issues"], ["1"])
            code, said = self.run_it("put", "--issue", 1, "--hurts", "sometimes")
            self.assertEqual((code, said.strip()), (1, "sometimes is no word for how badly it hurts. This project uses: safety, stops, promise, wastes, annoys."))
            self.assertEqual(self.minute([issue(9, body="Hurts: patient safety")])["open"][0]["hurts"], "safety")
        self.assertEqual(self.run_it("put", "--issue", 1, "--hurts", "safety")[0], 1)

    def test_a_page_that_cannot_be_understood_is_not_followed_in_part(self):
        for wrong in ("Order by: whoever shouts", "Most in a group: many", "Colour: red", "Hurts, worst first: stops, stops"):
            groups, said = self.rule("Group by: nothing", wrong)
            self.assertEqual(groups, [["2"], ["3", "4"], ["1"]])
            self.assertIn('This project\'s own order for Next cannot be understood, so Garura\'s is used: "%s".' % wrong, said)
            self.assertEqual((len(self.said["notes"]), "order" in self.list()), (1, False))

    def test_the_page_is_read_with_the_real_context_tool_and_a_changed_one_holds_at_the_next_look(self):
        tool = os.path.join(self.root, ".garura/core/tools/context")
        shutil.copytree(os.path.join(HERE, "..", "..", "..", "..", "tools", "context"), tool, ignore=shutil.ignore_patterns("test_*", "__pycache__"))
        self.write(".garura/core/tools/context/settings.json", json.dumps({
            "short-term": "../../../project/issues", "project": "../../..", "project_folders": ["core/context"], "phoenix": "none", "phoenix_ref": "main"}))
        self.write(".garura/" + wl.RULE_PAGE, self.PAGE % "- Order by: newer first")
        every = [issue(n) for n in (1, 2, 3, 4)]
        self.assertEqual(self.minute(every)["notes"], [])
        self.assertEqual([g["issues"] for g in self.list()["groups"]], [["4", "3"], ["2"], ["1"]])
        self.write(".garura/" + wl.RULE_PAGE, self.PAGE % "- Order by: older first")
        self.minute(every)
        self.assertEqual([g["issues"] for g in self.list()["groups"]], [["1"], ["2"], ["3", "4"]])


class AGroupThePersonNames(Project):
    """S25: it stays whole, whatever its size and however many issues, and carries their words."""

    TITLE = "support orchestrated ways of working across multiple repositories"

    def setUp(self):
        super().setUp()
        self.ok("start")
        for n in range(1, 8):
            self.ok("put", "--issue", n, "--in", "next", "--title", "Work %d" % n, *(["--hurts", "wastes", "--blast", "large" if n == 2 else "small", "--home", "bi-1", "cap-a"] if n != 6 else []))
        self.said = self.ok("group", "--issues", *range(2, 7), "--title", self.TITLE)

    def groups(self):
        return [(g["intent"] if not g["capability"] else None, g["issues"]) for g in self.list()["groups"]]

    def test_it_holds_more_than_three_a_large_one_and_one_nobody_judged(self):
        self.assertEqual(self.groups(), [(None, ["1", "7"]), (self.TITLE, ["3", "4", "5", "2", "6"])])
        self.assertIn('"%s": wastes, large, can start now' % self.TITLE, self.said)
        self.assertNotIn("Not judged yet", self.said)

    def test_what_waits_inside_it_does_not_hold_it_and_what_waits_outside_does(self):
        self.ok("put", "--issue", 3, "--after", 2)
        self.assertEqual(self.list()["groups"][1]["after"], [])
        self.ok("put", "--issue", 3, "--after", 2, 1)
        self.assertEqual(self.list()["groups"][1]["after"], ["1"])

    def test_its_issues_change_with_the_same_words_and_it_can_be_undone(self):
        self.ok("group", "--issues", 2, 3, "--title", self.TITLE)
        self.assertEqual((self.held(self.TITLE), self.list()["whole"]), (["2", "3"], [self.TITLE]))
        self.ok("group", "--issues", 3, "--title", "another")
        self.assertEqual((self.held(self.TITLE), self.held("another")), (["2"], ["3"]))
        self.ok("group", "--title", "another", "--none")
        self.assertEqual((self.list()["whole"], self.held("another")), ([self.TITLE], []))
        self.assertIn("carries the person's own words", self.run_it("group", "--issues", 3, "--title", "bi-1")[1])
        self.assertEqual(self.run_it("group", "--title", "another", "--none")[0], 1)
        self.assertEqual(self.run_it("group", "--title", "empty")[0], 1)

    def test_landed_issues_leave_it_and_it_goes_with_the_last_one(self):
        self.minute([issue(n) for n in (1, 5, 6, 7)], [done(n) for n in (2, 3, 4)])
        self.assertEqual(self.held(self.TITLE), ["5", "6"])
        self.minute([issue(1), issue(7)], [done(n) for n in (5, 6)])
        self.assertEqual((self.list()["whole"], self.groups()), ([], [(None, ["1", "7"])]))

    def held(self, words):
        return sorted(n for n, home in self.list()["home"].items() if home[0] == words)

    def test_words_that_are_none_change_nothing(self):
        before = self.list()
        for words in ("", "  ", "bi-1", "clinic:bi-1", "cap-a", "x: fn-b"):
            code, said = self.run_it("group", "--issues", 1, "--title", words)
            self.assertEqual((code, "carries the person's own words" in said), (1, True), words)
            self.assertEqual(self.run_it("group", "--title", words, "--none")[0], 1)
        self.assertEqual(self.list(), before)

    def test_the_home_an_issue_had_comes_back_when_it_leaves_the_group(self):
        def homes(*issues):
            return [self.list()["home"].get(str(n)) for n in issues]
        self.assertEqual(homes(1, 2), [["bi-1", "cap-a"], [self.TITLE, ""]])
        self.ok("group", "--issues", 2, 3, "--title", self.TITLE)  # fewer issues, the same words
        self.assertEqual(homes(4, 6), [["bi-1", "cap-a"], None])
        self.ok("group", "--issues", 3, "--title", "another")  # from one group to another
        self.ok("put", "--issue", 3, "--home", "bi-2", "cap-b")  # judged meanwhile: the group stays whole
        self.assertEqual(homes(3), [["another", ""]])
        self.ok("group", "--title", "another", "--none")
        self.ok("group", "--title", self.TITLE, "--none")
        self.assertEqual((homes(2, 3), self.list()["former"], self.list()["whole"]), ([["bi-1", "cap-a"], ["bi-2", "cap-b"]], {}, []))

    def test_what_the_commands_recorded_says_what_an_issue_of_the_group_serves(self):
        self.write(".garura/project/issues/2/specs/plan.md", "# Plan\n\n## Task 1: a\n\n**Covers:** fn-cancel/criterion-1\n")
        found = {i["number"]: i for i in self.minute([issue(2), issue(3), issue(4, body="Serves: fn-remind")])["open"]}
        self.assertEqual([(found[n]["serves"], found[n]["says"]) for n in (2, 3, 4)], [(["fn-cancel"], []), (["intent: " + self.TITLE], []), (["fn-remind"], [])])

    def test_the_group_another_orchestrator_wrote_is_the_same_group(self):
        """Its list says it by the home of each issue and by `whole`, and an issue names an intent the model lacks by its words."""
        wl.write_json(self.base + ".json", {"next": ["Work (#%d)" % n for n in range(1, 6)], "whole": ["across clinics"],
                                            "home": {str(n): ["across clinics", ""] for n in range(1, 6)}, "serves": {"9": ["intent: Across Clinics"]},
                                            "rank": {str(n): {"hurts": "wastes", "blast": "medium"} for n in range(1, 6)}})
        self.assertIn('1. "across clinics": wastes, large, can start now', self.ok("order"))
        self.assertEqual(self.groups(), [("across clinics", ["1", "2", "3", "4", "5"])])
        self.model(cancel="confirmed")
        opened = [issue(n) for n in range(1, 6)]
        self.write(".garura/product/product/clinic/_index.yaml", "intents:\n- id: bi-7\n  title: Across clinics\ncapabilities:\n- id: cap-a\n")
        self.assertEqual(self.minute(opened)["open"][0]["serves"], ["intent: across clinics"])


class KeysInPlaceOfNumbers(Project):
    """S24: an issue is named as its tracker names it."""

    def test_a_key_is_kept_shown_and_ordered_like_a_number(self):
        self.ok("start")
        for n in ("PAY-123", "PAY-9"):
            self.ok("put", "--issue", n, "--in", "next", "--title", "Work", "--hurts", "wastes", "--blast", "small", "--after", *(["PAY-9"] if n == "PAY-123" else []))
        self.assertEqual((self.list()["next"], [g["after"] for g in self.list()["groups"]]), (["Work (PAY-9)", "Work (PAY-123)"], [[], ["PAY-9"]]))
        said = self.minute([issue("PAY-123")], [done("PAY-9", "Paid")])
        self.assertEqual((said["done"][0]["number"], self.list()["next"], self.list()["groups"][0]["after"]), ("PAY-9", ["Work (PAY-123)"], []))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.run_it("put", "--issue", "pay it", "--in", "next")


class WhatLanded(Project):
    """S6, S7, S8: the list and the drift follow what landed, with nobody's hand."""

    def setUp(self):
        super().setUp()
        self.ok("start")

    def test_landed_work_leaves_next_and_frees_what_waited_for_it(self):
        self.ok("put", "--issue", 1, "--in", "next", "--title", "First", "--hurts", "annoys", "--blast", "small")
        self.ok("put", "--issue", 2, "--in", "next", "--title", "Second", "--hurts", "stops", "--blast", "small", "--after", 1)
        self.ok("waits", "--issue", 2, "--on", 1)
        self.minute([issue(2)], [done(1)])
        now = self.list()
        self.assertEqual((now["next"], now["groups"][0]["after"], now["under"]), (["Second (#2)"], [], {}))

    def test_work_built_on_code_that_has_not_landed_keeps_why_it_waits_until_that_lands(self):
        """S12."""
        self.ok("start")
        self.ok("waits", "--issue", 2, "--on", 1)
        self.ok("waits", "--issue", 3, "--on", 1, "--why", "it changes the table that one makes")
        self.assertEqual(self.list()["why"], {"2": "it is built on its code", "3": "it changes the table that one makes"})
        self.ok("waits", "--issue", 3, "--on", "none")
        self.assertEqual((self.list()["under"], self.list()["why"]), ({"2": "1"}, {"2": "it is built on its code"}))
        self.ok("landed", "--issue", 1)
        self.assertEqual((self.list()["under"], self.list()["why"]), ({}, {}))

    def test_an_issue_closed_long_ago_leaves_too_and_one_that_is_nowhere_is_named(self):
        for n in (1, 2):
            self.ok("put", "--issue", n, "--in", "later", "--title", "Work")
        found = self.minute(others={"1": issue(1, state="closed")})
        self.assertEqual(self.list()["later"], ["Work (#2)"])
        self.assertEqual(found["notes"], ["#2 was not found in GitHub. To look elsewhere, change tracker.platform in Garura's settings."])

    def test_done_lately_holds_the_last_seven_issues_closed_as_done_and_no_pull_request(self):
        """S8."""
        found = self.minute([issue(12)], [done(n, "[BUG] the list prints twice", days=n * 10) for n in (3, 1, 2, 9, 8, 7, 6, 5, 4)] + [
            done(20, "feat: two panels (#12) (#20)", days=0, kind="pull request", names=[12]), done(21, "V3.1.0", days=0, kind="pull request")])
        self.assertEqual([d["number"] for d in found["done"]], [1, 2, 3, 4, 5, 6, 7])
        self.assertEqual(found["done"][0], {"number": 1, "title": "The list prints twice"})

    def land(self, *names):
        for name in names:
            self.write(".garura/project/issues/" + name, "x\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "work")

    def test_finished_work_stands_in_drift_until_learn_work_has_finished_on_it(self):
        """S7: also when the model holds every feature it names, and when the tracker knows nothing of it."""
        self.model(remind="confirmed")
        self.land("5/context/sources/issue-5.md", "6/evidence/approvals.md")
        self.write(".garura/project/issues/5/context/sources/issue-5.md", "# One reminder is sent\n")
        self.land()
        found = self.minute([], [done(5, body="Serves: clinic fn-remind"), done(8, body="Serves: fn-gone")])
        self.assertEqual((found["drift"], found["drift_says"]), ([{"number": 6, "title": None}, {"number": 5, "title": "One reminder is sent"}], ""))
        wl.learned.leave(self.root, [5, 6])
        self.land()
        self.assertEqual(self.minute([], [done(5)])["drift"], [])

    def test_a_mark_on_a_branch_that_has_not_landed_takes_no_issue_out(self):
        self.land("5/context/a.md")
        self.git("checkout", "-q", "-b", "docs/lessons")
        wl.learned.leave(self.root, [5])
        self.land()
        self.assertEqual([d["number"] for d in self.minute()["drift"]], [5])

    def test_what_git_cannot_read_is_said_and_the_rest_shows(self):
        self.land("5/context/a.md")
        with mock.patch.object(wl.learned, "drift", side_effect=wl.learned.CannotRead("bad object")):
            found = self.minute([issue(1)])
        self.assertEqual((found["drift"], found["drift_says"], len(found["open"])), ([], "The issues' folders could not be read: bad object", 1))

    def test_a_main_branch_of_another_name_is_found_and_one_that_is_not_is_said(self):
        self.land("5/context/a.md")
        self.git("branch", "-m", "trunk")
        self.assertEqual([d["number"] for d in self.minute()["drift"]], [5])
        self.git("branch", "-m", "work")
        found = self.minute()
        self.assertEqual(found["drift"], [])
        self.assertIn("could not be read", found["drift_says"])

    def test_a_start_date_that_is_no_day_is_said_in_place_of_the_issues_and_the_rest_shows(self):
        self.land("5/context/a.md")
        self.write(".garura/core/config.yaml", "drift:\n  since: soon\n")
        found = self.minute([issue(1)], [done(5)])
        self.assertEqual((found["ok"], len(found["open"]), len(found["done"]), found["drift"]), (True, 1, 1, []))
        self.assertIn("says the start date for Drift is soon, and it can be a day, such as 2026-12-24.", found["drift_says"])

    def test_drift_is_read_also_when_the_tracker_cannot_be(self):
        self.land("5/context/a.md")
        client = Client()
        client.latest = mock.Mock(side_effect=wl.tracker.HostError("no network"))
        found = json.loads(self.ok("minute", client=client))
        self.assertEqual((found["ok"], [d["number"] for d in found["drift"]]), (False, [5]))


class WhatAnIssueServes(Project):
    """S10: the latest record wins, and nothing is guessed."""

    def setUp(self):
        super().setUp()
        self.model(remind="confirmed", cancel="confirmed")

    def serves(self, body=""):
        only = self.minute([issue(7, body=body)])["open"][0]
        return only["serves"], only["says"]

    def test_an_issue_that_names_nothing_serves_nothing(self):
        self.assertEqual(self.serves("Patients want fn-remind one day"), ([], []))

    def test_its_line_then_its_approvals_then_the_cause_of_its_fix_then_its_plan(self):
        line, folder = "Serves: clinic fn-remind", ".garura/project/issues/7/"
        self.assertEqual(self.serves(line), (["fn-remind"], []))
        self.write(folder + "evidence/approvals.md", '- 2026-12-01, /specify-product, dev, for the features of features-cap-booking-1: "yes"\n')
        self.assertEqual(self.serves(line), (["cap-booking"], ["fn-remind"]))
        self.write(folder + "evidence/approvals.md", '- 2026-12-30, /specify-product, dev, for bi-1, cap-booking, fn-remind: "yes"\n')
        self.assertEqual(self.serves(line)[0], ["fn-remind"])
        self.write(folder + "context/fix-work/analysis.json", json.dumps({"feature": {"id": "fn-cancel", "page": "x"}}, indent=1))
        self.assertEqual(self.serves(line)[0], ["fn-cancel"])
        self.write(folder + "specs/plan.md", "# Plan\n\n## Task 1: A\n**Covers:** fn-remind/criterion-1, fn-cancel/never-1\n")
        self.assertEqual(self.serves(line), (["fn-remind", "fn-cancel"], []))

    def test_the_plan_is_found_in_the_worktree_that_holds_it(self):
        self.write("a", "a")
        self.git("add", "a")
        self.git("commit", "-qm", "one")
        self.git("worktree", "add", "-q", "tree", "-b", "feature/7-x")
        self.write("tree/.garura/project/issues/7/specs/plan.md", "# Plan\n\n## Task 1: A\n**Covers:** fn-cancel/criterion-1\n")
        self.assertEqual(self.serves(), (["fn-cancel"], []))

    def test_a_part_of_another_product_keeps_its_product(self):
        self.write(".garura/product/product/shop/_index.yaml", "features:\n- id: fn-pay\n")
        self.assertEqual(self.serves("Serves: shop fn-pay")[0], ["shop:fn-pay"])


class HowBadlyItHurts(Project):
    """S9: the reporter's own word, and only that, unless the list says more."""

    def test_the_reporters_line_is_read_and_silence_is_no_answer(self):
        found = self.minute([issue(1, body="Hurts: it stops the front desk"), issue(2, body="It hurts"), issue(3, body="**How badly it hurts:** annoys")])
        self.assertEqual([i["hurts"] for i in found["open"]], ["stops", None, "annoys"])

    def test_the_lists_word_wins(self):
        self.ok("start")
        self.ok("put", "--issue", 1, "--hurts", "annoys", "--said-by", "person")
        self.assertEqual(self.minute([issue(1, body="Hurts: stops")])["open"][0]["hurts"], "annoys")


class WhoseWordOnHarmCounts(Project):
    """S9: the person before the reporter, the reporter before the session, and a reporter only when they may write to the project."""

    def setUp(self):
        super().setUp()
        self.ok("start")

    def put(self, *said):
        self.ok("put", "--issue", 1, "--in", "next", "--title", "A", "--blast", "small", *said)

    def test_the_reporter_comes_before_what_a_session_judged_and_after_the_person(self):
        line = [issue(1, body="Hurts: stops everybody")]
        self.put("--hurts", "annoys")
        self.assertEqual(self.minute(line)["open"][0]["hurts"], "stops")
        self.assertEqual((self.list()["rank"]["1"]["hurts"], self.list()["rank"]["1"]["said_by"], self.list()["groups"][0]["hurts"]), ("stops", "reporter", "stops"))
        self.put("--hurts", "wastes", "--said-by", "person")
        self.assertEqual((self.minute(line)["open"][0]["hurts"], self.list()["rank"]["1"]["hurts"]), ("wastes", "wastes"))

    def test_a_stranger_cannot_say_how_badly_their_own_issue_hurts(self):
        self.put("--hurts", "annoys")
        self.assertEqual(self.minute([issue(1, body="Hurts: stops everybody"), issue(2, body="Hurts: stops")], outsiders=[1, 2])["open"][0]["hurts"], "annoys")
        self.assertEqual(self.list()["rank"]["1"]["hurts"], "annoys")
        self.assertEqual(self.minute([issue(2, body="Hurts: stops")], outsiders=[2])["open"][0]["hurts"], None)

    def test_the_tracker_is_asked_once_who_wrote_an_issue_and_only_when_it_says_something(self):
        for n in range(2):
            client = Client([issue(1, body="Hurts: stops"), issue(2)])
            self.ok("minute", client=client)
            self.assertEqual(client.asked, ["1"] if n == 0 else [])


class WhoseListItIs(Project):
    """The list keeps the folder it is for, the session that runs the work, and what stood in it before."""

    def test_two_folders_with_almost_one_name_never_share_a_list(self):
        self.ok("start")
        self.ok("put", "--issue", 1, "--in", "next", "--title", "A")
        other = os.path.join(os.path.dirname(self.root), "cli-nic"), os.path.join(os.path.dirname(self.root), "cli_nic")
        for folder in other:
            os.makedirs(folder)
            subprocess.run(["git", "-C", folder, "init", "-q"], check=True)
        self.assertEqual(wl.base_of(other[0]), wl.base_of(other[1]))
        self.root = other[0]
        self.ok("start")
        self.root = other[1]
        for args in (["start"], ["put", "--issue", 1, "--in", "next", "--title", "B"], ["show"], ["order"]):
            code, said = self.run_it(*args)
            self.assertEqual((code, "is of another project, %s" % other[0] in said), (1, True), args)
        self.assertIn("is of another project", json.loads(self.run_it("minute", client=Client())[1])["notes"][0])

    def test_starting_again_leaves_the_list_the_order_and_the_notes(self):
        """S3."""
        self.ok("start")
        for n, where in ((1, "next"), (2, "next"), (3, "later")):
            self.ok("put", "--issue", n, "--in", where, "--title", "Work", "--hurts", "wastes", "--blast", "small")
        with open(self.base + ".md", "w", encoding="utf-8") as fh:
            fh.write("# notes")
        before = self.list()
        self.ok("start")
        self.assertEqual((self.list(), wl.read_text(self.base + ".md")), (before, "# notes"))

    def test_another_session_stays_the_orchestrator_until_it_is_taken_over(self):
        """S16."""
        self.ok("start")
        os.environ["CLAUDE_CODE_SESSION_ID"] = "second"
        for _ in range(2):
            said = json.loads(self.ok("start"))
            self.assertEqual((said["before"], said["taken_over"], self.list()["orchestrator"]), ("me", False, "me"))
        said = json.loads(self.ok("start", "--take-over"))
        self.assertEqual((said["before"], said["taken_over"], self.list()["orchestrator"]), ("me", True, "second"))
        self.assertIsNone(json.loads(self.ok("start"))["before"])

    def test_start_waits_for_the_one_who_is_writing(self):
        self.ok("start")
        with wl.changing(self.base, self.root) as data:
            ran = subprocess.Popen([sys.executable, os.path.join(HERE, "work_list.py"), "--project", self.root, "start", "--take-over"],
                                   env=dict(os.environ, CLAUDE_CODE_SESSION_ID="second"), stdout=subprocess.DEVNULL)
            with self.assertRaises(subprocess.TimeoutExpired):
                ran.wait(1.5)
            data["names"]["1"] = "written meanwhile"
        ran.wait(20)
        self.assertEqual((self.list()["names"], self.list()["orchestrator"]), ({"1": "written meanwhile"}, "second"))

    def test_the_list_another_orchestrator_kept_stays_beside_it_once(self):
        old = {"next": ["Open (#2)", "Gone (#1)"], "rank": {"2": {"hurts": "wastes", "blast": "small"}}, "mine": 1}
        wl.write_json(self.base + ".json", old)
        self.minute([issue(2)], [done(1)])
        self.assertEqual((self.list()["next"], self.list()["mine"]), (["Open (#2)"], 1))
        self.assertEqual(wl.read_json(self.base + ".before-garura.json", None), old)
        self.ok("out", "--issue", 2)
        self.assertEqual(wl.read_json(self.base + ".before-garura.json", None), old)

    def test_nothing_is_written_through_a_link(self):
        theirs = os.path.join(self.dir.name, "precious")
        with open(theirs, "w", encoding="utf-8") as fh:
            fh.write("precious")
        os.makedirs(os.path.dirname(self.base), exist_ok=True)
        os.symlink(theirs, self.base + ".json.tmp")
        self.ok("start")
        self.assertEqual(wl.read_text(theirs), "precious")
        self.assertEqual([f for f in os.listdir(os.path.dirname(self.base)) if f.startswith(".garura-")], [])


class ATrackerThatCannotBeReached(Project):
    def test_it_is_said_and_the_list_is_left_alone(self):
        class Broken(Client):
            def latest(self, limit):
                raise wl.tracker.HostError("no network")
        code, said = self.run_it("minute", client=Broken())
        self.assertEqual((code, json.loads(said)["ok"], json.loads(said)["notes"]), (0, False, ["The tracker could not be read: no network"]))


if __name__ == "__main__":
    unittest.main()
