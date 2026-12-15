#!/usr/bin/env python3
"""S22 to S28: /specify-product --from-code, on a made-up shop that exists (fixtures/brownfield): two services and a
document that is out of date. The map, its page and its check; one capability at a time; sources by kind; how the code and
a document are reconciled; the reviewer's cited lines; the commit each page records and the drift since; the note on tests.

    python3 test_from_code.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import agent_brief  # noqa: E402
import check_product_model as cpm  # noqa: E402
import from_code  # noqa: E402
import stop_page  # noqa: E402
import test_run_manifest as runs  # noqa: E402
from test_manifest_support import call  # noqa: E402

SHOP = os.path.join(HERE, "fixtures", "brownfield", "shop")
PRODUCT = ".garura/product/product"

FEATURE = """# Feature: Place an order

Serves: bi-1   ·   Stage: proposed

## Intent
A shopper places an order for what is in their basket [1].

## Context
- Who: a shopper
- Depends on: none
- Read first: bi-1, the ordering capability rules
- Out of scope: refunds, which are asked for and not built

## Expectation
- What the person sees and enters: the items of their basket [1]
- When it is refused:
  - Place an order > the basket is empty
- What the product keeps: the order: shopper, items, state
- What it sends: word to payments that the order was placed [4]
- Rules:
  - An order holds at most 20 items [2, 3] (Q1)
  - A placed order is paid; when the first try times out the shopper is charged again, suspected defect D1 [5]
- Acceptance criteria:
  - Given a basket with one item, when the shopper places the order, then the order is placed [1] (proven by [6])
  - Given an empty basket, when the shopper places the order, then it is refused [1] (proven by [7])
  - Must never: an order of more than 20 items is placed [2] (not proven by a test)
  - Must never: an empty order is placed [1] (proven by [7])
- Example: Ann places an order for tea

## Sources
- Checked against: shop %(sha)s
- [1] code: shop:orders/app.py:7-15
- [2] code: shop:orders/app.py:11-12
- [3] document: shop:docs/ordering.md:4
- [4] code: shop:orders/app.py:14
- [5] code: shop:payments/charge.py:7-11
- [6] test: shop:orders/test_orders.py:8-9
- [7] test: shop:orders/test_orders.py:4-5
"""

CAPABILITY = """# Capability: Ordering

For shoppers to place orders. Serves bi-1.

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Place an order | shopper | the items of the basket | the order | the basket is empty: "Your basket is empty"; it holds more than 20 items: "An order holds at most 20 items" |

## Sources
- Checked against: shop %(sha)s
- [1] code: shop:orders/app.py:9-12
"""

INTENT = """# Shoppers order what is in their basket

**Outcome:** a shopper gets what they put in their basket
**Why:** the shop sells goods (statement.md:1)
**Asked by:** the shop owner
**Proof it is met:**
- to be agreed (Q1)
**Must not:** charge a shopper twice
**Stage:** proposed
**Source:** statement.md:1
"""

README = """# The shop

## Intents
- bi-1: shoppers order what is in their basket

## Tree
- selling / ordering / place-order

## Who uses it
- the shopper

## Rules for the whole product
- None.

## Decisions
- none yet

## Not asked for, may be needed
- None.

## Asked for, not built
- A shopper can ask for a refund within 14 days, document: shop:docs/ordering.md:5. Open work.

## Suspected defects
- D1 — a payment that times out is tried again, so a shopper may pay twice; it looks wrong because the first try may have gone through. code: shop:payments/charge.py:7-11

## Open questions
- see QUESTIONS.md (Q1)
"""

QUESTIONS = """# Questions

## Q1 — the most items in an order
- Question: The code refuses an order of more than 20 items, and the ordering document says 50. Which holds?
- Proposed answer: 20, as the product does today
- Rests on: code: shop:orders/app.py:11-12
- Why it matters: shoppers with large orders are refused
- Example: a shop caps a basket; a pharmacy caps a medicine; a ticket office caps seats
- Blocking: no
"""

INDEX = {
    "repositories": [{"name": "shop", "path": "shop"}],
    "intents": [{"id": "bi-1", "title": "Shoppers order", "stage": "proposed", "page": "intents/bi-1.md"}],
    "domains": [{"id": "dom-selling", "intents": ["bi-1"], "page": "selling/domain.md"}],
    "capabilities": [{"id": "cap-ordering", "domain": "dom-selling", "intents": ["bi-1"], "page": "selling/ordering/capability.md", "map": "C1"}],
    "features": [{"id": "fn-place-order", "capability": "cap-ordering", "intents": ["bi-1"], "stage": "proposed",
                  "page": "selling/ordering/place-order.md"}],
}


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def lay_shop(at="shop"):
    """The shop, as its own git repository with one commit; returns the commit."""
    shutil.copytree(SHOP, at)
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "test"],
                 ["add", "-A"], ["commit", "-q", "-m", "the shop"]):
        subprocess.run(["git", "-C", at] + args, check=True, capture_output=True)
    return subprocess.run(["git", "-C", at, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


def lay_model(sha, base=PRODUCT):
    files = {"sources/statement.md": "Build the model of the shop from its code, and the ordering document.\n",
             "intents/bi-1.md": INTENT, "selling/domain.md": "# Domain: Selling\n\nThe shop sells goods. Source: statement.md:1\n",
             "selling/ordering/capability.md": CAPABILITY % {"sha": sha}, "selling/ordering/place-order.md": FEATURE % {"sha": sha},
             "README.md": README, "DATA.md": "# Data\n\n## Order\n- shopper, items, state\n- placed -> paid\n",
             "ASSUMPTIONS.md": "# Assumptions\n", "QUESTIONS.md": QUESTIONS}
    for rel, text in files.items():
        write(os.path.join(base, rel), text)
    write(os.path.join(base, "_index.yaml"), json.dumps(INDEX))


def the_map(sha, path="shop"):
    return {"repositories": [{"name": "shop", "path": path, "commit": sha}],
            "documents": ["document: shop:docs/ordering.md:1-5"],
            "capabilities": [
                {"id": "C1", "name": "Place an order", "for": "a shopper",
                 "reached_by": [{"kind": "route", "what": "the checkout sends the basket", "source": "code: shop:orders/app.py:7-15"}],
                 "through": [{"what": "payments hears of the order and takes the money", "source": "code: shop:payments/charge.py:5-12"}],
                 "tests": ["test: shop:orders/test_orders.py:4-5", "test: shop:orders/test_orders.py:8-9"],
                 "documents": ["document: shop:docs/ordering.md:3-4"]},
                {"id": "C2", "name": "Settle the day's payments", "for": "the shop",
                 "reached_by": [{"kind": "job", "what": "each night at two", "source": "code: shop:payments/nightly.py:1-5"}]}],
            "left_out": [{"what": "the message bus", "why": "how the services talk; nobody reaches it"}]}


def ids(found):
    return {f.split("]")[0] + "]" for f in found}


class InAShop(unittest.TestCase):
    def setUp(self):
        self.before = os.getcwd()
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="shop-"))
        os.chdir(self.root)
        self.sha = lay_shop()
        lay_model(self.sha)

    def tearDown(self):
        os.chdir(self.before)
        shutil.rmtree(self.root, ignore_errors=True)

    def change(self, rel, old, new):
        text = read(os.path.join(PRODUCT, rel))
        self.assertIn(old, text)
        write(os.path.join(PRODUCT, rel), text.replace(old, new))

    def check(self):
        return cpm.check(PRODUCT)

    def fails(self, mark):
        found = self.check()
        self.assertIn(mark, ids(found["errors"]), found["errors"])
        return found


class SourcesByKind(InAShop):
    def test_S24_a_model_from_code_with_every_claim_cited_passes(self):
        found = self.check()
        self.assertEqual(found["errors"], [])
        self.assertTrue(found["ok"])

    def test_S24_a_claim_with_no_source_fails(self):
        self.change("selling/ordering/place-order.md", "is placed [1] (proven by [6])", "is placed (proven by [6])")
        self.fails("[claim]")

    def test_S24_a_number_the_sources_do_not_name_fails(self):
        self.change("selling/ordering/place-order.md", "is placed [1] (proven by [6])", "is placed [9] (proven by [6])")
        self.fails("[sources-kind]")

    def test_S24_a_line_past_the_end_of_its_file_fails(self):
        self.change("selling/ordering/place-order.md", "shop:orders/app.py:11-12", "shop:orders/app.py:11-120")
        self.assertTrue(any("cites line 120" in e for e in self.fails("[sources-kind]")["errors"]))

    def test_S24_code_that_names_no_repository_fails(self):
        self.change("selling/ordering/place-order.md", "[4] code: shop:orders/app.py:14", "[4] code: orders/app.py:14")
        self.fails("[sources-kind]")

    def test_S24_S6_the_file_and_line_stand_in_the_sources_and_the_words_still_name_no_technology(self):
        self.assertNotIn("orders/app.py", from_code.without_sources(read(os.path.join(PRODUCT, "selling/ordering/place-order.md"))))
        self.change("selling/ordering/place-order.md", "the items of their basket [1]", "a JSON list of the items [1]")
        self.fails("[technology]")


class Reconcile(InAShop):
    def test_S25_what_only_a_document_says_is_never_stated_as_built(self):
        self.change("selling/ordering/place-order.md", "  - Must never: an empty order is placed [1] (proven by [7])",
                    "  - Must never: an empty order is placed [1] (proven by [7])\n  - A shopper gets a refund within 14 days [8]")
        self.change("selling/ordering/place-order.md", "- [7] test:", "- [8] document: shop:docs/ordering.md:5\n- [7] test:")
        self.fails("[built-from-document]")

    def test_S25_asked_for_not_built_cites_a_document_and_no_code(self):
        self.change("README.md", "document: shop:docs/ordering.md:5. Open work.", "code: shop:orders/app.py:9. Open work.")
        self.fails("[asked-not-built]")

    def test_S25_a_suspected_defect_fixed_in_the_model_fails(self):
        self.change("selling/ordering/place-order.md",
                    "  - A placed order is paid; when the first try times out the shopper is charged again, suspected defect D1 [5]\n",
                    "  - A placed order is paid exactly once [5]\n")
        self.assertTrue(any("never fixes it" in e for e in self.fails("[defect]")["errors"]))

    def test_S25_a_suspected_defect_written_with_no_code_fails(self):
        self.change("selling/ordering/place-order.md", "suspected defect D1 [5]", "suspected defect D1 [3]")
        self.fails("[defect]")

    def test_S25_readme_holds_both_lists_from_code(self):
        self.change("README.md", "## Suspected defects", "## Defects maybe")
        self.fails("[readme]")

    def test_S25_a_disagreement_is_a_question_with_todays_code_as_its_proposal(self):
        found = stop_page.open_questions(os.path.join(PRODUCT, "QUESTIONS.md"))
        self.assertEqual(found, {"Q1": True})
        self.assertIn("20, as the product does today", read(os.path.join(PRODUCT, "QUESTIONS.md")))
        with open(os.path.join(HERE, "..", "..", "..", "skills", "author-product-spec", "reference", "from-code.md"), encoding="utf-8") as fh:
            practice = fh.read()
        for case in ("features to keep, or accidents?", "Asked for, not built", "today's code", "suspected defect", "Never guess"):
            self.assertIn(case, practice)


class Commits(InAShop):
    def test_S27_a_page_that_records_no_commit_fails(self):
        self.change("selling/ordering/place-order.md", "- Checked against: shop %s\n" % self.sha, "")
        self.fails("[commit]")

    def test_S27_a_commit_the_repository_does_not_hold_fails(self):
        self.change("selling/ordering/place-order.md", "shop %s" % self.sha, "shop deadbeefdeadbeef")
        self.fails("[commit]")

    def test_S27_drift_names_the_pages_whose_cited_lines_changed(self):
        self.assertEqual(from_code.drift(PRODUCT)["pages"], [])
        write("shop/payments/nightly.py", read("shop/payments/nightly.py") + "# no page cites this\n")
        self.assertTrue(from_code.drift(PRODUCT)["ok"])
        text = read("shop/payments/charge.py").replace("TRIES):", "TRIES + 1):")
        write("shop/payments/charge.py", text)
        found = from_code.drift(PRODUCT)
        self.assertEqual(found["pages"], ["selling/ordering/place-order.md"])
        self.assertIn("changed since", found["drifted"][0]["why"])
        code, out = call(from_code.main, ["drift", "--product", PRODUCT])
        self.assertEqual((code, out["ok"]), (1, False))


class Tests(InAShop):
    def test_S28_proven_by_must_name_a_test(self):
        self.change("selling/ordering/place-order.md", "is placed [1] (proven by [6])", "is placed [1] (proven by [1])")
        self.fails("[proven]")

    def test_S28_a_criterion_with_no_test_is_a_note_never_a_failure(self):
        self.change("selling/ordering/place-order.md", "is refused [1] (proven by [7])", "is refused [1]")
        found = self.check()
        self.assertTrue(found["ok"], found["errors"])
        self.assertIn("[proven]", ids(found["warnings"]))


class TheMap(InAShop):
    def setUp(self):
        super().setUp()
        self.issue = ".garura/project/issues/7"
        write(os.path.join(self.issue, "context", "specify-product", "map", "state.json"), json.dumps({"mode": "from-code", "stage": "map"}))

    def lay(self, data):
        write(from_code.map_file(self.issue), json.dumps(data))
        return from_code.check_map(self.issue)

    def test_S22_a_map_that_holds_its_shape_is_drawn_in_full_and_counts_the_tests_S28(self):
        found = self.lay(the_map(self.sha))
        self.assertTrue(found["ok"], found["errors"])
        full = read(found["map"])
        self.assertIn("## C1 Place an order", full)
        self.assertIn("Tests that reach it: 2.", full)
        self.assertIn("code: shop:payments/charge.py:5-12", full)  # through the other service, in the one entry

    def test_S22_the_model_check_is_the_maps_while_the_map_waits(self):
        self.lay(the_map(self.sha))
        code = subprocess.run([sys.executable, os.path.join(HERE, "check_product_model.py"), "--issue-dir", self.issue], capture_output=True, text=True)
        self.assertEqual(code.returncode, 0, code.stdout)
        self.assertIn('"map"', code.stdout)

    def test_S22_a_call_between_services_is_never_a_capability(self):
        data = the_map(self.sha)
        data["capabilities"][1]["reached_by"][0]["kind"] = "call"
        found = self.lay(data)
        self.assertFalse(found["ok"])
        self.assertTrue(any("evidence" in e for e in found["errors"]))

    def test_S22_each_entry_cites_a_line_that_is_there_and_tests_are_tests(self):
        for broken in ({"source": "code: shop:orders/app.py:99"}, {"source": "orders/app.py:7"}):
            data = the_map(self.sha)
            data["capabilities"][0]["reached_by"][0].update(broken)
            self.assertFalse(self.lay(data)["ok"], broken)
        data = the_map(self.sha)
        data["capabilities"][0]["tests"] = ["code: shop:orders/app.py:7"]
        self.assertFalse(self.lay(data)["ok"])

    def test_S22_one_capability_is_one_entry_and_each_repository_records_its_commit(self):
        data = the_map(self.sha)
        data["capabilities"][1]["name"] = "Place an order"
        self.assertFalse(self.lay(data)["ok"])
        data = the_map("0" * 40)
        self.assertFalse(self.lay(data)["ok"])


class OneCapabilityAtATime(unittest.TestCase):
    """A whole run from code, in a project the shared harness makes: the map, its page, one pass for each capability."""

    def setUp(self):
        self.p = runs.ProductProject("specify-product", None, absent=runs.SpecifyProductRun.absent, level="standard",
                                     config="evidence: full\n", picks=runs.PICKS)
        self.addCleanup(self.p.close)
        self.sha = lay_shop()
        self.p.started = self.p.start(mode="from-code")

    def next(self):
        return call(from_code.main, ["next", "--issue-dir", self.p.issue, "--manifest", self.p.run.manifest_file])[1]

    def answer(self, words, *more):
        self.p.say(words)
        return call(from_code.main, ["answer", "--issue-dir", self.p.issue, "--manifest", self.p.run.manifest_file, "--answer", words, *more])[1]

    def brief_of(self, out):
        return read(out["prompt"].split()[1])

    def map_it(self):
        self.assertEqual(self.p.started["next"], "go-on")  # nothing is written before the map
        out = self.next()
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))
        self.assertIn("Map what the product does today", self.brief_of(out))
        write(from_code.map_file(self.p.issue), json.dumps(the_map(self.sha)))
        call_ = self.p.ask("product-manager", "How do I find the entry points of a service?", work="map the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is written.", "product": "the shop", "approve": "The map of what the shop does today."})
        self.assertEqual(went["next"], "go-on", went)
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "map"))
        self.p.show(page["page"])
        self.assertFalse(os.path.exists(PRODUCT + "/_index.yaml"))  # S22: no page before the person's yes
        return page

    def write_capability(self, out):
        lay_model(self.sha)
        call_ = self.p.ask("product-manager", "How is a feature page written?", work="write the ordering of the shop")
        return self.p.work_of(out["prompt"], "product-manager", [call_], {
            "status": "done", "says": "From code: C1 is written.", "product": "the shop's ordering",
            "approve": "What the shop does today when a shopper places an order."})

    def test_S22_S23_the_map_is_approved_first_then_each_capability_is_a_new_pass_with_its_own_page(self):
        page = self.map_it()
        self.assertIn("C1 Place an order", page["show"])
        self.assertIn("2 tests reach it", page["show"])
        self.assertLessEqual(len(page["show"].split()), 600)
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))  # S23: a new agent, never woken
        brief = self.brief_of(out)
        self.assertIn("Place an order", brief)
        self.assertIn("map/map.json", brief)
        went = self.write_capability(out)
        self.assertEqual(went["next"], "go-on", went)
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "cap-C1"))
        self.assertIn("### Q1:", page["show"])  # its questions, asked once, on its own page
        self.assertIn("3 of the 4 acceptance criteria are proven by a test", page["show"])  # S28
        self.p.show(page["page"])
        done = self.answer("yes, all of it")
        self.assertEqual(done["next"], "go-on")  # C2 was left out
        self.assertIn("- Q1", read(PRODUCT + "/QUESTIONS.md").split("## Settled")[1])
        self.assertTrue(os.path.isfile(os.path.join(self.p.work, "cap-C1", "answer.json")))

    def test_S21_S22_a_map_whose_page_the_check_refuses_goes_back_to_the_product_manager_once(self):
        self.assertEqual(self.p.started["next"], "go-on")
        out = self.next()
        bad = the_map(self.sha)
        bad["left_out"] = [{"what": "git_plain.py and prices.yaml", "why": "helpers"}]
        write(from_code.map_file(self.p.issue), json.dumps(bad))
        call_ = self.p.ask("product-manager", "How do I find the entry points of a service?", work="map the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is written.", "product": "the shop", "approve": "The map of what the shop does today."})
        self.assertEqual(went["next"], "go-on", went)
        again = self.next()
        self.assertEqual((again["next"], again["agent"], again["wake"]), ("start", "product-manager", False))
        brief = self.brief_of(again)
        self.assertIn("could not be shown to the person", brief)
        self.assertNotIn("did not approve the map", brief)  # the check speaks, never in the person's name
        bad["left_out"] = [{"what": "the helpers that format text and prices", "why": "no one reaches them"}]
        write(from_code.map_file(self.p.issue), json.dumps(bad))
        call_ = self.p.ask("product-manager", work="map the shop again")
        self.p.work_of(again["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is corrected.", "product": "the shop", "approve": "The map of what the shop does today."})
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "map"))
        self.assertNotIn("git_plain", page["show"])

    def test_S14_a_whole_run_from_code_closes_as_done_and_one_that_skipped_the_map_stop_does_not(self):
        for leave_out in (None, "map-stop"):
            with self.subTest(leave_out=leave_out):
                if leave_out:
                    self.setUp()
                self.map_it()
                out = self.answer("yes, leave out C2", "--leave", "C2")
                self.write_capability(out)
                self.p.show(self.next()["page"])
                self.answer("yes, all of it")
                if leave_out:
                    os.remove(os.path.join(self.p.work, "map", "answer.json"))
                write(self.p.work + "/check.json", json.dumps(cpm.check(PRODUCT)))
                self.p.review()
                self.p.last_page()
                write(self.p.issue + "/evidence/specify-product-20261215-1200.md", "# The run\n")
                code, said = self.p.check()
                if leave_out:
                    self.assertFalse(said["ok"])
                    self.assertIn("map-stop", [m["step"] for m in said["missing"]], said["plain"])
                else:
                    self.assertTrue(said["ok"], said["plain"])

    def test_S23_a_changed_answer_goes_to_a_new_product_manager_and_a_wrong_map_is_drawn_again(self):
        self.map_it()
        out = self.answer("no: the nightly job is no capability", "--say", "the nightly job is no capability")
        self.assertEqual((out["next"], out["wake"]), ("start", False))
        self.assertIn("did not approve the map", self.brief_of(out))
        call_ = self.p.ask("product-manager", work="map the shop again")
        self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is corrected.", "product": "the shop", "approve": "The map of what the shop does today."})
        again = self.next()
        self.assertIn("The map was drawn again", again["show"])
        self.p.show(again["page"])
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.write_capability(out)
        self.p.show(self.next()["page"])
        fix = self.answer("Q1: 50, as the document says", "--change", "Q1=50, as the document says")
        self.assertEqual((fix["next"], fix["agent"], fix["wake"]), ("start", "product-manager", False))
        self.assertIn("50, as the document says", read(PRODUCT + "/QUESTIONS.md"))

    def test_S26_the_reviewer_gets_the_cited_lines_as_they_read_at_the_commit(self):
        lay_model(self.sha)
        write("shop/payments/charge.py", "# all changed\n" * 12)
        out = from_code.write_lines(self.p.issue)
        lines = read(out["lines"])
        self.assertIn("for _ in range(TRIES):", lines)  # at the recorded commit, not as it reads now
        self.assertIn("### [5] code: shop:payments/charge.py:7-11", lines)
        text = os.path.join(HERE, "..", "reference", "review-from-code.md")
        code, said = call(agent_brief.main, ["--agent", "fresh-eyes-reviewer", "--job", "review", "--run", self.p.work, "--manifest", self.p.run.manifest_file,
                                             "--input", "the model and its sources=" + PRODUCT, "--input", "the lines the pages cite=" + out["lines"], "--text", text])
        self.assertEqual(code, 0, said)
        self.assertIn("what its line", read(said["brief"]) + read(os.path.join(HERE, "..", "reference", "ice.md")))
        code, said = call(agent_brief.main, ["--agent", "fresh-eyes-reviewer", "--job", "review", "--run", self.p.work, "--manifest", self.p.run.manifest_file,
                                             "--input", "the lines=" + out["lines"], "--input", "what was handed in=" + self.p.work + "/handed-in"])
        self.assertEqual(code, 1)  # still never the author's reasoning


if __name__ == "__main__":
    unittest.main()
