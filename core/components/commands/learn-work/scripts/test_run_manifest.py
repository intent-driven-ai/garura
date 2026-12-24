#!/usr/bin/env python3
"""S5 to S9, S11 to S16, S19 to S21: whole runs of /learn-work. Its lessons analyst collects and drafts, the context tool and a product manager
say what is worth learning, a script makes the page, and after the yes each part is written by the one whose work it is. A run that skipped a
step, or leaked an input, never closes as done. The context tool is the real one; only its model is made up.

    python3 test_run_manifest.py
"""
import json
import os
import re
import shutil
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "specify-product", "scripts"))
import collect_lessons_input  # noqa: E402
import lessons as lessons_py  # noqa: E402
import run_check  # noqa: E402
from test_check_product_model import FEATURE, valid_model  # noqa: E402
from test_lessons import DRAFT  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleProject, call, write  # noqa: E402

ROLE, MANAGER, PRODUCT = "lessons-analyst", "product-manager", ".garura/product/product"
INPUT = {"ok": True, "issues": [9], "home": 9, "evidence": [
    {"id": "E1", "kind": "file", "issue": 9, "issues": [9], "source": "commit abc", "text": "src/book.py changed", "path": "src/book.py", "line": 1},
    {"id": "E2", "kind": "fix-run", "issue": 9, "source": "fix-work", "text": "the clock was read twice"}],
         "owed": ["F2 on pull request #4, accepted by the owner until 2027-01-31: the slow query stays for now"], "problems": [], "empty": False}
LESSONS = {"lessons": [
    {"id": "L1", "goes_to": "context", "rule": "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.", "evidence": ["E1"],
     "context": {"shelf": "standards", "slug": "compare-dates-as-dates", "title": "Compare dates as dates", "draft": DRAFT}},
    {"id": "L2", "goes_to": "adr", "rule": "When the time of a visit is read, read the one clock, because two clocks disagreed.",
     "evidence": ["E2"], "adr": {"decision": "The service reads the time from one clock", "reasons": ["E2"], "alternatives": ["each part reads its own"],
                                 "affects": ["the booking interface"]}}],
    "product": [{"id": "P1", "now": "A patient moves a visit to another time.", "before": "They called the front desk.", "evidence": ["E1"]},
                {"id": "P2", "now": "Visits are kept in one file.", "evidence": ["E1"]}], "questions": []}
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
        self.assertLessEqual(len(page.split()), 600)
        for part in ("To the project's context, standards:\n- When a form takes a date, parse it", "To the product model:\n- A new feature, \"Move a visit\"",
                     "## Not learned, and why", "It only retells how the booking form was fixed.", "Nobody who books notices where visits are kept.",
                     "F2 on pull request #4", "Is the slow query still wanted for now?", "No sign-off was given"):
            self.assertIn(part, page)
        self.assertNotIn("decision record", page.lower().split("## full files")[0])
        self.assertIn("exactly as it is", self.skill())
        self.assertIn("stop_page.py --command learn-work", self.skill())

    def test_S13_a_long_page_shortens_its_lines_and_still_names_everything_the_yes_writes(self):
        """The trial on #1196 left four changes of the model behind "6 more", and a yes would have written them unseen."""
        many = ["L%d" % n for n in range(1, 13)]
        rule = "When a form of kind %s takes a date, parse it before comparing it, because a text comparison let a past date through and " + "nobody saw it " * 12
        first = LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule=rule % i, context=dict(first["context"], slug=i.lower())) for i in many]
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        said = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=lessons))
        self.assertEqual(said["next"], "go-on", said)
        p.judge()
        page = p.cli("page")[1]["show"]
        self.assertLessEqual(len(page.split()), 620)  # a link counts as its words
        for i in many + ["P1"]:
            self.assertIn("(%s)" % i, page)
        self.assertIn("each stands in full in the files below", page)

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
        p.draft(p.started["prompt"], lessons={"lessons": [], "product": [], "questions": []}, collected=empty)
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
