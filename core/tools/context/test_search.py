#!/usr/bin/env python3
"""Tests for the search that makes the short list (search.py). Run from the tool's folder: python3 test_search.py

No test runs a model. The last class measures the search over two sets of requests (test_search_cases.json): over the pages that stand in this repository always, and
over the whole of Phoenix context when a copy of it is on this machine (CONTEXT_PHOENIX_ROOT, else the usual place)."""

import json
import os
import random
import shutil
import sqlite3
import sys
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import library  # noqa: E402
import rules  # noqa: E402
import search  # noqa: E402
from local_finder import ALIASES, ROLES  # noqa: E402
from pull import Refusal  # noqa: E402
from test_pull import scratch, write  # noqa: E402

PRACTICE, STANDARD, DOMAIN = "engineering-practices", "technical-standards", "domain-knowledge"


def page(file, title, text, applies="Applies to all work.", tier="phoenix", kind=STANDARD, folder="knowledge/technology", **more):
    front = "".join(f"  {k.replace('_', '-')}: {v}\n" for k, v in more.pop("conditions", {}).items())
    body = (f"---\nconditions:\n{front}---\n" if front else "") + f"# {title}\n\n## When this applies\n{applies}\n\n## Rules\n{text}\n"
    return library.entry(tier, f"{folder}/{file}.md", body, kind, **more)


def rule(name, do, tier="phoenix", points_to=None, **when):
    text = rules.written({"title": name, "when": when, "points_to": [points_to] if points_to else [], "do": do, "because": "It was found out.", "how": "A person approved it."})
    return rules.entry(tier, f"choosing/{rules.slug(name)}.md", text, library.short_hash(text))


FILLER = [page(f"filler-{n}", f"Filler {word}", f"Keep the {word} of every {word} in good order and write it down.") for n, word in enumerate(
    "garden kitchen harbour mountain violin carpet lantern orchard pigeon quarry ribbon saddle".split())]
BACKUP = page("backup", "Backups of the data", "- Make a copy of the data every night and try to restore it once a month.")
REFUND = page("refund", "Refunds", "- Give the money back to the same card within five days.\n- See `backup.md` for the rows.", kind=DOMAIN)


class Searching(unittest.TestCase):
    def setUp(self):
        self.folder = scratch(self)
        self.search = None
        self.look()
        self.addCleanup(lambda: self.search.close())

    def look(self, *of):
        """A search that starts anew, as in another run of the tool."""
        if self.search:
            self.search.close()
        self.search = search.Search(*(of or (self.folder,)))

    def put(self, entries, held=(), **more):
        options = {k: more.pop(k) for k in list(more) if k in ("size", "used", "together", "choices", "filters", "linked", "most_used", "place")}
        request = {"role": "builder", "work": "do the work", "project": "a product", **more}
        return self.search.short_list(request, entries, held, **options)

    def names(self, answer, key="pieces"):
        return [os.path.splitext(os.path.basename(p["path"]))[0] for p in answer[key]]


class Ranking(Searching):
    def test_the_words_of_the_request_find_the_page_whatever_their_ending(self):
        a = self.put([*FILLER, BACKUP, REFUND], work="refunding a card")
        self.assertEqual(self.names(a)[0], "refund")

    def test_a_word_in_the_title_counts_more_than_one_in_the_text(self):
        told = page("other", "Storage", "- Look after the violin, the refund and the carpet of the house.")
        self.assertEqual(self.names(self.put([*FILLER, told, REFUND], work="a refund"))[:2], ["refund", "other"])

    def test_each_topic_is_a_search_of_its_own(self):
        self.assertNotIn("backup", self.names(self.put([*FILLER, BACKUP, REFUND], work="give money back to a card", linked=0)))
        self.assertIn("backup", self.names(self.put([*FILLER, BACKUP, REFUND], work="give money back to a card", topics=["nightly copy of data"], linked=0)))

    def test_what_several_topics_find_comes_before_what_one_finds(self):
        once, twice = page("once", "A violin", "- A thing to do with it all."), page("twice", "A carpet and a lantern", "- A thing to do with it all.")
        self.assertEqual(self.names(self.put([once, twice], work="x", role="x", project="y", topics=["violin", "carpet", "lantern"])), ["twice", "once"])

    def test_a_topic_that_a_piece_holds_whole_counts_more_than_one_it_holds_in_part(self):
        whole, part = page("whole", "Press the violin carpet", "- A thing to do with it all."), page("part", "Press the violin", "- A thing to do with it all.")
        self.assertEqual(self.names(self.put([part, whole], work="x", topics=["violin carpet"]))[0], "whole")

    def test_every_piece_says_why_it_is_there(self):
        a = self.put([*FILLER, BACKUP, REFUND], topics=["refunds"], used=None)
        for p in a["pieces"]:
            self.assertTrue(p["why"], p)
        self.assertRegex(a["pieces"][0]["why"][0], r"^refunds: place 1, by its .*title.* \(refunds, of the subject payments\)")

    def test_the_sections_that_fit_best_come_first(self):
        text = "- Look after the violin in the house.\n\n## Giving back\n- A refund goes to the card, and a refund is written down."
        a = self.put([page("two", "Two things", text), *FILLER], work="refund")
        self.assertEqual(a["pieces"][0]["sections"][0], 2)

    def test_the_same_request_gives_the_same_list_in_whatever_order_the_pieces_come(self):
        held, first = [*FILLER, BACKUP, REFUND], None
        for seed in range(4):
            random.Random(seed).shuffle(held)
            shutil.rmtree(self.folder)
            self.look()
            a = self.put(held, work="keep a copy of the garden and the harbour", topics=["refund", "violin"])
            first = first or a
            self.assertEqual(a, first)

    def test_only_the_kinds_asked_for_come(self):
        self.assertNotIn("refund", self.names(self.put([*FILLER, REFUND], work="refund", want=[PRACTICE, STANDARD])))
        self.assertIn("refund", self.names(self.put([*FILLER, REFUND], work="refund", want=[DOMAIN])))

    def test_a_request_with_no_word_that_is_held_gives_an_empty_list(self):
        self.assertEqual(self.put([BACKUP], role="zzz", work="qqq", project="vvv")["pieces"], [])
        self.assertEqual(self.put([])["pieces"], [])
        self.assertEqual(self.put([], role="the", work="the", project="a")["pieces"], [])


class Words(Searching):
    def test_words_that_mean_the_same_find_each_other(self):
        held = [*FILLER, page("screens", "Accessible to all", "- Every screen works with a screen reader."), page("doors", "Doors", "- A person can log in with a key.")]
        self.assertEqual(self.names(self.put(held, work="a11y"))[0], "screens")
        self.assertEqual(self.names(self.put(held, work="sign in"))[0], "doors")

    def test_a_person_adds_a_word_and_the_index_follows(self):
        file = os.path.join(self.folder, "mine.md")
        with open(search.VOCABULARY, encoding="utf-8") as fh:
            text = fh.read()
        write(self.folder, "mine.md", text)
        self.look(self.folder, file)
        self.assertNotIn("refund", self.names(self.put([*FILLER, REFUND], work="moneyback")))
        write(self.folder, "mine.md", text.replace("## Words that mean the same\n", "## Words that mean the same\n\n- refund, moneyback\n"))
        self.look(self.folder, file)
        self.assertEqual(self.names(self.put([*FILLER, REFUND], work="moneyback"))[0], "refund")

    def test_the_vocabulary_file_is_sound(self):
        v = search.Vocabulary()
        self.assertEqual(set(v.trees), {"Technologies", "Regions", "Industries"})
        for name, inside in (("Spring Boot", "Java"), ("France", "Europe"), ("Banking", "Financial services")):
            tree = next(t for t in v.trees.values() if name in t)
            self.assertIn(inside, tree[name]["within"])
        # names that are also ordinary words would take pages away from projects that never named them
        said = "we go live in spring; each node passes health checks, we express it with a factory, and the media queries and the energy of the team stay"
        for tree in v.trees:
            self.assertEqual(v.named(tree, said), set(), tree)


class Filters(Searching):
    JAVA = page("java", "A back end in Java", "- Use Java for the work.", conditions={"stack": "java-kotlin-spring"})
    NODE = page("node", "A back end in Node", "- Use Node for the work.", conditions={"stack": "node-typescript"})
    REACT = page("react", "Screens in React", "- Use React for the work.", conditions={"stack": "react-nextjs-app-router"})

    def left(self, entries, held=(), **more):
        return {(x["title"]): x["because"] for x in self.put(entries, held, **more)["left_out"]}

    def test_another_technology_for_the_same_side_is_left_out_and_says_why(self):
        left = self.left([self.JAVA, self.NODE, self.REACT, BACKUP], project="a service in Java 21")
        self.assertEqual(left, {"A back end in Node": "it is for Node.js, TypeScript, and the project is Java"})

    def test_a_framework_lies_in_its_language(self):
        spring = page("spring", "Spring Boot", "- Use it for the work.", conditions={"stack": "spring-boot"})
        self.assertEqual(self.left([spring, self.JAVA], project="a service in Java"), {})
        self.assertEqual(self.left([self.JAVA], project="a service with Spring Boot"), {})

    def test_what_says_nothing_stays_and_a_project_that_says_nothing_loses_nothing(self):
        self.assertEqual(self.left([self.JAVA, self.NODE, BACKUP], project="a product"), {})
        self.assertNotIn("Backups of the data", self.left([BACKUP], project="a service in Java"))

    def test_the_technology_may_be_a_fact_or_an_accepted_decision(self):
        self.assertIn("A back end in Node", self.left([self.JAVA, self.NODE], facts={"technology": "Java"}))
        decision = page("001-java", "The service is written in Java", "- We write the service in Java.", tier="project", kind="project-decisions", name="ADR 001: The service is written in Java")
        a = self.put([self.JAVA, self.NODE, decision])
        self.assertEqual([x["title"] for x in a["left_out"]], ["A back end in Node"])

    def test_a_region_holds_for_what_lies_in_it(self):
        uae, eu, france = (rule(f"Where data stays {r}", "Keep the data inside.", region=r) for r in ("United Arab Emirates", "European Union", "France"))
        kept = lambda project, **facts: set(self.names(self.put([BACKUP], [uae, eu, france], project=project, facts=facts), "rules"))  # noqa: E731
        self.assertEqual(kept("a bank in Dubai"), {"where-data-stays-united-arab-emirates"})
        self.assertEqual(kept("a shop in Lyon"), {"where-data-stays-european-union", "where-data-stays-france"})
        self.assertEqual(kept("a shop", region="Germany"), {"where-data-stays-european-union"})
        self.assertEqual(kept("a shop for the European Union"), {"where-data-stays-european-union", "where-data-stays-france"})  # the model decides

    def test_an_industry_and_a_role_and_a_size(self):
        self.assertEqual(list(self.left([BACKUP], [rule("For banks", "Keep it.", industry="banking"), rule("For all", "Keep it.", size="any")], project="the website of a hospital")), ["For banks"])
        for_writer = page("writer", "For the writer", "- Do the work.", conditions={"roles": "test-engineer"})
        self.assertEqual(list(self.left([for_writer])), ["For the writer"])
        self.assertEqual(self.left([for_writer], role="test-engineer"), {})
        big = page("big", "Many services: for many teams", "- Do the work.", conditions={"team-size": "over-15"})
        self.assertEqual(list(self.left([big], project="made by a team of three")), ["Many services: for many teams"])
        self.assertEqual(self.left([big], project="used by three people"), {})  # they are users, not the team
        self.assertEqual(self.left([big], project="many services, made by a team of three"), {})  # the project took it on
        self.assertEqual(self.left([big], project="made by 40 engineers"), {})

    def test_a_page_about_a_technology_of_the_project_comes_without_a_word(self):
        java = page("java", "The machine", "- Something else stands here now.", conditions={"stack": "java-kotlin-spring"})
        a = self.put([*FILLER, java], work="garden harbour violin", facts={"technology": "Java"}, size=2)
        self.assertEqual(self.names(a), ["filler-0", "filler-2", "java"])


class WhatComesAlong(Searching):
    def test_a_link_brings_one_step_and_stands_below(self):
        third = page("third", "Pigeons", "- Nothing more to say here.")
        second = page("second", "Orchards", "- See `third.md` for what comes next.")
        first = page("first", "Refunds", "- Give it back, see [the next](second.md) for how.")
        a = self.put([*FILLER[:3], first, second, third], work="refunds", role="x", project="y")
        self.assertEqual(self.names(a), ["first", "second"])
        self.assertEqual(a["pieces"][1]["why"], ["named by: Refunds"])
        self.assertEqual(self.names(self.put([first, second, third], work="refunds", role="x", project="y", linked=0)), ["first"])

    def test_a_rule_brings_the_page_it_points_to_also_from_the_project(self):
        for tier in ("phoenix", "project"):
            r = rule("Cards", "Give refunds to the card.", tier=tier, points_to="knowledge/technology/backup.md")
            a = self.put([*FILLER, BACKUP], [r], work="refunds", role="x", project="y")
            self.assertEqual(self.names(a), ["backup"], tier)

    def test_ways_come_together_and_choices_come_with_a_question(self):
        other = page("other-way", "Pigeons", "- Nothing more to say here.")
        a = self.put([*FILLER[:3], BACKUP, other], work="backups", role="x", project="y", together=[[BACKUP["path"], other["path"]]])
        self.assertEqual(self.names(a), ["backup", "other-way"])
        choices = [[FILLER[0]["path"], FILLER[1]["path"]]]
        self.assertEqual(self.names(self.put([*FILLER[:3], BACKUP], work="backups", role="x", project="y", choices=choices)), ["backup"])
        a = self.put([*FILLER[:3], BACKUP], work="backups", role="x", project="y", choices=choices, questions=["What to build it with?"])
        self.assertEqual(self.names(a), ["backup", "filler-0", "filler-1"])

    def used(self, *works):
        used = search.Used(os.path.join(self.folder, "used.json"))
        for work, role, paths in works:
            used.add(work, role, paths)
        return used

    def test_what_the_role_used_twice_comes_last_and_moves_nothing(self):
        path = FILLER[4]["path"]
        before = self.put([*FILLER, BACKUP], work="backups of the garden")
        a = self.put([*FILLER, BACKUP], work="backups of the garden", used=self.used((1, "builder", [path, BACKUP["path"]]), (2, "builder", [path]), (2, "planner", [FILLER[5]["path"]]), (3, "planner", [FILLER[5]["path"]])))
        self.assertEqual(a["pieces"][:-1], before["pieces"])
        self.assertEqual((a["pieces"][-1]["path"], a["pieces"][-1]["why"]), (path, ["this role used it in 2 finished works"]))

    def test_it_can_be_off_and_is_nothing_without_a_history(self):
        held = [*FILLER, BACKUP]
        plain = self.put(held, work="backups")
        used = self.used((1, "builder", [FILLER[4]["path"]]), (2, "builder", [FILLER[4]["path"]]))
        self.assertEqual(self.put(held, work="backups", used=used, most_used=0), plain)
        self.assertEqual(self.put(held, work="backups", used=search.Used(os.path.join(self.folder, "none.json"))), plain)
        self.assertEqual(self.put(held, work="backups", role="planner", used=used)["pieces"], plain["pieces"])

    def test_a_habit_never_brings_back_what_does_not_fit(self):
        used = self.used((1, "builder", [Filters.NODE["path"]]), (2, "builder", [Filters.NODE["path"]]))
        self.assertNotIn("node", self.names(self.put([*FILLER, Filters.NODE], project="a service in Java", used=used)))

    def test_a_work_counts_once_and_what_is_shared_names_no_work(self):
        used = self.used((41, "builder", ["a.md", "a.md"]))
        self.assertFalse(used.add(41, "builder", ["a.md"]))
        again = search.Used(used.file)
        self.assertEqual(again.counts("builder"), {"a.md": 1})
        self.assertEqual(again.to_share(), {"builder": {"a.md": 1}})
        self.assertNotIn("41", json.dumps(again.to_share()))


class Tiers(Searching):
    NOTE = page("issue", "A note", "- The password of the violin is secretword.", tier="short-term", kind=DOMAIN)

    def test_what_the_issue_holds_always_comes_and_is_never_written_down(self):
        a = self.put([*FILLER, self.NOTE], work="garden")
        self.assertEqual((a["pieces"][0]["tier"], a["pieces"][0]["why"][0]), ("short-term", "it binds this work"))
        for at, _, files in os.walk(self.folder):
            for name in files:
                with open(os.path.join(at, name), "rb") as fh:
                    self.assertNotIn(b"secretword", fh.read())
        self.assertNotIn("issue", self.names(self.put(FILLER, work="the password of the violin is secretword")))  # another issue, or a role it is kept from

    def test_decisions_come_and_when_there_are_many_the_words_choose(self):
        decision = lambda n, about: page(f"{n:03}-x", about, f"- We take {about}.", tier="project", kind="project-decisions", name=f"ADR {n:03}: {about}")  # noqa: E731
        few = [decision(1, "one violin"), decision(2, "a lantern")]
        self.assertEqual(self.names(self.put([*FILLER, *few], work="garden"))[:2], ["001-x", "002-x"])
        many = [decision(n, "a small thing") for n in range(1, 60)] + [decision(77, "the refund of a card")]
        a = self.put([*FILLER, *many], work="refund of a card")
        bound = [p for p in a["pieces"] if p["why"][0] == "it binds this work"]
        self.assertEqual((len(bound), os.path.basename(bound[0]["path"])), (search.MOST_BINDING, "077-x.md"))

    def test_a_decision_is_a_search_of_its_own(self):
        decision = page("001-x", "One program for all", "- We keep one program.", tier="project", kind="project-decisions", name="ADR 001: One program for all", decides="Keep a copy of the data every night.")
        self.assertIn("backup", self.names(self.put([*FILLER, BACKUP, decision], role="x", work="garden", project="y")))

    def test_a_rule_of_the_project_stands_in_the_place_of_the_one_with_its_name(self):
        held = [rule("Cards", "Use blue cards.", region="France"), rule("Cards", "Use red cards.", tier="project", region="France")]
        self.assertEqual([r["tier"] for r in self.put([BACKUP], held, project="in Paris")["rules"]], ["project"])

    def test_two_projects_on_one_machine_do_not_meet(self):
        mine, theirs = (page("own", "Own things", f"- Our {word} is here.", tier="project") for word in ("trumpet", "bassoon"))
        self.put([mine, BACKUP], work="trumpet", place="/one")
        a = self.put([theirs, BACKUP], work="trumpet", place="/two", role="x", project="y")
        self.assertEqual(a["pieces"], [])


class TheIndex(Searching):
    def renew(self, pieces):
        return self.search.shelf("phoenix", "").renew(pieces, self.search.vocabulary, self.search.words.of(pieces))

    def test_only_what_changed_is_read_again_and_what_is_gone_is_found_no_more(self):
        held = [*FILLER, BACKUP, REFUND]
        self.assertEqual(self.renew(held), len(held))
        self.assertEqual(self.renew(held), 0)
        changed = page("backup", "Backups of the data", "- Put a trumpet beside the data every night.")
        self.assertEqual(self.renew([*FILLER, changed]), 1)
        self.assertEqual(self.names(self.put([*FILLER, changed], role="x", work="trumpet", project="y")), ["backup"])
        db = self.search.shelf("phoenix", "").db
        self.assertEqual(db.execute("SELECT count(*) FROM uses WHERE piece NOT IN (SELECT id FROM pieces)").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT count(*) FROM uses WHERE term IN ('refund', 'month')").fetchone()[0], 0)

    def test_an_index_that_was_renewed_gives_the_same_list_as_a_new_one(self):
        held = [*FILLER, BACKUP, REFUND]
        self.renew([*FILLER[3:], page("backup", "Old words", "- Old words that are gone by now.")])
        a = self.put(held, work="garden money back", topics=["copy of data"])
        self.look(os.path.join(self.folder, "new"))
        self.assertEqual(self.put(held, work="garden money back", topics=["copy of data"]), a)

    def test_a_broken_file_is_made_anew_and_a_folder_that_cannot_be_written_does_not_stop_it(self):
        good = self.put([*FILLER, BACKUP], work="backups")
        for name in os.listdir(self.folder):
            write(self.folder, name, "this is no index\n" * 200)
        self.look()
        self.assertEqual(self.put([*FILLER, BACKUP], work="backups"), good)
        write(self.folder, "a-file", "x")
        self.look(os.path.join(self.folder, "a-file"))
        self.assertEqual(self.put([*FILLER, BACKUP], work="backups"), good)

    def test_a_file_that_another_run_holds_does_not_stop_it(self):
        held = [*FILLER, BACKUP]
        good, renew, tries = self.put(held, work="backups"), search.Shelf.renew, []

        def busy(shelf, *args):
            tries.append(shelf.file)
            if shelf.file:
                raise sqlite3.OperationalError("database is locked")
            return renew(shelf, *args)

        with mock.patch.object(search.Shelf, "renew", busy):
            self.assertEqual(self.put(held, work="backups"), good)
        self.assertEqual([bool(t) for t in tries], [True, False])
        self.assertEqual(self.put(held, work="backups"), good)

    def test_the_search_words_are_asked_for_once_and_go_when_the_page_changes(self):
        asked = []

        def ask(system, prompt):
            asked.append(prompt)
            return {"1": "moneyback, reimbursement", "9": "nothing"}, {"usd": 0.01}

        words = search.Words(self.folder)
        self.assertEqual(words.prepare([REFUND], ask), [{"usd": 0.01}])
        self.assertIn("Refunds", asked[0])
        self.assertEqual(search.Words(self.folder).prepare([REFUND], ask), [])
        self.assertEqual(len(asked), 1)
        self.look()
        self.assertEqual(self.names(self.put([*FILLER, REFUND], work="reimbursement"))[0], "refund")
        changed = page("refund", "Refunds", "- Give the money back within nine days.", kind=DOMAIN)
        self.assertEqual(search.Words(self.folder).of([changed]), {})

    def test_a_run_of_the_model_that_fails_loses_only_its_own_pages(self):
        many = [page(f"p-{n}", f"Page {n}", "- A rule that says a thing.") for n in range(search.Words.BATCH + 1)]

        def ask(system, prompt):
            if "Page 0" in prompt:
                raise Refusal("finder_unavailable", "out of reach")
            return {"1": "some words"}, {"usd": 0.01}

        words = search.Words(self.folder)
        self.assertEqual(len(words.prepare(many, ask)), 1)
        self.assertEqual(list(search.Words(self.folder).of(many)), [many[-1]["path"]])
        with self.assertRaises(Refusal):
            search.Words(self.folder).prepare(many[:2], ask)


class TwoSetsOfRequests(Searching):
    """How much of what a request should find is on its list. A floor stands a little below what was measured on 2026-12-14."""

    def setUp(self):
        super().setUp()
        with open(os.path.join(HERE, "test_search_cases.json"), encoding="utf-8") as fh:
            self.cases = json.load(fh)

    def pages(self, root):
        found = []
        for at, _, names in os.walk(root):
            for name in names:
                path = os.path.relpath(os.path.join(at, name), root).replace(os.sep, "/")
                if library.is_page(path):
                    with open(os.path.join(root, path), encoding="utf-8") as fh:
                        found.append(library.entry("phoenix", path, fh.read(), library.kind_of(path)))
        words = {p["path"]: [p["mark"], self.cases["words"][p["path"]]] for p in found if p["path"] in self.cases["words"]}
        write(self.folder, "words.json", json.dumps(words))
        self.look()
        return found

    def measure(self, name, pages, **more):
        """(the share of the wanted pages on the list, the pieces on a list, the slowest search in seconds)"""
        held, found, wanted, listed, slowest = {p["path"] for p in pages}, 0, 0, 0, 0
        for case in self.cases[name]:
            request = {**{k: case[k] for k in ("role", "work", "project", "want", "questions", "topics")}, "role_does": ROLES[ALIASES.get(case["role"], case["role"])]}
            began = time.perf_counter()
            got = [p["path"] for p in self.search.short_list(request, pages, **more)["pieces"]]
            slowest = max(slowest, time.perf_counter() - began)
            listed += len(got)
            wanted += len(held & set(case["wanted"]))
            found += len(set(got) & set(case["wanted"]))
        return found / wanted, listed / len(self.cases[name]), slowest

    def floors(self, pages, approved, fresh):
        self.put(pages)  # makes the index
        for name, (least, most) in (("approved", approved), ("fresh", fresh)):
            share, listed, slowest = self.measure(name, pages)
            self.assertGreaterEqual(share, least, name)
            self.assertLessEqual(listed, most, name)
            self.assertLess(slowest, 1.0, name)

    def test_over_the_pages_that_stand_in_this_repository(self):
        pages = self.pages(os.path.join(HERE, "..", "..", "components", "context"))
        self.assertGreater(len(pages), 60)
        self.floors(pages, (0.88, 37), (0.95, 37))

    def test_over_the_whole_of_phoenix_context(self):
        root = os.environ.get("CONTEXT_PHOENIX_ROOT") or os.path.expanduser("~/.phoenix/core/context")
        if not os.path.exists(os.path.join(root, "knowledge/architecture/identity-and-claims.md")):
            self.skipTest("no copy of Phoenix context with the standards of these requests on this machine")
        self.floors(self.pages(root), (0.88, 37), (0.94, 37))


if __name__ == "__main__":
    unittest.main()
