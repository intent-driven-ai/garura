#!/usr/bin/env python3
"""Tests for work_list.py: the list, the groups and their order, and what the panel shows once a minute.

    python3 test_work_list.py
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import work_list as wl  # noqa: E402

NOW = 1_800_000_000  # 2027-01-15
DAY = 86400


def at(days_ago):
    return wl.datetime.datetime.fromtimestamp(NOW - days_ago * DAY, wl.datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def issue(n, title="An issue", body="", state="open"):
    return {"number": n, "title": title, "body": body, "state": state, "labels": [], "url": "", "type": None}


def done(n, title="Done", days=1, kind="issue", names=(), body=""):
    return {"number": n, "title": title, "kind": kind, "names": list(names), "at": at(days), "body": body, "url": ""}


class Client:
    issues_on = "github"

    def __init__(self, opened=(), finished=(), others=None):
        self.opened, self.finished, self.others = list(opened), list(finished), others or {}

    def latest(self, limit):
        return {"open": self.opened, "done": self.finished}

    def view_issue(self, n):
        return self.others.get(str(n))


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
            code = wl.main(["--project", self.root] + [str(a) for a in args], now=NOW, client=client)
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
        self.assertEqual(found["drift"], ["Notes have no feature (#9)"])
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

    def test_an_issue_closed_long_ago_leaves_too_and_one_that_is_nowhere_is_named(self):
        for n in (1, 2):
            self.ok("put", "--issue", n, "--in", "later", "--title", "Work")
        found = self.minute(others={"1": issue(1, state="closed")})
        self.assertEqual(self.list()["later"], ["Work (#2)"])
        self.assertEqual(found["notes"], ["#2 was not found in GitHub. To look elsewhere, change tracker.platform in Garura's settings."])

    def test_done_goes_back_seven_days_and_shows_a_piece_once(self):
        found = self.minute([], [done(1), done(2, days=8), done(3, "fix (#1)", kind="pull request", names=[1]), done(4, "chore", kind="pull request")])
        self.assertEqual([d["number"] for d in found["done"]], [1, 4])

    def test_work_that_landed_with_a_gap_stands_in_drift_until_the_model_has_it(self):
        self.model(remind="confirmed", old="dropped")
        body = "Serves: clinic fn-remind, fn-cancel"
        found = self.minute([], [done(1, "Cancel a visit", body=body), done(2, "Old", body="Serves: fn-old"), done(3, "Fine", body="Serves: clinic fn-remind")])
        self.assertEqual(found["drift"], ["Old: not in the model: fn-old (#2)", "Cancel a visit: not in the model: fn-cancel (#1)"])
        self.model(remind="confirmed", cancel="proposed", old="confirmed")
        self.assertEqual(self.minute([], [])["drift"], [])

    def test_a_gap_is_remembered_after_its_seven_days(self):
        self.model(remind="confirmed")
        self.minute([], [done(1, "Cancel", body="Serves: clinic cap-booking")])
        self.assertEqual(self.minute([], [])["drift"], ["Cancel: no feature (#1)"])

    def test_landed_issues_that_name_nothing_are_one_line(self):
        self.model(remind="confirmed")
        self.assertEqual(self.minute([], [done(1), done(2)])["drift"], ["2 landed issues name no feature of the model"])

    def test_a_page_the_work_made_untrue_leaves_when_it_was_changed_after_the_landing(self):
        self.write("page.md", "two reminders\n")
        self.git("add", ".")
        self.git("commit", "-qm", "one", GIT_COMMITTER_DATE="%d +0000" % (NOW - DAY))
        self.ok("landed", "--issue", 5, "--says", "One reminder is sent", "--page", "page.md")
        self.assertEqual(self.minute()["drift"], ["One reminder is sent: 1 page out of date (#5)"])
        self.write("page.md", "one reminder\n")
        self.git("commit", "-qam", "two", GIT_COMMITTER_DATE="%d +0000" % (NOW + DAY))
        self.assertEqual(self.minute()["drift"], [])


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


class ATrackerThatCannotBeReached(Project):
    def test_it_is_said_and_the_list_is_left_alone(self):
        class Broken(Client):
            def latest(self, limit):
                raise wl.tracker.HostError("no network")
        code, said = self.run_it("minute", client=Broken())
        self.assertEqual((code, json.loads(said)["ok"], json.loads(said)["notes"]), (0, False, ["The tracker could not be read: no network"]))


if __name__ == "__main__":
    unittest.main()
