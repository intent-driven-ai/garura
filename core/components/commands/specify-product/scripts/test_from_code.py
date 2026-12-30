#!/usr/bin/env python3
"""S22 to S32: /specify-product --from-code, on a made-up shop that exists (fixtures/brownfield): two services, a document
that is out of date, and a history in which a feature was built and then taken out. The map, its page and its check; one
capability at a time; sources by kind; how the code and a document are reconciled, and what only a document lists
recommended to the person; the reviewer's cited lines; the commit each page records and the drift since; the note on
tests; the wording of a capability's page; the search of the history only at the deep depth.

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
import features  # noqa: E402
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
- Out of scope: refunds, which are recommended and not built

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

Shoppers order what is in their basket, and the shop takes the money for each order.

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

RECOMMENDATIONS = """# Recommendations

## Open
- R1 (C1): a shopper can ask for a refund within 14 days. Found only in a document: document: shop:docs/ordering.md:5

## Approved
None.

## Rejected
None.
"""

GIFT_CARDS = '''"""Gift cards: a shopper pays an order with a gift card."""


def pay_with_gift_card(order, card):
    return {"paid": order, "by": card}
'''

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
    """The shop, as its own git repository: gift cards built in the first commit and taken out in the second, so only the
    history shows them. Returns the last commit."""
    shutil.copytree(SHOP, at)
    write(os.path.join(at, "orders", "gift_cards.py"), GIFT_CARDS)
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "test"],
                 ["add", "-A"], ["commit", "-q", "-m", "the shop"], ["rm", "-q", "orders/gift_cards.py"],
                 ["commit", "-q", "-m", "gift cards are retired"]):
        subprocess.run(["git", "-C", at] + args, check=True, capture_output=True)
    return subprocess.run(["git", "-C", at, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


def built_then(at="shop"):
    """The commit that still held the gift cards."""
    return subprocess.run(["git", "-C", at, "rev-parse", "HEAD~1"], check=True, capture_output=True, text=True).stdout.strip()


def lay_model(sha, base=PRODUCT):
    files = {"sources/statement.md": "Build the model of the shop from its code, and the ordering document.\n",
             "intents/bi-1.md": INTENT, "selling/domain.md": "# Domain: Selling\n\nThe shop sells goods. Source: statement.md:1\n",
             "selling/ordering/capability.md": CAPABILITY % {"sha": sha}, "selling/ordering/place-order.md": FEATURE % {"sha": sha},
             "README.md": README, "DATA.md": "# Data\n\n## Order\n- shopper, items, state\n- placed -> paid\n",
             "ASSUMPTIONS.md": "# Assumptions\n", "QUESTIONS.md": QUESTIONS, "RECOMMENDATIONS.md": RECOMMENDATIONS}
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

    def test_S23_a_question_that_rests_only_on_an_earlier_answer_is_found_and_one_with_a_line_of_its_own_is_not(self):
        q2 = ("## Q2 — what the product keeps of an order\n- Question: Which day does an order keep?\n- Proposed answer: the day it was placed\n"
              "- Rests on: %s\n- Why it matters: reports count by day\n- Example: a shop; a clinic; a library\n- Blocking: no\n")
        for rests, refused in (("person: Q1, the answer on the page of C1", True), ("the earlier answer to Q1", True),
                               ("person: Q1; code: shop:orders/app.py:11-12", False), ("person: Q1 and A3", False), ("person: Q7", False)):
            write(os.path.join(PRODUCT, "QUESTIONS.md"), QUESTIONS + "\n" + q2 % rests)
            found = from_code.repeated(PRODUCT, ["Q1", "Q2"], ["Q1"])
            self.assertEqual(found, {"Q2": ["Q1"]} if refused else {}, rests)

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

    def test_S25_a_feature_page_that_cites_no_code_or_test_is_no_page_of_the_model(self):
        text = read(os.path.join(PRODUCT, "selling/ordering/place-order.md"))
        text = re.sub(r"\[\d+(, \d+)?\]", "[3]", text.split("## Sources")[0]).replace("(proven by [3])", "(not proven by a test)")
        write(os.path.join(PRODUCT, "selling/ordering/place-order.md"), text + "## Sources\n- [3] document: shop:docs/ordering.md:4\n")
        self.fails("[built-from-document]")

    def test_S25_a_recommendation_found_only_in_a_document_cites_a_document_and_no_code(self):
        self.change("RECOMMENDATIONS.md", "document: shop:docs/ordering.md:5", "code: shop:orders/app.py:9")
        self.assertTrue(any("cites no line of a document" in e for e in self.fails("[recommend]")["errors"]))
        lay_model(self.sha)
        self.change("RECOMMENDATIONS.md", "docs/ordering.md:5", "docs/ordering.md:5; code: shop:orders/app.py:9")
        self.assertTrue(any("Built and dropped" in e for e in self.fails("[recommend]")["errors"]))

    def test_S25_built_and_dropped_cites_what_shows_it_and_history_is_read_at_its_commit(self):
        then = built_then()
        line = "\n- R2 (C1): an order can be paid with a gift card. Built and dropped: document: shop:docs/ordering.md:6"
        self.change("RECOMMENDATIONS.md", "docs/ordering.md:5\n", "docs/ordering.md:5" + line + "\n")
        self.assertTrue(any("cites no code, test or history" in e for e in self.fails("[recommend]")["errors"]))
        self.change("RECOMMENDATIONS.md", "ordering.md:6", "ordering.md:6; history: shop:%s:orders/gift_cards.py:4-5" % then)
        found = self.check()
        self.assertTrue(found["ok"], found["errors"])
        self.change("RECOMMENDATIONS.md", "gift_cards.py:4-5", "gift_cards.py:4-50")
        self.assertTrue(any("had 5 lines then" in e for e in self.fails("[sources-kind]")["errors"]))
        self.change("RECOMMENDATIONS.md", "history: shop:%s:" % then, "history: shop:%s:" % self.sha)  # gone at the last commit
        self.fails("[sources-kind]")

    def test_S25_a_document_since_taken_out_is_cited_as_it_read_at_a_commit(self):
        then = built_then()
        self.change("RECOMMENDATIONS.md", "document: shop:docs/ordering.md:5", "document: shop:%s:docs/ordering.md:5" % then)
        found = self.check()
        self.assertTrue(found["ok"], found["errors"])
        self.change("RECOMMENDATIONS.md", "docs/ordering.md:5", "docs/gone.md:5")
        self.assertTrue(any("holds no docs/gone.md" in e for e in self.fails("[sources-kind]")["errors"]))

    def test_S25_a_recommendation_gets_a_page_only_when_the_person_approved_it(self):
        index = json.loads(read(os.path.join(PRODUCT, "_index.yaml")))
        index["features"].append({"id": "fn-refund", "capability": "cap-ordering", "intents": ["bi-1"], "stage": "proposed",
                                  "recommended": "R1", "page": "selling/ordering/refund.md"})
        write(os.path.join(PRODUCT, "_index.yaml"), json.dumps(index))
        page = FEATURE.replace("# Feature: Place an order", "# Feature: Ask for a refund\n\nRecommended: R1, from a document")
        write(os.path.join(PRODUCT, "selling/ordering/refund.md"), page % {"sha": self.sha})
        self.assertTrue(any("has not approved" in e for e in self.fails("[recommend]")["errors"]))
        self.change("RECOMMENDATIONS.md", "## Open\n- R1", "## Open\nNone.\n\n## Approved\n- R1")
        self.change("RECOMMENDATIONS.md", "ordering.md:5\n\n## Approved\nNone.\n", "ordering.md:5 Approved 2026-12-16.\n")
        found = self.check()
        self.assertEqual([e for e in found["errors"] if e.startswith("[recommend]")], [])

    def test_S25_a_rejected_recommendation_says_when_and_why_and_is_never_recommended_again(self):
        self.change("RECOMMENDATIONS.md", "## Rejected\nNone.", "## Rejected\n- R0 (C1): a shopper can ask for a refund. "
                    "Found only in a document: document: shop:docs/ordering.md:5 Rejected 2026-12-01.")
        errors = self.fails("[recommend]")["errors"]
        self.assertTrue(any("R0 is rejected and does not say" in e for e in errors))
        self.assertTrue(any("R1 recommends again" in e for e in errors))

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
        for case in ("features to keep, or accidents?", "RECOMMENDATIONS.md", "Built and dropped", "today's code", "suspected defect", "Never guess"):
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


class FromCodeRun(unittest.TestCase):
    """A whole run from code, in a project the shared harness makes, at the depth `level`."""

    level = "standard"

    def setUp(self):
        self.p = runs.ProductProject("specify-product", None, absent=runs.SpecifyProductRun.absent, level=self.level,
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

    def test_a_plain_run_after_one_from_code_is_no_run_from_code(self):
        if type(self) is not FromCodeRun:
            self.skipTest("once is enough")
        self.assertIn("This is a job from code", self.brief_of(self.next()))
        later = from_code.run_check.start(from_code.run_check.Run("specify-product", self.p.issue), self.p.projects, new=True)
        self.assertNotIn("This is a job from code", self.brief_of(later))
        self.assertIsNone(from_code.stage(self.p.issue))
        write(os.path.join(self.p.work, "analysis.json"), json.dumps({"kind": "bug", "asked": "It broke.", "earlier": "Nothing.", "not_in_model": "No page."}))
        out = call(features.main, ["kind", "--issue-dir", self.p.issue, "--manifest", self.p.run.manifest_file])[1]
        self.assertEqual((out["next"], out["kind"]), ("stop", "bug"))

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



class OneCapabilityAtATime(FromCodeRun):
    """The map, its page, one pass for each capability."""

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
        self.assertIn("- **R1**: a shopper can ask for a refund within 14 days. Found only in a document", page["show"])  # S25
        self.p.show(page["page"])
        done = self.answer("yes, all of it")
        self.assertEqual((done["next"], done["page"].split("/")[-2]), ("ask", "features-C1-1"))  # S32: then its features, by name
        self.assertIn("- Q1", read(PRODUCT + "/QUESTIONS.md").split("## Settled")[1])
        self.assertIn("- R1", read(PRODUCT + "/RECOMMENDATIONS.md").split("## Approved")[0])  # a plain yes decides no recommendation
        self.assertTrue(os.path.isfile(os.path.join(self.p.work, "cap-C1", "answer.json")))
        self.p.show(done["page"])
        done = self.answer("yes")
        self.assertEqual(done["next"], "go-on")  # C2 was left out

    def test_defect_code_in_what_the_person_said_of_the_map_is_no_link_on_its_page(self):
        from test_manifest_support import as_written
        self.map_it()
        said = "one\n\nhandlers[name](request) is wrong"
        out = self.answer("The page is wrong: " + said, "--say", said)
        self.assertEqual((out["next"], out["agent"]), ("start", "product-manager"), out)
        call_ = self.p.ask("product-manager", work="put the map of the shop right")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is drawn again.", "product": "the shop",
                                                                          "approve": "The map of what the shop does today."})
        self.assertEqual(went["next"], "go-on", went)
        page = self.next()
        why = re.search(r"could not be shown: `([^`]+)`", self.brief_of(page)) if page["next"] == "start" else None
        refused = read(why[1]) if why else page
        self.assertEqual(page["next"], "ask", "the page was not shown: %s" % refused)
        as_written(self, page["show"], 'You said: "%s"' % said)

    def test_S5_S7_a_question_from_a_correction_round_is_shown_in_full_and_settled_by_the_yes(self):
        """#1160: a correction round wrote Q6 below '## Settled'; the page shows it in full, and the yes settles it."""
        self.map_it()
        self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
        write(PRODUCT + "/QUESTIONS.md", "# Questions\n\n## Settled\n- Q1 \u2014 the most items in an order: 20. Decided 2026-12-16\n"
              "## Q6 \u2014 the most items in a nightly settlement\n- Question: How many orders does one nightly settlement hold?\n"
              "- Proposed answer: as many as the day had, as the code does today\n- Rests on: code: shop:orders/app.py:7-15\n"
              "- Why it matters: a settlement that stops early leaves orders unpaid\n"
              "- Example: a shop settles nightly; a pharmacy weekly; a ticket office after each show\n- Blocking: no\n")
        page = self.next()
        self.assertEqual(page["page"].split("/")[-2], "cap-C1")
        self.assertIn("### Q6: How many orders does one nightly settlement hold?", page["show"])
        self.assertIn("- Answer (proposed): as many as the day had, as the code does today", page["show"])
        self.assertNotIn("Also open", page["show"])
        self.p.show(page["page"])
        out = self.answer("yes")
        self.assertEqual(out["settled"], ["Q6"])
        questions = read(PRODUCT + "/QUESTIONS.md")
        self.assertNotIn("## Q6", questions)
        self.assertTrue(questions.split("## Settled\n")[1].startswith("- Q6 \u2014 the most items in a nightly settlement: as many as"))

    def to_capability_page(self):
        self.map_it()
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.write_capability(out)
        page = self.next()
        self.p.show(page["page"])
        return page, out

    def test_S30_a_capabilitys_page_says_first_what_it_does_today_and_never_leads_with_a_count(self):
        page, _ = self.to_capability_page()
        approve = page["show"].split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        first = approve.splitlines()[0]
        self.assertTrue(first.startswith("Ordering, for a shopper: For shoppers to place orders."), first)  # its page's name
        self.assertIn("Reached by: the checkout sends the basket", first)
        self.assertIsNone(re.search(r"(?<![A-Z])\d", first), first)  # no count up front, nor a file: only ids such as D1
        self.assertNotRegex(approve, r"capability pages?|\d+ features?|cited lines?")
        self.assertTrue(approve.splitlines()[-1].startswith("Note: 3 of the 4"))  # a count stays lower down, as a note

    def test_S30_the_page_the_person_approves_names_no_business_intent(self):
        for serves in ("Serves bi-1.", "Serves: bi-4, bi-5.", "**Serves:** Shoppers order what is in their basket."):
            with self.subTest(serves=serves):
                self.setUp()
                self.map_it()
                out = self.answer("yes, leave out C2", "--leave", "C2")
                self.write_capability(out)
                self.change_capability("Serves bi-1.", serves)
                page = self.next()
                self.assertNotIn("Serves", page["show"])
                self.assertNotRegex(page["show"], r"\bbi-\d|Shoppers order what is in their basket")
                self.assertIn("bi-1", read(PRODUCT + "/_index.yaml"))  # the intents stay in the model

    def test_S23_a_capability_renamed_on_its_page_is_shown_by_its_new_name_and_by_the_maps_only_without_a_page(self):
        self.map_it()
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.write_capability(out)
        self.change_capability("# Capability: Ordering", "# Capability: Take a shopper's order")
        page = self.next()
        self.assertTrue(page["show"].startswith("# Approve: C1 Take a shopper's order, as the product does it today"), page["show"][:80])
        approve = page["show"].split("## What you approve\n", 1)[1]
        self.assertTrue(approve.startswith("Take a shopper's order, for a shopper: For shoppers to place orders."), approve[:80])
        self.assertNotIn("Place an order, for a shopper", page["show"])
        self.p.show(page["page"])
        out = self.answer("yes, all of it")
        self.assertTrue(out["show"].startswith("# Approve: the features of C1 Take a shopper's order, each by name"), out["show"][:80])
        caps = [{"page": "selling/ordering/capability.md"}]
        self.assertEqual(from_code.name_of({}, caps, {"name": "Place an order"}), "Place an order")  # no page: the map's name

    def test_S23_S32_a_reply_that_says_the_page_is_wrong_settles_and_confirms_nothing_but_keeps_the_recommendation_it_named(self):
        self.to_capability_page()
        out = self.answer("R1: approve. The page is wrong: orders also come by phone", "--recommend", "R1=approve",
                          "--say", "orders also come by phone")
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))
        self.assertEqual(out["settled"], [])
        questions = read(PRODUCT + "/QUESTIONS.md")
        self.assertIn("## Q1", questions.split("## Settled")[0])  # Q1 was not answered: it stays open
        self.assertNotIn("- Q1", questions.split("## Settled")[1] if "## Settled" in questions else "")
        self.assertNotIn("confirmed", read(PRODUCT + "/_index.yaml"))
        self.assertRegex(read(PRODUCT + "/RECOMMENDATIONS.md").split("## Approved")[1].split("## Rejected")[0], r"- R1 \(C1\): .* Approved")
        self.assertIn("orders also come by phone", self.brief_of(out) + read(re.search(r"`([^`]*to-product-manager-\d+\.json)`", self.brief_of(out))[1]))

    def test_S23_a_reply_that_says_the_page_is_wrong_settles_only_the_question_it_answers(self):
        self.to_capability_page()
        out = self.answer("Q1: 50. The page is wrong: orders also come by phone", "--change", "Q1=50", "--say", "orders also come by phone")
        self.assertEqual(out["settled"], ["Q1"])
        self.assertIn("- Q1 \u2014 the most items in an order: 50.", read(PRODUCT + "/QUESTIONS.md"))
        self.assertNotIn("confirmed", read(PRODUCT + "/_index.yaml"))

    def test_S30_a_page_whose_name_and_summary_differ_shows_the_summary(self):
        self.map_it()
        self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
        self.change_capability("For shoppers to place orders. Serves bi-1.", "Serves: bi-1\n\nA shopper's basket becomes an order the shop then charges for.")
        page = self.next()
        first = page["show"].split("## What you approve\n", 1)[1].splitlines()[0]
        self.assertTrue(first.startswith("Ordering, for a shopper: A shopper's basket becomes an order the shop then charges for. Reached by:"), first)
        self.assertEqual(first.count("Ordering"), 1)  # the name once, never again as its summary
        self.assertNotIn("bi-1", first)

    def test_S30_the_summary_skips_serves_for_out_and_never_and_falls_back_to_does_never_the_name(self):
        page = ("# Capability: Build the tasks\n\nServes: bi-8, bi-9\n\n**Stage:** proposed\n\nThe tasks become tested code one at a time [15] [16].\n\n"
                "**For:** a developer [2].\n**Out:** planning [2].\n**Never:** opens the hidden eval [3].\n\n## Rules\n")
        self.assertEqual(from_code.summary_of(page), "The tasks become tested code one at a time.")
        self.assertEqual(from_code.summary_of("# Capability: Build the tasks\n\nServes: bi-8\n**For:** a developer.\nRecommended: R1, from a document\n\n## Rules\n"), "")
        for does, says in (("Turns a basket into an order.", "Ordering, for a shopper: Turns a basket into an order. Reached by:"),
                           (None, "Ordering, for a shopper: its page does not say yet what it does. Reached by:")):
            with self.subTest(does=does):
                self.setUp()
                self.map_it()
                self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
                self.change_capability("For shoppers to place orders. Serves bi-1.", "Serves: bi-1\n\n**For:** shoppers.")
                if does:
                    path = from_code.map_file(self.p.issue)
                    data = json.loads(read(path))
                    data["capabilities"][0]["does"] = does
                    write(path, json.dumps(data))
                first = self.next()["show"].split("## What you approve\n", 1)[1].splitlines()[0]
                self.assertTrue(first.startswith(says), first)

    def test_S18_a_page_shown_again_after_say_lists_only_its_own_corrections(self):
        import handoff
        self.to_capability_page()
        handoff.note_correction(self.p.run, "said on the last page, not on this one")
        handoff.note_correction(self.p.run, "said on the page of another capability", on="C2")
        out = self.answer("The page is wrong: orders also come by phone", "--say", "orders also come by phone")
        self.assertEqual((out["next"], out["agent"]), ("start", "product-manager"))
        call_ = self.p.ask("product-manager", work="put the ordering of the shop right")
        self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "Phone orders added.", "product": "the shop's ordering",
                                                                   "approve": "What the shop does today when a shopper places an order."})
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "cap-C1"))
        changed = page["show"].split("## What changed since last time\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("The map was approved.", changed)
        self.assertIn('You corrected this page, in your words:\n- "orders also come by phone"', changed)
        self.assertNotIn("last page", changed)
        self.assertNotIn("another capability", changed)
        self.assertIn('on the page of C1: "orders also come by phone"', read(handoff.corrections_file(self.p.run)))

    def change_capability(self, old, new):
        path = PRODUCT + "/selling/ordering/capability.md"
        write(path, read(path).replace(old, new))

    def c2_written(self, rests_on):
        """C1 answered on its page, then C2's pass, whose new question Q2 rests on `rests_on`. Returns C2's start and what came next."""
        self.map_it()
        out = self.answer("yes, all of it")
        self.assertIn("never ask a question that an earlier answer settles", self.brief_of(out))  # the map's answer is one already
        self.write_capability(out)
        self.p.show(self.next()["page"])
        out = self.answer("yes, all of it")  # C1's page; its features wait until every capability's page is answered (S32)
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))
        brief = self.brief_of(out)
        self.assertIn("Settle the day's payments", brief)
        self.assertIn("never ask a question that an earlier answer settles", brief)
        earlier = re.search(r"`([^`]*to-product-manager-\d+\.json)`", brief.split("what the person answered on earlier pages", 1)[1])
        said = json.loads(read(earlier[1]))
        self.assertIn("Q1, on the page of C1: the most items in an order: 20, as the product does today", " ".join(said["earlier answers"]))
        text = read(PRODUCT + "/QUESTIONS.md")
        write(PRODUCT + "/QUESTIONS.md", text.replace("\n## Settled", "\n## Q2 — the most items in a nightly settlement\n- Question: How many "
              "items may one settled order hold?\n- Proposed answer: 20\n- Rests on: %s\n- Why it matters: settlements may be cut short\n"
              "- Example: a shop; a pharmacy; a ticket office\n- Blocking: no\n\n## Settled" % rests_on, 1))
        call_ = self.p.ask("product-manager", "How is a feature page written?", work="write the nightly settlement of the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {
            "status": "done", "says": "From code: C2 is written.", "product": "the shop's payments", "approve": "What the shop does each night."})
        self.assertEqual(went["next"], "go-on", went)
        return self.next()

    def test_S23_an_earlier_answer_reaches_every_later_brief_and_a_question_it_settles_goes_back_once(self):
        again = self.c2_written("person: Q1, the answer on the page of C1")
        self.assertEqual((again["next"], again["agent"], again["wake"]), ("start", "product-manager", False))
        brief = self.brief_of(again)
        self.assertIn("could not be shown to the person", brief)
        why = json.loads(read(re.search(r"`([^`]*to-product-manager-\d+\.json)`", brief)[1]))
        self.assertIn("Q2 rests only on the person's earlier answer to Q1", why["page_check"][0])
        self.assertIn("the most items in an order", why["page_check"][0])  # names the earlier question
        text = read(PRODUCT + "/QUESTIONS.md")
        write(PRODUCT + "/QUESTIONS.md", re.sub(r"## Q2 .*?\n\n(?=## Settled)", "", text, flags=re.S))
        self.assertIn("**This is a job from code, and this brief says all of it.**", self.brief_of(again))  # a fix is told the rules from code too
        self.p.work_of(again["prompt"], "product-manager", [self.p.ask("product-manager", work="apply Q1 to C2")],
                       {"status": "done", "says": "Q1 applied to C2.", "product": "the shop's payments", "approve": "What the shop does each night."})
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "cap-C2"))
        self.assertNotIn("Q2", page["show"])

    def test_S23_a_page_that_still_asks_what_was_answered_after_its_one_round_stops(self):
        again = self.c2_written("person: Q1")
        self.p.work_of(again["prompt"], "product-manager", [self.p.ask("product-manager", work="apply Q1 to C2")],
                       {"status": "done", "says": "Nothing to change.", "product": "the shop's payments", "approve": "What the shop does each night."})
        out = self.next()
        self.assertFalse(out["ok"])
        self.assertIn("still asks what the person already answered: Q2 rests only on Q1", out["plain"])

    def test_S30_the_maps_page_leads_with_what_can_be_reached_not_a_count(self):
        page = self.map_it()
        approve = page["show"].split("## What you approve\n", 1)[1].split("\n", 1)[0]
        self.assertTrue(approve.startswith("What a user or another system can reach in shop today"), approve)
        self.assertIsNone(re.search(r"(?<![A-Z])\d", approve.split(". ")[0]), approve)
        self.assertIn("C1 Place an order**, for a shopper: the checkout sends the basket.", page["show"])

    def test_S25_the_person_approves_a_recommendation_and_a_new_product_manager_writes_it_as_proposed(self):
        self.to_capability_page()
        out = self.answer("R1: approve, the rest yes", "--recommend", "R1=approve")
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))
        self.assertIn("R1", self.brief_of(out))
        self.assertIn("stage proposed", self.brief_of(out))
        recs = read(PRODUCT + "/RECOMMENDATIONS.md")
        self.assertRegex(recs.split("## Approved")[1].split("## Rejected")[0], r"- R1 \(C1\): .* Approved \d{4}-\d{2}-\d{2}\.")
        self.assertNotIn("- R1", recs.split("## Approved")[0])

    def test_S25_a_rejected_recommendation_is_kept_with_why_and_gets_no_page(self):
        self.to_capability_page()
        out = self.answer("R1: reject", "--recommend", "R1=reject")
        self.assertFalse(out["ok"])
        self.assertIn("say why", out["plain"])
        out = self.answer("R1: reject, refunds go through the till", "--recommend", "R1=reject, refunds go through the till")
        self.assertEqual((out["next"], out["page"].split("/")[-2]), ("ask", "features-C1-1"))  # nothing to write: no product manager starts
        rejected = read(PRODUCT + "/RECOMMENDATIONS.md").split("## Rejected")[1]
        self.assertRegex(rejected, r"- R1 \(C1\): .* Rejected \d{4}-\d{2}-\d{2}: refunds go through the till\.")
        self.assertTrue(cpm.check(PRODUCT)["ok"], cpm.check(PRODUCT)["errors"])
        self.assertNotIn("refund.md", read(PRODUCT + "/_index.yaml"))
        out = self.answer("R9: approve", "--recommend", "R9=approve")
        self.assertFalse(out["ok"])  # a page of features waits now: a recommendation is no answer to it

    def test_S31_at_standard_the_brief_reads_the_code_as_it_is_and_never_the_history(self):
        self.map_it()
        brief = self.brief_of(self.answer("yes, leave out C2", "--leave", "C2"))
        self.assertIn("do not search the commit history", brief)
        self.assertNotIn("whole commit history", brief)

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

    def refused_capability_page(self):
        """C1's pages written with a file name in its title, so the page check refuses its page. Returns what came next."""
        self.map_it()
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.write_capability(out)
        self.change_capability("# Capability: Ordering", "# Capability: Ordering in orders.py")
        return self.next()

    def test_S23_a_capability_page_the_check_refuses_goes_back_once_with_the_checks_reason_and_is_shown_after(self):
        again = self.refused_capability_page()
        self.assertEqual((again["next"], again["agent"], again["wake"]), ("start", "product-manager", False))
        brief = self.brief_of(again)
        self.assertIn("could not be shown to the person", brief)
        self.assertNotIn("The person answered", brief)  # the check speaks, never in the person's name
        why = json.loads(read(re.search(r"`([^`]*to-product-manager-\d+\.json)`", brief)[1]))
        self.assertIn("names the file orders.py", why["page_check"])
        state = json.loads(read(os.path.join(self.p.work, "map", "state.json")))
        self.assertEqual(state["caps"]["C1"]["state"], "writing")  # never 'asking' while no page is kept
        self.change_capability("# Capability: Ordering in orders.py", "# Capability: Ordering")
        self.p.work_of(again["prompt"], "product-manager", [self.p.ask("product-manager", work="correct the page of C1")],
                       {"status": "done", "says": "The title names no file.", "product": "the shop's ordering", "approve": "What the shop does today."})
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "cap-C1"))
        self.assertNotIn("orders.py", page["show"].split("## Full files")[0])

    def test_S23_a_capability_page_refused_after_its_one_round_stops(self):
        again = self.refused_capability_page()
        self.p.work_of(again["prompt"], "product-manager", [self.p.ask("product-manager", work="correct the page of C1")],
                       {"status": "done", "says": "Nothing to change.", "product": "the shop's ordering", "approve": "What the shop does today."})
        out = self.next()
        self.assertFalse(out["ok"])
        self.assertIn("still cannot be shown", out["plain"])
        self.assertIn("names the file orders.py", out["plain"])

    def test_S23_a_run_left_asking_with_no_page_kept_draws_the_page_again(self):
        page, _ = self.to_capability_page()
        os.remove(page["page"])  # as a run stuck before #1170 left it: 'asking', and no page kept
        state = json.loads(read(os.path.join(self.p.work, "map", "state.json")))
        self.assertEqual(state["caps"]["C1"]["state"], "asking")
        again = self.next()
        self.assertEqual((again["next"], again["page"].split("/")[-2]), ("ask", "cap-C1"))
        self.assertTrue(os.path.isfile(again["page"]))
        self.p.show(again["page"])
        self.assertTrue(self.answer("yes, all of it")["show"].startswith("# Approve: the features of C1"))

    def test_S30_a_sentence_of_the_capabilitys_summary_that_names_a_file_is_left_off_the_page(self):
        self.map_it()
        self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
        self.change_capability("For shoppers to place orders.", "For shoppers to place orders. Its rules are in orders.py.")
        page = self.next()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "cap-C1"))
        self.assertIn("For shoppers to place orders.", page["show"])
        self.assertNotIn("orders.py", page["show"].split("## Full files")[0])

    def test_S14_a_whole_run_from_code_closes_as_done_and_one_that_skipped_the_map_stop_does_not(self):
        for leave_out in (None, "map-stop"):
            with self.subTest(leave_out=leave_out):
                if leave_out:
                    self.setUp()
                self.map_it()
                out = self.answer("yes, leave out C2", "--leave", "C2")
                self.write_capability(out)
                self.p.show(self.next()["page"])
                self.p.show(self.answer("yes, all of it")["page"])
                self.assertEqual(self.answer("yes")["next"], "go-on")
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


class FeaturesByName(FromCodeRun):
    """S32: the yes on a capability's page confirms that capability's page only; then its features are put to the person one line
    each, F1, F2 ..., each question about a feature under its label, and only what they named with a yes is confirmed."""

    Q2 = ("## Q2 — how long a shopper sees an order\n- Question: How long can a shopper see an order they placed?\n- Feature: fn-track-order\n"
          "- Proposed answer: as long as the shop keeps it, as the code does today\n- Rests on: code: shop:orders/app.py:7-15\n"
          "- Why it matters: shoppers look for old orders\n- Example: a shop keeps orders a year; a pharmacy ten; a ticket office until the show\n"
          "- Blocking: no\n\n")

    def write_two_features(self, out):
        """C1 with two features, Place an order (F1) and Track an order (F2), and a question about the second one."""
        lay_model(self.sha)
        track = (FEATURE % {"sha": self.sha}).replace("# Feature: Place an order", "# Feature: Track an order").replace(
            "A shopper places an order for what is in their basket [1].", "A shopper sees where the order they placed is [1].")
        write(PRODUCT + "/selling/ordering/track-order.md", track)
        index = json.loads(json.dumps(INDEX))
        index["features"].append({"id": "fn-track-order", "capability": "cap-ordering", "intents": ["bi-1"], "stage": "proposed",
                                  "page": "selling/ordering/track-order.md"})
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        write(PRODUCT + "/QUESTIONS.md", QUESTIONS + "\n" + self.Q2)
        call_ = self.p.ask("product-manager", "How is a feature page written?", work="write the ordering of the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {
            "status": "done", "says": "From code: C1 is written.", "product": "the shop's ordering",
            "approve": "What the shop does today when a shopper places an order."})
        self.assertEqual(went["next"], "go-on", went)

    def to_features(self):
        self.map_it()
        self.write_two_features(self.answer("yes, leave out C2", "--leave", "C2"))
        page = self.next()
        self.p.show(page["page"])
        self.assertIn("### Q1:", page["show"])
        self.assertNotIn("Q2", page["show"])  # a feature's question is asked beside the feature, not on the capability's page
        self.assertIn("It confirms none of its features", page["show"])
        out = self.answer("yes, all of it")
        self.assertEqual((out["next"], out["page"].split("/")[-2]), ("ask", "features-C1-1"))
        self.p.show(out["page"])
        return out

    def stages(self):
        idx = from_code.index_of(PRODUCT)
        return {e["id"]: str(e.get("stage") or "").split()[0] if e.get("stage") else None for k in ("intents", "capabilities", "features") for e in idx[k]}

    def test_S32_the_yes_on_a_capabilitys_page_confirms_its_page_only_and_its_features_come_one_line_each(self):
        page = self.to_features()  # bi-1 is served by cap-ordering alone, so it is confirmed with it (S5)
        self.assertEqual(self.stages(), {"bi-1": "confirmed", "cap-ordering": "confirmed", "fn-place-order": "proposed", "fn-track-order": "proposed"})
        show = page["show"]
        self.assertTrue(show.startswith("# Approve: the features of C1 Ordering, each by name"), show[:80])
        self.assertIn("- **F1 Place an order**: A shopper places an order for what is in their basket. Tests prove 3 of its 4 acceptance criteria.", show)
        self.assertIn("- **F2 Track an order**: A shopper sees where the order they placed is. Tests prove 3 of its 4 acceptance criteria. Asked about it: Q2.", show)
        self.assertIn("### Q2: about F2 Track an order: How long can a shopper see an order they placed?", show)
        self.assertIn("\"F1: no, <why>\" drops it", show)
        self.assertLessEqual(len(stop_page.LINK.sub(r"\1", show).split()), 600)
        kept = json.loads(read(os.path.join(self.p.work, "features-C1-1", "features.json")))
        self.assertEqual(kept["labels"], {"F1": "fn-place-order", "F2": "fn-track-order"})

    def test_S32_a_feature_question_below_settled_is_asked_beside_its_feature(self):
        """#1160: Q2 stands below '## Settled'; it is still asked on the features page, beside F2, never on the capability's."""
        self.Q2 = "## Settled\n- Q5 \u2014 the shop's name: not shown. Decided 2026-12-16\n" + FeaturesByName.Q2
        page = self.to_features()  # it also holds that Q2 is not on the capability's page
        self.assertIn("### Q2: about F2 Track an order: How long can a shopper see an order they placed?", page["show"])
        self.assertIn("Asked about it: Q2.", page["show"])

    def test_S32_a_no_without_its_reason_is_refused_and_nothing_is_recorded(self):
        self.to_features()
        out = self.answer("F1: no", "--feature", "F1=no")
        self.assertFalse(out["ok"])
        self.assertIn("F1 is dropped only with a reason", out["plain"])
        self.assertFalse(os.path.exists(os.path.join(self.p.work, "features-C1-1", "answer.json")))
        self.assertEqual(self.stages()["fn-place-order"], "proposed")
        out = self.answer("F1: later", "--feature", "F1=later")  # F1 has no question: yes, or no and why
        self.assertFalse(out["ok"])
        self.assertIn("F1 has no question to answer", out["plain"])
        out = self.answer("F7: yes", "--feature", "F7=yes")
        self.assertFalse(out["ok"])
        self.assertIn("the page has no F7", out["plain"])

    def test_S32_a_whole_run_a_no_with_its_reason_drops_a_yes_confirms_the_rest_and_the_last_page_confirms_nothing_new(self):
        self.to_features()
        words = "F1: no, the till takes orders now; yes to the rest"
        out = self.answer(words, "--feature", "F1=no, the till takes orders now", "--rest", "yes")
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))  # a drop changes the model
        self.assertEqual(self.stages(), {"bi-1": "confirmed", "cap-ordering": "confirmed", "fn-place-order": "dropped", "fn-track-order": "confirmed"})
        self.assertIn("> Dropped on ", read(PRODUCT + "/selling/ordering/place-order.md"))
        self.assertIn(": the till takes orders now", read(PRODUCT + "/selling/ordering/place-order.md"))
        self.assertIn("- Q2 — how long a shopper sees an order: as long as the shop keeps it", read(PRODUCT + "/QUESTIONS.md").split("## Settled")[1])
        said = json.loads(read(os.path.join(self.p.work, "features-C1-1", "answer.json")))
        self.assertEqual((said["words"], said["decided"]["F1"]["said"], said["decided"]["F2"]["said"]), (words, "no, the till takes orders now", "yes"))
        self.assertIn("the till takes orders now", self.brief_of(out) + read(re.search(r"`([^`]*to-product-manager-\d+\.json)`", self.brief_of(out))[1]))
        self.p.work_of(out["prompt"], "product-manager", [], {"status": "done", "says": "F1 is taken out of the other pages."})
        self.assertEqual(self.next()["next"], "go-on")  # C2 was left out
        write(self.p.work + "/check.json", json.dumps(cpm.check(PRODUCT)))
        self.p.review()
        page = self.p.cli("page")[1]
        approve = page["show"].split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("This yes confirms nothing new", approve)
        self.assertNotIn("Still not confirmed", approve)  # bi-1 was confirmed with its capability: nothing truly waits (S5)
        self.assertNotRegex(approve, r"\((bi-1|cap-ordering|fn-track-order|fn-place-order)\)")
        self.p.show(page["page"])
        self.p.say("yes, approved")
        self.assertTrue(from_code.run_check.record_stop(self.p.run, "yes, approved", projects=self.p.projects)["ok"])
        self.assertEqual(self.stages()["bi-1"], "confirmed")  # by its capability's yes, never by the last page
        write(self.p.issue + "/evidence/specify-product-20261216-1200.md", "# The run\n")
        code, said = self.p.check()
        self.assertTrue(said["ok"], said["plain"])

    def test_S32_an_answer_to_a_features_question_is_settled_applied_and_the_feature_put_again(self):
        self.to_features()
        out = self.answer("F2: a year, then it is archived", "--feature", "F2=a year, then it is archived")
        self.assertEqual((out["next"], out["agent"]), ("start", "product-manager"))
        self.assertIn("- Q2 — how long a shopper sees an order: a year, then it is archived", read(PRODUCT + "/QUESTIONS.md"))
        self.assertEqual((self.stages()["fn-place-order"], self.stages()["fn-track-order"]), ("proposed", "proposed"))  # named by no yes
        self.p.work_of(out["prompt"], "product-manager", [], {"status": "done", "says": "Q2's answer is applied to F2."})
        again = self.next()
        self.assertEqual(again["page"].split("/")[-2], "features-C1-2")
        self.assertIn("**F2 Track an order**", again["show"])
        self.assertNotIn("**F1 ", again["show"])  # F1 was not named: it is not asked again, and it stays proposed
        self.assertIn("answered the question of F2", again["show"])
        self.p.show(again["page"])
        self.assertEqual(self.answer("yes")["next"], "go-on")
        self.assertEqual((self.stages()["fn-place-order"], self.stages()["fn-track-order"]), ("proposed", "confirmed"))
        named = features.named(self.p.issue)
        self.assertIn("- the feature Place an order (fn-place-order)", named["approve"])

    def test_defect_every_feature_of_a_capability_stands_on_one_page_with_its_long_question(self):
        self.map_it()
        self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
        index = json.loads(json.dumps(INDEX))
        index["features"] += [{"id": "fn-more-%d" % n, "title": "Look at order %d" % n, "capability": "cap-ordering", "intents": ["bi-1"],
                               "stage": "proposed", "page": "selling/ordering/place-order.md"} for n in range(2, 31)]
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        asked = ["How long can a shopper see order %d, %sin the shop?" % (n, "counting from the day it was placed " * 4) for n in range(2, 31)]
        write(PRODUCT + "/QUESTIONS.md", QUESTIONS + "".join(
            "\n## Q%d — order %d\n- Question: %s\n- Feature: fn-more-%d\n- Proposed answer: as long as the shop keeps it\n"
            "- Rests on: code: shop:orders/app.py:7-15\n- Why it matters: shoppers look for old orders\n- Example: a shop; a pharmacy; a ticket office\n"
            "- Blocking: no\n" % (100 + n, n, q, n) for n, q in zip(range(2, 31), asked)))
        self.p.show(self.next()["page"])
        page = self.answer("yes, all of it")
        self.assertEqual(len(re.findall(r"(?m)^- \*\*F\d+ ", page["show"])), 30, page["show"])
        for q in asked:
            self.assertIn(q, page["show"])
        self.assertNotIn("follow on the next page", page["show"])
        self.assertNotIn("Also open", page["show"])

    def test_defect_the_last_page_of_a_product_from_code_names_every_part_it_leaves_proposed(self):
        self.map_it()
        self.write_capability(self.answer("yes, leave out C2", "--leave", "C2"))
        index = json.loads(json.dumps(INDEX))
        index["features"] += [{"id": "fn-more-%d" % n, "title": "Look at order %d" % n, "capability": "cap-ordering", "intents": ["bi-1"],
                               "stage": "proposed", "page": "selling/ordering/place-order.md"} for n in range(2, 41)]
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        said = "\n".join(features.named(self.p.issue)["approve"])
        for n in range(2, 41):
            self.assertIn("(fn-more-%d)" % n, said)
        self.assertNotRegex(said, r"And \d+ more")

    def test_defect_the_page_of_the_map_holds_all_60_capabilities(self):
        data = the_map(self.sha)
        first = data["capabilities"][0]
        data["capabilities"] = [dict(first, id="C%d" % n, name="Handle order kind %d" % n) for n in range(1, 61)]
        out = self.next()
        write(from_code.map_file(self.p.issue), json.dumps(data))
        call_ = self.p.ask("product-manager", "How do I find the entry points of a service?", work="map the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {"status": "done", "says": "The map is written.", "product": "the shop", "approve": "The map."})
        self.assertEqual(went["next"], "go-on", went)
        page = self.next()
        self.assertEqual(page["next"], "ask", page)
        for n in range(1, 61):
            self.assertIn("**C%d Handle order kind %d**" % (n, n), page["show"])
        self.assertNotIn("more, in the whole map", page["show"])


class CapabilitiesFirst(FeaturesByName):
    """S23, S32: the page of every capability comes first, in the map's order; only then the features, capability by capability."""

    def test_S23_S32_every_capabilitys_page_is_answered_before_any_features_page(self):
        self.map_it()
        self.write_two_features(self.answer("yes, all of it"))
        self.p.show(self.next()["page"])
        out = self.answer("yes, all of it")
        self.assertEqual((out["next"], out["agent"]), ("start", "product-manager"))  # C2's pass, not C1's features
        self.assertIn("Settle the day's payments", self.brief_of(out))
        self.assertFalse(any(d.startswith("features-") for d in os.listdir(self.p.work)))
        self.p.work_of(out["prompt"], "product-manager", [self.p.ask("product-manager", work="write the nightly settlement")],
                       {"status": "done", "says": "From code: C2 is written.", "product": "the shop's payments", "approve": "What the shop does each night."})
        page = self.next()
        self.assertEqual(page["page"].split("/")[-2], "cap-C2")
        self.p.show(page["page"])
        out = self.answer("yes")
        self.assertEqual((out["next"], out["page"].split("/")[-2]), ("ask", "features-C1-1"))  # now the features, in the map's order
        self.assertIn("You answered the page of every capability", out["show"])
        self.p.show(out["page"])
        self.assertEqual(self.answer("yes")["next"], "go-on")  # C2 has no feature of its own
        self.assertEqual(self.stages()["fn-track-order"], "confirmed")

    def test_S32_a_run_that_showed_a_features_page_between_capabilities_goes_on_to_the_next_capability(self):
        """A run begun before this order: C1 to C3 answered, and the features page of C3 shown but not answered."""
        self.map_it()
        self.write_two_features(self.answer("yes, all of it"))
        data = json.loads(read(from_code.map_file(self.p.issue)))
        data["capabilities"] += [dict(data["capabilities"][1], id="C3", name="Refund an order"),
                                 dict(data["capabilities"][1], id="C4", name="Close the till")]
        write(from_code.map_file(self.p.issue), json.dumps(data))
        path = os.path.join(self.p.work, "map", "state.json")
        state = json.loads(read(path))
        state.update(order=["C1", "C2", "C3", "C4"], done=["C1", "C2"], current="C3")
        state["caps"] = {c: {"state": "done", "forms": 0, "before": [], "asked": [], "recommended": []} for c in ("C1", "C2")}
        state["caps"]["C3"] = {"state": "features", "forms": 0, "before": [], "asked": [], "recommended": []}
        write(path, json.dumps(state))
        write(os.path.join(self.p.work, "features-C3-1", "stop.md"), "# Approve: the features of C3 Refund an order, each by name\n")
        write(os.path.join(self.p.work, "features", "state.json"), json.dumps({"started": state["started"], "order": ["C3"], "groups": {"C3": {
            "name": "C3 Refund an order", "caps": ["cap-ordering"], "labels": {"F1": "fn-place-order", "F2": "fn-track-order"}, "todo": [],
            "again": [], "state": "asking", "note": None, "forms": None, "pages": [{"folder": "features-C3-1", "labels": ["F1", "F2"], "asked": []}],
            "coded": True}}}))
        out = self.next()
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))  # C4's pass, not C3's features
        self.assertIn("C4 Close the till", self.brief_of(out))
        kept = json.loads(read(path))
        self.assertEqual((kept["done"], kept["current"]), (["C1", "C2", "C3"], "C4"))
        self.assertEqual(json.loads(read(os.path.join(self.p.work, "features", "state.json")))["groups"]["C3"]["state"], "parked")
        self.assertFalse(os.path.exists(os.path.join(self.p.work, "features-C3-1", "answer.json")))  # nothing was confirmed


class IntentsWithTheirCapabilities(FeaturesByName):
    """S5: from code, a business intent is confirmed once every live capability that serves it is confirmed on its own page, and
    recorded with those approvals; a run already at its last page gets it when the page is drawn again."""

    def stage_of(self, i):
        return self.stages()[i]

    def test_S5_two_capabilities_serve_bi_1_one_yes_leaves_it_proposed_and_the_second_confirms_it(self):
        self.map_it()
        self.write_two_features(self.answer("yes, all of it"))
        index = from_code.index_of(PRODUCT)
        index["capabilities"].append({"id": "cap-settling", "domain": "dom-selling", "intents": ["bi-1"],
                                      "page": "selling/ordering/capability.md", "map": "C2"})
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        self.p.show(self.next()["page"])
        out = self.answer("yes, all of it")
        self.assertEqual((self.stage_of("cap-ordering"), self.stage_of("cap-settling"), self.stage_of("bi-1")), ("confirmed", None, "proposed"))
        self.assertEqual(out["confirmed"], ["cap-ordering"])
        self.p.work_of(out["prompt"], "product-manager", [self.p.ask("product-manager", work="write the nightly settlement")],
                       {"status": "done", "says": "From code: C2 is written.", "product": "the shop's payments", "approve": "What the shop does each night."})
        page = self.next()
        self.assertEqual(page["page"].split("/")[-2], "cap-C2")
        self.p.show(page["page"])
        out = self.answer("yes, settling is right")
        self.assertEqual(out["confirmed"], ["cap-settling", "bi-1"])
        self.assertEqual(self.stage_of("bi-1"), "confirmed")
        said = [e for e in features.set_stage.approvals.read(self.p.issue) if "bi-1" in e["by"]]
        self.assertEqual(len(said), 1, said)
        self.assertIn("confirmed with its capabilities cap-ordering, cap-settling", said[0]["by"])
        self.assertEqual(said[0]["words"], "cap-ordering: yes, all of it; cap-settling: yes, settling is right")

    def at_the_last_page_of_an_earlier_run(self):
        """Every capability and feature answered, and bi-1 still proposed, as a run left it before this rule."""
        self.to_features()
        self.assertEqual(self.answer("yes")["next"], "go-on")
        index = from_code.index_of(PRODUCT)
        index["intents"][0]["stage"] = "proposed"
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        write(PRODUCT + "/intents/bi-1.md", re.sub(r"\*\*Stage:\*\* confirmed - \S+", "**Stage:** proposed", read(PRODUCT + "/intents/bi-1.md")))
        self.assertEqual(self.stage_of("bi-1"), "proposed")
        return index

    def test_S5_a_run_at_its_last_page_gets_its_intents_confirmed_when_the_page_is_drawn_again(self):
        self.at_the_last_page_of_an_earlier_run()
        write(self.p.work + "/check.json", json.dumps(cpm.check(PRODUCT)))
        self.p.review()
        page = self.p.cli("page")[1]
        approve = page["show"].split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        self.assertNotIn("(bi-1)", approve)  # only what truly waits is listed
        self.assertEqual(self.stage_of("bi-1"), "confirmed")
        said = [e for e in features.set_stage.approvals.read(self.p.issue) if "bi-1" in e["by"]]
        self.assertEqual([e["words"] for e in said], ["cap-ordering: yes, all of it"])  # its capability's yes is the record

    def test_S5_an_intent_whose_only_capability_was_dropped_stays_proposed(self):
        index = self.at_the_last_page_of_an_earlier_run()
        index["capabilities"][0]["stage"] = "dropped"
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        named = features.named(self.p.issue)
        self.assertIn("- the business intent Shoppers order (bi-1)", named["approve"])
        self.assertEqual(self.stage_of("bi-1"), "proposed")


    def test_S5_S18_the_last_page_names_the_capabilities_still_proposed_and_its_yes_confirms_them_and_their_intent(self):
        """A run begun before each capability had its page: two capabilities left proposed at the last page (#1175)."""
        index = self.at_the_last_page_of_an_earlier_run()
        index["capabilities"][0]["stage"] = "proposed"
        index["capabilities"].append({"id": "cap-settling", "title": "Settling", "domain": "dom-selling", "intents": ["bi-1"],
                                      "stage": "proposed", "page": "selling/ordering/capability.md", "map": "C2"})
        index["capabilities"].append({"id": "cap-gift-cards", "title": "Gift cards", "domain": "dom-selling", "intents": ["bi-1"],
                                      "stage": "dropped", "page": "selling/ordering/capability.md"})
        write(PRODUCT + "/_index.yaml", json.dumps(index))
        write(PRODUCT + "/ASSUMPTIONS.md", "# Assumptions\n\n- A1 — An order is kept as long as the shop keeps it. Basis: code: shop:orders/app.py:7-15\n"
                                           "- A2 — A gift card pays a whole order (cap-gift-cards). Basis: code: shop:orders/app.py:7-15\n")
        write(self.p.work + "/check.json", json.dumps(cpm.check(PRODUCT)))
        self.p.review()
        page = self.p.cli("page")[1]
        approve = page["show"].split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("This yes confirms the parts below, each by name, and nothing else", approve)
        for line in ("- the capability Ordering (cap-ordering)", "- the capability Settling (cap-settling)", "- the business intent Shoppers order (bi-1)"):
            self.assertIn(line, approve)
        self.assertNotIn("confirms nothing new", approve)
        self.assertEqual(json.loads(read(self.p.work + "/last-named.json"))["confirm"], ["cap-ordering", "cap-settling"])
        self.assertNotIn("## Assumptions", page["show"])  # each capability's own page showed what it leans on (#1262)
        self.assertNotIn("An order is kept as long as the shop keeps it", page["show"])
        self.assertEqual(self.stage_of("bi-1"), "proposed")
        self.p.show(page["page"])
        self.p.say("yes, approved")
        self.assertTrue(from_code.run_check.record_stop(self.p.run, "yes, approved", projects=self.p.projects)["ok"])
        self.assertEqual((self.stage_of("cap-ordering"), self.stage_of("cap-settling"), self.stage_of("bi-1")), ("confirmed",) * 3)
        said = [e for e in features.set_stage.approvals.read(self.p.issue) if "bi-1" in e["by"]]
        self.assertIn("confirmed with its capabilities cap-ordering, cap-settling", said[-1]["by"])

    def test_S12_from_code_nothing_new_is_assumed_either(self):
        self.at_the_last_page_of_an_earlier_run()
        self.assertNotIn("[assumption]", " ".join(cpm.with_analysis(cpm.check(PRODUCT), self.p.issue)["errors"]))
        write(PRODUCT + "/ASSUMPTIONS.md", "# Assumptions\n\n- A7 \u2014 An order is kept for a year. Basis: code: shop:orders/app.py:7-15\n")
        out = cpm.with_analysis(cpm.check(PRODUCT), self.p.issue)
        self.assertFalse(out["ok"])
        self.assertIn("[assumption] A7 is a new assumption", " ".join(out["errors"]))

    def test_S5_nothing_left_at_the_last_page_confirms_nothing_new(self):
        self.at_the_last_page_of_an_earlier_run()
        named = features.named(self.p.issue)
        self.assertEqual(named["approve"][0].split(":")[0], "This yes confirms nothing new")
        self.assertEqual(json.loads(read(self.p.work + "/last-named.json"))["confirm"], [])
        self.assertNotIn("assumptions", named)


class AtTheDeepDepth(FromCodeRun):
    """The same run at the deep depth: only here is the whole commit history searched for what was built and dropped (S31)."""
    level = "deep"

    def test_S31_the_brief_names_rev_parse_and_at_deep_only_log_format_and_show(self):
        """#1178: the brief names only the git commands the product manager's limits let through."""
        self.map_it()
        brief = self.brief_of(self.answer("yes, leave out C2", "--leave", "C2"))
        self.assertIn("`git rev-parse HEAD` in it", brief)
        self.assertIn("`git log --format=%H -S '<words>' -- <path>` and `git show <commit>:<path>`", brief)
        limits = agent_brief.Limits("product-manager", agent_brief.read_limits(), self.p.root)
        for command in ("git -C shop rev-parse HEAD", "git -C shop log --format=%H -S 'gift card' -- orders/gift_cards.py",
                        "git -C shop show abc123:orders/gift_cards.py"):
            self.assertIsNone(limits.why_command(command), command)
        self.assertIsNone(limits.why_command("git -C shop log -1"))  # it says where something came from (#1249)
        self.assertIn("pull or merge request", limits.why_command("gh pr view 5 --comments"))

    def test_S31_at_deep_the_brief_searches_the_whole_history_and_a_dropped_feature_cites_it(self):
        self.map_it()
        out = self.answer("yes, leave out C2", "--leave", "C2")
        self.assertIn("whole commit history", self.brief_of(out))
        self.assertIn("history: <repository>:<commit>:<path>:<line>", self.brief_of(out))
        lay_model(self.sha)
        text = read(PRODUCT + "/RECOMMENDATIONS.md").replace("docs/ordering.md:5\n", "docs/ordering.md:5\n- R2 (C1): an order can be paid with a "
                                                              "gift card. Built and dropped: document: shop:docs/ordering.md:6; history: "
                                                              "shop:%s:orders/gift_cards.py:4-5\n" % built_then())
        write(PRODUCT + "/RECOMMENDATIONS.md", text)
        call_ = self.p.ask("product-manager", "How is a feature page written?", work="write the ordering of the shop")
        went = self.p.work_of(out["prompt"], "product-manager", [call_], {
            "status": "done", "says": "From code: C1 is written.", "product": "the shop's ordering",
            "approve": "What the shop does today when a shopper places an order."})
        self.assertEqual(went["next"], "go-on", went)
        page = self.next()
        self.assertIn("- **R2**: an order can be paid with a gift card. Built and dropped", page["show"])
        self.assertIn("history: shop:%s:orders/gift_cards.py:4-5" % built_then(), page["show"])


if __name__ == "__main__":
    unittest.main()
