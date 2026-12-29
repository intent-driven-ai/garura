#!/usr/bin/env python3
"""S2, S5, S7, S9, S10, S14, S18 to S21, S32: a run of /specify-product, in which the product manager does the work and the command
holds the workflow. The shared tests of _shared/test_manifest_support.py for a command whose roles collect their own context run
on this command's reference/run.yaml, with a project in which the product manager interviews the person and writes a model.

    python3 test_run_manifest.py
"""
import os
import re
import sys
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import agent_brief  # noqa: E402
import test_check_product_model as model  # noqa: E402
import run_check  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleCase, RoleProject, call, write, product_choice  # noqa: E402

PRODUCT = ".garura/product/product"
INPUT = "statement-2026-12-15.md"
# the made-up finder gives each role a part of the small Phoenix context, and no choice to settle
PICKS = {"product-manager": [{"sections": ["interfaces.1"]}], "fresh-eyes-reviewer": [{"sections": ["doubt.1"]}]}


ANALYSIS = {  # what the product manager says of the clinic's first model
    "title": "patients book their own visits", "approve": "Patients book their own visits online, and the front desk stops taking calls for it.",
    "changes": [{"page": "intents/bi-1.md", "title": "Patients book their own visits", "says": "It is new."},
                {"page": "care/domain.md", "title": "Care", "says": "It is new."}, {"page": "DATA.md", "title": "What the product keeps", "says": "It is new."},
                {"page": "care/booking/capability.md", "title": "Booking", "rules": ["For patients to book visits."]},
                {"page": "care/booking/book-visit.md", "title": "Book a visit", "criteria": ["Given a free slot, when the patient books it, then the slot is theirs", "Must never: two patients hold the same slot", "Must never: a patient books without the emailed code"]}],
    "expectations": [{"id": "E1", "says": "A patient who books a free slot holds it."}],
    "context": {"today": "There is no product yet.", "sources": [{"source": "brief.md:1-7", "gave": "who books, and how"}]},
    "history": {"says": "Nothing was built before.", "not_found": "There is no code yet.", "looked": []},
    "intent": {"changes": True, "which": "bi-1", "page": "intents/bi-1.md", "words": "a patient books a visit without phoning",
               "afterwards": "a patient books a visit without phoning", "says": "The intent is new."},
    "approach": {"should": "Patients book by themselves.", "gap": "Everything is missing.", "says": "One capability with one feature.", "rests_on": []},
    "blast_radius": {"reaches": "Nothing is there that it could reach.", "tests": [], "no_tests": "There are no tests yet."},
    "assumptions": [{"number": "A1", "says": "the front desk measures its phone time", "from": "source", "rests_on": "brief.md:3"},
                    {"number": "A2", "says": "a code sent by email proves who the patient is", "from": "made up"}],
    "questions": ["Q1"]}


def question(n=1, **more):
    """An interview question, with the product manager's guess."""
    return {"decides": "product", "question": ("How will you know the booking works?", "Who books for a patient who cannot?")[n - 1],
            "propose": ("The front desk spends under an hour a day on the phone", "The front desk books for them")[n - 1],
            "why": "the brief says the desk is swamped", "matters": "nobody can tell whether it worked", "example": "a salon, a garage, a gym",
            "rests_on": "the brief, line 3", **more}


class ProductProject(RoleProject):
    """A run of /specify-product: what the person gave is kept, the product manager asks one question, then writes the model."""

    def start(self, **more):
        write(os.path.join(self.run.work, "input", INPUT), model.BRIEF)
        return super().start(**more)

    def collect(self, said, ask=None):
        call_ = self.ask(self.lead, "How is a feature page written?", work="write down what the clinic wants", project="a clinic's booking service")
        return self.work_of(said["prompt"], self.lead, [call_], {"status": "needs-person", "says": "Interview: the input names no measure of success.",
                                                                 "product": "a clinic's bookings", "ask": [ask or question()]})

    def write_files(self):
        base = model.valid_model()
        for folder, _, names in os.walk(base):
            for name in names:
                with open(os.path.join(folder, name), encoding="utf-8") as fh:
                    text = fh.read()
                write(os.path.join(PRODUCT, os.path.relpath(os.path.join(folder, name), base)), text if self.passes or name != "README.md" else "# Clinic\n")
        write(self.work + "/analysis.json", ANALYSIS)

    def done(self, settles=None, **more):
        return {"status": "done", "says": "Write mode: the model is written.", "product": "a clinic's bookings",
                "approve": "Patients book their own visits online, and the front desk stops taking calls for it.",
                "decisions": [{"decision": "A first visit is 45 minutes, as the brief says", "rests_on": [PRODUCT + "/sources/brief.md:5"]}], **more}

    def write_it(self, prompt, wake=False, **more):
        call_ = self.ask(self.lead, work="write down what the clinic wants", project="a clinic's booking service")
        self.write_files()
        return self.work_of(prompt, self.lead, [call_], self.done(**more), wake)

    def features(self, *argv, words=None):
        import features
        if words is not None:
            self.say(words)
            argv = ("--answer", words) + argv
        return call(features.main, ["answer" if words is not None else "next", "--issue-dir", self.issue, "--manifest", self.run.manifest_file, *argv])[1]

    def stages(self):
        with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
            idx = yaml.safe_load(fh)
        return {e["id"]: (str(e.get("stage") or "").split() or [None])[0] for k in ("intents", "capabilities", "features") for e in idx[k]}

    def features_page(self, words="yes"):
        """After the last page, the features of each capability, answered by name (S32)."""
        page = self.features()
        assert page["next"] == "ask", page
        self.show(page["page"])
        out = self.features(words=words)
        assert out["next"] == "go-on", out
        return page, out

    def review(self, *findings, n=1):
        text = os.path.join(COMMANDS, self.command, "reference", "review-questions.md")
        path, _ = self.brief("fresh-eyes-reviewer", "review", "--input", "the model and its sources=" + PRODUCT, "--text", text)
        call_ = self.ask("fresh-eyes-reviewer", work="find what is wrong in the product model, round %d" % n)
        return self.work_of("Read %s and do what it says." % path, "fresh-eyes-reviewer", [call_], {
            "status": "done", "says": "I read it all.", **({"findings": list(findings)} if findings else {})})

    def whole(self, rounds=1, leave_out=None):
        """Every step of a run, less the one named."""
        if leave_out == "input":
            os.remove(os.path.join(self.run.work, "input", INPUT))
        first = self.collect(self.started)
        if leave_out in ("settle", "model"):
            self.write_files()
            return
        self.write_it(self.choices()[1]["prompt"])
        for n in range(1, rounds + 1):
            if leave_out != ("review" if n == 1 else "second-review"):
                self.review(n=n)
        if leave_out != "stop":
            self.last_page()
            if leave_out != "features":
                self.features_page()
        if leave_out == "check":  # the page of an analysis runs the check itself, so it is gone only after that
            os.remove(self.run.work + "/check.json")
        if leave_out != "record":
            write(self.issue + "/evidence/%s-20261215-1200.md" % self.command, "# The run\n")
        return first


class SpecifyProductRun(RoleCase, unittest.TestCase):
    command = "specify-product"
    project_class = ProductProject
    absent = (PRODUCT + "/fn-book.md", PRODUCT + "/README.md", PRODUCT + "/_index.yaml")
    picks = PICKS
    not_here = ("map", "map-stop", "capabilities")  # the steps of a run from code, proved in test_from_code.py

    def test_S29_the_model_is_written_in_the_folder_of_the_product_named_else_kept_else_the_only_one(self):
        product_choice(self, "specify-product", "product")
        for name in ("argus", "garura"):
            os.rmdir(".garura/product/product/" + name)
        os.remove(".garura/project/issues/9/checkpoint/product.json")
        asked = run_check.choose_product(run_check.Run("specify-product", ".garura/project/issues/9"))
        self.assertEqual((asked["next"], asked["needs"]), ("ask", "product"))
        self.assertEqual(asked["default"], run_check.places.name_of(os.path.basename(os.getcwd())))
        made = run_check.choose_product(run_check.Run("specify-product", ".garura/project/issues/9"), "shop")
        self.assertEqual(made["product"], "shop")
        self.assertTrue(os.path.isdir(".garura/product/product/shop"))
        self.assertIn("--first-word", self.skill())

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_S2_an_interview_asks_one_question_at_a_time_and_goes_on_with_the_answer(self):
        p = self.project("standard")
        page = p.collect(p.started)
        self.assertEqual(page["next"], "ask")
        self.assertEqual(len(re.findall(r"(?m)^### Q\d+", page["show"])), 1)
        self.assertIn("The front desk spends under an hour a day on the phone", page["show"])
        code, out = p.choices("No: patients stop phoning in", "--change", "Q1=Patients stop phoning in to book")
        self.assertEqual((code, out["next"], out["agent"]), (0, "start", "product-manager"))
        with open(out["prompt"].split()[1], encoding="utf-8") as fh:
            brief = fh.read()
        self.assertIn("hand in `needs-person` again", brief)
        self.assertIn("An interview question", brief)  # the way of asking of reference/asking.md
        with open(re.search(r"`([^`]*to-product-manager-\d+\.json)` holds", brief)[1], encoding="utf-8") as fh:
            self.assertIn("Patients stop phoning in to book", fh.read())
        second = p.collect(out, question(2))
        self.assertEqual((second["next"], second["page"].split("/")[-2]), ("ask", "choices-2"))
        self.assertIn("Who books for a patient who cannot?", second["show"])
        self.assertIn("interview mode", self.ice("S2") + self.skill())

    def test_S20_each_start_says_its_model_and_effort(self):
        p = self.project("standard")
        self.assertEqual((p.started["agent"], p.started["model"], p.started["effort"]), ("product-manager", "opus", "medium"))
        out = (p.collect(p.started), p.choices()[1])[1]
        self.assertEqual((out["model"], out["effort"]), ("opus", "medium"))
        self.assertIn("on the `model` and at the `effort` it prints", self.skill())

    def test_S21_every_error_of_the_check_goes_to_one_new_product_manager_once_then_the_run_stops(self):
        p = self.project("standard")
        p.passes = False
        p.collect(p.started)
        out = p.write_it(p.choices()[1]["prompt"])
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "product-manager", False))
        stopped = p.fixed(out["prompt"])
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(stopped["errors"])
        self.assertIn("once in a run", self.skill())

    def test_S7_S18_S5_the_last_page_holds_every_open_question_and_names_what_its_yes_confirms_which_a_script_confirms(self):
        p = self.project("standard")
        p.collect(p.started)
        p.write_it(p.choices()[1]["prompt"])
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask")
        self.assertLessEqual(len(out["show"].split()), 600)
        self.assertIn("### Q1: How large is the late cancellation fee?", out["show"])
        self.assertIn("- Answer: none proposed, because no source backs a number", out["show"])
        self.assertNotIn("how it is built", out["show"])
        approve = out["show"].split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("It confirms no feature", approve)
        self.assertIn("- the business intent Patients book (bi-1)", approve)
        self.assertIn("- the capability Booking (cap-booking)", approve)
        self.assertNotIn("fn-book-visit", approve)
        self.assertTrue(p.last_page()["ok"])
        self.assertEqual(p.stages(), {"bi-1": "confirmed", "cap-booking": "confirmed", "fn-book-visit": "proposed"})  # S5: only what it named

    def test_S32_from_a_brief_each_capabilitys_features_come_after_the_last_page_and_only_a_named_yes_confirms_one(self):
        p = self.project("standard")
        p.collect(p.started)
        p.write_it(p.choices()[1]["prompt"])
        p.last_page()
        page = p.features()
        self.assertEqual((page["next"], page["page"].split("/")[-2]), ("ask", "features-cap-booking-1"))
        self.assertIn("- **F1 Book a visit**: A patient books a free slot with a physiotherapist, and never a slot that is taken.", page["show"])
        self.assertNotIn("test proves", page["show"])  # from a brief there is no test to speak of
        p.show(page["page"])
        out = p.features("--feature", "F1=no", words="F1: no")
        self.assertFalse(out["ok"])
        self.assertIn("only with a reason", out["plain"])
        self.assertEqual(p.stages()["fn-book-visit"], "proposed")
        out = p.features("--feature", "F1=yes", words="F1: yes")
        self.assertEqual(out["next"], "go-on")
        self.assertEqual(p.stages()["fn-book-visit"], "confirmed")
        self.assertIn("Every part of the model was confirmed or dropped by name", out["plain"])

    def test_S10_with_the_stop_off_the_interview_still_asks_and_nothing_is_confirmed(self):
        p = self.project("standard", settings={"specify-product": "off"})
        self.assertEqual(p.collect(p.started)["next"], "ask")  # S2: an interview is no stop a setting skips
        p.write_it(p.choices()[1]["prompt"])
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "go-on")
        self.assertEqual(p.features()["next"], "go-on")  # no feature page either: nobody is asked
        self.assertNotIn("confirmed", p.stages().values())

    def test_S9_the_reviewer_never_gets_what_the_product_manager_handed_in(self):
        p = self.project("standard")
        p.collect(p.started)
        p.write_it(p.choices()[1]["prompt"])
        code, out = call(agent_brief.main, ["--agent", "fresh-eyes-reviewer", "--job", "review", "--run", p.work, "--manifest", p.run.manifest_file,
                                            "--input", "the work=" + PRODUCT, "--input", "what was handed in=" + p.work + "/handed-in"])
        self.assertEqual(code, 1, out)
        self.assertIn("never receives", out["plain"])
        self.assertIn("Never pass it what the product manager handed in", self.skill())

    def test_S19_the_command_holds_the_workflow_and_names_no_skill_and_no_page(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(?:knowledge|standards)/[\w/-]+\.md")
        with open(os.path.join(HERE, "..", "reference", "run.yaml"), encoding="utf-8") as fh:
            manifest = fh.read()
        self.assertNotIn("context:", manifest)
        self.assertNotIn("context-gatherer", manifest)
        for part in ("run_check.py start --command specify-product", "handoff.py next --command specify-product", "--choices",
                     "handoff.py page --command specify-product", "stop_page.py --command specify-product",
                     "run_check.py stop --command specify-product --issue-dir <I> --answer", "run_check.py check --command specify-product --issue-dir <I> --summary",
                     "agent_brief.py --agent fresh-eyes-reviewer", "reference/review-questions.md", "no other word", "exactly as it is", "**incomplete**",
                     "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`", "--mode interview"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command specify-product [^`]*\[--depth")
        self.assertNotIn("depth.py", skill)
        self.assertIn("ask the context for what their role must know", self.ice("S19"))

    def test_S17_the_script_says_the_depth_and_no_review_runs_at_light(self):
        for level, review in (("light", "off"), ("standard", "once"), ("deep", "twice")):
            p = self.project(level)
            self.assertIn("Depth: %s" % level, p.started["depth"])
            said = p.started["settings"]["checks.fresh-review"]
            self.assertEqual(said if isinstance(said, str) else said["now"], review)
            p.close()
        self.assertIn("one script decides the settings", self.ice("S17"))

    def test_the_input_step_counts_its_first_output(self):
        """#1133: a correction kept under input/ after the review leaves the run in order: the input counts by its first file."""
        with open(os.path.join(HERE, "..", "reference", "run.yaml"), encoding="utf-8") as fh:
            step = next(s for s in yaml.safe_load(fh)["steps"] if s["id"] == "input")
        self.assertEqual(step["counts"], "first")
        p = self.project()
        p.whole()
        later = os.path.join(p.run.work, "input", "correction.md")
        write(later, "The refund limit is 30 days.\n")
        os.utime(later, (p.now(),) * 2)
        code, out = p.check()
        self.assertEqual((code, out["out_of_order"]), (0, []), out["plain"])

    def test_S14_a_run_that_skipped_a_step_is_named_in_the_ice(self):
        self.assertIn("cannot close as done", self.ice("S14"))

    def ice(self, scenario):
        with open(os.path.join(HERE, "..", "reference", "ice.md"), encoding="utf-8") as fh:
            return next(ln for ln in fh if ln.startswith("- Scenario: %s " % scenario))


if __name__ == "__main__":
    unittest.main()
