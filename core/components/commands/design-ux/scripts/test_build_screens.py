#!/usr/bin/env python3
"""Tests for build_screens.py: the pages a person opens, drawn from the source of each flow, and what
check_ux_design.py says of them. Run: python3 test_build_screens.py

Each test names the scenario of reference/ice.md it checks (S1, S2, S5, S7, S11, S12, S15 to S18).
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_screens as bs  # noqa: E402
import check_ux_design as cux  # noqa: E402

INDEX = """capabilities:
  - {id: cap-booking, page: booking/capability.md}
features:
  - {id: fn-book, stage: confirmed, page: booking/book.md}
  - {id: fn-cancel, stage: confirmed, page: booking/cancel.md}
  - {id: fn-old, stage: superseded, page: booking/old.md}
"""
CAPABILITY = """# Capability: Booking

| Action | Who | Gives | Gets back | Refused when (and the message) |
|---|---|---|---|---|
| Book a visit | patient | a time | the visit | the time is taken: "That time has just gone <script>alert(1)</script>"; the name is missing: "Enter a name." |
| Cancel a visit | patient | the visit | nothing | it has started: "This visit has started."; it is reminded: no message, because the list already says "reminded" |
"""
FEATURE = "# Feature: %s\n\n## Expectation\n- What the person sees and enters: a list\n- When it is refused:\n%s"
BOOK = """# Flow: Book a visit

Features: fn-book
Who: a patient, with a code (.garura/product/product/README.md:3)
Entry: the web address
Sources: booking/book.md

## Pick a time
Job: find a free time.
- choice Length: 45 minutes* | 30 minutes
- tiles Free times
  - 10:15 | Tuesday -> Check and book
  - ~ 11:00 | taken [gone]
Empty, Free times: "No free time <b>today</b>."
- link Show the next day -> Pick a time
Loading, Free times: grey rows
Error:
- Book a visit > the time is taken: above Free times, which takes focus
Success: -> Check and book

## Check and book
Job: say the name, then book.
- facts Your visit
  - When: Tuesday, 10:15
- field Your name: up to 80 characters
- button* Book this visit
Empty: the name is empty
Loading: "Booking..."
Error:
- Book a visit > the name is missing: at Your name
- "We got no answer." (proposed)
Success: -> Booked

## Booked
Job: know that it worked.
- link My visits -> cancel#My visits
Empty: does not apply: it opens after a booking
Loading: does not apply: nothing loads
Error: does not apply: nothing is sent
Success: "You are booked."

## Accessibility
- Keyboard path: Tab through the times
- Focus order: the heading, then the times
- Labels: as the design system
- Contrast: as the design system
- Motion: nothing moves
"""
CANCEL = """# Flow: Cancel a visit

Features: fn-cancel
Who: patient, with a code
Entry: My visits in the bar

## My visits
Job: see what is booked.
- list Your visits
  - Tue 2 March, 10:15 | Follow-up {Cancel -> Cancel this visit?}
Empty, Your visits: "You have no visits."
Loading, Your visits: as the design system
Error: as the design system
Success: the visit is gone

## Cancel this visit? (dialog)
Job: make sure.
- text Tue 2 March, 10:15
- button* Cancel the visit -> My visits
- button Keep it -> My visits
Empty: does not apply: it always holds one visit
Loading: "Cancelling..."
Error:
- Cancel a visit > it has started: on top
Success: -> My visits

## Accessibility
- Keyboard path: Tab; Escape closes the dialog
- Focus order: into the dialog and back
- Labels: as the design system
- Contrast: as the design system
- Motion: nothing moves
"""
SYSTEM = """# Design system

## Follows
Nothing found.
## Layout grid
One column on a phone. Text is at most 600 px wide. Columns from 900 px.
## Bars
- patient: Clinic | Book a visit -> book | My visits -> cancel
## Type scale
- Font: Georgia, serif; } body { display:none
- Sizes: 14 small, 17 body, 21 h2, 30 h1 px
## Colour roles
| Role | Light |
|---|---|
| surface, page | #FFFFFF |
| text | #1B2226 |
| muted text | #545E64 |
| primary, focus ring | #0B5C6B |
| danger | #A8231B |
| success | #1E6B3A |
| border | #768087 |
## Spacing
Steps of 4 px. Corners 2 px.
## Components used
Button, List, Dialog.
## Shared states
- Loading: grey rows.
- Error: in place.
  - Nothing loads: "We could not load this."
- Labels: every input has one.
- Contrast: by script.
"""
DARK = SYSTEM.replace("| Role | Light |\n|---|---|", "| Role | Light | Dark |\n|---|---|---|").replace("#FFFFFF |", "#FFFFFF | #15191B |") \
    .replace("#1B2226 |", "#1B2226 | #EDF1F2 |").replace("#545E64 |", "#545E64 | #A9B4B9 |").replace("#0B5C6B |", "#0B5C6B | #7CC9D6 |") \
    .replace("#A8231B |", "#A8231B | #FF9D94 |").replace("#1E6B3A |", "#1E6B3A | #86D19F |").replace("#768087 |", "#768087 | #7F8A90 |")


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def decided(level="standard", value=None, **parts):
    out = {"depth": level, "highest": level, "parts": {p.replace("_", "-"): v for p, v in parts.items()}}
    if value:
        out["settings"] = {"screen-flows": {"value": value, "from": "you set it", "parts": {}, "now": value}}
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.product, self.ux = os.path.join(self.tmp, ".garura", "product", "product"), os.path.join(self.tmp, ".garura", "product", "ux")
        write(self.product, "README.md", "# The clinic: the product model\n")
        write(self.product, "_index.yaml", INDEX)
        write(self.product, "booking/capability.md", CAPABILITY)
        write(self.product, "booking/book.md", FEATURE % ("Book a visit", "  - Book a visit > the time is taken\n  - Book a visit > the name is missing\n"))
        write(self.product, "booking/cancel.md", FEATURE % ("Cancel a visit", "  - Cancel a visit > it has started\n  - Cancel a visit > it is reminded\n"))
        write(self.ux, "screens/book.md", BOOK)
        write(self.ux, "screens/cancel.md", CANCEL)
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM)
        self.hashes = os.path.join(self.tmp, "h.json")
        self.freeze()

    def freeze(self):
        with open(self.hashes, "w", encoding="utf-8") as fh:
            json.dump(cux.hashes(self.product), fh)

    def build(self, at=None):
        return bs.write(self.product, self.ux, at or decided())

    def text(self, rel):
        return bs.read(os.path.join(self.ux, rel))

    def view(self, name, page="screens/book.html"):
        """One screen in one state: what stands between its id and the next one."""
        m = re.search(r'<article class="view" id="%s">(.*?)</article>' % re.escape(name), self.text(page), re.S)
        self.assertTrue(m, "%s has no view %s" % (page, name))
        return m.group(1)

    def frame(self, name, page="screens/book.html"):
        return self.view(name, page).split('<div class="frame">')[1].split('<div class="notes">')[0]

    def check(self, at=None, build=True):
        if build:
            self.build(at)
        return cux.check(self.product, self.ux, self.hashes, None, at or decided())

    def assertFound(self, result, *words):
        for w in words:
            self.assertIn(w, "\n".join(result["errors"]))
        self.assertFalse(result["ok"])


class Pages(Base):
    def test_S15_a_flow_is_one_page_and_the_index_lists_every_flow_and_screen_by_person_with_its_features(self):
        out = self.build()
        self.assertEqual((out["ok"], out["flows"], out["screens"], out["errors"]), (True, 2, 5, []))
        self.assertEqual(sorted(out["written"]), ["index.html", "screens/book.html", "screens/cancel.html"])
        index = self.text("index.html")
        self.assertEqual(re.findall(r"<h2>(.*?)</h2>", index), ["Patient"])  # "a patient" and "patient" are one person
        for part in ("<h1>The clinic</h1>", 'href="screens/book.html"', 'href="screens/cancel.html#cancel-this-visit"', "Cancel a visit (fn-cancel)"):
            self.assertIn(part, index)
        self.assertEqual(self.check()["errors"], [])
        self.assertEqual(self.build()["written"], [])  # nothing changed, so nothing is written

    def test_S15_every_state_of_every_screen_can_be_seen_and_one_that_does_not_apply_says_why(self):
        self.build()
        for name in ("pick-a-time", "pick-a-time.empty", "pick-a-time.loading", "pick-a-time.error-1", "pick-a-time.success", "check-and-book.error-2"):
            self.view(name)
        self.assertIn("No free time", self.frame("pick-a-time.empty"))
        self.assertIn("Show the next day", self.frame("pick-a-time.empty"))
        self.assertNotIn("10:15", self.frame("pick-a-time.empty"))
        self.assertIn('aria-busy="true"', self.frame("pick-a-time.loading"))
        self.assertIn("disabled>Booking...", self.frame("check-and-book.loading"))
        self.assertIn("does not apply: it opens after a booking", self.frame("booked.empty"))
        self.assertIn("We could not load this.", self.frame("my-visits.error-1", "screens/cancel.html"))  # what every screen shares
        self.assertIn('class="over"', self.frame("cancel-this-visit", "screens/cancel.html"))

    def test_S15_a_refusal_shows_its_message_from_the_actions_table_where_the_source_says(self):
        self.build()
        taken = self.frame("pick-a-time.error-1")
        self.assertLess(taken.index("That time has just gone"), taken.index("10:15"))
        field = self.frame("check-and-book.error-1")
        self.assertRegex(field, r'Your name</span>.*?id="(e\d+)">Enter a name\.</span><input type="text" aria-invalid="true" aria-describedby="\1"')
        self.assertNotIn("Enter a name.", self.frame("check-and-book"))

    def test_S15_a_person_steps_on_by_the_buttons_and_links_of_the_screen_itself(self):
        self.build()
        self.assertIn('href="#check-and-book"', self.frame("pick-a-time"))
        self.assertRegex(self.frame("check-and-book"), r'class="button main" href="#booked">Book this visit')  # what Success says
        self.assertIn('href="cancel.html#my-visits"', self.frame("booked"))
        self.assertRegex(self.frame("pick-a-time"), r'<nav class="bar".*href="cancel\.html"')
        self.assertNotIn('class="bar"', self.frame("cancel-this-visit", "screens/cancel.html"))

    def test_S15_every_screen_says_its_features_and_their_names(self):
        self.build()
        for name in ("pick-a-time", "booked.success"):
            self.assertIn("Book a visit <code>fn-book</code>", self.view(name))

    def test_S15_text_of_a_product_page_is_never_code_and_no_page_can_run_or_load_anything(self):
        write(self.product, "README.md", "# The <img src=x onerror=alert(1)> clinic\n")
        write(self.product, "booking/book.md", FEATURE % ("Book <script>alert(2)</script>", "  - Book a visit > the time is taken\n  - Book a visit > the name is missing\n"))
        write(self.ux, "screens/book.md", BOOK.replace("Length: 45", '"><script>alert(3)</script>: 45').replace("field Your name", "field Your \" onfocus=\"alert(4)")
              .replace("at Your name", "at Your \" onfocus=\"alert(4)"))
        self.freeze()
        self.assertEqual(self.check()["errors"], [])
        for page in ("index.html", "screens/book.html", "screens/cancel.html"):
            text = self.text(page)
            self.assertEqual(bs.faults(text, os.path.dirname(os.path.join(self.ux, page))), [])
            self.assertNotRegex(text, r"<script|<img|https?:|url\(|@import")
            self.assertRegex(text, r"default-src 'none'; style-src 'sha256-[^']+'\"")
        self.assertIn("&lt;script&gt;</var>alert(1)&lt;/script&gt;", self.frame("pick-a-time.error-1"))

    def test_S15_a_source_that_cannot_be_drawn_is_named_by_line_and_nothing_is_written(self):
        for old, new, said in (("- choice Length: 45 minutes* | 30 minutes", "- slider Length: 1", "line 10: \"slider Length: 1\" starts with no kind"),
                               ("10:15 | Tuesday -> Check and book", "10:15 | Tuesday -> Check", "\"-> Check\" leads nowhere"),
                               ("- field Your name: up", "- field : up", "has no label"),
                               ("- link My visits -> cancel#My visits", "- link My visits", "leads nowhere"),
                               ("above Free times, which", "above Times, which", "\"Times\" names no part of the screen"),
                               ("- choice Length: 45 minutes* | 30 minutes", "- choice Length", "has no options"),
                               ("## Booked\n", "## Pick a time\n", "two screens have the name Pick a time")):
            write(self.ux, "screens/book.md", BOOK.replace(old, new))
            out = self.build()
            self.assertFalse(out["ok"], new)
            self.assertIn(said, "\n".join(out["errors"]))
            self.assertEqual(out["written"], [])
            self.assertFound(cux.check(self.product, self.ux, self.hashes, None, decided()), said, "(S15)")

    def test_S15_the_check_fails_a_page_that_is_old_changed_by_hand_or_without_a_source(self):
        self.build()
        write(self.product, "booking/capability.md", CAPABILITY.replace("Enter a name.", "Please enter a name."))
        self.freeze()
        self.assertFound(self.check(build=False), "screens/book.html: it is not what its source gives now")
        self.build()
        write(self.ux, "screens/book.html", self.text("screens/book.html").replace("</main>", '<script src="https://example.com/x.js"></script><input><a href="#no">x</a></main>'))
        self.assertFound(self.check(build=False), "it holds a <script>", "an address outside the folder: https://example.com", "an input has no label",
                         "the link #no leads to no part of the page")
        os.remove(os.path.join(self.ux, "screens/cancel.md"))
        write(self.ux, "screens/book.md", BOOK.replace("cancel#My visits", "Pick a time"))
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM.replace(" | My visits -> cancel", ""))
        self.assertFound(self.check(build=False), "screens/cancel.html: it has no source beside it")
        self.assertIn("screens/cancel.html (removed)", self.build()["written"])


class Look(Base):
    def test_S16_designed_pages_carry_the_tokens_and_wireframes_are_grey(self):
        self.build()
        self.assertNotIn("#0b5c6b", self.text("screens/book.html"))
        self.build(decided("deep"))
        css = self.text("screens/book.html").split("<style>")[1].split("</style>")[0]
        for part in ("--primary:#0b5c6b", "--focus:#0b5c6b", "--body:17px", "--h1:30px", "--corner:2px", "--wide:600px", "min-width:900px"):
            self.assertIn(part, css)
        self.assertRegex(css, r"--font:[\w ,]+;")  # a font is a name, never more style
        self.assertNotIn("prefers-color-scheme", css)

    def test_S16_dark_only_when_the_design_system_has_it_and_then_for_every_role(self):
        write(self.ux, "DESIGN-SYSTEM.md", DARK)
        self.assertEqual(self.check(decided("deep"))["errors"], [])
        self.assertIn("prefers-color-scheme:dark", self.text("screens/book.html"))
        write(self.ux, "DESIGN-SYSTEM.md", DARK.replace("| #86D19F |", "| |"))
        self.assertFound(self.check(decided("deep")), "the colour role success has a light value and no dark one", "(S16)")

    def test_S16_a_text_too_pale_to_read_and_a_role_with_no_value_fail_on_designed_alone(self):
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM.replace("#545E64", "#9AA4AA").replace("| border | #768087 |\n", ""))
        self.assertFound(self.check(decided("deep")), "the colour role border has no value")
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM.replace("#545E64", "#9AA4AA"))
        self.assertFound(self.check(decided("deep")), "muted text (#9aa4aa) on surface (#ffffff) has a contrast of 2.5:1; WCAG 2.2 AA asks for 4.5:1")
        self.assertEqual(self.check()["errors"], [])

    def test_the_contrast_is_the_one_of_wcag(self):
        self.assertAlmostEqual(bs.contrast("#000000", "#ffffff"), 21, 2)
        self.assertAlmostEqual(bs.contrast("#767676", "#ffffff"), 4.54, 2)

    def test_pages_that_were_designed_stay_so_until_a_person_says_otherwise(self):
        self.build(decided("deep"))
        self.assertEqual((self.build(decided())["look"], self.build(decided("light"))["look"]), ("designed", "designed"))
        self.assertEqual(self.build(decided(value="wireframes"))["look"], "wireframes")


class Sources(Base):
    def test_S1_a_screen_of_a_flow_with_several_features_says_which_it_serves(self):
        two = BOOK.replace("Features: fn-book", "Features: fn-book, fn-cancel")
        write(self.ux, "screens/book.md", two)
        self.assertFound(self.check(), "screen 'Pick a time' does not say which features it serves")
        write(self.ux, "screens/book.md", re.sub(r"(?m)^(Job: .*)$", r"\1\nFeatures: fn-book", two))
        self.assertFound(self.check(), "no screen says that it serves fn-cancel")

    def test_S1_a_live_feature_that_no_flow_names_fails(self):
        os.remove(os.path.join(self.ux, "screens/cancel.md"))
        self.assertFound(cux.check(self.product, self.ux, self.hashes, None, decided()), "live feature fn-cancel has no flow page that names it")

    def test_S2_a_refusal_left_out_or_worded_by_the_flow_fails_and_a_silent_one_is_not_asked_for(self):
        write(self.ux, "screens/book.md", BOOK.replace("- Book a visit > the name is missing: at Your name\n", '- "Enter a name."\n'))
        self.assertFound(self.check(), '"Book a visit > the name is missing" is in no Error or Empty state', "copies the message of a refusal")
        self.assertNotIn("it is reminded", "\n".join(self.check()["errors"]))

    def test_S5_a_part_of_the_floor_left_to_the_design_system_must_be_there(self):
        write(self.ux, "screens/book.md", BOOK.replace("- Motion: nothing moves", "- Motion: as the design system"))
        self.assertFound(self.check(), "the motion is left to the design system")
        write(self.ux, "screens/book.md", BOOK.replace("- Motion: nothing moves\n", ""))
        self.assertFound(self.check(), "does not state the motion")

    def test_S7_each_screen_has_its_four_states_a_reason_for_the_ones_it_lacks_and_a_job(self):
        write(self.ux, "screens/book.md", BOOK.replace("Loading, Free times: grey rows\n", "").replace("Job: say the name, then book.\n", "")
              .replace("Loading: does not apply: nothing loads", "Loading: does not apply").replace("Empty: the name is empty", "Empty:"))
        self.assertFound(self.check(), "'Pick a time' has no Loading state", "'Check and book' has no Job line", "does not say why its Loading state does not apply",
                         "'Check and book' has a blank Empty state")

    def test_S11_a_long_flow_passes_and_its_page_shows_every_word(self):
        label = "Show the next day " + " ".join("word%d" % n for n in range(1, 421))
        write(self.ux, "screens/book.md", BOOK.replace("Show the next day", label))
        result = self.check()
        self.assertEqual(result["errors"], [])
        self.assertEqual([w for w in result["warnings"] if "words" in w], [])
        self.assertIn(label, self.text("screens/book.html"))

    def test_S18_a_flow_written_as_words_before_still_counts_until_its_source_is_there(self):
        source = self.text("screens/cancel.md")
        os.remove(os.path.join(self.ux, "screens/cancel.md"))
        old = ("# Flow: Cancel a visit\n\nFeatures: fn-cancel\n\n## Screens\n\n### Screen 1: My visits\n#### Empty\nNone.\n#### Loading\nRows.\n#### Error\n"
               "- Cancel a visit > it has started\n#### Success\nGone.\n\n## Accessibility\n" + source.split("## Accessibility\n")[1])
        write(self.ux, "flows/cancel.md", old)
        write(self.ux, "screens/book.md", BOOK.replace("cancel#My visits", "cancel"))
        self.assertEqual(self.check()["errors"], [])
        self.assertIn('<a href="flows/cancel.md">Cancel a visit</a>', self.text("index.html"))
        write(self.ux, "screens/cancel.md", source)
        self.assertFound(self.check(), "flows/cancel.md and screens/cancel.md are the same flow")


WIRES = """# Screens

| Screen | Who | Shows | The person can | Features |
|---|---|---|---|---|
| Pick a time | patient | free times | book one | fn-book |
| My visits | patient | the visits to come | cancel one | fn-cancel |

### Pick a time
```
| 10:15  [[ Book ]]  |
```
Empty: the next free day. Refused: Book a visit, above the times.

### My visits
```
| Tue 2 March  [[ Cancel ]] |
```
Empty: a link to book. Refused: Cancel a visit > it has started, beside the visit.
"""


class Wires(Base):
    LIGHT = decided("light", fn_book="light", fn_cancel="light")

    def setUp(self):
        super().setUp()
        shutil.rmtree(self.ux)

    def wires(self, *changes, at=None):
        text = WIRES
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new)
        write(self.ux, "SCREENS.md", text)
        return cux.check(self.product, self.ux, self.hashes, None, at or self.LIGHT)

    def test_S17_each_row_is_drawn_with_its_main_action_and_the_line_under_it(self):
        self.assertEqual(self.wires()["errors"], [])
        self.assertFound(self.wires(("### My visits", "### Visits")), "the screen 'My visits' is not drawn")
        self.assertFound(self.wires(("[[ Cancel ]]", "[ Cancel ]")), "marks no main action")
        self.assertFound(self.wires(("Empty: a link to book. ", "")), "does not say what is there when it is empty")
        self.assertFound(self.wires((" Refused: Book a visit, above the times.", "")), "does not say where a refusal shows",
                         'the refusal "Book a visit > the time is taken" has no place on a screen')

    def test_S17_a_refusal_is_named_by_its_row_or_by_its_action_for_all_of_them_and_never_worded(self):
        self.assertFound(self.wires(("Refused: Book a visit, above", "Refused: Book a visit > the time is taken, above")), '"Book a visit > the name is missing" has no place')
        self.assertFound(self.wires(("it has started, beside", "it is late, beside")), "names no refusal of an Actions table")
        self.assertFound(self.wires(("Cancel a visit > it has started, beside the visit", 'Cancel a visit, "This visit has started."')), "copies the message")

    def test_S17_a_wire_is_read_at_a_glance_and_is_not_counted_as_words(self):
        r = self.wires(("| 10:15  [[ Book ]]  |", "| 10:15  [[ Book ]]  |" + "x" * 45))
        self.assertTrue(r["ok"], r["errors"])
        self.assertIn("67 characters wide", r["warnings"][0])
        self.assertFound(self.wires(("| 10:15  [[ Book ]]  |", "| 10:15  [[ Book ]]  |" + "x" * 60)), "82 characters wide")
        self.assertFound(self.wires(("| 10:15  [[ Book ]]  |", "| 10:15  [[ Book ]]  |\n" + "|\n" * 26)), "28 lines long")
        words = self.wires(("| 10:15  [[ Book ]]  |", "\n".join(["| 10:15  [[ Book ]]  |"] + ["a b c d e f g h i j k l m n o p q r s t u v w x y z"] * 19)))
        self.assertNotIn("SCREENS.md is", " ".join(words["warnings"] + words["errors"]))

    def test_defect_a_long_page_of_screens_is_not_refused_or_warned_about(self):
        r = self.wires(("### Pick", "word " * 2000 + "\n\n### Pick"))
        self.assertTrue(r["ok"], r["errors"])
        self.assertEqual([w for w in r["warnings"] if "words" in w], [])

    def test_S12_off_is_the_table_alone_and_a_risky_feature_at_light_gets_its_wireframe(self):
        table = WIRES.split("### Pick")[0]
        write(self.ux, "SCREENS.md", table)
        off = decided("light", "off", fn_book="light", fn_cancel="light")
        off["settings"]["screen-flows"]["parts"] = {"fn-book": "off", "fn-cancel": "off"}
        self.assertEqual(cux.check(self.product, self.ux, self.hashes, None, off)["errors"], [])
        risky = decided("light", fn_book="light", fn_cancel="standard")
        self.assertFound(self.wires(("| My visits | patient | the visits to come | cancel one | fn-cancel |\n", ""), at=risky), "live feature fn-cancel has no flow page")
        write(self.ux, "screens/cancel.md", CANCEL)
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM.replace("-> book |", "-> Pick a time |"))
        self.assertEqual(self.check(risky)["errors"], [])
        self.assertIn('href="SCREENS.md"', self.text("index.html"))

    def test_S12_at_light_a_feature_that_a_flow_already_shows_needs_no_second_place(self):
        for name, text in (("book", BOOK), ("cancel", CANCEL)):
            write(self.ux, "screens/%s.md" % name, text)
        write(self.ux, "DESIGN-SYSTEM.md", SYSTEM)
        self.assertEqual(self.check(self.LIGHT)["errors"], [])


if __name__ == "__main__":
    unittest.main()
