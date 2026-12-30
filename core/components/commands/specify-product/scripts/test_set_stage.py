#!/usr/bin/env python3
"""Tests for set_stage.py. Run: python3 test_set_stage.py"""
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_product_model as cpm  # noqa: E402
import set_stage  # noqa: E402
import yaml  # noqa: E402
from test_check_product_model import valid_model  # noqa: E402

SCRIPT = os.path.join(HERE, "set_stage.py")


def run(*args):
    proc = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


class SetStage(unittest.TestCase):
    def setUp(self):
        self.base = valid_model()

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def page(self, rel):
        with open(os.path.join(self.base, rel)) as fh:
            return fh.read()

    def test_S5_S32_there_is_no_way_to_confirm_every_proposed_part_at_once(self):
        """S5, S32: what the person did not name is never confirmed; the one yes that confirmed every proposed part is gone."""
        proc = subprocess.run([sys.executable, SCRIPT, self.base, "--stage", "confirmed", "--date", "2026-12-12", "--all-proposed"],
                              capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12")
        self.assertEqual(code, 1, out)
        self.assertIn("name each part", out["error"])
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

    def last_page_named(self, *ids):
        issue = tempfile.mkdtemp(prefix="issue-")
        self.addCleanup(shutil.rmtree, issue, True)
        os.makedirs(os.path.join(issue, "context", "specify-product"))
        with open(os.path.join(issue, "context", "specify-product", "last-named.json"), "w") as fh:
            json.dump({"confirm": list(ids)}, fh)
        return issue

    def test_S5_the_yes_to_the_last_page_confirms_only_what_it_named_settles_each_proposed_answer_and_runs_the_check_only(self):
        """S5: --approve, after the person's yes to the last page: only the parts the page named, no agent, no review, only the check."""
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n## Q2 — reminders\n- Question: Is a reminder sent before a visit?\n- Proposed answer: yes, a day before\n"
                     "- Rests on: README.md, not asked for\n- Why it matters: patients forget\n- Example: a salon; a garage; a gym\n- Blocking: no\n")
        code, out = run(self.base, "--approve", "--date", "2026-12-15", "--issue-dir", self.last_page_named("bi-1", "cap-booking"))
        self.assertEqual((code, out["ok"], out["settled"], out["errors"]), (0, True, ["Q2"], []), out)
        self.assertEqual(out["changed"], ["bi-1", "cap-booking"])
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))  # S32: the feature was not named, so it waits
        self.assertEqual({e["id"]: e.get("stage") for k in ("intents", "capabilities", "features") for e in yaml.safe_load(self.page("_index.yaml"))[k]},
                         {"bi-1": "confirmed", "cap-booking": "confirmed - 2026-12-15", "fn-book-visit": "proposed"})
        self.assertNotIn("Stage", self.page("care/booking/capability.md"))  # a capability page keeps its words; its entry says the date
        questions = self.page("QUESTIONS.md")
        self.assertIn("## Q1 — fee", questions)  # no proposed answer: it stays open
        self.assertNotIn("## Q2", questions)
        self.assertIn("## Settled\n- Q2 — reminders: yes, a day before. Decided 2026-12-15", questions)
        self.assertIn("- Q2 — reminders: yes, a day before. Decided 2026-12-15", self.page("README.md").split("## Not asked for")[0])
        code, out = run(self.base, "--approve", "--issue-dir", self.last_page_named())  # from code: the last page names nothing new
        self.assertEqual((code, out["changed"], out["settled"]), (0, [], []), out)
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

    def test_settle_moves_an_open_block_from_below_settled_into_settled(self):
        """#1160: a question a correction round wrote below '## Settled' is settled where it stands, and its line goes first."""
        with open(os.path.join(self.base, "QUESTIONS.md"), "a") as fh:
            fh.write("\n## Settled\n- Q5 — the clinic's name: not shown. Decided 2026-12-16\n"
                     "## Q6 — reminders\n- Question: Is a reminder sent before a visit?\n- Proposed answer: yes, a day before\n"
                     "- Rests on: README.md, not asked for\n- Why it matters: patients forget\n- Example: a salon; a garage; a gym\n")
        self.assertEqual(set_stage.settle(self.base, "2026-12-22"), ["Q6"])
        questions = self.page("QUESTIONS.md")
        self.assertNotIn("## Q6", questions)
        self.assertNotIn("Is a reminder sent", questions)
        self.assertIn("## Q1 — fee", questions.split("## Settled")[0])  # no proposed answer: it stays open, above
        self.assertIn("## Settled\n- Q6 — reminders: yes, a day before. Decided 2026-12-22\n- Q5 — the clinic's name", questions)
        self.assertEqual(questions.count("## Settled"), 1)
        self.assertIn("- Q6 — reminders: yes, a day before. Decided 2026-12-22", self.page("README.md").split("## Decisions")[1])

    def test_confirm_named_ids_only(self):
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1")
        self.assertEqual(code, 0)
        self.assertIn("Stage: proposed", self.page("care/booking/book-visit.md"))

    def test_unknown_id_changes_nothing(self):
        before = self.page("intents/bi-1.md")
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1", "bi-9")
        self.assertEqual(code, 1)
        self.assertEqual(self.page("intents/bi-1.md"), before)

    def test_a_confirmed_part_is_not_confirmed_again(self):
        run(self.base, "--stage", "confirmed", "--date", "2026-12-12", "--ids", "bi-1")
        code, out = run(self.base, "--stage", "confirmed", "--date", "2026-12-13", "--ids", "bi-1")
        self.assertEqual(code, 1)

    def test_dropped_needs_why_and_leaves_one_line(self):
        code, _ = run(self.base, "--stage", "dropped", "--date", "2026-12-12", "--ids", "fn-book-visit")
        self.assertEqual(code, 1)
        code, _ = run(self.base, "--stage", "dropped", "--date", "2026-12-12", "--ids", "fn-book-visit",
                      "--why", "the owner does not want it")
        self.assertEqual(code, 0)
        self.assertIn("> Dropped on 2026-12-12: the owner does not want it", self.page("care/booking/book-visit.md"))

    def test_bad_date(self):
        code, _ = run(self.base, "--stage", "confirmed", "--date", "12/12/2026", "--ids", "bi-1")
        self.assertEqual(code, 1)


class IntentsWithTheirCapabilities(unittest.TestCase):
    """S5: a business intent is confirmed once every live capability that serves it is, recorded with those approvals; one that
    no live capability serves stays proposed."""

    def setUp(self):
        self.base = valid_model()
        self.issue = tempfile.mkdtemp(prefix="issue-")
        self.addCleanup(shutil.rmtree, self.base, True)
        self.addCleanup(shutil.rmtree, self.issue, True)
        idx = self.index()
        idx["capabilities"][0]["map"] = "C1"
        idx["capabilities"].append({"id": "cap-reminding", "domain": "dom-care", "intents": ["bi-1"], "page": "care/booking/capability.md", "map": "C2"})
        self.save(idx)
        for cid, words in (("C1", "yes, booking is right"), ("C2", "yes")):
            folder = os.path.join(self.issue, "context", "specify-product", "cap-" + cid)
            os.makedirs(folder)
            with open(os.path.join(folder, "answer.json"), "w") as fh:
                json.dump({"words": words, "on": "2026-12-2%sT10:00:00Z" % cid[1], "by": "a product owner"}, fh)

    def index(self):
        with open(os.path.join(self.base, "_index.yaml")) as fh:
            return yaml.safe_load(fh)

    def save(self, idx):
        with open(os.path.join(self.base, "_index.yaml"), "w") as fh:
            yaml.safe_dump(idx, fh)

    def stage(self, i):
        return {e["id"]: str(e.get("stage") or "").split(" ")[0] for k in ("intents", "capabilities") for e in self.index()[k]}[i]

    def approvals(self):
        try:
            with open(os.path.join(self.issue, "evidence", "approvals.md")) as fh:
                return fh.read()
        except OSError:
            return ""

    def test_S5_one_of_two_capabilities_confirmed_leaves_the_intent_proposed_and_both_confirm_it_with_their_approvals(self):
        set_stage.apply(self.base, "confirmed", "2026-12-21", ["cap-booking"])
        self.assertEqual(set_stage.confirm_served(self.base, "2026-12-21", self.issue), [])
        self.assertEqual(self.stage("bi-1"), "proposed")
        set_stage.apply(self.base, "confirmed", "2026-12-21", ["cap-reminding"])
        self.assertEqual(set_stage.confirm_served(self.base, "2026-12-21", self.issue), ["bi-1"])
        self.assertEqual(self.stage("bi-1"), "confirmed")
        with open(os.path.join(self.base, "intents/bi-1.md")) as fh:
            self.assertIn("Stage:** confirmed - 2026-12-21", fh.read())
        said = self.approvals()
        self.assertIn("for business intent bi-1, confirmed with its capabilities cap-booking, cap-reminding", said)
        self.assertIn('"cap-booking: yes, booking is right; cap-reminding: yes"', said)

    def test_S5_an_intent_served_by_a_dropped_capability_alone_stays_proposed(self):
        idx = self.index()
        idx["capabilities"] = [dict(idx["capabilities"][0], stage="dropped")]
        self.save(idx)
        self.assertEqual(set_stage.confirm_served(self.base, "2026-12-21", self.issue), [])
        self.assertEqual(self.stage("bi-1"), "proposed")
        self.assertEqual(self.approvals(), "")

    def test_S5_a_dropped_capability_beside_a_confirmed_one_does_not_hold_the_intent_back(self):
        set_stage.apply(self.base, "confirmed", "2026-12-21", ["cap-booking"])
        idx = self.index()
        idx["capabilities"][1]["stage"] = "dropped"
        self.save(idx)
        self.assertEqual(set_stage.confirm_served(self.base, "2026-12-21", self.issue), ["bi-1"])

    def test_S5_from_a_brief_the_yes_to_the_last_page_is_the_record(self):
        os.makedirs(os.path.join(self.issue, "evidence"))
        with open(os.path.join(self.issue, "evidence", "approvals.md"), "w") as fh:
            fh.write('# Approvals: #1\n\n- 2026-12-21T09:00:00Z, /specify-product, a product owner: "yes, approved"\n')
        shutil.rmtree(os.path.join(self.issue, "context"))
        idx = self.index()
        idx["capabilities"] = idx["capabilities"][:1]
        self.save(idx)
        os.makedirs(os.path.join(self.issue, "context", "specify-product"))
        with open(os.path.join(self.issue, "context", "specify-product", "last-named.json"), "w") as fh:
            json.dump({"confirm": ["cap-booking"]}, fh)
        code, out = run(self.base, "--approve", "--date", "2026-12-21", "--issue-dir", self.issue)
        self.assertEqual((code, out["changed"], out["intents"]), (0, ["cap-booking"], ["bi-1"]), out)
        self.assertIn('a product owner, for business intent bi-1, confirmed with its capabilities cap-booking: "cap-booking: yes, approved"', self.approvals())


class OnlyTheStageOfAPart(unittest.TestCase):
    def test_a_rule_that_speaks_of_a_stage_is_no_stage(self):
        import set_stage
        for line in ("Serves: bi-1   \u00b7   Stage: confirmed - 2026-12-01", "**Stage:** confirmed", "**Serves:** bi-1 \u00b7 **Stage:** confirmed", "- **Stage:** confirmed"):
            self.assertTrue(set_stage.STAGE_LINE.sub(lambda m: m.group(1) + "proposed", line).endswith("proposed"), line)
        for rule in ("- Sales stage: won deals are never deleted", "- Stage: won deals are never deleted"):
            self.assertEqual(set_stage.STAGE_LINE.sub("x", rule), rule)


class TheLastPageOfAManyPartedProduct(unittest.TestCase):
    """#1247: the last page of a product from a brief names every part its yes confirms, however many there are."""

    def test_defect_the_last_page_names_all_40_proposed_parts(self):
        model = valid_model()
        self.addCleanup(shutil.rmtree, model, ignore_errors=True)
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        product = os.path.join(root, ".garura", "product", "product")
        shutil.copytree(model, product)
        path = os.path.join(product, "_index.yaml")
        with open(path, encoding="utf-8") as fh:
            index = yaml.safe_load(fh)
        first = index["capabilities"][0]
        index["capabilities"] = [dict(first, id="cap-area-%d" % n, title="Area %d of the clinic" % n, stage="proposed") for n in range(1, 41)]
        with open(path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(index, fh)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(root)
        features = importlib.import_module("features")
        os.makedirs(".garura/project/issues/9/context/specify-product")
        with open(".garura/project/issues/9/context/specify-product/analysis.json", "w", encoding="utf-8") as fh:
            json.dump({"kind": "new requirement", "asked": "x", "why": None, "earlier": "y"}, fh)
        subprocess.run(["git", "init", "-q"], check=True)  # with no commit yet, every page is one this change touched
        said = "\n".join(features.named(".garura/project/issues/9")["approve"]).split("No part of this change")[0]
        for n in range(1, 41):
            self.assertIn("Area %d of the clinic (cap-area-%d)" % (n, n), said)
        self.assertNotRegex(said, r"And \d+ more")


if __name__ == "__main__":
    unittest.main(verbosity=1)
