#!/usr/bin/env python3
"""#1282: every line of the product model that a change touched, in the tree of the model, and nothing picked by anybody.

    python3 test_model_tree.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_tree as mt  # noqa: E402

PAGE = """# Feature: Book a visit

Serves: bi-1   \u00b7   Stage: proposed

## Context
- Who: a patient (brief.md:3)
- Out of scope: visits at home

## Expectation
- Acceptance criteria:
  - Given a free slot, when the patient books it, then the slot is theirs [4]
  - Must never: two patients hold the same slot
- **Must not:**
  - show another patient

## Sources
- brief.md:3
"""
INDEX = {"intents": [{"id": "bi-1", "title": "Patients book", "page": "intents/bi-1.md"}, {"id": "bi-2", "title": "Fewer calls", "page": "intents/bi-2.md"}],
         "capabilities": [{"id": "cap-booking", "title": "Booking", "intents": ["bi-1"], "page": "care/booking/capability.md"}],
         "features": [{"id": "fn-book", "title": "Book a visit", "capability": "cap-booking", "intents": ["bi-1", "bi-2"], "page": "care/booking/book.md"},
                      {"id": "fn-move", "title": "Move a visit", "capability": "cap-booking", "intents": ["bi-1"], "page": "care/booking/move.md"}]}
TITLE = lambda e: e.get("title") or e["id"]  # noqa: E731


def page(*rows, **more):
    return dict({"title": "x", "new": False, "replaced": False, "taken_out": False, "rows": [[a, b, ""] for a, b in rows]}, **more)


class Rows(unittest.TestCase):
    def rows(self, *swaps):
        now = PAGE
        for old, new in swaps:
            self.assertIn(old, now)
            now = now.replace(old, new)
        return [r[:2] for r in mt.rows(PAGE, now)]

    def test_S33_a_changed_line_stands_as_it_was_and_as_it_is(self):
        self.assertEqual(self.rows(("then the slot is theirs", "then the slot is theirs for a week")), [
            ["Given a free slot, when the patient books it, then the slot is theirs", "Given a free slot, when the patient books it, then the slot is theirs for a week"]])

    def test_S33_a_new_line_and_a_line_that_is_gone_are_each_there(self):
        self.assertEqual(self.rows(("  - Must never: two patients hold the same slot\n", "")), [["Must never: two patients hold the same slot", None]])
        self.assertEqual(self.rows(("- Who: a patient (brief.md:3)\n", "- Who: a patient (brief.md:3)\n- Read first: bi-1\n")), [[None, "Read first: bi-1"]])

    def test_S33_another_source_or_stage_is_no_change(self):
        self.assertEqual(self.rows(("(brief.md:3)", "(brief.md:9)"), ("[4]", "[7]"), ("Stage: proposed", "Stage: confirmed - 2026-12-30"), ("- brief.md:3\n", "- other.md:1\n")), [])

    def test_S33_a_sign_a_number_and_what_a_part_serves_are_changes(self):
        self.assertEqual(mt.rows("- under 2 s\n", "- over 2 s\n")[0][:2], ["under 2 s", "over 2 s"])
        self.assertEqual(len(mt.rows("- a page in < 2 s\n", "- a page in > 2 s\n")), 1)
        self.assertEqual(self.rows(("Serves: bi-1 ", "Serves: bi-2 ")), [["Serves: bi-1", "Serves: bi-2"]])
        self.assertEqual(self.rows(("# Feature: Book a visit", "# Feature: Book or move a visit")), [["Title: Book a visit", "Title: Book or move a visit"]])

    def test_S33_a_line_that_leaves_a_must_not_list_says_the_opposite_and_is_shown(self):
        rows = self.rows(("- **Must not:**\n  - show another patient\n", "- show another patient\n"))
        self.assertIn("Must not: show another patient", [a for a, _ in rows])
        self.assertIn("show another patient", [b for _, b in rows])

    def test_S33_the_same_words_under_another_heading_are_a_change_and_a_heading_with_a_new_name_is_one_line(self):
        rows = mt.rows("## Asked for\n- a card\n\n## Not asked for\n- a loan\n", "## Asked for\n- a card\n- a loan\n\n## Not asked for\n")
        self.assertEqual([r[:2] for r in rows], [["Not asked for: a loan", "Asked for: a loan"]])
        self.assertEqual([r[:2] for r in mt.rows("## Visit\n- one\n- two\n", "## Appointment\n- one\n- two\n")], [["Heading: Visit", "Heading: Appointment"]])

    def test_S33_only_a_line_that_names_sources_and_nothing_else_is_left_out(self):
        for source in ("- brief.md:3", "- [12] person: a-b.md:5-7, 9", "- [3] document: garura:core/x/SKILL.md:12; code: garura:a/b.py:7", "- Checked against: garura 4333345d52f8", "**Source:** [1] to [12]"):
            self.assertTrue(mt.only_sources(source), source)
        for said in ("- brief.md:3, and the list is sent out", "**Source:** the owner allows it", "- never"):
            self.assertFalse(mt.only_sources(said), said)
        self.assertIn(("**Stage:** is no stage".replace("**", ""), ""), mt.lines_of("**Stage:** is no stage\n"))

    def test_S33_a_replaced_and_a_dropped_part_say_so(self):
        self.assertEqual([mt.state_of("x", {"x": page(**more)}) for more in ({"replaced": True}, {"dropped": True, "new": False}, {"taken_out": True}, {"new": True}, {})],
                         [" (replaced)", " (dropped, as you said)", " (taken out)", " (new)", ""])

    def test_S33_a_line_that_stood_twice_and_stands_once_is_shown(self):
        self.assertEqual([r[:2] for r in mt.rows("- a rule\n- a rule\n", "- a rule\n")], [["a rule", None]])

    def test_S33_an_assumption_is_compared_with_itself_by_its_number(self):
        rows = mt.rows("- A1 \u2014 one visit a day. Basis: x\n- A2 \u2014 no card. Basis: y\n", "- A2 \u2014 no card. Basis: y\n- A1 \u2014 Superseded on 2026-12-30: the owner said two.\n")
        self.assertEqual([r[:2] for r in rows], [["A1 \u2014 one visit a day. Basis: x", "A1 \u2014 Superseded on 2026-12-30: the owner said two."]])

    def test_S33_a_new_page_has_each_of_its_lines_and_no_heading(self):
        rows = mt.rows("", PAGE)
        self.assertTrue(all(a is None for a, _, _ in rows))
        self.assertIn("Must never: two patients hold the same slot", [b for _, b, _ in rows])
        self.assertFalse([b for _, b, _ in rows if b.startswith("Heading")])


class Cut(unittest.TestCase):
    LONG = "Out of scope: " + " ".join("word%d" % n for n in range(60))

    def test_S33_a_long_line_is_cut_to_what_changed_and_a_short_one_never(self):
        self.assertEqual(mt.cut("a b c", "a b d"), ("a b c", "a b d"))
        was, now = mt.cut(self.LONG, self.LONG.replace("word30", "other"))
        self.assertTrue(was.startswith("Out of scope: word0 ... ") and was.endswith(" ..."))
        self.assertIn("word30", was)
        self.assertIn("other", now)
        self.assertLess(len(now.split()), 25)

    def test_S33_a_word_that_turns_the_sentence_is_never_cut_away(self):
        line = "The clinic says that " + " ".join("w%d" % n for n in range(10)) + " never " + " ".join("x%d" % n for n in range(30)) + " tells the patient unless they ask."
        _, now = mt.cut(line.replace("tells", "shows"), line)
        self.assertIn(" never ", now)
        self.assertIn("unless they ask.", now)

    def test_S33_every_word_that_changed_stands_on_the_page(self):
        now = self.LONG.replace("word5 ", "five ").replace("word50", "fifty")
        for word in ("five", "fifty"):
            self.assertIn(word, mt.cut(self.LONG, now)[1])


class Tree(unittest.TestCase):
    def drawn(self, pages, since=None, now=INDEX, then=INDEX):
        shown = set(pages) | set((since or {}).get("back") or {})
        return mt.draw(mt.grow(now, then, shown, TITLE), pages, since)

    def test_S33_one_changed_line_of_a_feature_stands_under_its_intent_and_capability_which_have_none(self):
        self.assertEqual(self.drawn({"care/booking/move.md": page(("at noon", "at one"))}).split("\n"), [
            "  bi-1  Patients book (no change)",
            "    \u2514\u2500 cap-booking  Booking (no change)",
            "         \u2514\u2500 fn-move  Move a visit",
            "-             was:  at noon",
            "              now:  at one"])

    def test_S33_what_was_and_what_is_gone_is_red_also_where_it_runs_on_and_nothing_else_is(self):
        long = " ".join(["word"] * 38)
        said = self.drawn({"care/booking/move.md": page((long, long + " more"), ("it went", None), (None, "it came"))})
        red = [ln[2:].strip() for ln in said.split("\n") if ln.startswith("- ")]
        self.assertGreater(len(red), 2)
        self.assertTrue(red[0].startswith("was:") and red[-1] == "gone: it went")
        self.assertNotIn("more", " ".join(red))
        self.assertTrue(all(ln.startswith(("- ", "  ")) for ln in said.split("\n")))

    def test_S33_a_part_that_serves_two_intents_stands_once_under_its_first(self):
        said = self.drawn({"care/booking/book.md": page((None, "new"))})
        self.assertEqual(said.count("fn-book"), 1)
        self.assertIn("fn-book  Book a visit (also serves bi-2)", said)
        self.assertNotIn("bi-2  Fewer calls", said)
        both = dict(INDEX, capabilities=[dict(INDEX["capabilities"][0], intents=["bi-1", "bi-2"])], features=[dict(INDEX["features"][0], intents=["bi-2"])])
        said = self.drawn({"care/booking/book.md": page((None, "new")), "care/booking/capability.md": page((None, "a rule"))}, now=both, then=both)
        self.assertEqual((said.count("a rule"), said.count("cap-booking")), (1, 2))  # Q68: named again under the other intent, only to show the place
        self.assertLess(said.index("a rule"), said.index("bi-2  Fewer calls"))
        self.assertIn("cap-booking  Booking (its changes stand under bi-1)", said)

    def test_S33_a_part_that_was_taken_out_keeps_the_place_it_had(self):
        now = dict(INDEX, features=[])
        self.assertIn("fn-move  Move a visit (taken out)", self.drawn({"care/booking/move.md": page(("a line", None), taken_out=True)}, now=now))

    def test_S33_a_feature_of_no_capability_or_intent_is_not_lost(self):
        lone = {"intents": [], "capabilities": [], "features": [{"id": "fn-x", "title": "X", "page": "x/y.md"}]}
        said = self.drawn({"x/y.md": page((None, "a line"))}, now=lone, then={})
        self.assertIn("Under no business intent", said)
        self.assertIn("new:  a line", said)

    def test_S33_words_of_the_model_cannot_end_the_block(self):
        self.assertNotIn("```", self.drawn({"care/booking/move.md": page((None, "``` ends here"))}))

    def test_S33_what_belongs_to_no_branch_stands_below_by_page_and_heading(self):
        pages = {"DATA.md": dict(page(), title="What the product keeps", rows=[["a day", "a week", "Visit"], [None, "a card", "Payment"], ["a call", None, "Visit"]])}
        self.assertEqual(self.drawn(pages), "")
        self.assertEqual(mt.draw_below([], pages).split("\n"), [
            "  What the product keeps", "    Visit", "-     was:  a day", "      now:  a week", "-     gone: a call", "    Payment", "      new:  a card"])


class Again(unittest.TestCase):
    MOVE = "care/booking/move.md"

    def said(self, before, now):
        pages = {self.MOVE: page(*now)} if now else {}
        marked, back = mt.marks({self.MOVE: page(*before)["rows"]}, pages)
        since = {"marks": marked, "back": back}
        return mt.draw(mt.grow(INDEX, INDEX, set(pages) | set(back), TITLE), pages, since)

    def test_S18_only_the_line_that_a_correction_changed_has_the_mark(self):
        said = self.said([("at noon", "at one"), (None, "a card")], [("at noon", "at two"), (None, "a card")])
        self.assertIn("now (after your correction):  at two", said)
        self.assertEqual(said.count("after your correction"), 1)
        self.assertNotIn("taken back", said)

    def test_S18_a_change_that_was_undone_is_marked_taken_back_also_when_nothing_else_of_its_page_changed(self):
        self.assertIn("taken back: at one", self.said([("at noon", "at one")], []))
        said = self.said([(None, "a card"), ("it went", None)], [(None, "a loan of money for one year")])
        self.assertIn("taken back: a card", said)
        self.assertIn("taken back: it stays: it went", said)
        self.assertIn("new (after your correction):  a loan of money for one year", said)

    def test_S18_nothing_has_a_mark_when_nothing_changed(self):
        self.assertNotIn("(after", self.said([("at noon", "at one")], [("at noon", "at one")]))


if __name__ == "__main__":
    unittest.main()
