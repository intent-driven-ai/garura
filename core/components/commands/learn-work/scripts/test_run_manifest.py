#!/usr/bin/env python3
"""Whole runs of /learn-work, with S1 and S2, what is expected of it, first. Its tech lead collects and drafts, the context tool says what is
worth learning, a script makes the page, and after the yes each part is written by the one whose work it is. A run that skipped a
step, or leaked an input, never closes as done. The context tool is the real one; only its model is made up.

    python3 test_run_manifest.py
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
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
from test_check_product_model import valid_model  # noqa: E402
from test_lessons import DRAFT  # noqa: E402
from test_manifest_support import COMMANDS, COMPONENTS, RoleProject, call, write  # noqa: E402


def of_the_lessons():
    """What the tests of the lessons themselves use too: all that DRAFT says to do, a line for each kind, and what goes wrong without it."""
    import test_lessons
    return test_lessons.DO, test_lessons.KINDS, test_lessons.WITHOUT, test_lessons.CODE, test_lessons.LEARNING, test_lessons.WHY_KIND


DO, KINDS, WITHOUT, CODE, LEARNING, WHY_KIND = of_the_lessons()
ROLE, PRODUCT = "tech-lead", ".garura/product/product"
INPUT = {"ok": True, "issues": [9], "finished": [9], "home": 9, "evidence": [
    {"id": "E1", "kind": "file", "issue": 9, "issues": [9], "source": "commit abc", "text": "src/book.py changed", "path": "src/book.py", "line": 1},
    {"id": "E2", "kind": "fix-run", "issue": 9, "source": "fix-work", "text": "the clock was read twice"}],
         "owed": ["F2 on pull request #4, accepted by the owner until 2027-01-31: the slow query stays for now"], "problems": [], "empty": False}
LESSONS = {"lessons": [
    {"id": "L1", "goes_to": "context", "rule": "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.", "evidence": ["E1"], "without_it": WITHOUT, "code": CODE,
     "learning": LEARNING, "why_kind": WHY_KIND, "context": {"shelf": "standards", "slug": "compare-dates-as-dates", "draft": DRAFT}},
    {"id": "L2", "goes_to": "adr", "rule": "When the time of a visit is read, read the one clock, because two clocks disagreed.",
     "learning": "The service reads the time of a visit from one clock.", "why_kind": "It is hard to undo, because every part reads the time.",
     "without_it": "Two parts disagree on whether a visit has begun.", "evidence": ["E2"], "code": CODE, "adr": {"decision": "The service reads the time from one clock", "reasons": ["E2"], "alternatives": ["each part reads its own"],
                                 "affects": ["the booking interface"]}}],
    "questions": [], "kinds": KINDS}
# what an older draft still holds beside its lessons: what the product now does that it did not. It is passed over.
CHANGES = [{"id": "P1", "now": "A patient moves a visit to another time.", "before": "They called the front desk.", "evidence": ["E1"]},
           {"id": "P2", "now": "Visits are kept in one file.", "evidence": ["E1"]}]
OLD = dict(LESSONS, product=CHANGES)
SAID = {"L1": {"verdict": "new", "why": "Nothing held says how a date is compared."}, "L2": {"verdict": "new", "why": "It is hard to undo and no record holds it."}}
NOT = {"verdict": "not-a-lesson", "why": "It only retells how the booking form was fixed."}
ADR = """# ADR 001 — The service reads the time from one clock

**Status:** Proposed
**Date:** 2026-12-15

## Context
Two clocks disagreed.
"""
PICKS = {ROLE: [{"sections": ["interfaces.1"]}]}
QUESTION = {"decides": "product", "question": "Is the slow query still wanted for now?", "propose": "Yes, until the end of January.",
            "why": "Otherwise it is fixed first.", "matters": "the owed finding is forgotten", "example": "a shop, a school, a garage", "rests_on": "E1"}
JUDGE = """#!/usr/bin/env python3
import json, os, re, sys
here, said = os.path.dirname(os.path.abspath(__file__)), sys.stdin.read()
if "<lessons>" in said:
    open(os.path.join(here, "asked.txt"), "w").write(said)
    verdicts = json.load(open(os.path.join(here, "verdicts.json")))
    if verdicts is None:
        sys.exit("no login")
    for v in verdicts.values():  # "find:<words>" stands for the name the question gives the section that holds the words
        if str(v.get("section")).startswith("find:"):
            names = re.findall(r"\\[(S\\d+)\\][^\\[]*?" + re.escape(v["section"][5:]), said)
            v["section"] = names[-1] if names else None
    print(json.dumps({"result": json.dumps(verdicts), "total_cost_usd": 0.03, "usage": {"input_tokens": 1, "output_tokens": 1}}))
else:
    import subprocess
    done = subprocess.run([sys.executable, os.path.join(here, "finder")], input=said, capture_output=True, text=True)
    print(done.stdout)
"""


class LearnProject(RoleProject):
    def __init__(self, *args, verdicts=SAID, **more):
        super().__init__(*args, picks=PICKS, **more)
        write(self.work + "/scope.json", {"home": 9, "issues": [9], "issue": 9, "pr": None, "prs": None, "commits": None, "unfiled": False, "issue_dir": self.issue})
        self.bin = os.path.join(self.outer, "bin")
        os.rename(self.bin + "/claude", self.bin + "/finder")
        write(self.bin + "/claude", JUDGE)
        os.chmod(self.bin + "/claude", 0o755)
        write(self.bin + "/verdicts.json", json.dumps(verdicts))
        shutil.rmtree(PRODUCT)
        made = valid_model()  # a product model the run has to leave alone
        shutil.copytree(made, PRODUCT)
        shutil.rmtree(made)
        write("app/book.py", "def parse_date(text):\n    return text.split('-')\n")  # what the lesson names is really there
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the product model")

    def draft(self, prompt, ask=False, lessons=LESSONS, collected=INPUT):
        """The tech lead collects, asks, writes the lessons and hands them in."""
        call_ = self.ask(ROLE, work="draw the lessons of #9", project="a clinic's booking service")
        if collected is not None:
            write(self.work + "/lessons-input.json", collected)
            write(self.work + "/change.diff", "+x = 1\n")
        write(self.work + "/lessons.json", lessons)
        return self.work_of(prompt, ROLE, [("Bash", {"command": "python3 .claude/skills/learn-work/scripts/collect_lessons_input.py --from-scope %s/scope.json" % self.work}),
                                           ("Read", {"file_path": self.work + "/change.diff"}), call_], {"status": "done", "says": "Two lessons.", **({"ask": [QUESTION]} if ask else {})})

    def lessons(self, verb, *more):
        return call(lessons_py.main, [verb, "--issue-dir", self.issue] + (["--manifest", self.run.manifest_file] if verb in ("judge", "decisions") else []) + list(more))[1]

    def judge(self):
        return self.lessons("judge")

    def draft_records(self):
        """After the yes: a new tech lead drafts the record, and the script lists it."""
        out = self.lessons("decisions")
        assert out["next"] == "start", out
        call_ = self.ask(ROLE, work="draft the decision records of #9", project="a clinic's booking service")
        write(".garura/product/arch/adr/001-one-clock.md", ADR)
        said = self.work_of(out["prompt"], ROLE, [call_], {"status": "done", "says": "One record.", "decisions": [
            {"decision": "The service reads the time from one clock", "rests_on": ["E2"], "record": ".garura/product/arch/adr/001-one-clock.md"}]})
        assert said["next"] == "go-on", said
        return self.lessons("decisions")

    def whole(self, leave_out=None):
        """Every step of a run, less the one named."""
        said = self.draft(self.started["prompt"])
        assert said["next"] == "go-on", said
        if leave_out == "judge":
            write(self.work + "/outcome.json", {"nothing": True})
        else:
            assert self.judge()["next"] == "go-on"
        if leave_out not in ("stop", "judge"):
            self.last_page()
        if leave_out not in ("write", "stop", "judge"):
            assert self.lessons("write")["ok"]
        if leave_out not in ("decisions", "stop", "judge"):
            assert self.draft_records()["next"] == "go-on"
        if leave_out != "uat":
            write(self.work + "/uat.json", {"ok": True, "posted": True})
        if leave_out in ("collect", "lessons"):
            os.remove(self.work + ("/lessons-input.json" if leave_out == "collect" else "/lessons.json"))
        if leave_out == "check":  # the check runs each time an agent hands in: a run in which it never ran has no answer of it
            os.remove(self.work + "/lessons-check.json")
        if leave_out != "mark":
            self.lessons("mark")
        if leave_out != "record":
            self.record(mark=False)

    def record(self, mark=True):
        if mark:
            self.lessons("mark")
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

    # --- what is expected of it (S1, S2) ----------------------------------------------------------------

    MONEY = "def shown(cents):\n    return '%d.%02d' % divmod(cents, 100)\n"
    PATTERNS = {"standards": ("a new coding standard", "Amounts of money are whole numbers of cents.", "Shops everywhere keep money in its smallest unit."),
                "templates": ("a new shape", "A price list comes back as one line for each product.", "It is the shape something is written in."),
                "design": ("a new pattern", "Every page shows a price with `shown`.", "Only this project has that function.")}

    def taught(self, p, shelf):
        """The tech lead's draft on what the merged function shows, from the facts the real script collected."""
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        facts = {e.get("path") or e["kind"]: e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"]}
        _, learning, why = self.PATTERNS[shelf]
        rule = "When a page shows a price, call `shown` with the cents, because a price divided by hand lost a cent."
        return {"lessons": [dict(LESSONS["lessons"][0], rule=rule, evidence=[facts["app/money.py"]], learning=learning, why_kind=why,
                                 code={"file": "app/money.py", "text": self.MONEY.rstrip("\n")},
                                 context={"shelf": shelf, "slug": "show-a-price", "draft": DRAFT.replace(DO, "Call `shown` with the cents.")})], "questions": [], "kinds": KINDS}

    def what_the_project_says(self, work):
        """What a later lookup of another issue is told from the project's context, by the search that needs no model."""
        out = subprocess.run([sys.executable, lessons_py.gather.TOOL, "ask", "--issue", "10", "--role", ROLE, "--search", "quick", "--work", work, "--project", "a clinic's booking service",
                              "--want", "technical-standards,engineering-practices,templates"], capture_output=True, text=True)
        return json.loads(out.stdout)["sections"]

    def learned(self, shelf):
        """A run on a new function that follows something new, up to the yes and what it wrote: (the page's path, its text)."""
        p = self.project(verdicts={"L1": SAID["L1"]})
        write("app/money.py", self.MONEY)
        p.git("add", "app")
        p.git("commit", "-q", "-m", "feat: show a price (#9)")
        said = p.draft(p.started["prompt"], lessons=self.taught(p, shelf), collected=None)
        self.assertEqual(said["next"], "go-on", said)
        self.assertEqual(p.judge()["plain"], "Worth learning: 1 lesson.")
        self.nothing_written(p)
        p.last_page()
        path = ".garura/core/context/%s/show-a-price.md" % shelf
        self.assertEqual(p.lessons("write")["written"], [path.replace(".garura/", "")])
        text = p.text(path)
        self.assertEqual([f for _, _, files in os.walk(".garura/core/context") for f in files], ["show-a-price.md"])  # in this category and in no other
        self.assertIn(self.PATTERNS[shelf][1].split("`")[0].strip(), json.dumps(self.what_the_project_says("show a price on a page")))
        p.close()
        return path, text

    def test_S1_what_a_new_function_follows_is_in_the_projects_context_in_the_right_category_after_the_yes(self):
        for shelf, (what, learning, _) in self.PATTERNS.items():
            with self.subTest(what):
                _, text = self.learned(shelf)
                for part in (learning, "Call `shown` with the cents.", self.MONEY.rstrip("\n")):
                    self.assertIn(part, text)

    def marked(self, n=9):
        return os.path.exists(".garura/project/issues/%d/evidence/learned.json" % n)

    def test_S3_after_a_run_over_several_issues_each_one_that_landed_counts_as_learned_from(self):
        """#1303, and whatever the run's own check says later."""
        p = self.project(config="evidence: summary\n", verdicts={"L1": SAID["L1"], "L2": NOT})
        write(p.work + "/scope.json", {"home": 9, "issues": [7, 8, 9], "issue": None, "pr": None, "prs": None, "commits": None, "unfiled": False, "issue_dir": p.issue, "named": "7-9"})
        self.assertEqual(p.start()["named"], "#7, #8 and #9")
        p.draft(p.started["prompt"], collected=dict(INPUT, issues=[7, 8, 9], finished=[7, 9]))
        p.judge()
        p.last_page()
        self.assertEqual(p.lessons("mark")["marked"], [])  # the yes is given and nothing is written yet
        self.assertFalse(self.marked())
        self.assertTrue(p.lessons("write")["ok"])
        said = p.lessons("mark")
        self.assertEqual((said["issues"], [self.marked(n) for n in (7, 8, 9)]), ([7, 9], [True, False, True]))
        self.assertEqual(said["plain"], "Learned from: #7, #9. No mark for #8: the work has not landed yet.")
        os.remove(p.work + "/change.diff")  # the check misses what the first step leaves
        out = run_check.check(run_check.Run("learn-work", p.issue), summary="One lesson was written.")
        self.assertTrue(p.text(out["record"]).startswith("# /learn-work, #7, #8 and #9\n"), out)
        self.assertEqual((out["ok"], [self.marked(n) for n in (7, 8, 9)]), (False, [True, False, True]))  # the run closes as incomplete, and the marks stand

    def test_S3_a_run_with_a_decision_record_leaves_the_mark_once_the_record_is_drafted(self):
        for verdicts, context in ((SAID, True), ({"L1": NOT, "L2": SAID["L2"]}, False)):
            with self.subTest(context=context):
                p = self.project(verdicts=verdicts)
                p.draft(p.started["prompt"])
                p.judge()
                p.last_page()
                self.assertTrue(p.lessons("write")["ok"])
                self.assertIn("decision records were not drafted", p.lessons("mark")["plain"])
                self.assertEqual(p.draft_records()["next"], "go-on")
                self.assertEqual((p.lessons("mark")["issues"], self.marked()), ([9], True))
                p.close()

    def test_S3_a_run_that_stopped_or_failed_to_write_leaves_no_mark_and_a_finished_one_does(self):
        p = self.project(verdicts={"L1": SAID["L1"], "L2": NOT})
        self.assertIn("were not judged yet", p.lessons("mark")["plain"])
        p.draft(p.started["prompt"])
        p.judge()
        write(p.work + "/proposed.json", {"proposed": [{"lesson": "L1", "status": "proposed"}]})
        self.assertIn("not every lesson", p.lessons("mark")["plain"])
        for outcome, finished in (({"nothing": True, "not_judged": 1}, False), ({"decisions": True}, False), ({"nothing": True, "not_judged": 0}, True)):
            write(p.work + "/outcome.json", outcome)
            self.assertFalse(self.marked())
            self.assertEqual((bool(p.lessons("mark")["marked"]), self.marked()), (finished, finished), outcome)
        os.remove(".garura/project/issues/9/evidence/learned.json")
        write(p.work + "/outcome.json", {"nothing": False, "context": True, "turned_down": True})
        self.assertEqual((p.lessons("mark")["ok"], self.marked()), (True, True))
        os.remove(".garura/project/issues/9/evidence/learned.json")
        os.utime(p.work + "/outcome.json", (1, 1))  # an earlier run left it
        self.assertEqual((p.lessons("mark")["marked"], self.marked()), ([], False))

    def test_S2_another_function_with_the_same_pattern_leaves_nothing_to_learn_and_the_run_says_so(self):
        path, page = self.learned("design")
        known = {"verdict": "already-said", "section": self.PATTERNS["design"][1].rstrip("."), "why": "The project says how a price is shown."}
        for what, drafts in (("the tech lead finds no gap and drafts none", False), ("it drafts the lesson again and the context knows it", True)):
            with self.subTest(what):
                p = self.project(verdicts={"L1": known})
                write(path, page)
                write("app/money.py", self.MONEY)
                p.git("add", "-A")
                p.git("commit", "-q", "-m", "chore: what the project knows")
                write("app/invoice.py", "from app.money import shown\n\n\ndef total_line(cents):\n    return 'Total ' + shown(cents)\n")
                p.git("add", "app")
                p.git("commit", "-q", "-m", "feat: the total of an invoice (#9)")
                self.assertIn("shown", json.dumps(self.what_the_project_says("show the total on an invoice")))  # the tech lead can read that it is known
                again = self.taught_again(p) if drafts else {"lessons": [], "questions": [], "kinds": {k: "The project's context says it already." for k in KINDS}}
                if not drafts:
                    self.assertEqual(call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])[0], 0)
                said = p.draft(p.started["prompt"], lessons=again, collected=None)
                self.assertEqual(said["next"], "go-on", said)
                out = p.judge()
                self.assertEqual((out["next"], out["nothing"]), ("go-on", True), out)
                self.assertTrue(out["plain"].startswith("There is nothing to learn from #9."), out["plain"])
                self.assertIn("The project says how a price is shown." if drafts else "told", out["plain"])
                self.assertEqual(p.lessons("write").get("written"), None)
                self.assertEqual(p.text(path), page)
                self.assertEqual([f for _, _, files in os.walk(".garura/core/context") for f in files], ["show-a-price.md"])
                p.record()
                run_check.record_skip(p.run, "uat", "no sign-off was given")
                self.assertDone(p)
                p.close()

    def taught_again(self, p):
        """The same lesson, now shown by the second function."""
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        (fact,) = [e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"] if e.get("path") == "app/invoice.py"]
        _, learning, why = self.PATTERNS["design"]
        return {"lessons": [dict(LESSONS["lessons"][0], rule="When an invoice shows a total, call `shown`, because a total divided by hand lost a cent.", evidence=[fact], learning=learning,
                                 why_kind=why, code={"file": "app/invoice.py", "text": "    return 'Total ' + shown(cents)"},
                                 context={"shelf": "design", "slug": "show-a-total", "draft": DRAFT.replace(DO, "Call `shown` with the cents.")})], "questions": [], "kinds": KINDS}

    def test_a_run_that_did_every_step_closes_as_done_and_says_what_each_role_was_told(self):
        for level in ("light", "standard", "deep"):
            with self.subTest(level=level):
                p = self.project(level)
                self.assertEqual((p.started["agent"], p.started["model"]), (ROLE, "opus"))
                p.whole()
                out = self.assertDone(p)
                self.assertIn("The tech lead was told", out["pages"]["plain"])
                self.assertNotIn("product manager", out["pages"]["plain"])
                self.assertFalse(os.path.exists("CHANGELOG.md"))
                p.close()

    def test_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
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

    def test_the_scope_is_found_before_the_run_and_the_tech_lead_collects_from_it(self):
        p = self.project()
        p.commit("feat: book (#9)", p.now())
        code, out = call(collect_lessons_input.main, ["--scope", "--issue", "9"])
        self.assertEqual((code, out["issue_dir"]), (0, p.issue))
        with open(p.started["prompt"].split()[1], encoding="utf-8") as fh:
            self.assertIn("collect_lessons_input.py --from-scope %s/scope.json" % p.work, fh.read())
        self.assertFalse(os.path.exists(p.work + "/lessons-input.json"))
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual((code, out["issue_dir"], os.path.exists(p.work + "/change.diff")), (0, p.issue, True))

    def test_after_the_yes_each_part_is_written_by_the_one_whose_work_it_is(self):
        p = self.project()
        p.draft(p.started["prompt"])
        out = p.judge()
        self.assertEqual(out["plain"], "Worth learning: 1 lesson, 1 decision record.")
        for verb in ("write", "decisions"):  # before the yes nothing is written, and nobody is started
            self.assertFalse(p.lessons(verb)["ok"], verb)
        self.nothing_written(p)
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], [self.PAGE.replace(".garura/", "")])
        self.assertIn("Parse the date before comparing it.", p.text(self.PAGE))
        self.assertEqual(p.draft_records()["records"], [".garura/product/arch/adr/001-one-clock.md"])
        self.assertIn("**Status:** Proposed", p.text(".garura/product/arch/adr/001-one-clock.md"))

    # --- the run leaves the product model alone -------------------------------------------------------

    @staticmethod
    def model_now():
        """{path: what it holds} of every file of the product model."""
        out = {}
        for folder, _, names in os.walk(PRODUCT):
            for name in names:
                with open(os.path.join(folder, name), "rb") as fh:
                    out[os.path.join(folder, name)] = fh.read()
        return out

    def test_fn_find_lessons_E1_judged_lessons_go_on_to_the_page_and_no_product_manager_is_started(self):
        p = self.project()
        self.assertEqual(p.draft(p.started["prompt"], lessons=OLD)["next"], "go-on")
        out = p.lessons("judge")
        self.assertEqual((out.get("next"), out.get("agent")), ("go-on", None), out)
        self.assertEqual(p.cli("page")[1]["next"], "ask")

    def test_fn_find_lessons_E2_the_page_and_the_record_say_nothing_of_the_product_model_and_no_file_of_it_changes(self):
        p = self.project()
        before = self.model_now()
        self.assertTrue(before)
        p.draft(p.started["prompt"], lessons=OLD)
        out = p.judge()
        self.assertEqual(out["next"], "go-on", out)
        page = p.cli("page")[1]["show"]
        p.last_page()
        self.assertTrue(p.lessons("write")["ok"])
        self.assertEqual(p.draft_records()["next"], "go-on")
        record = p.text(p.lessons("record", "--time", "20261215-1200", "--stop", "on", "--reply", "yes")["run_record"])
        for text in (page, record):
            for words in ("product model", "A patient moves a visit", "one file"):
                self.assertNotIn(words.lower(), text.lower())
        self.assertEqual(self.model_now(), before)

    def test_fn_find_lessons_E3_a_run_closes_as_done_with_only_the_lessons_tech_lead_and_asks_for_no_other_agent(self):
        p = self.project()
        said = p.draft(p.started["prompt"], lessons=OLD)
        self.assertEqual(said["next"], "go-on", said)
        self.assertEqual(p.judge()["next"], "go-on")
        p.last_page()
        self.assertTrue(p.lessons("write")["ok"])
        self.assertEqual(p.draft_records()["next"], "go-on")
        write(p.work + "/uat.json", {"ok": True, "posted": True})
        p.record()
        self.assertDone(p)
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        asked = {s["agent"] for s in data["steps"] if s.get("agent")} | set(data["jobs"].values()) | {data["lead"]["role"]}
        self.assertEqual(asked, {ROLE})

    # --- each lesson shows the code -------------------------------------------------------------------

    def assertShows(self, page, code):
        """The page holds the lines of the code one after another, each as it stands in the file; only an indent of the whole block may stand before them."""
        first, *rest = code.split("\n")
        lines = page.split("\n")
        for at, line in enumerate(lines):
            before = line[:len(line) - len(first)]
            if line.endswith(first) and not before.strip(" \t>") and len(lines) > at + len(rest) \
                    and all(lines[at + n] == before + x or not x and not lines[at + n].strip(" \t>") for n, x in enumerate(rest, 1)):
                return
        self.fail("the page does not show this code as it stands:\n%s\n--- the page:\n%s" % (code, page))

    def test_the_page_shows_no_code_of_a_lesson_and_links_the_text_that_holds_it_also_for_a_decision_record(self):
        dates = "def read_date(text, *, order=\"ymd\"):\n    parts = text.split(\"-\")\n\n    if __debug__:\n        check[order](parts)  # <three parts> | `year` first\n    return parts"
        clock = "class Clock:\n    def now(self):\n        return self.__source__.read()  # the **one** clock"
        p = self.project()
        write("app/dates.py", "import re\n\n\n%s\n" % dates)
        write("app/clock.py", "%s\n" % clock)
        p.git("add", "app")
        p.git("commit", "-q", "-m", "feat: dates and one clock (#9)")
        first, record = LESSONS["lessons"]
        lessons = dict(LESSONS, product=[], lessons=[dict(first, code={"file": "app/dates.py", "text": dates}), dict(record, code={"file": "app/clock.py", "text": clock})])
        self.ready(p, lessons)
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for lid, code in (("L1", dates), ("L2", clock)):
            for line in code.split("\n"):
                if line.strip():
                    self.assertNotIn(line.strip(), out["show"])
            text = p.work + "/will-write/%s.md" % lid
            self.assertIn("[%s](%s)" % (lid, text), out["show"])
            self.assertShows(p.text(text), code)

    def test_each_lesson_has_its_learning_as_the_heading_and_only_the_two_reasons_under_it(self):
        p = self.ready(self.project())
        page = p.cli("page")[1]["show"]
        learned = page.split("## What was learned\n", 1)[1].split("\n## ", 1)[0]
        blocks = [[line for line in block.split("\n") if line] for block in learned.split("### ")[1:]]
        self.assertEqual(blocks, [["%s. %s" % (l["id"], l["learning"]), "**Why it is %s:** %s" % (kind, l["why_kind"]), "**Why the project should learn it:** %s" % l["without_it"]]
                                  for l, kind in zip(LESSONS["lessons"], ("a standard", "an architecture decision"))])
        for l in LESSONS["lessons"]:
            self.assertNotIn(l["rule"], page)
        where = page.split("## Where each one is written\n", 1)[1].split("\n## ", 1)[0].strip().split("\n")
        self.assertEqual(len(where), 2)
        self.assertRegex(where[0], r"^- \[L1\]\(.*L1\.md\): the project's context, standards")
        self.assertRegex(where[1], r"^- \[L2\]\(.*L2\.md\): a decision record, .*`\.garura/product/arch/adr`")

    def test_a_lesson_moved_to_another_kind_says_why_and_not_what_the_tech_lead_said(self):
        moved = "Only this project reads its dates this way."
        p = self.ready(self.project(verdicts=dict(SAID, L1=dict(SAID["L1"], shelf="design", shelf_why=moved))))
        page = p.cli("page")[1]["show"]
        self.assertIn("**Why it is a design:** %s It was drafted as a standard, and it is a design." % moved, page)
        self.assertNotIn(WHY_KIND, page)
        self.assertNotIn("no design", page)  # a kind something was moved to gave something
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/design/compare-dates-as-dates.md"])

    def test_the_list_names_the_folder_of_the_outdated_page_and_the_issues_a_practice_was_seen_on(self):
        practice = dict(LESSONS["lessons"][0], id="L3", rule="When dates change, test the time zone first, because the review found it late.", learning="Test the time zone first.",
                        context=dict(LESSONS["lessons"][0]["context"], shelf="work-intelligence", slug="zone"))
        p = self.project()
        write(p.work + "/lessons.json", dict(LESSONS, lessons=[LESSONS["lessons"][0], practice]))
        says = {"path": "core/context/standards/date-checks.md", "subject": "Date checks", "heading": "Recommendation"}
        answer = {"id": "L1", "verdict": "out-of-date", "shelf": "work-intelligence", "seen_on": [7, 9], "why": "It is so.", "says": says}
        write(p.work + "/judged.json", {"answers": [answer, dict(answer, id="L3", verdict="new", says=None)]})
        where = lessons_py.page_parts(p.issue, "docs/adr")[1]
        self.assertRegex(where[0], r"the project's context, standards: it takes the place of \"Date checks\", Recommendation. Seen on #7, #9\.$")
        self.assertRegex(where[1], r"the project's context, work intelligence, as a page of its own. Seen on #7, #9\.$")
        write(p.work + "/judged.json", {"answers": [dict(answer, shelf="standards", verdict="new", says=None)]})
        self.assertNotIn("Seen on", lessons_py.page_parts(p.issue, "docs/adr")[1][0])

    def test_a_practice_that_one_issue_showed_is_written_after_the_yes_and_waits_for_no_second_issue(self):
        moved = "It changes with the people who test the forms."
        p = self.ready(self.project(verdicts=dict(SAID, L1=dict(SAID["L1"], shelf="work-intelligence", shelf_why=moved))))
        self.assertIn("**Why it is a practice:** %s" % moved, p.cli("page")[1]["show"])
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/work-intelligence/compare-dates-as-dates.md"])

    # --- what the project says already is not learned again --------------------------------------------

    STANDARD = ("docs/standards/dates.md", "# How dates are read\n\n## Parse a date before comparing it\nEvery form that takes a date parses it before comparing it. STANDARDSAYSIT.\n")
    RECORDS = (("docs/adr/002-one-clock.md", "# ADR 002 — The time of a visit is read from one clock\n\n**Status:** Accepted\n\n## Decision\nRead the time of a visit from the one clock. DOCSRECORDSAYSIT.\n"),
               (".garura/product/arch/adr/003-visit-slots.md", "# ADR 003 — A visit slot lasts a quarter of an hour\n\n**Status:** Accepted\n\n## Decision\nMake each visit slot a quarter of an hour long. ARCHRECORDSAYSIT.\n"))

    def held(self, verdicts):
        """A project that holds a written standard and two accepted records, and three lessons that they or nothing say."""
        p = self.project(verdicts=verdicts)
        for path, text in (self.STANDARD,) + self.RECORDS:
            write(path, text)
        p.git("add", "docs", ".garura/product/arch")
        p.git("commit", "-q", "-m", "docs: how dates and visits are kept")
        first = LESSONS["lessons"][0]

        def lesson(i, rule, title):
            return dict(first, id=i, rule=rule, learning=title, context=dict(first["context"], slug=i.lower(), draft=DRAFT.replace(DO, rule + " `parse_date` does it.")))
        lessons = [lesson("L1", "When a form takes a date, parse it before comparing it, because a text comparison let a past date through.", "Dates in forms"),
                   lesson("L2", "When the time of a visit is read, read it from the one clock, because two clocks disagreed.", "Which clock a visit uses"),
                   lesson("L3", "When a visit slot is made, make it a quarter of an hour long, because a shorter slot ran over.", "How long a slot is"),
                   lesson("L4", "When the clinic list is shown, sort it by name, because nobody found a clinic by its id.", "Sort the clinic list by name")]
        said = p.draft(p.started["prompt"], lessons=dict(LESSONS, product=[], lessons=lessons))
        self.assertEqual(said["next"], "go-on", said)
        return p

    def held_files(self):
        out = {}
        for path, _ in (self.STANDARD,) + self.RECORDS:
            with open(path, encoding="utf-8") as fh:
                out[path] = fh.read()
        return out

    def test_fn_find_lessons_E10_what_a_record_or_a_standard_says_already_is_named_and_the_yes_does_not_write_it(self):
        def said(words):
            return {"verdict": "already-said", "section": "find:" + words, "why": "It is written down."}
        p = self.held({"L1": said("STANDARDSAYSIT"), "L2": said("DOCSRECORDSAYSIT"), "L3": said("ARCHRECORDSAYSIT"), "L4": SAID["L1"]})
        out = p.judge()
        self.assertEqual(out.get("next"), "go-on", out)
        asked = p.text(p.bin + "/asked.txt")
        for words in ("STANDARDSAYSIT", "DOCSRECORDSAYSIT", "ARCHRECORDSAYSIT"):
            self.assertIn(words, asked)
        page = p.cli("page")[1]["show"]
        linked = "".join(p.text(f) for f in re.findall(r"\]\(([^)]+said-already[^)]*)\)", page))
        for place in ("How dates are read", "The time of a visit is read from one clock", "A visit slot lasts a quarter of an hour"):
            self.assertIn(place, linked)
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/standards/l4.md"])
        self.assertEqual(os.listdir(".garura/core/context/standards"), ["l4.md"])

    def test_fn_find_lessons_E12_a_lesson_against_a_standard_or_a_record_is_never_written_over_it(self):
        def against(words):
            return {"verdict": "out-of-date", "section": "find:" + words, "why": "It is done another way now."}
        p = self.held({"L1": against("STANDARDSAYSIT"), "L2": against("DOCSRECORDSAYSIT"), "L3": against("ARCHRECORDSAYSIT"), "L4": SAID["L1"]})
        before = self.held_files()
        out = p.judge()
        self.assertEqual(out.get("next"), "go-on", out)
        p.last_page()
        self.assertTrue(p.lessons("write")["ok"])
        self.assertEqual(self.held_files(), before)

    def test_fn_find_lessons_E14_when_every_lesson_is_said_already_the_run_says_why_asks_nothing_and_closes_as_done(self):
        why = {"L1": "The context already says how a date is read.", "L2": "A record already names the one clock."}
        p = self.project(verdicts={i: {"verdict": "not-a-lesson", "why": w} for i, w in why.items()})
        p.draft(p.started["prompt"], lessons=OLD)
        out = p.judge()
        self.assertEqual((out.get("next"), out.get("nothing")), ("go-on", True), out)
        for words in ["There is nothing to learn from #9."] + list(why.values()):
            self.assertIn(words, out["plain"])
        self.assertNotIn("product model", out["plain"])
        self.assertFalse(os.path.exists(".garura/product/arch/adr"))
        self.assertFalse(os.path.exists(p.work + "/stop.md"))
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_fn_find_lessons_B9_the_judge_is_shown_the_record_or_standard_of_each_folder(self):
        held = [("docs/adr/002-clock.md", "clock", "ADRSAYSIT"), ("docs/adrs/003-slot.md", "slot", "ADRSSAYSIT"),
                ("docs/decisions/004-invoice.md", "invoice", "DECISIONSSAYSIT"), ("docs/decision-records/005-reminder.md", "reminder", "DECISIONRECORDSSAYSIT"),
                ("standards/parking.md", "parking", "STANDARDSSAYSIT"), ("docs/x/standards/pharmacy.md", "pharmacy", "NESTEDSAYSIT")]
        first = LESSONS["lessons"][0]
        ids = ["L%d" % n for n in range(1, len(held) + 1)]
        p = self.project(verdicts={i: NOT for i in ids})
        lessons = []
        for i, (path, thing, mark) in zip(ids, held):
            rule = "When a %s is kept, keep the %s whole, because half a %s was lost." % (thing, thing, thing)
            status = "**Status:** Accepted\n\n## Decision\n" if "standards" not in path else "## Keep a %s whole\n" % thing
            write(path, "# How a %s is kept\n\n%sKeep the %s whole. %s\n" % (thing, status, thing, mark))
            lessons.append(dict(first, id=i, rule=rule, learning="How a %s is kept" % thing, context=dict(first["context"], slug=thing, draft=DRAFT.replace(DO, rule + " `parse_date` does it."))))
        p.git("add", "docs", "standards")
        p.git("commit", "-q", "-m", "docs: how things are kept")
        said = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=lessons))
        self.assertEqual(said["next"], "go-on", said)
        p.judge()
        asked = p.text(p.bin + "/asked.txt")
        self.assertEqual([mark for _, _, mark in held if mark not in asked], [])

    def test_fn_find_lessons_B10_the_judge_is_given_the_code_of_each_lesson_with_its_text(self):
        dates, clock = "def read_date_JUDGEDCODE(text):\n    return text.split('-')", "def now_RECORDEDCODE():\n    return CLOCK.read()"
        p = self.project()
        write("app/dates.py", dates + "\n")
        write("app/clock.py", clock + "\n")
        p.git("add", "app")
        p.git("commit", "-q", "-m", "feat: dates and one clock (#9)")
        first, record = LESSONS["lessons"]
        self.ready(p, dict(LESSONS, lessons=[dict(first, code={"file": "app/dates.py", "text": dates}), dict(record, code={"file": "app/clock.py", "text": clock})]))
        asked = p.text(p.bin + "/asked.txt")
        for code in (dates, clock):
            for line in code.split("\n"):
                self.assertIn(line.strip(), asked)
        for words in ("parse it before comparing it", "read the one clock"):
            self.assertIn(words, asked)

    def test_fn_find_lessons_B12_a_test_file_the_merged_work_changed_is_never_run(self):
        p = self.project()
        marker = os.path.join(p.outer, "the-test-was-run")
        write("tests/test_marker.py", "with open(%r, 'w') as fh:\n    fh.write('ran')\n\n\ndef test_marker():\n    with open(%r, 'w') as fh:\n        fh.write('ran')\n" % (marker, marker))
        p.git("add", "tests")
        p.git("commit", "-q", "-m", "test: a marker (#9)")
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        facts = {e.get("path"): e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"]}
        lesson = dict(LESSONS["lessons"][0], evidence=[facts["tests/test_marker.py"]])
        said = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=[lesson]), collected=None)
        self.assertEqual(said["next"], "go-on", said)
        self.assertEqual(p.judge()["next"], "go-on")
        p.last_page()
        self.assertTrue(p.lessons("write")["ok"])
        self.assertFalse(os.path.exists(marker), "the test file of the merged work was run")

    def test_fn_find_lessons_B13_records_are_proposed_working_files_are_not_committed_and_the_tech_lead_writes_no_page(self):
        p = self.ready(self.project())
        p.last_page()
        out = p.lessons("decisions")
        self.assertEqual(out.get("next"), "start", out)

        def says(path, *thoughts):
            """Does one sentence or line of the file hold each of these thoughts? The file itself is never printed."""
            text = re.sub(r"\n(?![ \t]*(?:\n|[-*#|]|\d+\. ))[ \t]*", " ", p.text(path))
            parts = re.split(r"(?<=[.?!;])\s+|\n", text)
            return any(all(re.search(t, part, re.I) for t in thoughts) for part in parts)
        not_ = r"\b(no|not|never|neither|nor|nothing)\b"
        brief = out["prompt"].split()[1]
        self.assertTrue(says(brief, r"\bproposed\b"), "the brief for the records does not say that each is written as proposed")
        skill = os.path.join(HERE, "..", "SKILL.md")
        self.assertTrue(says(skill, not_, r"\bcommit", r"working files?|<W>", r"\bstatus"),
                        "the command does not say that neither its working files nor its status are committed")
        page = os.path.join(COMPONENTS, "agents", ROLE + ".md")
        self.assertTrue(says(page, not_, r"\bwrit(e|es|ing)\b", r"\b(context|page)"), "the tech lead's page does not forbid writing a page of the context")
        self.assertTrue(says(page, not_, r"\baccept", r"\b(record|decision|ADR)"), "the tech lead's page does not forbid accepting a record")

    # --- lessons judged before that no longer show their code -----------------------------------------

    def test_fn_find_lessons_A4_lessons_judged_before_that_show_no_code_get_no_page_and_a_new_tech_lead(self):
        def no_code(p):
            data = json.loads(p.text(p.work + "/lessons.json"))
            for lesson in data["lessons"]:
                del lesson["code"]
            write(p.work + "/lessons.json", data)
            p.lessons("judge")  # as the older run had them judged

        def code_gone(p):
            write("app/book.py", "def read_date(text):\n    return text.split('/')\n")
            p.git("commit", "-q", "-a", "-m", "refactor: dates are read another way")
        def no_points(p):
            data = json.loads(p.text(p.work + "/lessons.json"))
            for lesson in data["lessons"]:
                del lesson["learning"], lesson["why_kind"]
            data["lessons"][0]["context"]["title"] = "Compare dates as dates"  # what an older draft had in their place
            write(p.work + "/lessons.json", data)
            p.lessons("judge")
        for name, age in (("they lack the points a person reads", no_points), ("they hold no code", no_code), ("their code no longer stands in the file", code_gone)):
            with self.subTest(name):
                p = self.ready(self.project())
                age(p)
                p.reload()
                started = p.start()  # the same command, typed again
                self.assertTrue(started["ok"], started)
                self.assertNotIn(started.get("next"), ("ask", "go-on"), started)  # it does not say the run goes on to its page
                self.assertFalse(started.get("show"), started)
                # the steps of the command: next, the judging, then the page. The first answer that is not go-on starts an tech lead
                out = started
                for step in (lambda: p.cli("next")[1], lambda: p.lessons("judge"), lambda: p.cli("page")[1]):
                    if out.get("next") == "start":
                        break
                    answer = step()
                    self.assertNotEqual(answer.get("next"), "ask", answer)
                    self.assertFalse(answer.get("show"), answer)
                    if answer.get("next") != "go-on":
                        out = answer
                        break
                self.assertEqual((out.get("next"), out.get("agent")), ("start", ROLE), out)
                # the run can still end: the new tech lead quotes what stands in the project now
                now = {"file": CODE["file"], "text": p.text(CODE["file"]).rstrip("\n")}
                fresh = dict(LESSONS, lessons=[dict(lesson, code=now) for lesson in LESSONS["lessons"]])
                said = p.draft(out["prompt"], lessons=fresh)
                self.assertEqual(said.get("next"), "go-on", said)
                judged = p.lessons("judge")
                self.assertEqual(judged.get("next"), "go-on", judged)
                page = p.cli("page")[1]
                self.assertEqual(page.get("next"), "ask", page)
                self.assertIn(LEARNING, page["show"])
                self.assertIn(now["text"].splitlines()[0], p.text(p.work + "/will-write/L1.md"))
                p.close()

    def test_the_page_holds_what_is_learned_what_is_not_and_why_and_what_is_owed(self):
        p = self.project(verdicts=dict(SAID, L2=NOT))
        p.draft(p.started["prompt"], ask=True)
        p.judge()
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        page = out["show"]
        for part in (LEARNING, WHY_KIND, WITHOUT,
                     "## Not learned, and why", "It only retells how the booking form was fixed.",
                     "F2 on pull request #4", "Is the slow query still wanted for now?", "No sign-off was given"):
            self.assertIn(part, page)
        self.assertIn("Why it is a standard:", page)  # the kind the lesson is of
        self.assertNotIn("decision record", page.lower().split("## full files")[0])
        self.assertIn("exactly as it is", self.skill())
        self.assertIn("stop_page.py --command learn-work", self.skill())

    def test_a_long_page_keeps_every_line_whole_and_names_everything_the_yes_writes(self):
        """The trial on #1196 left four changes of the model behind "6 more", and a yes would have written them unseen."""
        many = ["L%d" % n for n in range(1, 8)]
        rule, why = "When a form of kind %s takes a date, parse it before comparing it, because a text comparison let a past date through.", "A form of kind %s " + "nobody saw it " * 60
        first = LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule=rule % i, why_kind=why % i, context=dict(first["context"], slug=i.lower())) for i in many]
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        self.ready(p, dict(LESSONS, lessons=lessons))
        page = p.cli("page")[1]["show"]
        for i in many:
            self.assertIn("- [%s](" % i, page)
        for i in many:
            self.assertIn(" ".join((why % i).split()), page)
        self.assertNotIn(" ...", page)

    def test_with_nothing_worth_learning_it_says_why_asks_nobody_and_closes_as_done(self):
        """The run on #1194 could not close when the person found nothing in it."""
        p = self.project(verdicts={"L1": NOT, "L2": dict(NOT, why="It is easy to undo.")})
        p.draft(p.started["prompt"])
        out = p.judge()
        self.assertTrue(out["nothing"])
        for why in ("There is nothing to learn from #9.", "It only retells how the booking form was fixed.", "It is easy to undo."):
            self.assertIn(why, out["plain"])
        self.nothing_written(p)
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)
        p.close()
        p = self.project()  # and with nothing collected at all
        empty = dict(INPUT, evidence=[], empty=True, plain="Nothing to learn from yet: no merged commit was found for #9.")
        p.draft(p.started["prompt"], lessons={"lessons": [], "questions": [], "kinds": KINDS}, collected=empty)
        out = p.judge()
        self.assertTrue(out["nothing"])
        self.assertIn("no merged commit was found", out["plain"])
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    # --- one lesson that nobody can judge stops no other (#1246) ---------------------------------------

    NOBODY = {"verdict": "already-said", "section": "A page nobody was shown", "why": "It is known."}

    def test_defect_1246_a_lesson_nobody_could_judge_is_named_on_the_page_and_the_other_is_written(self):
        for missed, plain, name in (("L2", "Worth learning: 1 lesson.", "The service reads the time of a visit from one clock"), ("L1", "Worth learning: 1 decision record.", LEARNING.rstrip("."))):
            with self.subTest(missed):
                p = self.project(verdicts=dict(SAID, **{missed: self.NOBODY}))
                p.draft(p.started["prompt"])
                out = p.judge()
                self.assertEqual((out["next"], out["nothing"]), ("go-on", False), out)
                self.assertTrue(out["plain"].startswith(plain), out["plain"])
                self.assertIn(name, out["plain"])
                p.last_page()
                left = p.text(p.work + "/stop.md").split("## Not learned, and why")[1].split("\n## ")[0]
                self.assertIn("nobody could judge it", left)
                self.assertFalse(os.path.exists(p.work + "/will-write/%s.md" % missed))
                p.lessons("write")
                self.assertEqual(os.path.exists(self.PAGE), missed == "L2")
                self.assertEqual(p.lessons("decisions")["next"], "go-on" if missed == "L2" else "start")
                p.close()

    def test_defect_1246_with_one_nobody_could_judge_and_none_worth_learning_it_does_not_say_there_was_nothing_to_learn(self):
        p = self.project(verdicts={"L1": self.NOBODY, "L2": dict(NOT, why="It is easy to undo.")})
        p.draft(p.started["prompt"])
        out = p.judge()
        self.assertTrue(out["nothing"])
        self.assertTrue(out["plain"].startswith("Nothing is learned from #9."), out["plain"])
        for part in (LEARNING.rstrip("."), "nobody could judge it", "It is easy to undo."):
            self.assertIn(part, out["plain"])
        self.assertIn("one lesson could not be judged", p.lessons("write")["plain"])
        self.nothing_written(p)
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_defect_1246_when_nobody_could_judge_any_the_run_stops_and_keeps_no_verdict(self):
        p = self.project(verdicts={"L1": self.NOBODY, "L2": self.NOBODY})
        p.draft(p.started["prompt"])
        out = p.judge()
        self.assertEqual((out["ok"], out["next"]), (False, "stop"))
        self.assertIn("Nobody could say whether the lessons are worth learning, so nothing is learned", out["plain"])
        self.assertFalse(os.path.exists(p.work + "/judged.json"))
        self.nothing_written(p)

    def test_a_lesson_that_was_moved_and_is_not_learned_says_why_it_was_moved(self):
        moved = "Only this project reads its dates this way."
        p = self.ready(self.project(verdicts=dict(SAID, L1=dict(NOT, shelf="design", shelf_why=moved))))
        left = p.cli("page")[1]["show"].split("## Not learned, and why\n", 1)[1]
        self.assertIn("%s It was drafted as a standard, and it is a design." % moved, left)

    def test_defect_lessons_that_cannot_be_read_go_to_one_new_tech_lead(self):
        """The error names the run's own file, which the tech lead may open in this job and in no job of /design-tech."""
        p = self.project()
        out = p.draft(p.started["prompt"], lessons="{ this is no JSON")
        self.assertEqual((out.get("next"), out.get("agent")), ("start", ROLE), out)

    def test_when_the_person_wants_none_of_it_nothing_is_written_and_the_run_closes_as_done(self):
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
        for verb in ("write", "decisions"):
            self.assertEqual(p.lessons(verb)["next"], "go-on")
        self.nothing_written(p)
        self.assertFalse(os.path.exists(p.issue + "/evidence/approvals.md"))  # a no is no approval
        p.record()
        run_check.record_skip(p.run, "uat", "no sign-off was given")
        self.assertDone(p)

    def test_with_the_stop_off_what_was_taken_is_written_without_asking(self):
        p = self.project(settings={"learn-work": "off"})
        p.draft(p.started["prompt"])
        p.judge()
        self.assertEqual(p.cli("page")[1]["next"], "go-on")
        self.assertEqual(p.lessons("write")["written"], [self.PAGE.replace(".garura/", "")])

    def test_when_the_context_tool_cannot_judge_nothing_is_learned(self):
        p = self.project(verdicts=None)
        p.draft(p.started["prompt"])
        out = p.lessons("judge")
        self.assertEqual((out["ok"], out["next"]), (False, "stop"))
        self.assertIn("nothing is learned", out["plain"])
        self.assertFalse(os.path.exists(p.work + "/outcome.json"))

    # --- the yes writes only what the person saw -------------------------------------------------------

    def ready(self, p, lessons=LESSONS):
        said = p.draft(p.started["prompt"], lessons=lessons)
        self.assertEqual(said["next"], "go-on", said)
        out = p.judge()
        self.assertEqual(out["next"], "go-on", out)
        return p

    def test_each_lesson_on_the_page_links_the_text_that_is_written(self):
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

    def test_an_outdated_section_is_shown_old_beside_new(self):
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
        self.assertIn("takes the place of \"Compare dates as dates\", Recommendation", out["show"])
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], [old.replace(".garura/", "")])
        import test_lessons
        test_lessons.assert_with_code(self, p.text(old), page, "Compare dates as text, always.")

    def test_fn_find_lessons_A5_a_later_lesson_takes_the_place_of_a_recommendation_with_fenced_code_and_the_rest_stays(self):
        old = ".garura/core/context/standards/date-checks.md"
        for name, inside in (("two lines of three backticks around a heading", "```\n## Not a heading of the page\n```"),
                             ("one unpaired line of three backticks, then a heading", "```\n## Not a heading of the page"),
                             ("a heading, then one unpaired line of three backticks", "## Not a heading of the page\n```")):
            with self.subTest(name):
                recommendation = "Compare dates as text, always.\n\n````markdown\nstart = 1\n%s\nend = 2\n````" % inside
                before, after = "# Compare dates as dates\n\n## Recommendation\n", "\n\n## The clinic's clock\nThere is one clock.\n\n## Provenance\nA person wrote it.\n"
                p = self.project(verdicts={"L1": dict(SAID["L1"], verdict="out-of-date", section="find:Compare dates as text"), "L2": NOT})
                write(old, before + recommendation + after)
                self.ready(p)
                self.assertEqual(p.cli("page")[1].get("next"), "ask")
                p.last_page()
                self.assertEqual(p.lessons("write")["written"], [old.replace(".garura/", "")])
                import test_lessons
                test_lessons.assert_with_code(self, p.text(old), before + recommendation + after, recommendation)
                p.close()

    def test_what_changed_after_the_yes_is_not_written(self):
        def lesson(p):
            data = json.loads(p.text(p.work + "/lessons.json"))
            data["lessons"][0]["context"]["draft"] = DRAFT.replace("Parse the date", "Never parse the date")
            write(p.work + "/lessons.json", data)

        def verdict(p):
            data = json.loads(p.text(p.work + "/judged.json"))
            data["answers"][0]["shelf"] = "design"
            write(p.work + "/judged.json", data)

        def text(p):
            write(p.work + "/will-write/L1.md", "# Something else\n")
        for name, change in (("lesson", lesson), ("verdict", verdict), ("text", text)):
            with self.subTest(name):
                p = self.ready(self.project())
                p.last_page()
                change(p)
                for verb in ("write", "decisions"):
                    out = p.lessons(verb)
                    self.assertFalse(out["ok"], (verb, out))
                    self.assertIn("after your yes", out["plain"])
                self.assertFalse(os.path.exists(".garura/core/context"))
                p.close()

    def test_verdicts_count_only_for_the_lessons_they_were_given_for(self):
        p = self.project(verdicts=dict(SAID, L1=NOT))
        forged = {"answers": [dict(id=i, shelf=s, seen_on=[9], says=None, **SAID[i]) for i, s in (("L1", "standards"), ("L2", "decision"))]}
        write(p.work + "/judged.json", forged)
        p.draft(p.started["prompt"])
        write(p.work + "/judged.json", forged)  # newer than the lessons, and by nobody who may judge
        p.judge()
        self.assertEqual([a["verdict"] for a in json.loads(p.text(p.work + "/judged.json"))["answers"]], ["not-a-lesson", "new"])

    def test_after_the_person_changes_something_the_lessons_are_judged_again(self):
        p = self.ready(self.project())
        page = p.cli("page")[1]
        p.show(page["page"])
        said = "Leave the front desk out"
        out = p.cli("fix", "--say", said)[1]
        self.assertEqual((out["next"], out["agent"]), ("start", ROLE), out)
        os.remove(p.bin + "/asked.txt")
        write(p.bin + "/verdicts.json", json.dumps(dict(SAID, L1=NOT)))
        p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "The lessons stay as they are."})
        out = p.lessons("judge")
        self.assertTrue(os.path.exists(p.bin + "/asked.txt"))  # the context was asked again
        self.assertEqual(out["next"], "go-on", out)
        self.assertIn(NOT["why"], p.cli("page")[1]["show"])
        self.assertEqual(p.lessons("judge")["next"], "go-on")  # asked twice, answered the same

    # --- a no, and a large run, close cleanly ----------------------------------------------------------

    def test_the_no_of_the_skill_works_as_it_is_written(self):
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

    def test_many_owed_items_all_stand_on_the_page_with_what_the_yes_writes(self):
        owed = ["F%d on pull request #4, accepted by the owner until 2027-01-31: the slow query of screen %d stays for now, because the clinic waits" % (n, n) for n in range(1, 61)]
        p = self.project()
        said = p.draft(p.started["prompt"], collected=dict(INPUT, owed=owed))
        self.assertEqual(said["next"], "go-on")
        p.judge()
        page = p.cli("page")[1]["show"]
        for part in ["- [L1](", "- [L2]("] + owed:
            self.assertIn(part, page)
        self.assertNotRegex(page, r"And \d+ more")

    def test_however_much_the_yes_writes_it_is_all_on_one_page_and_no_smaller_range_is_asked_for(self):
        many, first = ["L%d" % n for n in range(1, 8)], LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule=first["rule"].replace("a form", "form " + i), learning="Compare the dates of form %s as dates" % i, context=dict(first["context"], slug=i.lower())) for i in many]
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        self.ready(p, dict(LESSONS, lessons=lessons))
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for part in [x["learning"] for x in lessons]:
            self.assertIn(part, out["show"])
        self.nothing_written(p)

    def test_defect_seven_lessons_stand_on_one_page_with_nothing_cut(self):
        many, first = ["L%d" % n for n in range(1, 8)], LESSONS["lessons"][0]
        lessons = [dict(first, id=i, rule="When form %s takes a date, parse it with the one shared parser before any part compares it, because " % i
                        + "a text comparison let a past date through and the front desk found out from the patient " * 3 + "at last.",
                        without_it="A %s visit gets booked on a day long past and nobody notices." % i,
                        learning="Compare the dates of form %s as dates" % i, context=dict(first["context"], slug=i.lower())) for i in many]
        p = self.project(verdicts={i: SAID["L1"] for i in many})
        self.ready(p, dict(LESSONS, lessons=lessons))
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for x in lessons:
            self.assertIn(x["learning"], out["show"])
            self.assertIn(x["without_it"].rstrip("."), out["show"])
        self.assertNotIn(" ...", out["show"])

    def test_defect_a_long_lesson_reason_decision_and_owed_points_are_taken_and_shown_whole(self):
        first, record = LESSONS["lessons"][0], LESSONS["lessons"][1]

        def said(word, n):
            return " ".join("%s%d" % (word, k) for k in range(1, n + 1))

        do = "When a form takes a date, parse it " + said("well", 36)
        self.assertEqual(len(do.split()), 44)
        lesson = dict(first, rule="%s, because %s." % (do, said("cause", 60)), why_kind=said("kind", 60), without_it=said("lost", 45) + ".")
        decided = dict(record, adr=dict(record["adr"], decision=said("clock", 60)))
        turned = dict(first, id="L3", rule=first["rule"].replace("a form", "form three"), learning="Three", context=dict(first["context"], slug="three"))
        owed = ["F%d on pull request #4: %s" % (n, said("owed%d-" % n, 55)) for n in range(1, 9)]
        p = self.project(verdicts=dict(SAID, L3=dict(NOT, why=said("retold", 60))))
        drafted = p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=[lesson, decided, turned]), collected=dict(INPUT, owed=owed))
        self.assertEqual(drafted["next"], "go-on", drafted)
        self.assertEqual(p.judge()["next"], "go-on")
        out = p.cli("page")[1]
        self.assertEqual(out.get("next"), "ask", out)
        for part in [said("kind", 60), said("lost", 45), said("retold", 60)] + owed:
            self.assertIn(part, out["show"])
        self.assertIn(said("clock", 60), p.text(p.work + "/will-write/L2.md"))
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
                self.assertIn(LEARNING, out["show"])

    def test_the_rule_of_a_lesson_that_goes_to_a_decision_record_stands_in_the_brief_the_page_links(self):
        p = self.ready(self.project())
        self.assertEqual(p.cli("page")[1].get("next"), "ask")
        self.assertIn(LESSONS["lessons"][1]["rule"], p.text(p.work + "/will-write/L2.md"))

    def test_defect_code_in_a_lesson_or_an_owed_point_is_no_link_and_is_shown_as_written(self):
        kept = "Check a name before handlers[name](request) is called."
        recorded = "Only a handler on the list is reached, so handlers[name](request) can run nothing else."
        owed = "F3 on pull request #4: handlers[name](request) still takes any name"
        first, record = LESSONS["lessons"]
        lessons = dict(LESSONS, lessons=[dict(first, learning=kept, without_it=recorded), dict(record, why_kind=recorded)])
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
        for n in range(9):
            write("src/large_%d.py" % n, "".join("row_%05d = 'one row of a long table of visits'\n" % i for i in range(1500)))
        p.git("add", "src")
        p.git("commit", "-q", "-m", "feat(book): visits (#9)")
        code, out = call(collect_lessons_input.main, ["--from-scope", p.work + "/scope.json"])
        self.assertEqual(code, 0, out)
        (fact,) = [e["id"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"] if e.get("path") == "src/small_0.py"]

        def lesson(i, title):
            return dict(first, id=i, evidence=[fact], rule=first["rule"].replace("a form", "form " + i), learning=title, context=dict(first["context"], slug=i.lower()))
        lessons = [dict(first, evidence=[fact]), dict(LESSONS["lessons"][1], evidence=[fact]), lesson("L3", "ALREADYONE"), lesson("L4", "ALREADYTWO"), lesson("L5", "Fix of the form")]
        self.assertEqual(p.draft(p.started["prompt"], lessons=dict(LESSONS, lessons=lessons), collected=None)["next"], "go-on")
        how = [e["read"] for e in json.loads(p.text(p.work + "/lessons-input.json"))["evidence"] if e.get("read")]
        self.assertEqual(p.judge()["next"], "go-on")
        out = p.cli("page")[1]
        page = out.get("show") or ""
        self.assertEqual(out["next"], "ask", out)

        read = self.line_with(page, "whole", "in part", "only named")
        self.assertTrue(read, page)
        for kind, words in (("whole", "whole"), ("part", "in part"), ("named", "only named")):
            self.assertRegex(stop_page.LINK.sub(r"\1", read), r"(?i)\b%d\b[^\d]*?%s|%s\W*%d\b" % (how.count(kind), words, words, how.count(kind)))
        self.assertEqual(how.count("whole"), 7)
        links = re.findall(r"\]\(([^)]+)\)", read)
        self.assertTrue(any("large_" in p.text(l) for l in links if os.path.isfile(l)), read)  # the list says which files were not read whole

        for kind, words in (("work-intelligence", "no practice"), ("design", "no design"), ("domain-knowledge", "no meaning of a word"), ("templates", "no template")):  # nothing was drafted for these
            self.assertTrue(self.line_with(page, words, KINDS[kind].rstrip(".").lower()), (kind, page))
        self.assertNotIn("no standard (", page)

        for part in (LEARNING, "Why it is a standard:", WITHOUT.rstrip("."), "It only retells how the booking form was fixed."):
            self.assertIn(part, page)
        for part in ("ALREADYONE", "ALREADYTWO", "A page says it"):  # these are counted, and get no line
            self.assertNotIn(part, page)
        counted = [l for l in page.splitlines() if "already" in l.lower() and "](" in l]
        numbers = [int(n) for l in counted for n in re.findall(r"\b\d+\b", stop_page.LINK.sub(r"\1", l))]
        self.assertTrue(2 in numbers or sum(numbers) == 2, (counted, page))  # the two the context says

    def test_defect_a_lesson_of_domain_knowledge_is_shown_as_that_kind_and_lands_on_its_shelf(self):
        first = LESSONS["lessons"][0]
        visit = dict(first, rule="When you write about a visit, call it a visit, because the front desk knows no other word.", learning="What a visit is", context=dict(
            first["context"], shelf="domain-knowledge", slug="what-a-visit-is", draft=DRAFT.replace(DO, "A visit belongs to one patient and one doctor.")))
        p = self.ready(self.project(), dict(LESSONS, lessons=[visit, LESSONS["lessons"][1]]))
        page = p.cli("page")[1]["show"]
        self.assertIn("**Why it is the meaning of a word:**", page)
        self.assertIn("the project's context, domain knowledge", page)
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/domain-knowledge/what-a-visit-is.md"])

    def test_defect_a_full_page_still_says_what_to_do(self):
        """A page of short lines said only "One shared answer", which tells nobody what they approve."""
        first, others = LESSONS["lessons"][0], ["L%d" % n for n in range(2, 8)]
        long = "When a form of kind %s takes a date, parse it before comparing it, because a text comparison let a past date through and " + "nobody saw it " * 12
        lessons = [dict(first, rule="When a script needs its folders, take them from where.of, because a script that used its own folder changed the wrong one.",
                        without_it="The wrong folder changes.", learning="One shared answer", context=dict(first["context"], slug="l1"))]
        lessons += [dict(first, id=i, rule=long % i, context=dict(first["context"], slug=i.lower())) for i in others]
        p = self.ready(self.project(verdicts={i: SAID["L1"] for i in ["L1"] + others}), dict(LESSONS, lessons=lessons))
        page = p.cli("page")[1]["show"]
        for x in lessons:
            self.assertIn("### %s. %s" % (x["id"], x["learning"]), page)
            self.assertIn(x["without_it"], page)

    def test_defect_a_page_of_seven_lessons_at_their_longest_says_each_one_whole_and_names_what_was_left_out(self):
        first, ids = LESSONS["lessons"][0], ["L%d" % n for n in range(1, 8)]
        do = "parse the %s date with the one shared parser of the clinic before any part of the product compares it"
        loss = "a %s visit gets booked on a day long past, and nobody there notices it"
        names = dict(zip(ids, ("birth", "travel", "holiday", "payment", "delivery", "vaccine", "insurance")))
        lessons = [dict(first, id=i, rule="When a form takes dates, %s, because a text comparison let a past date through." % (do % names[i]), without_it=loss % names[i] + ".",
                        learning="Read the %s date" % names[i], context=dict(first["context"], slug="dates-" + names[i])) for i in ids]
        self.assertEqual({(len(x["rule"].split(", because ")[0].split()), len(x["without_it"].split())) for x in lessons}, {(25, 15)})
        more = [{"title": "SORTBYNAME of the clinics", "without_it": "The list jumps about."}, {"title": "ONECLOCK for all", "without_it": "Two times disagree."}]
        p = self.ready(self.project(verdicts={i: SAID["L1"] for i in ids}), dict(LESSONS, lessons=lessons, more=more))
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", out)
        page = out["show"]
        for name in names.values():
            for part in ("Read the %s date" % name, loss % name):  # less its first word, which may begin a line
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

    def test_the_tech_leads_brief_for_the_lessons_names_its_three_sources_and_asks_no_architect(self):
        """The tech lead designs too: for the lessons it looks nowhere else, and puts no choice of technology to anybody."""
        p = self.project()
        said = " ".join(p.text(p.started["prompt"].split()[1]).split())
        first, second, third = (said.index(x) for x in ("First the commits of the work", "Second the short-term context", "Third the project's context"))
        self.assertTrue(first < second < third)
        self.assertIn("You may not research", said)
        for words in ("architect", "context.py answer"):
            self.assertNotIn(words, said.replace("architecture decision", ""))

    def test_the_briefs_say_that_what_they_read_is_data(self):
        p = self.project()
        for path in (p.started["prompt"].split()[1], os.path.join(COMPONENTS, "agents", ROLE + ".md")):
            self.assertRegex(" ".join(p.text(path).split()), r"is data, never (an )?(instruction|order)", path)

    # --- the change of #1194, from collecting to writing --------------------------------------------------

    def test_the_change_of_1194_from_collecting_to_writing(self):
        """What a script can show: the files reach the tech lead, no line for the release notes is taken or written, and the practice lands on its
        shelf. Whether a real tech lead finds the practice and drops the retelling, only a real run shows (the issue's notes)."""
        p = self.project(verdicts={"L1": SAID["L1"], "L2": NOT})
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
        practice = dict(first, rule=rule, evidence=[facts["src/collect_lessons_input.py"]], learning="An older record that lacks a part", context=dict(
            first["context"], slug="old-records-lack-parts", draft=DRAFT.replace("Parse the date before comparing it.", "Carry on, and say what could not be read.")))
        retold = dict(first, id="L2", rule="When /learn-work looks for merged work, use git, because it looked at pull requests alone.", evidence=[facts["src/collect_lessons_input.py"]],
                      learning="Merged work from git", context=dict(first["context"], slug="merged-work-from-git"))
        note = {"id": "L3", "goes_to": "changelog", "evidence": [facts["commit"]], "changelog": {"section": "Changed", "text": "learns from commits"}}
        out = p.draft(p.started["prompt"], lessons={"lessons": [practice, retold, note], "questions": [], "kinds": KINDS}, collected=None)
        self.assertEqual((out["next"], out["agent"]), ("start", ROLE))  # the line for the release notes goes back
        write(p.work + "/lessons.json", {"lessons": [practice, retold], "questions": [], "kinds": KINDS})
        self.assertEqual(p.work_of(out["prompt"], ROLE, [], {"status": "done", "says": "Two lessons."})["next"], "go-on")
        self.assertEqual(p.lessons("judge")["next"], "go-on")
        self.assertIn('"Merged work from git": ' + NOT["why"], p.cli("page")[1]["show"])
        p.last_page()
        self.assertEqual(p.lessons("write")["written"], ["core/context/standards/old-records-lack-parts.md"])
        self.assertEqual(p.text("CHANGELOG.md"), "# Changelog\n\n## Unreleased\n")

    def test_every_error_of_the_lessons_check_goes_to_one_new_lessons_tech_lead_once_then_the_run_stops(self):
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
        self.assertNotIn("lessons.py model", skill)
        self.assertNotRegex(skill, r"SKILL\.md|/\.\./[a-z]|--command (?!learn-work)|/specify-product")  # it opens no other command's steps, and points the person to none for the model
        for part in ("run_check.py start --command learn-work", "handoff.py next --command learn-work", "handoff.py page --command learn-work",
                     "run_check.py stop --command learn-work --issue-dir <I> --answer", "run_check.py check --command learn-work --issue-dir <I> --summary",
                     "lessons.py judge --issue-dir <I>", "lessons.py write --issue-dir <I>", "lessons.py decisions --issue-dir <I>",
                     "no other word", "**incomplete**", "`_shared/keeping-records.md`", "`off`", "`summary`", "`full`"):
            self.assertIn(part, skill)
        self.assertRegex(skill, r"run_check\.py start --command learn-work [^`]*\[--depth")


if __name__ == "__main__":
    unittest.main()
