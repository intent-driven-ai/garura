#!/usr/bin/env python3
"""S3, S6, S10, S12 to S14, S19, S20: a run of /design-ux, in which the UX designer does the work, a script draws the screens and the
command holds the workflow. The shared tests of _shared/test_manifest_support.py for a command whose roles collect their own context run
on this command's reference/run.yaml, with a project in which the UX designer writes the sources of two flows.

    python3 test_run_manifest.py
"""
import glob
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import check_ux_design as cux  # noqa: E402
import test_build_screens as fixture  # noqa: E402
import run_check  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleCase, RoleProject, call, write, product_choice  # noqa: E402

PRODUCT, UX = ".garura/product/product", ".garura/product/ux"
PICKS = {"ux-designer": [{"sections": ["interfaces.1"]}], "fresh-eyes-reviewer": [{"sections": ["doubt.1"]}]}
QUESTIONS = """# Questions

## Q1: Does a patient see the times other patients booked?
- Proposed answer: no, only the free times
- Rests on: the feature page of booking (booking/book.md:4)
- Why it matters: a booked time would show who visits
- Example: a clinic, a salon, a garage
"""


class UxProject(RoleProject):
    """A run of /design-ux: the product model of the screens' own tests, and a UX designer who writes the sources of its flows."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        write(PRODUCT + "/_index.yaml", fixture.INDEX)
        write(PRODUCT + "/booking/capability.md", fixture.CAPABILITY)
        write(PRODUCT + "/booking/book.md", fixture.FEATURE % ("Book a visit", "  - Book a visit > the time is taken\n  - Book a visit > the name is missing\n"))
        write(PRODUCT + "/booking/cancel.md", fixture.FEATURE % ("Cancel a visit", "  - Cancel a visit > it has started\n  - Cancel a visit > it is reminded\n"))
        write(PRODUCT + "/README.md", "# The clinic: the product model\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the model")

    def level(self):
        with open(".garura/core/config.yaml", encoding="utf-8") as fh:
            found = re.search(r"(?m)^depth: (\w+)", fh.read())
        return found[1] if found else "standard"

    def write_files(self, surface=True):
        if not surface:
            write(UX + "/NO-SURFACE.md", "# No screen\n\nEvery user is another program (.garura/product/product/README.md:1).\n")
            return
        if self.level() == "light":
            write(UX + "/SCREENS.md", fixture.WIRES)
        else:
            write(UX + "/screens/book.md", fixture.BOOK if self.passes else fixture.BOOK.split("## Accessibility")[0])
            write(UX + "/screens/cancel.md", fixture.CANCEL)
            write(UX + "/DESIGN-SYSTEM.md", fixture.SYSTEM)
        write(UX + "/QUESTIONS.md", QUESTIONS)

    def drawn(self):
        """The check the UX designer runs before it hands in: it draws the screens first."""
        return call(cux.main, ["check_ux_design.py", "check", "--issue-dir", self.issue])

    def done(self, settles=None, **more):
        return {"status": "done", "says": "The screens are designed.", "product": "a clinic's bookings",
                "approve": "Patients pick a free time and book it, and see and cancel their visits, on screens you can click through.", **more}

    def write_it(self, prompt, wake=False, surface=True, **more):
        call_ = self.ask(self.lead, work="design the screens of the bookings", project="a clinic's booking service, with screens")
        self.write_files(surface)
        self.drawn()
        return self.work_of(prompt, self.lead, [call_], self.done(**more), wake)

    def review(self, *findings, n=1):
        text = os.path.join(COMMANDS, self.command, "reference", "review-questions.md")
        path, _ = self.brief("fresh-eyes-reviewer", "review", "--input", "the work=" + UX, "--input", "the contract=" + PRODUCT, "--text", text)
        call_ = self.ask("fresh-eyes-reviewer", work="find what is wrong in the screens, round %d" % n)
        return self.work_of("Read %s and do what it says." % path, "fresh-eyes-reviewer", [call_], {
            "status": "done", "says": "I read it all.", **({"findings": list(findings)} if findings else {})})

    def whole(self, rounds=1, leave_out=None):
        """Every step of a run, less the one named."""
        if leave_out in ("design", "settle"):
            self.write_files()
            self.drawn()
            return
        self.write_it(self.started["prompt"])
        for n in range(1, rounds + 1):
            if leave_out != ("review" if n == 1 else "second-review"):
                self.review(n=n)
        if leave_out != "stop":
            self.last_page()
        if leave_out != "record":
            write(self.issue + "/evidence/%s-20261215-1200.md" % self.command, "# The run\n")
        self.drawn()  # the check that closes the run
        for step, gone in (("check", self.run.work + "/check.json"), ("pages-to-open", UX + "/index.html"), ("flows", UX + "/screens/*.md"),
                           ("fingerprint", self.issue + "/checkpoint/design-ux.product-hashes.json")):
            if leave_out == step:
                for path in glob.glob(gone):
                    os.remove(path)


class DesignUxRun(RoleCase, unittest.TestCase):
    command = "design-ux"
    project_class = UxProject
    absent = (PRODUCT + "/fn-book.md",)
    picks = PICKS
    not_here = ("no-surface", "wires")  # the first is for a product with no screen, the second for the light depth

    def test_S21_the_screens_are_drawn_for_the_product_named_else_kept_else_the_only_one(self):
        product_choice(self, "design-ux", "ux")
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn("--product", fh.read())

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def ice(self, scenario):
        with open(os.path.join(HERE, "..", "reference", "ice.md"), encoding="utf-8") as fh:
            return next(ln for ln in fh if ln.startswith("- Scenario: %s " % scenario))

    def test_S19_each_start_says_its_model_and_effort(self):
        p = self.project("standard")
        self.assertEqual((p.started["next"], p.started["agent"], p.started["model"], p.started["effort"]), ("start", "ux-designer", "opus", "medium"))
        self.assertIn("on the `model` and at the `effort` it prints", self.skill())

    def test_S20_the_check_draws_the_screens_and_every_error_goes_to_one_new_ux_designer_once(self):
        p = self.project("standard")
        p.passes = False
        out = p.write_it(p.started["prompt"])
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "ux-designer", False))
        self.assertTrue(os.path.isfile(UX + "/screens/book.html"))  # drawn by the script, never by the designer
        stopped = p.fixed(out["prompt"])
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(any("Accessibility" in e or "keyboard" in e.lower() for e in stopped["errors"]), stopped["errors"])
        self.assertIn("once in a run", self.skill())

    def test_S6_S13_the_one_page_links_the_screens_with_how_to_open_them_and_holds_every_open_question(self):
        p = self.project("standard")
        p.write_it(p.started["prompt"])
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask")
        self.assertLessEqual(len(out["show"].split()), 600)
        self.assertIn("- [the screens, to click through](%s/index.html): double-click it, or type open %s/index.html" % (UX, UX), out["show"])
        self.assertIn("### Q1: Does a patient see the times other patients booked?", out["show"])
        self.assertTrue(p.last_page()["ok"])
        with open(UX + "/QUESTIONS.md", encoding="utf-8") as fh:
            self.assertIn("## Settled\n- Q1: Does a patient see the times other patients booked: no, only the free times (person, ", fh.read())
        with open(UX + "/DESIGN-SYSTEM.md", encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r"(?m)^Status: approved - \d{4}-\d{2}-\d{2}$")

    def test_S6_the_ux_designer_asks_no_person_before_the_end(self):
        p = self.project("standard")
        p.agent("ux-designer", p.started["prompt"], [("Read", {"file_path": p.started["prompt"].split()[1]}), p.ask("ux-designer")])
        p.leave_handoff("ux-designer")
        code, out = p.cli("hand-in", "--role", "ux-designer", text={"status": "needs-person", "says": "One point is open.", "ask": [{
            "decides": "product", "question": "Does a patient see booked times?", "propose": "No", "matters": "privacy", "example": "a clinic, a salon",
            "rests_on": "booking/book.md:4"}]})
        self.assertEqual(code, 1, out)
        self.assertIn("goes in `%s/QUESTIONS.md`" % UX, out["plain"])

    def test_S3_a_product_with_no_screen_gets_one_page_and_the_run_ends_there(self):
        p = self.project("standard")
        out = p.write_it(p.started["prompt"], surface=False)
        self.assertEqual(out["next"], "go-on")
        self.assertEqual(out["changed"], [UX + "/NO-SURFACE.md"])
        write(p.issue + "/evidence/design-ux-20261215-1200.md", "# The run\n")
        p.drawn()
        code, said = p.check()
        self.assertEqual((code, said["ok"]), (0, True), said)

    def test_S12_the_script_says_what_each_depth_draws_and_how_many_reviews_run(self):
        for level, flows, review in (("light", "wires", "off"), ("standard", "wireframes", "once"), ("deep", "designed", "twice")):
            p = self.project(level)
            said = {k: v if isinstance(v, str) else v["now"] for k, v in p.started["settings"].items()}
            self.assertEqual((said["screen-flows"], said["checks.fresh-review"]), (flows, review))
            p.close()
        self.assertIn("one script decides the settings", self.ice("S12"))

    def test_S10_S14_the_command_holds_the_workflow_and_names_no_skill_and_no_page(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(?:knowledge|standards)/[\w/-]+\.md")
        with open(os.path.join(HERE, "..", "reference", "run.yaml"), encoding="utf-8") as fh:
            manifest = fh.read()
        self.assertNotIn("context:", manifest)
        self.assertNotIn("context-gatherer", manifest)
        for part in ("run_check.py start --command design-ux", "handoff.py next --command design-ux", "handoff.py page --command design-ux",
                     "stop_page.py --command design-ux", "run_check.py stop --command design-ux --issue-dir <I> --answer",
                     "run_check.py check --command design-ux --issue-dir <I> --summary", "agent_brief.py --agent fresh-eyes-reviewer",
                     "reference/review-questions.md", "no other word", "exactly as it is", "**incomplete**", "`_shared/keeping-records.md`",
                     "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command design-ux [^`]*\[--depth")
        self.assertNotIn("depth.py", skill)
        self.assertIn("ask the context for what their role must know", self.ice("S14"))
        self.assertIn("cannot close as done", self.ice("S10"))


if __name__ == "__main__":
    unittest.main()
