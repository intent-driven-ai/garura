#!/usr/bin/env python3
"""What goes from one step of a command to the next: the form every agent hands in, what a person settles, what an answer from
outside needs before it is used, and what the run proves. Run on /design-tech, the first command that works this way.

    python3 test_handoff.py
"""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import gather  # noqa: E402
import handoff  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
import usage  # noqa: E402
from test_manifest_support import ADR, PICKS, RoleCase, RoleProject, call, write  # noqa: E402

OUTSIDE = "Keep the data of patients inside the country, on machines the clinic rents there."
LINK = "https://rules.example.org/health-data"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class Case(unittest.TestCase):
    project = RoleCase.project
    command = "design-tech"

    def tool(self, *argv):
        return json.loads(subprocess.run([sys.executable, gather.TOOL, *argv], capture_output=True, text=True).stdout)

    def outside(self, role="tech-lead"):
        """An answer the role found on the web."""
        a = self.tool("answer", "--issue", "9", "--role", role, "--question", "Where may the data be kept?", "--answer", OUTSIDE, "--source", "web", "--link", LINK)
        return a["answer"]["id"]

    def where(self, uid, **more):
        return {"decides": "where it runs", "question": "Where may the data be kept?", "propose": OUTSIDE, "why": "The law asks for it.", "matters": "A fine.",
                "example": "A bank does the same.", "answer": uid, **more}

    def both(self, p):
        """The first start of a run in which a choice is open and an answer came from the web."""
        call_ = p.ask("tech-lead", "What is the back end built with?")
        self.uid = self.outside()
        return p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "Two things are open.", "product": "a clinic's bookings",
                                                                    "ask": [p.choice(), self.where(self.uid)]})

    def hand(self, p, form, role="tech-lead"):
        return p.cli("hand-in", "--role", role, text=form)[1]


class HowAnAgentStarts(Case):
    def test_the_brief_says_the_role_the_commands_and_what_to_cover_and_names_no_page(self):
        p = self.project()
        self.assertEqual((p.started["next"], p.started["agent"]), ("start", "tech-lead"))
        self.assertNotIn("gather", p.started)
        text = read(p.started["prompt"].split()[1])
        for part in ("Your role is `tech-lead`", "context.py have --issue 9 --role tech-lead", "context.py ask --issue 9 --role tech-lead", "context.py answer --issue 9",
                     "handoff.py hand-in --command design-tech --issue-dir %s --role tech-lead" % p.issue, "You may research", "who may call what", "`product`",
                     "check_tech_design.py check --issue-dir %s" % p.issue, "What a script found in the repository", "collecting-context.md", "handing-in.md"):
            self.assertIn(part, text)
        self.assertNotRegex(text, r"(knowledge|standards)/|pages/")
        self.assertEqual(agent_brief.read_brief(p.started["prompt"].split()[1])["problems"], [])

    def test_every_role_is_told_the_same_and_a_reviewer_may_not_research(self):
        p = self.project()
        path, _ = p.brief("fresh-eyes-reviewer", "review")
        text = read(path)
        self.assertIn("Your role is `fresh-eyes-reviewer`", text)
        self.assertIn("You may not research", text)
        self.assertNotIn("context.py answer", text)

    def test_with_no_issue_the_commands_name_none(self):
        p = self.project()
        run = run_check.Run("design-tech", ".garura/project/issues/_unfiled")
        self.assertTrue(run_check.start(run, p.projects)["ok"])
        text = read(".garura/project/issues/_unfiled/briefs/design-tech/tech-lead-1.md")
        self.assertIn("context.py ask --role tech-lead", text)
        self.assertNotIn("--issue ", text.replace("--issue-dir", ""))

    def test_no_product_model_stops_the_run_in_plain_words(self):
        p = self.project()
        os.remove("product/README.md")
        out = run_check.start(p.run, p.projects, new=True)
        self.assertEqual((out["ok"], out["next"]), (False, "stop"))
        self.assertIn("/specify-product comes first", out["plain"])

    def test_a_run_that_goes_on_is_told_where_it_stands(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice()]})
        self.assertEqual(run_check.start(p.run, p.projects)["next"], "look")
        page = p.cli("next")[1]["page"]
        again = run_check.start(p.run, p.projects)
        self.assertEqual((again["resumed"], again["next"], again["page"]), (True, "ask", page))
        self.assertEqual(run_check.start(p.run, p.projects, new=True)["next"], "start")
        self.assertFalse(os.path.exists(p.work + "/handoffs.json") or os.path.exists(p.work + "/choices"))

    def test_a_command_works_one_way_or_the_other(self):
        lead = {"role": "tech-lead", "job": "design", "work": ["product"], "task": "x", "cover": ["x"], "writes": [{"path": "x", "what": "x"}]}
        self.assertEqual(handoff.lead_problems({"lead": lead}), [])
        self.assertIn("one way or the other", handoff.lead_problems({"lead": lead, "context": {}})[0])
        self.assertIn("its lead needs", handoff.lead_problems({"lead": {"role": "tech-lead"}})[0])
        p = self.project()
        write("old.yaml", "command: design-tech\ncontext: {must: [], may: []}\nsteps: [{id: a, says: b, outputs: [c]}]\n")
        self.assertIn("works the older way", call(handoff.main, ["next", "--command", "design-tech", "--issue-dir", p.issue, "--manifest", "old.yaml"])[1]["plain"])


class TheForm(Case):
    def test_what_does_not_fit_the_schema_is_named(self):
        p = self.project()
        for form, says in (({"status": "ready", "says": "x"}, "one of done, needs-person, stopped"), ({"status": "done"}, "has no `says`"), ([], "is no object"),
                           ({"status": "done", "says": "x", "files": ["a"]}, "`files`, which no form has"), ({"status": "done", "says": "x", "decisions": [{"decision": "y"}]}, "has no `rests_on`")):
            out = self.hand(p, form)
            self.assertFalse(out["ok"])
            self.assertIn(says, out["plain"])

    def test_it_stays_thin(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "says": "word " * 501, "product": "x", "approve": "y"})
        self.assertIn("has 504 words, and at most 500", out["plain"])

    def test_a_refused_form_is_kept_and_corrected_with_a_small_edit(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "product": "x", "approve": "It is one service."})
        path = p.work + "/to-tech-lead-form.json"
        self.assertIn("--form %s" % path, out["plain"])
        write(path, {**json.loads(read(path)), "says": "The design is there."})
        self.assertTrue(p.cli("hand-in", "--role", "tech-lead", "--form", path)[1]["ok"])
        self.assertEqual(handoff.hand_over(p.run, {}, {}, "x"), p.work + "/to-tech-lead-1.json")

    def test_an_open_choice_is_asked_or_left_and_never_passed_over(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        done = {"status": "done", "says": "x", "product": "x", "approve": "y"}
        self.assertIn("the choice of the back end is neither asked nor left", self.hand(p, done)["plain"])
        (c,) = p.asked["choices"]
        self.assertTrue(self.hand(p, {**done, "leave": [{"ids": [o["id"] for o in c["options"]], "why": "It has no back end."}]})["ok"])

    def test_what_it_names_must_exist(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        ask = lambda **more: self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice(**more)]})["plain"]  # noqa: E731
        self.assertIn("not the name of one of its options", ask(propose="Kotlin"))
        self.assertIn("never gave this role", ask(ids=["c9-000000000000"]))
        self.assertIn("no such answer waits", ask(answer="mu-20261214-001"))
        self.assertIn("is not there", self.hand(p, {"status": "done", "says": "x", "decisions": [{"decision": "x", "rests_on": ["UNVERIFIED"], "record": "docs/adr/009-x.md"}]})["plain"])

    def test_an_answer_from_outside_that_waits_is_put_to_the_person(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        uid = self.outside()
        self.assertIn("the answer from outside %s waits" % uid, self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice()]})["plain"])

    def test_a_reviewer_asks_a_person_nothing(self):
        p = self.project()
        p.brief("fresh-eyes-reviewer", "review")
        out = self.hand(p, {"status": "needs-person", "says": "x", "ask": [{"decides": "product", "question": "a?", "propose": "b", "matters": "c", "example": "d", "rests_on": "e"}]}, "fresh-eyes-reviewer")
        self.assertIn("your role asks a person nothing", out["plain"])

    def test_the_script_says_which_files_changed(self):
        p = self.project()
        p.whole(1)
        forms = handoff.read(p.run)["forms"]
        self.assertEqual([f["changed"] for f in forms if f["role"] == "tech-lead"], [[], ["CONSTRAINTS.md", "design/DESIGN.md", "docs/adr/001-java.md"]])

    def test_an_agent_that_could_not_work_stops_the_command_with_its_reason(self):
        p = self.project()
        self.assertTrue(self.hand(p, {"status": "stopped", "says": "The finder could not be run."})["ok"])
        out = p.cli("next")[1]
        self.assertEqual(out["next"], "stop")
        self.assertIn("The finder could not be run.", out["plain"])


class WhatAPersonSettles(Case):
    def test_the_page_holds_each_choice_with_its_options_what_is_proposed_and_where_it_comes_from(self):
        p = self.project()
        out = self.both(p)
        self.assertEqual(out["next"], "ask")
        page = read(out["page"])
        for part in ("# Approve: a clinic's bookings, and what it is built on", "2 things must be settled", "### Q1: What is the back end written in?", "- Answer (proposed): Java. The clinic is regulated.",
                     "- Options, and when each fits: **Java**: when the group knows it; **Node**: when the group knows it.", "- Rests on: Phoenix context, version ", "- Rests on: the web, opened and read: [rules.example.org](%s)" % LINK,
                     "[what the product must do](product/README.md)"):
            self.assertIn(part, page)
        self.assertEqual(stop_page.standing(os.path.dirname(out["page"]))[0], None)
        self.assertEqual(set(stop_page.open_questions(p.issue + "/context/grounding-questions.md")), {"Q1", "Q2"})
        self.assertEqual(p.cli("next")[1], out)  # asked twice, the same page
        self.assertEqual(out["show"], page)

    def test_a_yes_settles_each_tells_the_tool_and_starts_the_lead_with_the_answers(self):
        p = self.project()
        self.both(p)
        self.assertNotIn(OUTSIDE, json.dumps(self.tool("have", "--issue", "9", "--role", "tech-lead")))
        self.assertIn("decides nothing", p.choices("sounds good", say=False)[1]["plain"])
        out = p.choices("yes, all of it")[1]
        self.assertEqual((out["next"], out["agent"]), ("start", "tech-lead"))
        given = json.loads(read(p.work + "/to-tech-lead-1.json"))
        self.assertEqual([(a["q"], a["answer"], a["by"]) for a in given["answers"]], [("Q1", "Java", "person"), ("Q2", OUTSIDE, "person")])
        self.assertEqual(given["record"], ["Q1", "Q2"])
        self.assertIn("to-tech-lead-1.json", read(out["prompt"].split()[1]))
        (u,) = self.tool("updates")["updates"]
        self.assertEqual((u["status"], u["decided_by"], u["reply"]), ("applied", "test", "yes, all of it"))
        self.assertEqual(stop_page.open_questions(p.issue + "/context/grounding-questions.md"), {})
        self.assertIn('"yes, all of it"', read(p.issue + "/runs/approvals.md"))
        again = call(run_check.main, ["stop", "--command", "design-tech", "--issue-dir", p.issue, "--choices", "--answer", "yes"])[1]
        self.assertIn("No page waits", again["plain"])

    def test_a_change_and_a_refusal_are_the_persons_own_words(self):
        p = self.project()
        self.both(p)
        out = p.choices("Q1: Kotlin. Q2: no", "--change", "Q1=Kotlin 2", "--refuse", "Q2")[1]
        self.assertEqual(out["next"], "start")
        given = json.loads(read(p.work + "/to-tech-lead-1.json"))["answers"]
        self.assertEqual([a["answer"] for a in given], ["Kotlin 2", "Refused, and nothing in its place."])
        self.assertEqual(self.tool("updates")["updates"][0]["status"], "rejected")
        kept = read(p.issue + "/context/grounding-questions.md")
        self.assertIn('user_decision: "replaced_with"', kept)

    def test_a_choice_cannot_only_be_refused(self):
        p = self.project()
        self.both(p)
        self.assertIn("say with --change what the person wants", p.choices("not Q1", "--refuse", "Q1")[1]["plain"])
        self.assertIn("the page has no Q7", p.choices("not Q7", "--refuse", "Q7", show=False)[1]["plain"])
        self.assertEqual(self.tool("updates")["updates"][0]["status"], "waiting")

    def test_a_question_for_the_product_owner_comes_on_the_same_page(self):
        p = self.project()
        call_ = p.ask("tech-lead", "What is the back end built with?")
        out = p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "x", "ask": [p.choice(), {
            "decides": "product", "question": "May two clinics share one diary?", "propose": "No", "rests_on": "product/README.md:1", "matters": "It doubles the work.", "example": "A shop has one stock."}]})
        self.assertIn("### Q2: May two clinics share one diary?", read(out["page"]))
        self.assertIn("One thing must be settled", read(out["page"]))


class WithTheStopOff(Case):
    OFF = {"design-tech": "off"}

    def test_what_phoenix_context_proposes_is_taken_and_nobody_is_asked(self):
        p = self.project(settings=self.OFF)
        out = p.collect(p.started)
        self.assertEqual((out["next"], out["agent"]), ("start", "tech-lead"))
        self.assertEqual([a["by"] for a in json.loads(read(p.work + "/to-tech-lead-1.json"))["answers"]], ["setting"])
        p.write_it(out["prompt"])
        p.review()
        out = p.cli("page")[1]
        self.assertEqual((out["next"], out["accepted"]), ("go-on", []))
        self.assertIn("**Status:** Proposed", read("docs/adr/001-java.md"))  # no person said yes to it
        self.assertEqual(stop_page.open_questions(p.issue + "/context/grounding-questions.md"), {"Q1": True})

    def test_an_answer_from_the_web_still_stops_the_run_for_exactly_that(self):
        p = self.project(settings=self.OFF)
        out = self.both(p)
        self.assertEqual(out["next"], "ask")
        self.assertIn("human.design-tech is off, and an answer from the model or the web still needs your yes", out["why"])
        page = read(out["page"])
        self.assertIn("### Q2: Where may the data be kept?", page)
        self.assertNotIn("### Q1", page)
        self.assertEqual(p.choices()[1]["next"], "start")
        self.assertEqual([(s["q"], s["by"]) for s in handoff.read(p.run)["settled"]], [("Q1", "setting"), ("Q2", "person")])


class FromTheWorkToTheYes(Case):
    def test_the_check_runs_by_itself_and_its_errors_go_back_to_the_lead_three_times(self):
        p = self.project()
        p.passes = False
        out = p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        self.assertEqual((out["next"], out["agent"]), ("start", "tech-lead"))
        self.assertIn("names no", read(p.work + "/to-tech-lead-2.json").replace("does not name", "names no"))
        self.assertEqual([p.fixed(out["prompt"])["next"] for _ in range(3)], ["start", "start", "stop"])
        p.close()
        p = self.project()
        self.assertEqual(p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])["next"], "go-on")
        self.assertTrue(json.loads(read(p.work + "/check.json"))["ok"])

    def test_findings_go_to_the_lead_and_nothing_else_of_the_reviewer_does(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        finding = {"where": "design/DESIGN.md:3", "what": "No interface for cancelling.", "breaks": "product/fn-book.md:4"}
        out = p.review(finding)
        self.assertEqual((out["next"], out["agent"]), ("start", "tech-lead"))
        path = p.work + "/to-tech-lead-2.json"
        self.assertEqual(json.loads(read(path)), {"from": "a reviewer who saw only the work and what it must meet", "problems": [finding]})
        brief = read(out["prompt"].split()[1])
        self.assertIn("Job: fix", brief)
        self.assertIn("You hold already what you must know", brief)
        self.assertEqual(p.fixed(out["prompt"])["next"], "go-on")

    def test_a_failed_check_and_the_persons_words_go_the_same_way(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        write("check.json", {"ok": False, "errors": [{"scenario": "S1", "problem": "no interface for x"}]})
        self.assertEqual(p.cli("fix", "--check", "check.json")[1]["next"], "start")
        self.assertIn("no interface for x", read(p.work + "/to-tech-lead-2.json"))
        self.assertEqual(p.cli("fix", "--say", "use two databases")[1]["next"], "start")
        self.assertEqual(json.loads(read(p.work + "/to-tech-lead-3.json"))["problems"], ["use two databases"])
        write("check.json", {"ok": True})
        self.assertEqual(p.cli("fix", "--check", "check.json")[1], {"ok": True, "next": "go-on"})

    def test_a_settled_record_is_accepted_before_the_last_page_and_the_others_after_the_yes(self):
        p = self.project()
        prompt = (p.collect(p.started), p.choices()[1])[1]["prompt"]
        call_ = p.ask("tech-lead", project="in Java 21")
        p.write_files()
        write("docs/adr/002-sign-in.md", ADR.replace("001", "002").replace("The back end is written in Java 21", "People sign in with a code"))
        form = p.done()
        form["decisions"].append({"decision": "People sign in with a code", "rests_on": ["product/fn-book.md:3"], "record": "docs/adr/002-sign-in.md"})
        p.work_of(prompt, "tech-lead", [call_], form)
        out = p.cli("page")[1]
        self.assertEqual(out["accepted"], ["docs/adr/001-java.md"])
        self.assertIn("**Decided by:** test, who accepted the proposal", read("docs/adr/001-java.md"))
        self.assertIn("**Status:** Proposed", read("docs/adr/002-sign-in.md"))
        page = read(out["page"])
        for part in ("You approved this already.", "Its record waits for this yes.", "[the technical design](design/DESIGN.md)", "[a decision record](docs/adr/002-sign-in.md)"):
            self.assertIn(part, page)
        p.show(out["page"])
        p.say("yes, approved")
        said = run_check.record_stop(p.run, "yes, approved", projects=p.projects)
        self.assertEqual(said["accepted"], ["docs/adr/002-sign-in.md"])
        self.assertRegex(read("design/DESIGN.md"), r"Status: approved - \d{4}-\d\d-\d\d")
        self.assertRegex(read("CONSTRAINTS.md"), r"Last reviewed: \d{4}-\d\d-\d\d by nobody")
        self.assertIn("Sign".lower(), read("docs/adr/_index.md").lower())


class WhatTheRunProves(Case):
    def incomplete(self, p, says):
        code, out = p.check()
        self.assertEqual(code, 1)
        self.assertIn(says, out["plain"])

    def test_an_agent_that_never_asked(self):
        p = self.project("light")
        p.ask("tech-lead", "What is the back end built with?")
        p.work_of(p.started["prompt"], "tech-lead", [], {"status": "needs-person", "says": "x", "ask": [p.choice()]})
        self.incomplete(p, "the tech-lead never asked what it must know")

    def test_an_agent_that_asked_in_another_role_or_looked_for_a_place(self):
        for command, says in (("ask --issue 9 --role fresh-eyes-reviewer --work x", "it asked in the role fresh-eyes-reviewer"), ("find --issue 9 --glob 'x'", "it used `find`"),
                              ("approve --id mu-20261214-001 --by me", "it used `approve`"), ("trace --id c9-000000000000", "it used `trace`")):
            with self.subTest(command=command):
                p = self.project("light")
                call_ = p.ask("tech-lead", "What is the back end built with?")
                p.work_of(p.started["prompt"], "tech-lead", [call_, ("Bash", {"command": "python3 %s %s" % (gather.TOOL, command)})],
                          {"status": "needs-person", "says": "x", "ask": [p.choice()]})
                self.incomplete(p, says)
                p.close()

    def test_an_agent_that_opened_what_another_one_was_handed(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        path, _ = p.brief("fresh-eyes-reviewer", "review")
        p.agent("fresh-eyes-reviewer", "Read %s and do what it says." % path, [("Read", {"file_path": p.work + "/to-tech-lead-1.json"})])
        self.incomplete(p, "it opened the command's working files")

    def test_work_that_was_written_before_the_answer(self):
        p = self.project("light")
        call_ = p.ask("tech-lead", "What is the back end built with?")
        p.write_files()
        p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "x", "ask": [p.choice()]})
        self.incomplete(p, "docs/adr/001-java.md was written before a person settled")

    def test_an_answer_from_outside_approved_with_no_page_or_still_waiting(self):
        p = self.project("light")
        p.whole(0)
        self.assertEqual(p.check()[0], 0)
        uid = self.outside()
        p.run.data.pop("closed", None)
        self.incomplete(p, "a person's word on the answer from outside")
        self.tool("approve", "--id", uid, "--by", "somebody")
        self.incomplete(p, "a page on which a person said yes to the answer from outside %s" % uid)

    def test_words_the_person_never_typed_and_a_page_never_shown(self):
        p = self.project("light")
        p.collect(p.started)
        p.choices("yes, all of it", say=False)
        self.incomplete(p, "the person typed no such words")
        p.close()
        p = self.project("light")
        p.collect(p.started)
        p.choices("yes, all of it", show=False)
        self.incomplete(p, "the person was not shown the page")

    def test_the_lead_may_be_woken_for_its_next_brief_and_for_nothing_else(self):
        for wake in (True, False):
            with self.subTest(wake=wake):
                p = self.project("light")
                p.collect(p.started)
                out = p.choices()[1]
                self.assertTrue(out["wake"])
                p.write_it(out["prompt"], wake=wake)
                p.last_page()
                write(p.issue + "/runs/design-tech-20261214-1200.md", "# The run\n")
                code, said = p.check()
                self.assertEqual(code, 0, said)
                (run,) = json.loads(read(p.issue + "/status/design-tech-usage.json"))["runs"].values()
                self.assertEqual([(s["brief"], s["how"]) for s in run["starts"][1:]], [("tech-lead-1", "started"), ("tech-lead-2", "woken" if wake else "started")])
                self.assertIn("2 starts of an agent, %d of them by waking it" % wake, said["usage"])
                if wake:
                    p.wake("The person likes it. Go on.", [])
                    self.incomplete(p, "it was sent more words while it worked")
                p.close()

    def test_the_summary_says_what_the_role_was_told_and_from_where(self):
        p = self.project("light", config="evidence: summary\n")
        p.whole(0, leave_out="record")
        code, out = call(run_check.main, ["check", "--command", "design-tech", "--issue-dir", p.issue, "--projects-dir", p.projects, "--summary", "The design was written."])
        self.assertEqual(code, 0, out)
        self.assertRegex(read(out["record"]), r"The tech lead was told 2 parts: 2 from Phoenix context at [0-9a-f]+\.")

    def test_at_full_each_decision_is_recorded_with_the_part_it_rests_on(self):
        p = self.project("light")
        p.whole(0)
        code, out = p.check()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(out["pages"]["cited"]), 1, out["pages"])
        self.assertIn("The back end is Java 21", out["pages"]["cited"][0])


class WhatARunUsed(Case):
    def turn(self, n, model="claude-sonnet-5-5", calls=(), **tokens):
        return {"type": "assistant", "timestamp": "2026-12-14T10:00:%02d.000Z" % n, "message": {
            "id": "m%d" % n, "model": model, "role": "assistant", "content": [{"type": "tool_use", "id": "t%d" % n, "name": "Bash", "input": {"command": c}} for c in calls],
            "usage": {"input_tokens": 10, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 100000, "output_tokens": 500, **tokens}}}

    def test_tokens_cost_and_time_of_one_start(self):
        lines = [self.turn(1), self.turn(1), self.turn(9, calls=["python3 x/handoff.py hand-in --role y"]), {"type": "user", "timestamp": "2026-12-14T10:00:20.000Z", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "t9", "content": "twelve chars"}]}}]
        write("/tmp/usage-test.jsonl", "".join(json.dumps(r) + "\n" for r in lines))
        self.addCleanup(os.remove, "/tmp/usage-test.jsonl")
        m = usage.measure("/tmp/usage-test.jsonl")
        self.assertEqual((m["calls"], m["read"], m["from_cache"], m["written"], m["handed_in"], m["seconds"], m["shown"]), (2, 2020, 200000, 1000, 500, 19, 12))
        self.assertAlmostEqual(m["usd"], (20 * 2 + 2000 * 2.5 + 200000 * 0.1 + 1000 * 10) / 1e6, places=4)

    def test_every_run_leaves_one_file_with_each_start_and_the_command_itself(self):
        p = self.project("light")
        p.whole(0)
        p.check()
        data = json.loads(read(p.issue + "/status/design-tech-usage.json"))
        (run,) = data["runs"].values()
        self.assertEqual([(s["who"], s["job"]) for s in run["starts"]], [("the command itself", None), ("tech-lead", "design"), ("tech-lead", "design")])
        self.assertEqual(run["total"]["context_usd"], 0.02)  # the made-up finder says one cent for each request
        self.assertTrue(run["roles_collect"])
        self.assertEqual(set(run["total"]), set(usage.NUMBERS))


if __name__ == "__main__":
    assert PICKS  # the made-up finder's answers are in test_manifest_support.py
    unittest.main()
