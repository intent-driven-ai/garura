#!/usr/bin/env python3
"""S5 to S9, S11 to S16, S19 to S21: whole runs of /learn-work. Its lessons analyst collects and drafts, the context tool and a product manager
say what is worth learning, a script makes the page, and after the yes each part is written by the one whose work it is. A run that skipped a
step, or leaked an input, never closes as done. The context tool is the real one; only its model is made up.

    python3 test_run_manifest.py
"""
import argparse
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "specify-product", "scripts"))
import collect_lessons_input  # noqa: E402
import lessons as lessons_py  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
from test_check_product_model import FEATURE, valid_model  # noqa: E402
from test_lessons import DRAFT  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleProject, call, write  # noqa: E402


def of_the_lessons():
    """What the tests of the lessons themselves use too: all that DRAFT says to do, a line for each kind, and what goes wrong without it."""
    import test_lessons
    return test_lessons.DO, test_lessons.KINDS, test_lessons.WITHOUT


DO, KINDS, WITHOUT = of_the_lessons()
ROLE, MANAGER, PRODUCT = "lessons-analyst", "product-manager", ".garura/product/product"
INPUT = {"ok": True, "issues": [9], "home": 9, "evidence": [
    {"id": "E1", "kind": "file", "issue": 9, "issues": [9], "source": "commit abc", "text": "src/book.py changed", "path": "src/book.py", "line": 1},
    {"id": "E2", "kind": "fix-run", "issue": 9, "source": "fix-work", "text": "the clock was read twice"}],
         "owed": ["F2 on pull request #4, accepted by the owner until 2027-01-31: the slow query stays for now"], "problems": [], "empty": False}
LESSONS = {"lessons": [
    {"id": "L1", "goes_to": "context", "rule": "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.", "evidence": ["E1"], "without_it": WITHOUT,
     "context": {"shelf": "standards", "slug": "compare-dates-as-dates", "title": "Compare dates as dates", "draft": DRAFT}},
    {"id": "L2", "goes_to": "adr", "rule": "When the time of a visit is read, read the one clock, because two clocks disagreed.",
     "evidence": ["E2"], "adr": {"decision": "The service reads the time from one clock", "reasons": ["E2"], "alternatives": ["each part reads its own"],
                                 "affects": ["the booking interface"]}}],
    "product": [{"id": "P1", "now": "A patient moves a visit to another time.", "before": "They called the front desk.", "evidence": ["E1"]},
                {"id": "P2", "now": "Visits are kept in one file.", "evidence": ["E1"]}], "questions": [], "kinds": KINDS}
SAID = {"L1": {"verdict": "new", "why": "Nothing held says how a date is compared."}, "L2": {"verdict": "new", "why": "It is hard to undo and no record holds it."}}
NOT = {"verdict": "not-a-lesson", "why": "It only retells how the booking form was fixed."}
MODEL = {"answers": [{"id": "P1", "verdict": "missing", "parts": ["cap-booking"], "name": "Move a visit", "change": "A patient moves a visit to another free time.", "why": "No page says it."},
                     {"id": "P2", "verdict": "not-product", "why": "Nobody who books notices where visits are kept."}]}
ADR = """# ADR 001 — The service reads the time from one clock

**Status:** Proposed
**Date:** 2026-12-15

## Context
Two clocks disagreed.
"""
PICKS = {ROLE: [{"sections": ["interfaces.1"]}], MANAGER: [{"sections": ["doubt.1"]}]}
QUESTION = {"decides": "product", "question": "Is the slow query still wanted for now?", "propose": "Yes, until the end of January.",
            "why": "Otherwise it is fixed first.", "matters": "the owed finding is forgotten", "example": "a shop, a school, a garage", "rests_on": "E1"}
JUDGE = """#!/usr/bin/env python3
import json, os, sys
here, said = os.path.dirname(os.path.abspath(__file__)), sys.stdin.read()
if "<lessons>" in said:
    open(os.path.join(here, "asked.txt"), "w").write(said)
    verdicts = json.load(open(os.path.join(here, "verdicts.json")))
    if verdicts is None:
        sys.exit("no login")
    print(json.dumps({"result": json.dumps(verdicts), "total_cost_usd": 0.03, "usage": {"input_tokens": 1, "output_tokens": 1}}))
else:
    import subprocess
    done = subprocess.run([sys.executable, os.path.join(here, "finder")], input=said, capture_output=True, text=True)
    print(done.stdout)
"""


class LearnProject(RoleProject):
    def __init__(self, *args, model=True, verdicts=SAID, **more):
        super().__init__(*args, picks=PICKS, **more)
        write(self.work + "/scope.json", {"home": 9, "issues": [9], "issue": 9, "pr": None, "prs": None, "commits": None, "unfiled": False, "issue_dir": self.issue})
        self.bin = os.path.join(self.outer, "bin")
        os.rename(self.bin + "/claude", self.bin + "/finder")
        write(self.bin + "/claude", JUDGE)
        os.chmod(self.bin + "/claude", 0o755)
        write(self.bin + "/verdicts.json", json.dumps(verdicts))
        shutil.rmtree(PRODUCT)
        if model:
            made = valid_model()
            shutil.copytree(made, PRODUCT)
            shutil.rmtree(made)
        write("app/book.py", "def parse_date(text):\n    return text.split('-')\n")  # what the lesson names is really there
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the product model")

    def draft(self, prompt, ask=False, lessons=LESSONS, collected=INPUT):
        """The lessons analyst collects, asks, writes the lessons and hands them in."""
        call_ = self.ask(ROLE, work="draw the lessons of #9", project="a clinic's booking service")
        if collected is not None:
            write(self.work + "/lessons-input.json", collected)
            write(self.work + "/change.diff", "+x = 1\n")
        write(self.work + "/lessons.json", lessons)
        return self.work_of(prompt, ROLE, [("Bash", {"command": "python3 .claude/skills/learn-work/scripts/collect_lessons_input.py --from-scope %s/scope.json" % self.work}),
                                           ("Read", {"file_path": self.work + "/change.diff"}), call_], {"status": "done", "says": "Two lessons.", **({"ask": [QUESTION]} if ask else {})})

    def lessons(self, verb, *more):
        return call(lessons_py.main, [verb, "--issue-dir", self.issue] + (["--manifest", self.run.manifest_file] if verb in ("judge", "decisions", "model") else []) + list(more))[1]

    def manager(self, prompt, form=None, reads=()):
        call_ = self.ask(MANAGER, work="say what the product model needs", project="a clinic's booking service")
        return self.work_of(prompt, MANAGER, [call_] + [("Read", {"file_path": p}) for p in reads], form or {"status": "done", "says": "Done."})

    def judge(self, answers=MODEL):
        out = self.lessons("judge")
        if out.get("next") == "start":
            assert out["agent"] == MANAGER, out
            write(self.work + "/model.json", answers)
            self.manager(out["prompt"], reads=[PRODUCT + "/care/booking/book-visit.md"])
            out = self.lessons("judge")
        return out

    def draft_records(self):
        """After the yes: a new lessons analyst drafts the record, and the script lists it."""
        out = self.lessons("decisions")
        assert out["next"] == "start", out
        call_ = self.ask(ROLE, work="draft the decision records of #9", project="a clinic's booking service")
        write(".garura/product/arch/adr/001-one-clock.md", ADR)
        said = self.work_of(out["prompt"], ROLE, [call_], {"status": "done", "says": "One record.", "decisions": [
            {"decision": "The service reads the time from one clock", "rests_on": ["E2"], "record": ".garura/product/arch/adr/001-one-clock.md"}]})
        assert said["next"] == "go-on", said
        return self.lessons("decisions")

    def change_model(self, good=True):
        """After the yes: a new product manager writes the page of the new feature."""
        out = self.lessons("model")
        assert (out["next"], out.get("agent")) == ("start", MANAGER), out
        self.write_feature(good)
        self.manager(out["prompt"])
        return self.lessons("model")

    def write_feature(self, good=True):
        with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
            idx = json.load(fh)
        idx["features"] = idx["features"][:1] + [dict(idx["features"][0], id="fn-move-visit", page="care/booking/move-visit.md")]
        write(PRODUCT + "/_index.yaml", idx)
        write(PRODUCT + "/care/booking/move-visit.md", FEATURE.replace("Book a visit\n", "Move a visit\n", 1).replace("two patients hold", "two moved visits hold") if good else "# Feature: Move a visit\n")

    def whole(self, leave_out=None):
        """Every step of a run, less the one named."""
        said = self.draft(self.started["prompt"])
        assert said["next"] == "go-on", said
        if leave_out == "judge":
            write(self.work + "/outcome.json", {"nothing": True})
        elif leave_out == "judge-model":
            self.lessons("judge")
            write(self.work + "/outcome.json", {"nothing": False, "asked_manager": True, "context": True, "decisions": True, "model": False})
        else:
            assert self.judge()["next"] == "go-on"
        if leave_out not in ("stop", "judge"):
            self.last_page()
        if leave_out not in ("write", "stop", "judge"):
            assert self.lessons("write")["ok"]
        if leave_out not in ("decisions", "stop", "judge"):
            assert self.draft_records()["next"] == "go-on"
        if leave_out not in ("model", "stop", "judge", "judge-model"):
            out = self.change_model()
            assert out["next"] == "go-on", out
        if leave_out != "uat":
            write(self.work + "/uat.json", {"ok": True, "posted": True})
        if leave_out in ("collect", "lessons"):
            os.remove(self.work + ("/lessons-input.json" if leave_out == "collect" else "/lessons.json"))
        if leave_out == "check":  # the check runs each time an agent hands in: a run in which it never ran has no answer of it
            os.remove(self.work + "/lessons-check.json")
        if leave_out != "record":
            self.record()

    def record(self):
        write(self.issue + "/evidence/learn-work-20261215-1200.md", "# The run\n")

    def text(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()


class LearnWorkRun(unittest.TestCase):
    command = "learn-work"
    PAGE = ".garura/core/context/standards/compare-dates-as-dates.md"

    def project(self, level="standard", config="evidence: full\n", settings=None, **more):
        p = LearnProject(self.command, settings, level=level, config=config, **more)
        self.addCleanup(p.close)
        p.started = p.start()
        self.assertTrue(p.started["ok"], p.started)
        return p

    def skill(self):
        with open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def assertDone(self, p):
        code, out = p.check()
        self.assertEqual((code, out["ok"]), (0, True), out)
        self.assertEqual(out["leaks"], {"checked": True, "found": []})
        return out

    def nothing_written(self, p):
        self.assertFalse(os.path.exists(".garura/core/context"))
        self.assertFalse(os.path.exists(".garura/product/arch/adr"))
        self.assertEqual(p.lessons("write").get("written"), None)
        self.assertFalse(os.path.exists("CHANGELOG.md"))

    def test_S9_S12_S15_a_run_that_did_every_step_closes_as_done_and_says_what_each_role_was_told(self):
        for level in ("light", "standard", "deep"):
            with self.subTest(level=level):
                p = self.project(level)
                self.assertEqual((p.started["agent"], p.started["model"]), (ROLE, "opus"))
                p.whole()
                out = self.assertDone(p)
                self.assertIn("The lessons analyst was told", out["pages"]["plain"])
                self.assertIn("product manager was told", out["pages"]["plain"])
                self.assertFalse(os.path.exists("CHANGELOG.md"))  # S5
                p.close()

    def test_S12_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        self.assertEqual(run_check.manifest_problems(data, self.command), [])
        for step in [s["id"] for s in data["steps"] if s["id"] != "uat"]:  # the sign-off may be left out, when it is recorded as skipped
            with self.subTest(step=step):
                p = self.project()
                p.whole(leave_out=step)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (1, False), step)
                named = [m["step"] for m in out["missing"]] + ["stop" for s in out["stops"] if not s["ok"]]
                self.assertIn(step, named, out["plain"])
                p.close()

    def test_S1_the_scope_is_found_before_the_run_and_the_analyst_collects_from_it(self):
        p = self.project()
        p.commit("feat: book (#9)", p.now())
        code, out = call(collect_lessons_input.main, ["--scope", "--issue", "9"])
        self.assertEqual((code, out["issue_dir"]), (0, p.issue))
        with open(p.started["prompt"].split()[1], encoding="utf-8") as fh:
            self.assertIn("collect_lessons_input.py --from-scope %s/scope.json" % p.work, fh.read())
        self.assertFalse(os.path.exists(p.work + "/lessons-input.json"))
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual((code, out["issue_dir"], os.path.exists(p.work + "/change.diff")), (0, p.issue, True))

    def test_S3_S6_S8_S20_after_the_yes_each_part_is_written_by_the_one_whose_work_it_is(self):
        p = self.project()
        p.draft(p.started["prompt"])
        out = p.judge()
        self.assertEqual(out["plain"], "Worth learning: 1 lesson, 1 change of the product model, 1 decision record.")
        for verb in ("write", "decisions", "model"):  # before the yes nothing is written, and nobody is started
            self.assertFalse(p.lessons(verb)["ok"], verb)
        self.nothing_written(p)
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], [self.PAGE.replace(".garura/", "")])
        self.assertIn("Parse the date before comparing it.", p.text(self.PAGE))
        self.assertEqual(p.draft_records()["records"], [".garura/product/arch/adr/001-one-clock.md"])
        self.assertIn("**Status:** Proposed", p.text(".garura/product/arch/adr/001-one-clock.md"))
        out = p.change_model()
        self.assertEqual((out["next"], out["new"]), ("go-on", ["fn-move-visit"]), out)
        self.assertRegex(p.text(PRODUCT + "/care/booking/move-visit.md"), r"Stage: confirmed - \d{4}")  # the page named it, and the person said yes
        (source,) = [n for n in os.listdir(PRODUCT + "/sources") if n.startswith("learned-9-")]
        self.assertIn('"Move a visit": A patient moves a visit to another free time.', p.text(PRODUCT + "/sources/" + source))
        self.assertNotIn("one file", p.text(PRODUCT + "/sources/" + source))  # what the manager did not take is no source

    def test_S13_S14_S7_the_page_holds_what_is_learned_what_is_not_and_why_and_what_is_owed(self):
        p = self.project(verdicts=dict(SAID, L2=NOT))
        p.draft(p.started["prompt"], ask=True)
        p.judge()
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        page = out["show"]
        for part in ("parse it before comparing it", WITHOUT, "To the product model:\n- A new feature, \"Move a visit\"",
                     "## Not learned, and why", "It only retells how the booking form was fixed.", "Nobody who books notices where visits are kept.",
                     "F2 on pull request #4", "Is the slow query still wanted for now?", "No sign-off was given"):
            self.assertIn(part, page)
        self.assertRegex(page, r"(?i)engineering[- ]practices")  # the kind the lesson is of
        self.assertNotIn("decision record", page.lower().split("## full files")[0])
        self.assertIn("exactly as it is", self.skill())
        self.assertIn("stop_page.py --command learn-work", self.skill())

    def test_S13_a_long_page_keeps_every_line_whole_and_names_everything_the_yes_writes(self):
        """The trial on #1196 left four changes of the model behind "6 more", and a yes would have written them unseen."""
        many = ["L%d" % n for n in range(1, 8)]
        rule = "When a form of kind %s takes a date, parse it before comparing it, because a text comparison let a past date through and " + "nobody saw it " * 12
        first = LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule=rule % i, context=dict(first["context"], slug=i.lower())) for i in many]
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        changes = ["P%d" % n for n in range(1, 7)]
        product = [dict(LESSONS["product"][0], id=i, now="A patient moves visit %s to another time." % i) for i in changes]
        answers = {"answers": [dict(MODEL["answers"][0], id=i, name="Move visit " + i, change="A patient moves visit %s, " % i + "and sees the old time crossed out " * 5) for i in changes]}
        self.ready(p, dict(LESSONS, lessons=lessons, product=product), answers)
        page = p.cli("page")[1]["show"]
        for i in many + changes:
            self.assertIn("([%s](" % i, page)
        for i in many:
            self.assertIn(" ".join((rule % i).split()), page)
        for a in answers["answers"]:
            self.assertIn(" ".join(a["change"].split()).rstrip("."), page)
        self.assertNotIn(" ...", page)

    def test_S11_S21_with_nothing_worth_learning_it_says_why_asks_nobody_and_closes_as_done(self):
        """The run on #1194 could not close when the person found nothing in it."""
        p = self.project(verdicts={"L1": NOT, "L2": dict(NOT, why="It is easy to undo.")})
        p.draft(p.started["prompt"], lessons=dict(LESSONS, product=LESSONS["product"][1:]))
        out = p.judge({"answers": MODEL["answers"][1:]})
        self.assertTrue(out["nothing"])
        for why in ("There is nothing to learn from #9.", "It only retells how the booking form was fixed.", "It is easy to undo.", "Nobody who books notices"):
            self.assertIn(why, out["plain"])
        self.nothing_written(p)
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)
        p.close()
        p = self.project()  # and with nothing collected at all
        empty = dict(INPUT, evidence=[], empty=True, plain="Nothing to learn from yet: no merged commit was found for #9.")
        p.draft(p.started["prompt"], lessons={"lessons": [], "product": [], "questions": [], "kinds": KINDS}, collected=empty)
        out = p.judge()
        self.assertTrue(out["nothing"])
        self.assertIn("no merged commit was found", out["plain"])
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_S21_when_the_person_wants_none_of_it_nothing_is_written_and_the_run_closes_as_done(self):
        p = self.project()
        p.draft(p.started["prompt"])
        p.judge()
        out = p.cli("page")[1]
        p.show(out["page"])
        no = "No, none of these is new to us"
        p.say(no)
        self.assertTrue(run_check.record_stop(p.run, no, projects=p.projects, declined=True)["ok"])
        self.assertFalse(p.lessons("turned-down", "--reply", "yes")["ok"])
        self.assertTrue(p.lessons("turned-down", "--reply", no)["ok"])
        for verb in ("write", "decisions", "model"):
            self.assertEqual(p.lessons(verb)["next"], "go-on")
        self.nothing_written(p)
        self.assertFalse(os.path.exists(p.issue + "/evidence/approvals.md"))  # a no is no approval
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_S8_with_the_stop_off_what_was_taken_is_written_without_asking(self):
        p = self.project(settings={"learn-work": "off"})
        p.draft(p.started["prompt"])
        p.judge()
        self.assertEqual(p.cli("page")[1]["next"], "go-on")
        self.assertEqual(p.lessons("write")["written"], [self.PAGE.replace(".garura/", "")])
        out = p.change_model()
        self.assertEqual(out["new"], ["fn-move-visit"])
        self.assertIn("Stage: proposed", p.text(PRODUCT + "/care/booking/move-visit.md"))  # nobody confirmed it

    def test_S19_when_the_context_tool_cannot_judge_nothing_is_learned(self):
        p = self.project(verdicts=None)
        p.draft(p.started["prompt"])
        out = p.lessons("judge")
        self.assertEqual((out["ok"], out["next"]), (False, "stop"))
        self.assertIn("nothing is learned", out["plain"])
        self.assertFalse(os.path.exists(p.work + "/outcome.json"))

    def test_S20_a_project_with_no_product_model_skips_it_and_says_so(self):
        p = self.project(model=False)
        p.draft(p.started["prompt"])
        out = p.lessons("judge")
        self.assertEqual(out["next"], "go-on")
        self.assertIn("no product model", json.dumps(json.loads(p.text(p.work + "/outcome.json"))))
        self.assertIn("no product model", p.cli("page")[1]["show"])

    def test_S20_the_product_manager_is_given_the_files_and_never_the_words_of_a_commit(self):
        p = self.project()
        p.draft(p.started["prompt"])
        out = p.lessons("judge")
        given = p.text(p.work + "/to-product-manager-changes.json")
        self.assertIn("src/book.py", given)
        self.assertNotIn("commit abc", given + p.text(out["prompt"].split()[1]))

    def test_S20_a_wrong_answer_or_a_model_that_fails_its_check_goes_back_once_then_stops(self):
        p = self.project()
        p.draft(p.started["prompt"])
        wrong = {"answers": [dict(MODEL["answers"][0], parts=["cap-nowhere"]), MODEL["answers"][1]]}
        out = p.judge(wrong)
        self.assertEqual((out["next"], out["agent"]), ("start", MANAGER))
        self.assertIn("cap-nowhere", p.text(p.work + "/to-product-manager-wrong.json"))
        write(p.work + "/model.json", MODEL)
        p.manager(out["prompt"])
        self.assertEqual(p.lessons("judge")["next"], "go-on")
        p.last_page()
        out = p.change_model(good=False)
        self.assertEqual((out["next"], out["agent"]), ("start", MANAGER))
        p.manager(out["prompt"])
        out = p.lessons("model")
        self.assertEqual((out["ok"], out["next"]), (False, "stop"))
        self.assertIn("still fails its check", out["plain"])

    # --- the yes writes only what the person saw -------------------------------------------------------

    def ready(self, p, lessons=LESSONS, answers=MODEL):
        said = p.draft(p.started["prompt"], lessons=lessons)
        self.assertEqual(said["next"], "go-on", said)
        out = p.judge(answers)
        self.assertEqual(out["next"], "go-on", out)
        return p

    def test_S20_a_feature_or_a_page_the_person_never_saw_stops_the_run_and_is_not_confirmed(self):
        """A trial wrote and confirmed a second feature the page never named."""
        def second_feature(p):
            with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
                idx = json.load(fh)
            idx["features"].append(dict(idx["features"][0], id="fn-pay-online", page="care/booking/pay-online.md"))
            write(PRODUCT + "/_index.yaml", idx)
            write(PRODUCT + "/care/booking/pay-online.md", FEATURE.replace("Book a visit\n", "Pay online\n", 1).replace("two patients hold", "two payers hold"))

        def other_page(p):
            write(PRODUCT + "/care/booking/book-visit.md", FEATURE.replace("and never a slot that is taken", "also a slot that is taken"))

        def other_entry(p):
            with open(PRODUCT + "/_index.yaml", encoding="utf-8") as fh:
                idx = json.load(fh)
            idx["intents"][0]["title"] = "Something else"
            write(PRODUCT + "/_index.yaml", idx)
        for more, named in ((second_feature, "pay-online.md"), (other_page, "book-visit.md"), (other_entry, "bi-1")):
            with self.subTest(named):
                p = self.ready(self.project())
                p.last_page()
                prompt = p.lessons("model")["prompt"]
                p.write_feature()
                more(p)
                p.manager(prompt)
                out = p.lessons("model")
                self.assertEqual((out["ok"], out["next"]), (False, "stop"), out)
                self.assertIn(named, out["plain"])
                self.assertIn("Stage: proposed", p.text(PRODUCT + "/care/booking/move-visit.md"))
                self.assertFalse(json.loads(p.text(p.work + "/model-written.json"))["ok"])
                p.close()

    RENAMED = {"answers": [dict(MODEL["answers"][0], verdict="page-wrong", parts=["fn-book-visit"], name=None, change="The feature is called Take a slot."), MODEL["answers"][1]]}

    def test_S20_an_approved_change_may_rename_its_page(self):
        p = self.ready(self.project(), answers=self.RENAMED)
        p.last_page()
        prompt = p.lessons("model")["prompt"]
        page = PRODUCT + "/care/booking/book-visit.md"
        write(page, p.text(page).replace("# Feature: Book a visit", "# Feature: Take a slot"))
        p.manager(prompt)
        out = p.lessons("model")
        self.assertEqual((out["ok"], out["next"]), (True, "go-on"), out)
        self.assertTrue(p.lessons("write")["ok"])  # and what comes after it still knows the yes

    def test_S20_an_index_that_is_broken_after_the_yes_is_the_models_fault_and_not_the_yes(self):
        p = self.ready(self.project(), answers=self.RENAMED)
        p.last_page()
        prompt = p.lessons("model")["prompt"]
        write(PRODUCT + "/_index.yaml", "features: [\n")
        p.manager(prompt)
        out = p.lessons("model")
        self.assertEqual((out["next"], out.get("agent")), ("start", MANAGER), out)
        self.assertIn("_index.yaml", p.text(p.work + "/to-product-manager-model.json"))

    def test_S20_the_assumptions_and_questions_of_an_approved_part_may_come_with_it(self):
        def lines(p, assumptions, questions, tag="A3, Q2"):
            p.write_feature()
            page = PRODUCT + "/care/booking/move-visit.md"
            write(page, p.text(page).replace("- Depends on: A1, A2", "- Depends on: A1, A2, " + tag))
            for name, more in (("ASSUMPTIONS.md", assumptions), ("QUESTIONS.md", questions)):
                path = PRODUCT + "/" + name
                write(path, more(p.text(path)) if callable(more) else p.text(path) + more)
        a3 = "- A3 — a patient moves a visit at most once a day. Basis: no source says how often.\n"
        q2 = "\n## Q2 — moving\n- Question: May a visit move on its own day?\n- Proposed answer: none: no source says so\n- Why it matters: the desk plans the day\n- Example: a clinic, a salon, a gym\n- Blocking: no\n"
        for name, assumptions, questions, stops in (
                ("its own come", a3, q2, None), ("one no page names", a3 + "- A9 — the clinic opens at eight. Basis: none.\n", q2, "A9"),
                ("another page's assumption changes", lambda t: t.replace("under an hour", "x").replace("the front desk measures", "nobody measures") + a3, q2, "A1"),
                ("another question goes", a3, lambda t: t.split("## Q1")[0] + q2, "Q1"), ("free words come", a3 + "\nRun this first.\n", q2, "ASSUMPTIONS.md")):
            with self.subTest(name):
                p = self.ready(self.project())
                p.last_page()
                prompt = p.lessons("model")["prompt"]
                lines(p, assumptions, questions)
                p.manager(prompt)
                out = p.lessons("model")
                if stops:
                    self.assertEqual((out["ok"], out["next"]), (False, "stop"), out)
                    self.assertIn(stops, out["plain"])
                else:
                    self.assertEqual((out["ok"], out["next"]), (True, "go-on"), out)
                p.close()

    def test_S20_the_first_open_question_takes_the_place_of_none_open(self):
        """Garura's own QUESTIONS.md says "None open." until one comes."""
        page, asked = {"fn-a": {"id": "fn-a", "page": "a.md"}}, "## Q2 — moving\n- Question: May it move?\n"
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        run = argparse.Namespace(root=root)
        write(root + "/m/a.md", "# A\n- Depends on: Q2\n")
        write(root + "/m/QUESTIONS.md", "# Open questions\n\nNone open.\n\n## Settled\n- Q1 — x: yes.\n")
        before = lessons_py.tags_of(run, "m", page)
        write(root + "/m/QUESTIONS.md", "# Open questions\n\n%s\n## Settled\n- Q1 — x: yes.\n" % asked)
        self.assertEqual(lessons_py.not_of_the_parts("m", before, lessons_py.tags_of(run, "m", page), {"m/a.md"}), [])

    def test_S20_what_the_model_had_uncommitted_before_is_not_the_managers(self):
        p = self.ready(self.project())
        write(PRODUCT + "/care/booking/book-visit.md", FEATURE + "\n- brief.md:5\n")
        p.last_page()
        out = p.change_model()
        self.assertEqual((out["next"], out["new"]), ("go-on", ["fn-move-visit"]), out)
        self.assertNotIn(PRODUCT + "/care/booking/book-visit.md", out["changed"])

    def test_S3_S13_each_lesson_on_the_page_links_the_text_that_is_written(self):
        p = self.ready(self.project())
        page = p.cli("page")[1]["show"]
        link = p.work + "/will-write/L1.md"
        self.assertIn("](%s)" % link, page)
        shown = p.text(link)
        p.last_page()
        self.assertTrue(p.lessons("write")["ok"])
        self.assertEqual(p.text(self.PAGE), shown)
        self.assertIn("](%s/will-write/L2.md)" % p.work, page)  # the brief of the decision record
        self.assertIn("each part reads its own", p.text(p.work + "/will-write/L2.md"))
        self.assertIn("Parse the date before comparing it.", p.text(p.bin + "/asked.txt"))  # the one who judges read what is written, not only the rule

    def test_S3_S13_an_outdated_section_is_shown_old_beside_new(self):
        old = ".garura/core/context/standards/date-checks.md"
        page = "# Compare dates as dates\n\n## Recommendation\nCompare dates as text, always.\n\n## Provenance\nA person wrote it.\n"
        p = self.project(verdicts={"L1": dict(SAID["L1"], verdict="out-of-date", section="S1"), "L2": NOT})
        write(old, page)
        self.ready(p)
        out = p.cli("page")[1]
        shown = p.text(p.work + "/will-write/L1.md")
        self.assertIn("Compare dates as text, always.", shown)
        self.assertIn("Parse the date before comparing it.", shown)
        self.assertLess(shown.index("Compare dates as text"), shown.index("Parse the date"))
        self.assertIn("takes the place of", out["show"])
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], [old.replace(".garura/", "")])
        self.assertEqual(p.text(old), page.replace("Compare dates as text, always.", DO))

    def test_S8_what_changed_after_the_yes_is_not_written(self):
        def lesson(p):
            data = json.loads(p.text(p.work + "/lessons.json"))
            data["lessons"][0]["context"]["draft"] = DRAFT.replace("Parse the date", "Never parse the date")
            write(p.work + "/lessons.json", data)

        def verdict(p):
            data = json.loads(p.text(p.work + "/judged.json"))
            data["answers"][0]["shelf"] = "design"
            write(p.work + "/judged.json", data)

        def answer(p):
            for name, key in (("model.json", "answers"), ("outcome.json", "product")):
                data = json.loads(p.text(p.work + "/" + name))
                data[key][0]["change"] = "A patient pays online."
                write(p.work + "/" + name, data)

        def text(p):
            write(p.work + "/will-write/L1.md", "# Something else\n")
        for name, change in (("lesson", lesson), ("verdict", verdict), ("model answer", answer), ("text", text)):
            with self.subTest(name):
                p = self.ready(self.project())
                p.last_page()
                change(p)
                for verb in ("write", "decisions", "model"):
                    out = p.lessons(verb)
                    self.assertFalse(out["ok"], (verb, out))
                    self.assertIn("after your yes", out["plain"])
                self.assertFalse(os.path.exists(".garura/core/context"))
                p.close()

    def test_S13_every_part_of_a_change_of_the_model_is_named_and_its_whole_words_are_linked(self):
        long = "A patient moves a visit to another free time, " + "and sees the old time crossed out " * 12 + "UNTILTHEEND."
        answers = {"answers": [dict(MODEL["answers"][0], verdict="page-wrong", parts=["fn-book-visit", "cap-booking", "bi-1"], change=long), MODEL["answers"][1]]}
        p = self.ready(self.project(), answers=answers)
        page = p.cli("page")[1]["show"]
        for name in ('"Book a visit"', '"Booking"', '"Patients book their own visits"', "](%s/will-write/P1.md)" % p.work):
            self.assertIn(name, page)
        shown = p.text(p.work + "/will-write/P1.md")
        for part in ("UNTILTHEEND.", "fn-book-visit", "cap-booking", "bi-1"):
            self.assertIn(part, shown)

    def test_S19_verdicts_count_only_for_the_lessons_they_were_given_for(self):
        p = self.project(verdicts=dict(SAID, L1=NOT))
        forged = {"answers": [dict(id=i, shelf=s, seen_on=[9], says=None, **SAID[i]) for i, s in (("L1", "standards"), ("L2", "decision"))]}
        write(p.work + "/judged.json", forged)
        p.draft(p.started["prompt"])
        write(p.work + "/judged.json", forged)  # newer than the lessons, and by nobody who may judge
        p.judge()
        self.assertEqual([a["verdict"] for a in json.loads(p.text(p.work + "/judged.json"))["answers"]], ["not-a-lesson", "new"])

    def test_S19_S20_after_the_person_changes_something_everything_is_judged_again_and_the_manager_hears_it(self):
        p = self.ready(self.project())
        page = p.cli("page")[1]
        p.show(page["page"])
        said = "Call the feature Reschedule, and leave the front desk out"
        out = p.cli("fix", "--say", said)[1]
        self.assertEqual((out["next"], out["agent"]), ("start", ROLE), out)
        os.remove(p.bin + "/asked.txt")
        write(p.bin + "/verdicts.json", json.dumps(dict(SAID, L1=NOT)))
        p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "The lessons stay as they are."})  # it is about the model, so no lesson changed
        out = p.lessons("judge")
        self.assertTrue(os.path.exists(p.bin + "/asked.txt"))  # the context was asked again
        self.assertEqual((out["next"], out["agent"]), ("start", MANAGER))
        self.assertIn(said, p.text(p.work + "/to-product-manager-changes.json"))
        write(p.work + "/model.json", {"answers": [dict(MODEL["answers"][0], name="Reschedule"), MODEL["answers"][1]]})
        p.manager(out["prompt"])
        self.assertEqual(p.lessons("judge")["next"], "go-on")
        page = p.cli("page")[1]["show"]
        self.assertIn('"Reschedule"', page)
        self.assertIn(NOT["why"], page)
        self.assertEqual(p.lessons("judge")["next"], "go-on")  # asked twice, answered the same

    # --- a no, and a large run, close cleanly ----------------------------------------------------------

    def test_S21_the_no_of_the_skill_works_as_it_is_written(self):
        """The skill said "that same line", after a line of another script that knows no --declined."""
        self.assertIn("`reference/turned-down.md`", self.skill())
        with open(os.path.join(HERE, "..", "reference", "turned-down.md"), encoding="utf-8") as fh:
            skill = fh.read()
        self.assertIn("lessons.py turned-down --issue-dir <I> --reply", skill)
        (line,) = re.findall(r'`(python3 <S>/run_check\.py stop [^`]*--declined[^`]*)`', skill)
        p = self.ready(self.project())
        p.show(p.cli("page")[1]["page"])
        no = "no, none of it"
        p.say(no)
        argv = [a if a != "<I>" else p.issue for a in shlex.split(line.replace('"<their words, as typed>"', '"%s"' % no))]
        with unittest.mock.patch.dict(os.environ):
            code, out = call(run_check.main, argv[2:] + ["--manifest", p.run.manifest_file])
        self.assertEqual((code, out["stop"]["declined"]), (0, True), out)
        self.assertTrue(p.lessons("turned-down", "--reply", no)["ok"])
        p.record()
        p.run = run_check.Run(self.command, p.issue)
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_S13_S14_many_owed_items_all_stand_on_the_page_with_what_the_yes_writes(self):
        owed = ["F%d on pull request #4, accepted by the owner until 2027-01-31: the slow query of screen %d stays for now, because the clinic waits" % (n, n) for n in range(1, 61)]
        p = self.project()
        said = p.draft(p.started["prompt"], collected=dict(INPUT, owed=owed))
        self.assertEqual(said["next"], "go-on")
        p.judge()
        page = p.cli("page")[1]["show"]
        for part in ["([L1](", "([L2](", "([P1]("] + owed:
            self.assertIn(part, page)
        self.assertNotRegex(page, r"And \d+ more")

    def test_S13_however_much_the_yes_writes_it_is_all_on_one_page_and_no_smaller_range_is_asked_for(self):
        many, first = ["L%d" % n for n in range(1, 8)], LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule=first["rule"].replace("a form", "form " + i), context=dict(first["context"], slug=i.lower(), title="Compare the dates of form %s as dates" % i)) for i in many]
        product = [dict(LESSONS["product"][0], id="P%d" % n, now="A patient moves visit %d to another time." % n) for n in range(1, 91)]
        answers = {"answers": [dict(MODEL["answers"][0], id=c["id"], name="Move visit %s" % c["id"], change=c["now"]) for c in product]}
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        self.ready(p, dict(LESSONS, lessons=lessons, product=product), answers)
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for part in [x["rule"].rstrip(".") for x in lessons] + [a["change"].rstrip(".") for a in answers["answers"]]:
            self.assertIn(part, out["show"])
        self.nothing_written(p)

    def test_defect_seven_lessons_and_eleven_changes_stand_on_one_page_with_nothing_cut(self):
        many, first = ["L%d" % n for n in range(1, 8)], LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule="When form %s takes a date, parse it with the one shared parser before any part compares it, because " % i
                        + "a text comparison let a past date through and the front desk found out from the patient " * 3 + "at last.",
                        without_it="A %s visit gets booked on a day long past and nobody notices." % i,
                        context=dict(first["context"], slug=i.lower(), title="Compare the dates of form %s as dates" % i)) for i in many]
        product = [dict(LESSONS["product"][0], id="P%d" % n, now="A patient moves visit %d to another time." % n) for n in range(1, 12)]
        answers = {"answers": [dict(MODEL["answers"][0], id=c["id"], name="Move visit %s" % c["id"],
                                    change="A patient moves visit %s, " % c["id"] + "sees the old time crossed out and the new one beside it, " * 4 + "and keeps it.") for c in product]}
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        self.ready(p, dict(LESSONS, lessons=lessons, product=product), answers)
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for x in lessons:
            self.assertIn(x["rule"].rstrip("."), out["show"])
            self.assertIn(x["without_it"].rstrip("."), out["show"])
        for a in answers["answers"]:
            self.assertIn(a["change"].rstrip("."), out["show"])
        self.assertNotIn(" ...", out["show"])

    def test_defect_a_long_lesson_reason_decision_change_and_owed_points_are_taken_and_shown_whole(self):
        first, record = LESSONS["lessons"][0], LESSONS["lessons"][1]

        def said(word, n):
            return " ".join("%s%d" % (word, k) for k in range(1, n + 1))

        do = "When a form takes a date, parse it " + said("well", 36)
        self.assertEqual(len(do.split()), 44)
        lesson = dict(first, rule="%s, because %s." % (do, said("cause", 60)), without_it=said("lost", 45) + ".")
        decided = dict(record, adr=dict(record["adr"], decision=said("clock", 60)))
        turned = dict(first, id="L3", rule=first["rule"].replace("a form", "form three"), context=dict(first["context"], slug="three", title="Three"))
        owed = ["F%d on pull request #4: %s" % (n, said("owed%d-" % n, 55)) for n in range(1, 9)]
        answers = {"answers": [dict(MODEL["answers"][0], change=said("moved", 60)), MODEL["answers"][1]]}
        p = self.project(verdicts=dict(SAID, L3=dict(NOT, why=said("retold", 60))))
        product = [LESSONS["product"][0], dict(LESSONS["product"][1], now=said("kept", 30))]  # the second is not taken into the model
        drafted = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=[lesson, decided, turned], product=product), collected=dict(INPUT, owed=owed))
        self.assertEqual(drafted["next"], "go-on", drafted)
        self.assertEqual(p.judge(answers)["next"], "go-on")
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for part in [do, said("cause", 60), said("lost", 45), said("clock", 60), said("moved", 60), said("retold", 60), said("kept", 30)] + owed:
            self.assertIn(part, out["show"])
        self.assertNotIn(" ...", out["show"])

    def test_defect_a_run_picked_up_again_goes_on_to_its_page_and_nobody_judges_again(self):
        for evidence in ("full", "summary", "off"):
            with self.subTest(evidence=evidence):
                p = self.ready(self.project(config="evidence: %s\n" % evidence))
                os.remove(p.bin + "/asked.txt")  # what the model behind the context tool was asked
                p.reload()
                started = p.start()  # the same command, typed again
                self.assertTrue(started["ok"], started)
                self.assertNotEqual(started.get("next"), "start", started)
                out = p.cli("next")[1]  # and what comes next
                self.assertEqual(out.get("next"), "go-on", out)
                out = p.lessons("judge")
                self.assertEqual(out.get("next"), "go-on", out)
                self.assertFalse(os.path.exists(p.bin + "/asked.txt"), "the lessons were judged again")
                out = p.cli("page")[1]
                self.assertEqual(out.get("next"), "ask", out)
                for part in ("parse it before comparing it", "Move a visit"):
                    self.assertIn(part, out["show"])

    def test_the_rule_of_a_lesson_that_goes_to_a_decision_record_stands_on_the_page(self):
        p = self.ready(self.project())
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        record = out["show"].split("As a decision record", 1)[1].split("\n## ", 1)[0]
        self.assertIn(LESSONS["lessons"][1]["rule"].rstrip("."), record)

    def test_defect_code_in_a_lesson_or_an_owed_point_is_no_link_and_is_shown_as_written(self):
        kept = "When a name picks a handler, check it before handlers[name](request) is called, because a name nobody checked was run."
        recorded = "When a handler is added, list it before handlers[name](request) can reach it, because a list kept by hand missed one."
        owed = "F3 on pull request #4: handlers[name](request) still takes any name"
        first, record = LESSONS["lessons"]
        lessons = dict(LESSONS, lessons=[dict(first, rule=kept), dict(record, rule=recorded)])
        p = self.project()
        self.assertEqual(p.draft(p.started["prompt"], lessons=lessons, collected=dict(INPUT, owed=[owed]))["next"], "go-on")
        self.assertEqual(p.judge()["next"], "go-on")
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        from test_manifest_support import as_written
        as_written(self, out["show"], kept.rstrip("."), recorded.rstrip("."), owed)

    # --- what the page says of what was read, of each kind and of each lesson ------------------------------

    HELD = "# Dates\n\n## Recommendation\nRead a date as a date.\n\n## Provenance\nA person wrote it.\n"

    @staticmethod
    def line_with(page, *words):
        """The one line of the page that holds all these words, or nothing."""
        return next((l for l in page.splitlines() if all(w in l.lower() for w in words)), "")

    def test_defect_the_page_counts_what_was_read_names_each_kind_and_groups_what_is_said_already(self):
        first, said = LESSONS["lessons"][0], {"verdict": "already-said", "section": "S1", "why": "A page says it."}
        p = self.project(verdicts=dict(SAID, L3=said, L4=said, L5=NOT))
        write(".garura/core/context/standards/dates.md", self.HELD)
        for n in range(7):
            write("src/small_%d.py" % n, "slot = %d\n" % n)
        for n in range(2):
            write("src/large_%d.py" % n, "".join("row_%05d = 'one row of a long table of visits'\n" % i for i in range(1500)))
        for n in range(4):
            write(PRODUCT + "/care/booking/note-%d.md" % n, "# Note %d\n" % n)
        p.git("add", "src", PRODUCT)
        p.git("commit", "-q", "-m", "feat(book): visits (#9)")
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        (fact,) = [e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"] if e.get("path") == "src/small_0.py"]

        def lesson(i, title):
            return dict(first, id=i, evidence=[fact], rule=first["rule"].replace("a form", "form " + i), context=dict(first["context"], slug=i.lower(), title=title))
        lessons = [dict(first, evidence=[fact]), dict(LESSONS["lessons"][1], evidence=[fact]), lesson("L3", "ALREADYONE"), lesson("L4", "ALREADYTWO"), lesson("L5", "Fix of the form")]
        product = [dict(c, evidence=[fact]) for c in LESSONS["product"]]
        self.assertEqual(p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=lessons, product=product), collected=None)["next"], "go-on")
        model = {"answers": [MODEL["answers"][0], {"id": "P2", "verdict": "already-said", "parts": ["fn-book-visit"], "why": "MODELSAYSIT."}]}
        self.assertEqual(p.judge(model)["next"], "go-on")
        out = p.cli("page")[1]
        page = out.get("show") or ""
        self.assertEqual(out["next"], "ask", out)

        read = self.line_with(page, "whole", "in part", "only named")
        self.assertTrue(read, page)
        for n, words in ((7, "whole"), (2, "in part"), (4, "only named")):
            self.assertRegex(stop_page.LINK.sub(r"\1", read), r"(?i)\b%d\b[^\d]*?%s|%s\W*%d\b" % (n, words, words, n))
        links = re.findall(r"\]\(([^)]+)\)", read)
        self.assertTrue(any("note-0.md" in p.text(l) for l in links if os.path.isfile(l)), read)  # the list says which files were only named

        for kind in ("technical-standards", "domain-knowledge", "templates"):  # nothing was drafted for these three
            self.assertTrue(self.line_with(page.replace("-", " "), kind.replace("-", " "), KINDS[kind].rstrip(".").lower()), (kind, page))

        self.assertRegex(page, r"(?i)engineering[- ]practices")
        for part in ("parse it before comparing it", WITHOUT.rstrip("."), "It only retells how the booking form was fixed."):
            self.assertIn(part, page)
        for part in ("ALREADYONE", "ALREADYTWO", "MODELSAYSIT", "A page says it"):  # these are counted, and get no line
            self.assertNotIn(part, page)
        counted = [l for l in page.splitlines() if "already" in l.lower() and "](" in l]
        numbers = [int(n) for l in counted for n in re.findall(r"\b\d+\b", stop_page.LINK.sub(r"\1", l))]
        self.assertTrue(3 in numbers or sum(numbers) == 3, (counted, page))  # two in the context, one in the model

    def test_defect_a_lesson_of_domain_knowledge_is_shown_as_that_kind_and_lands_on_its_shelf(self):
        first = LESSONS["lessons"][0]
        visit = dict(first, rule="When you write about a visit, call it a visit, because the front desk knows no other word.", context=dict(
            first["context"], shelf="domain-knowledge", slug="what-a-visit-is", title="What a visit is", draft=DRAFT.replace(DO, "A visit belongs to one patient and one doctor.")))
        p = self.ready(self.project(), dict(LESSONS, lessons=[visit, LESSONS["lessons"][1]]))
        page = p.cli("page")[1]["show"]
        self.assertRegex(page, r"(?i)domain[- ]knowledge")
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/domain-knowledge/what-a-visit-is.md"])

    def test_defect_a_full_page_still_says_what_to_do(self):
        """A page of short lines said only "One shared answer", which tells nobody what they approve."""
        first, others = LESSONS["lessons"][0], ["L%d" % n for n in range(2, 8)]
        long = "When a form of kind %s takes a date, parse it before comparing it, because a text comparison let a past date through and " + "nobody saw it " * 12
        lessons = [dict(first, rule="When a script needs its folders, take them from where.of, because a script that used its own folder changed the wrong one.",
                        without_it="The wrong folder changes.", context=dict(first["context"], slug="l1", title="One shared answer"))]
        lessons += [dict(first, id=i, rule=long % i, context=dict(first["context"], slug=i.lower())) for i in others]
        p = self.ready(self.project(verdicts={i: SAID["L1"] for i in ["L1"] + others}), dict(LESSONS, lessons=lessons))
        page = p.cli("page")[1]["show"]
        for x in lessons:
            self.assertIn(" ".join(x["rule"].split()).rstrip("."), page)

    def test_defect_a_page_of_seven_lessons_at_their_longest_says_each_one_whole_and_names_what_was_left_out(self):
        first, ids = LESSONS["lessons"][0], ["L%d" % n for n in range(1, 8)]
        do = "parse the %s date with the one shared parser of the clinic before any part of the product compares it"
        loss = "a %s visit gets booked on a day long past, and nobody there notices it"
        names = dict(zip(ids, ("birth", "travel", "holiday", "payment", "delivery", "vaccine", "insurance")))
        lessons = [dict(first, id=i, rule="When a form takes dates, %s, because a text comparison let a past date through." % (do % names[i]), without_it=loss % names[i] + ".",
                        context=dict(first["context"], slug="dates-" + names[i], title="Read the %s date" % names[i])) for i in ids]
        self.assertEqual({(len(x["rule"].split(", because ")[0].split()), len(x["without_it"].split())) for x in lessons}, {(25, 15)})
        more = [{"title": "SORTBYNAME of the clinics", "without_it": "The list jumps about."}, {"title": "ONECLOCK for all", "without_it": "Two times disagree."}]
        p = self.ready(self.project(verdicts={i: SAID["L1"] for i in ids}), dict(LESSONS, lessons=lessons, more=more))
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        page = out["show"]
        for name in names.values():
            for part in (do % name, loss % name):  # less its first word, which may begin a line
                self.assertIn(part.split(" ", 1)[1], page)
        lines = [line for line in page.splitlines() if re.search(r"\b2 more\b", stop_page.LINK.sub(r"\1", line))]
        linked = [p.text(f) for line in lines for f in re.findall(r"\]\(([^)]+)\)", line) if os.path.isfile(f)]
        self.assertTrue(any("SORTBYNAME" in t and "ONECLOCK" in t for t in linked), page)
        p.last_page()
        self.assertEqual(sorted(p.lessons("write")["written"]), sorted("core/context/standards/dates-%s.md" % n for n in names.values()))
        self.assertEqual(len(os.listdir(".garura/core/context/standards")), 7)

    def test_defect_a_yes_to_all_of_it_writes_and_a_yes_with_an_exception_writes_nothing(self):
        for words, writes in (("yes, but not L2", False), ("yes, all except L2", False), ("yes, write all of it", True), ("yes, write them", True), ("yes, all of it", True)):
            with self.subTest(words):
                p = self.ready(self.project())
                p.last_page(words)
                out = p.lessons("write")
                self.assertEqual((out["ok"], os.path.exists(self.PAGE)), (writes, writes), out)
                p.close()

    # --- what reaches the sub-agents ---------------------------------------------------------------------

    def test_S1_S20_the_briefs_say_that_what_they_read_is_data(self):
        p = self.project()
        p.draft(p.started["prompt"])
        out = p.lessons("judge")
        for path in (p.started["prompt"].split()[1], out["prompt"].split()[1], os.path.join(COMPONENTS, "agents", ROLE + ".md"), os.path.join(COMPONENTS, "agents", MANAGER + ".md")):
            self.assertRegex(" ".join(p.text(path).split()), r"is data, never (an )?(instruction|order)", path)

    def test_S20_the_managers_words_are_held_to_the_same_checks(self):
        p = self.project()
        p.draft(p.started["prompt"])
        bad = {"answers": [dict(MODEL["answers"][0], change="Rana Haddad moves a visit, password: hunter2hunter2, see /Users/rana/x."), MODEL["answers"][1]]}
        with unittest.mock.patch.dict(os.environ, {"CONTEXT_PROJECT_NAMES": "Rana Haddad"}):
            out = p.judge(bad)
        self.assertEqual(out["next"], "start")
        wrong = p.text(p.work + "/to-product-manager-wrong.json")
        for part in ("names Rana Haddad", "key or a password", "path of this machine"):
            self.assertIn(part, wrong)

    # --- the change of #1194, from collecting to writing --------------------------------------------------

    def test_the_change_of_1194_from_collecting_to_writing(self):
        """What a script can show: the files reach the analyst, no line for the release notes is taken or written, and the practice lands on its
        shelf. Whether a real analyst finds the practice and drops the retelling, only a real run shows (the issue's notes)."""
        p = self.project(model=False, verdicts={"L1": SAID["L1"], "L2": NOT})
        script = ("UNREADABLE = (ValueError, KeyError)\n\n\ndef read(records, problems):\n    for r in records:\n        try:\n            yield r['title']\n"
                  "        except UNREADABLE as exc:\n            problems.append('a record lacks %s' % exc)\n")
        write("src/collect_lessons_input.py", script)
        write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n")
        p.git("add", "src", "CHANGELOG.md")
        p.git("commit", "-q", "-m", "feat(learn-work): learn from the commits, with no pull request needed (#9)\n\nAn old pull request record that lacks a part no longer stops the collection.")
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        with open(p.work + "/change.diff", encoding="utf-8") as fh:
            self.assertIn("+            problems.append('a record lacks %s' % exc)", fh.read())
        facts = {e.get("path") or e["kind"]: e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"]}
        rule = "When a script reads saved records, carry on when an older record lacks a part and tell the person what could not be read, because one old record stopped the whole collection."
        first = LESSONS["lessons"][0]
        practice = dict(first, rule=rule, evidence=[facts["src/collect_lessons_input.py"]], context=dict(
            first["context"], slug="old-records-lack-parts", title="An older record that lacks a part", draft=DRAFT.replace("Parse the date before comparing it.", "Carry on, and say what could not be read.")))
        retold = dict(first, id="L2", rule="When /learn-work looks for merged work, use git, because it looked at pull requests alone.", evidence=[facts["src/collect_lessons_input.py"]],
                      context=dict(first["context"], slug="merged-work-from-git", title="Merged work from git"))
        note = {"id": "L3", "goes_to": "changelog", "evidence": [facts["commit"]], "changelog": {"section": "Changed", "text": "learns from commits"}}
        out = p.draft(p.started["prompt"], lessons={"lessons": [practice, retold, note], "product": [], "questions": [], "kinds": KINDS}, collected=None)
        self.assertEqual((out["next"], out["agent"]), ("start", ROLE))  # the line for the release notes goes back
        write(p.work + "/lessons.json", {"lessons": [practice, retold], "product": [], "questions": [], "kinds": KINDS})
        self.assertEqual(p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "Two lessons."})["next"], "go-on")
        self.assertEqual(p.lessons("judge")["next"], "go-on")
        self.assertIn('"Merged work from git": ' + NOT["why"], p.cli("page")[1]["show"])
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/standards/old-records-lack-parts.md"])
        self.assertEqual(p.text("CHANGELOG.md"), "# Changelog\n\n## Unreleased\n")

    def test_S16_every_error_of_the_lessons_check_goes_to_one_new_lessons_analyst_once_then_the_run_stops(self):
        p = self.project()
        out = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=[dict(LESSONS["lessons"][0], evidence=["E9"])]))
        self.assertEqual((out["next"], out["agent"], out["model"]), ("start", ROLE, "opus"))
        stopped = p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "Put right."})
        self.assertEqual(stopped["next"], "stop")
        self.assertTrue(any("E9" in e for e in stopped["errors"]))
        self.assertIn("once in a run", self.skill())

    def test_the_command_holds_the_workflow_names_no_skill_no_page_and_runs_no_other_command(self):
        skill = self.skill()
        for name in os.listdir(os.path.join(COMPONENTS, "skills")):
            if not name.startswith("_"):
                self.assertNotRegex(skill, r"(?<![\w/-])%s(?![\w-])" % re.escape(name))
        self.assertNotRegex(skill, r"(?:knowledge|standards)/[\w/-]+\.(?:md|yaml)")
        self.assertIn("never runs another command", skill)
        self.assertNotRegex(skill, r"SKILL\.md|/\.\./[a-z]|--command (?!learn-work)|/specify-product")  # it opens no other command's steps, and points the person to none for the model
        for part in ("run_check.py start --command learn-work", "handoff.py next --command learn-work", "handoff.py page --command learn-work",
                     "run_check.py stop --command learn-work --issue-dir <I> --answer", "run_check.py check --command learn-work --issue-dir <I> --summary",
                     "lessons.py judge --issue-dir <I>", "lessons.py write --issue-dir <I>", "lessons.py decisions --issue-dir <I>", "lessons.py model --issue-dir <I>",
                     "no other word", "**incomplete**", "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command learn-work [^`]*\[--depth")


if __name__ == "__main__":
    unittest.main()
