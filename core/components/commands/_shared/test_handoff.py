#!/usr/bin/env python3
"""What goes from one step of a command to the next: the form every agent hands in, what a person settles, what an answer from
outside needs before it is used, and what the run proves. Run on /design-tech, the first command that works this way.

    python3 test_handoff.py
"""
import glob
import json
import os
import subprocess
import sys
import time
import unittest
import unittest.mock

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
        return {"decides": "data", "decide": [{"what": "where the data is kept", "take": "inside the country"}], "recommend": OUTSIDE, "because": "The law asks for it.",
                "rejected": [{"name": "A region abroad", "why": "the law does not allow it"}], "revisit": "the law changes", "answers": [uid], **more}

    def both(self, p):
        """The first start of a run in which a choice is open and an answer came from the web."""
        call_ = p.ask("tech-lead", "What is the back end built with?")
        self.uid = self.outside()
        return p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "Two things are open.", "product": "a clinic's bookings",
                                                                    "ask": [p.choice(), self.where(self.uid)]})

    def hand(self, p, form, role="tech-lead"):
        if isinstance(form, dict) and form.get("status") == "needs-person":
            p.leave_handoff(role)
        return p.cli("hand-in", "--role", role, text=form)[1]


class AReviewersForm(Case):
    command = "review-work"

    def review(self, **more):
        p = RoleProject(self.command, level="standard", config="evidence: full\n")  # a command with no lead starts no agent by itself
        self.addCleanup(p.close)
        self.assertTrue(run_check.start(p.run, p.projects)["ok"])
        brief, _ = p.brief("code-reviewer", "review", "--input", "the work=.garura/product/product/fn-book.md")
        return p.cli("hand-in", "--role", "code-reviewer", "--brief", brief, text={"status": "done", "says": "Read it.", **more})[1]

    def test_2000_words_of_findings_are_taken_because_a_person_reads_them(self):
        out = self.review(findings=[{"where": "src/book.py:4", "what": "word " * 2000, "breaks": "fn-book criterion 1"}])
        self.assertTrue(out["ok"], out)

    def test_1000_words_of_notes_are_taken_and_1600_are_refused(self):
        out = self.review(notes=["word " * 1000])
        self.assertTrue(out["ok"], out)
        out = self.review(notes=["word " * 1600])
        self.assertFalse(out["ok"], out)
        self.assertIn("at most 1500", out["plain"])

    def test_defect_why_an_earlier_finding_is_not_fixed_is_read_by_a_person_and_not_counted(self):
        out = self.review(earlier=[{"id": "F%d" % n, "fixed": False, "why": "word " * 400} for n in range(1, 5)])
        self.assertTrue(out["ok"], out)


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
        text = read(".garura/project/issues/_unfiled/context/briefs/design-tech/tech-lead-1.md")
        self.assertIn("context.py ask --role tech-lead", text)
        self.assertNotIn("--issue ", text.replace("--issue-dir", ""))

    def test_no_product_model_stops_the_run_in_plain_words(self):
        p = self.project()
        os.remove(".garura/product/product/README.md")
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
        lead = {"role": "tech-lead", "job": "design", "work": [".garura/product/product"], "task": "x", "cover": ["x"], "writes": [{"path": "x", "what": "x"}]}
        self.assertEqual(handoff.lead_problems({"lead": lead}), [])
        self.assertIn("one way or the other", handoff.lead_problems({"lead": lead, "context": {}})[0])
        self.assertIn("its lead needs", handoff.lead_problems({"lead": {"role": "tech-lead"}})[0])
        p = self.project()
        write("old.yaml", "command: design-tech\ncontext: {must: [], may: []}\nsteps: [{id: a, says: b, outputs: [c]}]\n")
        self.assertIn("works the older way", call(handoff.main, ["next", "--command", "design-tech", "--issue-dir", p.issue, "--manifest", "old.yaml"])[1]["plain"])


class TheForm(Case):
    def test_what_does_not_fit_the_schema_is_named(self):
        p = self.project()
        for form, says in (({"status": "ready", "says": "x"}, "one of done, mid-job, needs-person, stopped"), ({"status": "done"}, "has no `says`"), ([], "is no object"),
                           ({"status": "done", "says": "x", "files": ["a"]}, "`files`, which no form has"), ({"status": "done", "says": "x", "decisions": [{"decision": "y"}]}, "has no `rests_on`")):
            out = self.hand(p, form)
            self.assertFalse(out["ok"])
            self.assertIn(says, out["plain"])

    def test_it_stays_thin(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "says": "word " * 501, "product": "x", "approve": "y"})
        self.assertRegex(out["plain"], r"has 50\d words, and at most 500")

    def test_defect_what_a_person_reads_is_not_counted_among_the_words_for_agents(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")

        def said(word, n):
            return " ".join("%s%d" % (word, k) for k in range(1, n + 1))

        form = {"status": "needs-person", "says": said("done", 100), "product": "a clinic's bookings", "approve": said("approve", 200),
                "assumptions": [{"says": said("assumed%d-" % n, 50), "rests_on": ".garura/product/product/README.md:1"} for n in range(3)],
                "ask": [p.choice(because=said("because", 200)), owner("Who receives the alerts?", said("alert", 150))]}
        out = self.hand(p, form)
        self.assertTrue(out["ok"], out)

    def test_600_words_of_notes_that_only_agents_read_are_refused(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "says": "x", "product": "x", "approve": "y", "notes": ["word " * 600]})
        self.assertFalse(out["ok"])
        self.assertIn("at most 500", out["plain"])

    def test_a_lead_with_long_decisions_is_taken(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "says": "x", "product": "x", "approve": "y",
                            "decisions": [{"decision": "word " * 700, "rests_on": [".garura/product/product/fn-book.md:3"]}]})
        self.assertTrue(out["ok"], out)

    def test_a_refused_form_is_kept_and_corrected_with_a_small_edit(self):
        p = self.project()
        p.ask("tech-lead")
        out = self.hand(p, {"status": "done", "product": "x", "approve": "It is one service."})
        path = p.work + "/to-tech-lead-form.json"
        self.assertIn("--form %s" % path, out["plain"])
        write(path, {**json.loads(read(path)), "says": "The design is there."})
        self.assertTrue(p.cli("hand-in", "--role", "tech-lead", "--form", path)[1]["ok"])
        self.assertEqual(handoff.hand_over(p.run, {}, {}, "x"), p.work + "/to-tech-lead-1.json")

    def test_hand_over_refuses_words_that_name_a_file_the_agent_may_not_open(self):
        """#1178: what the person says is handed over as words, never as a working file the lead would then open."""
        p = self.project()
        earlier = p.work + "/cap-C1/answer.json"
        with self.assertRaises(handoff.Wrong) as said:
            handoff.hand_over(p.run, {}, {"problems": ["Read %s again: the refund limit is 30 days." % earlier]}, "the person")
        self.assertEqual(str(said.exception), "Nothing was handed over: the words name %s, and tech-lead never receives the command's working "
                                              "files (notes, drafts, analysis, briefs and answers of other agents). Hand over the words, never the file." % earlier)
        self.assertEqual(glob.glob(p.work + "/to-tech-lead-*.json"), [])
        self.assertEqual(handoff.hand_over(p.run, {}, {"problems": ["The refund limit is 30 days; see .garura/product/product/README.md."]}, "the person"),
                         p.work + "/to-tech-lead-1.json")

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
        owner = {"decides": "product", "question": "a?", "propose": "b", "matters": "c", "example": "d", "rests_on": "e", "options": [{"name": "x", "fits": "y"}]}
        self.assertIn("not the name of one of its options", self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice(), owner]})["plain"])
        self.assertIn("never gave this role", ask(ids=["c9-000000000000"]))
        self.assertIn("no such answer waits", ask(answers=["mu-20261214-001"]))
        self.assertIn("is not there", self.hand(p, {"status": "done", "says": "x", "decisions": [{"decision": "x", "rests_on": ["UNVERIFIED"], "record": ".garura/product/arch/adr/009-x.md"}]})["plain"])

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
        self.assertEqual([f["changed"] for f in forms if f["role"] == "tech-lead"], [[], [".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/DESIGN.md", ".garura/product/arch/adr/001-java.md"]])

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
        for part in ("# Approve: a clinic's bookings, its architecture", "2 architecture decisions must be settled", "### Q1: Back end", "- To decide: **language**: Java 21; **API style**: REST.",
                     "- Recommendation: Java 21.", "- Because: The clinic is regulated.", "- Rejected: **Node**: the group does not know it.", "- Revisit when: the team changes.",
                     "- Source: options from Phoenix context, recommendation by the tech lead.", "- Source: recommendation by the tech lead; the web, opened and read: [rules.example.org](%s)" % LINK,
                     "[what the product must do](.garura/product/product/README.md)"):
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
        self.assertEqual([(a["q"], a["answer"], a["by"]) for a in given["answers"]], [("Q1", "Java 21", "person"), ("Q2", OUTSIDE, "person")])
        self.assertEqual(given["record"], ["Q1", "Q2"])
        self.assertIn("to-tech-lead-1.json", read(out["prompt"].split()[1]))
        self.assertEqual((given["answers"][0]["decided"], given["answers"][0]["rejected"][0]["name"]), ({"language": "Java 21", "API style": "REST"}, "Node"))
        (u,) = self.tool("updates")["updates"]
        self.assertEqual((u["status"], u["decided_by"], u["reply"]), ("applied", "the product owner", "yes, all of it"))
        self.assertEqual(stop_page.open_questions(p.issue + "/context/grounding-questions.md"), {})
        self.assertIn('"yes, all of it"', read(p.issue + "/evidence/approvals.md"))
        again = call(run_check.main, ["stop", "--command", "design-tech", "--issue-dir", p.issue, "--choices", "--answer", "yes"])[1]
        self.assertIn("No page waits", again["plain"])

    def test_a_change_and_a_refusal_are_the_persons_own_words(self):
        p = self.project()
        self.both(p)
        out = p.choices("Q1: Kotlin. Q2: no", "--change", "Q1=Kotlin 2", "--refuse", "Q2")[1]
        self.assertEqual(out["next"], "start")
        given = json.loads(read(p.work + "/to-tech-lead-1.json"))["answers"]
        self.assertEqual([a["answer"] for a in given], ["Kotlin 2", "Refused, and nothing in its place."])
        web, said = self.tool("updates")["updates"]
        self.assertEqual(web["status"], "rejected")
        self.assertEqual((said["draft_source"], said["status"], said["missing"], said["id"]), ("person", "applied", "Back end: language, API style", json.loads(read(p.work + "/to-tech-lead-1.json"))["answers"][0]["correction"]))
        self.assertIn("It takes the place of: Recommended: Java 21", said["draft"])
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
            "decides": "product", "question": "May two clinics share one diary?", "propose": "No", "rests_on": ".garura/product/product/README.md:1", "matters": "It doubles the work.", "example": "A shop has one stock."}]})
        self.assertIn("### Q2: May two clinics share one diary?", read(out["page"]))
        self.assertIn("One architecture decision and one question about the product must be settled", read(out["page"]))
        self.assertIn("- Example: A shop has one stock.", read(out["page"]))  # what the product must do keeps the older form


class HowItAsksAnArchitect(Case):
    """design-tech S19."""

    def refused(self, says, **more):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        out = self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice(**more)]})
        self.assertFalse(out["ok"], more)
        self.assertIn(says, out["plain"])
        p.close()

    def test_an_area_has_what_to_decide_what_lost_and_when_to_look_again_and_no_parts_of_the_older_form(self):
        self.refused("an empty `decide`", decide=[])
        self.refused("an empty `rejected`", rejected=[])
        self.refused("`example`, which no form has", example="A bank takes Java.")
        self.refused("is 'React', and it is one of front end", decides="React")
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        twice = self.hand(p, {"status": "needs-person", "says": "x", "ask": [p.choice(), p.choice()]})
        self.assertIn("back end stands in `ask` more than once", twice["plain"])

    def test_a_structure_and_a_place_to_run_are_one_area(self):
        self.assertEqual({handoff.AREA_OF[c] for c in ("structure", "where it runs")}, {"deployment and runtime"})
        part = {"choices": [{"decides": "structure", "options": [{"option": "One", "id": "c1-1"}]}], "conflicts": [], "new": {}}
        state = {"forms": [], "settled": [{"decides": "deployment and runtime", "chosen": "x", "ids": []}]}
        self.assertEqual(handoff.unsettled({}, state, part, {}), [])

    def test_an_assumption_no_file_supports_is_a_question(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        form = {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()], "assumptions": [{"says": "The clinic is in France", "rests_on": "nothing"}]}
        self.assertIn("ask it as a question of `product`", self.hand(p, form)["plain"])
        form["assumptions"] = [{"says": "One clinic only", "rests_on": ".garura/product/product/README.md:1"}]
        self.assertTrue(self.hand(p, form)["ok"])
        self.assertIn("The tech lead's own reading, so say which one is wrong:\n- One clinic only (.garura/product/product/README.md:1)", p.cli("next")[1]["show"])

    def test_of_five_assumptions_the_page_holds_the_first_three(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        says = ["One clinic only", "Visits last half an hour", "Nobody books by phone", "One diary for all", "No patient pays online"]
        out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()],
                            "assumptions": [{"says": s, "rests_on": ".garura/product/product/README.md:1"} for s in says]})
        self.assertTrue(out["ok"], out)
        page = p.cli("next")[1]["show"]
        self.assertEqual([s for s in says if s in page], says[:3])

    def test_defect_a_long_reason_for_an_area_is_taken_and_shown_whole(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        because = " ".join("why%d" % n for n in range(1, 701))
        out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice(because=because)]})
        self.assertTrue(out["ok"], out)
        self.assertIn(because, p.cli("next")[1]["show"])

    def test_five_technical_areas_in_one_round_are_refused(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        areas = ["back end", "front end", "data", "deployment and runtime", "operations"]
        more = [dict(p.choice(decides=a), ids=[], rejected=[{"name": "Node", "why": "the group does not know it"}]) for a in areas[1:]]
        out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()] + more})
        self.assertFalse(out["ok"], out)
        self.assertRegex(out["plain"], r"(?i)\b(four|4)\b.{0,20}areas")

    def test_what_the_person_says_about_the_questions_goes_to_the_context(self):
        p = self.project()
        p.collect(p.started)
        out = p.choices("yes, and ask for the release cadence next time", "--remark", "ask for the release cadence")[1]
        self.assertEqual(out["next"], "start")
        (said,) = self.tool("updates")["updates"]
        self.assertEqual((said["draft_source"], said["status"], said["decided_by"]), ("person", "applied", "the product owner"))
        self.assertIn("ask for the release cadence", said["draft"])
        self.assertIn("It takes the place of: Back end: language, API style", said["draft"])

    def test_wrong_questions_settle_nothing_are_kept_and_are_asked_again(self):
        p = self.project("light", picks={**PICKS, "tech-lead": PICKS["tech-lead"][:1] + PICKS["tech-lead"]})  # the choice is open the second time too
        p.collect(p.started)
        p.show(p.cli("next")[1]["page"])
        words = "Not like this. Ask which rendering, and say why."
        p.say(words)
        out = p.cli("fix", "--say", words)[1]
        self.assertEqual((out["next"], out["agent"], handoff.read(p.run)["settled"]), ("start", "tech-lead", []))
        given = json.loads(read(p.work + "/to-tech-lead-1.json"))
        self.assertEqual((given["said"], given["asked"][0]["decides"]), (words, "back end"))
        self.assertIn("Nothing on that page is settled yet", read(out["prompt"].split()[1]))
        (said,) = self.tool("updates")["updates"]
        self.assertEqual(said["id"], given["correction"])
        self.assertIn("decides nothing by itself. " + words, said["draft"])  # so no technology they name in passing counts as taken on
        self.assertEqual(stop_page.open_questions(p.issue + "/context/grounding-questions.md"), {})
        self.assertEqual(p.cli("next")[1], out)
        call_ = p.ask("tech-lead", "What is the back end built with?", project="a clinic's booking service, said again")
        again = p.work_of(out["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "Asked again.", "product": "a clinic's bookings", "ask": [p.choice()]})
        self.assertIn("### Q2: Back end", again["show"])
        p.write_it(p.choices()[1]["prompt"], settles="Q2")
        p.last_page()
        write(p.issue + "/evidence/design-tech-20261214-1200.md", "# The run\n")
        code, said = p.check()
        self.assertEqual(code, 0, said)


class WhatAnAgentLearns(Case):
    """Every sub-agent may teach the context at most two rules; it hands in only their ids."""

    def rule(self, role="tech-lead", title="Codes are limited"):
        return self.tool("rule", "draft", "--role", role, "--title", title, "--when", "sign_in=with a code", "--do", "Limit the tries.", "--because", "A code can be guessed.",
                         "--source", "finding", "--rests-on", "A review found no limit.")["rule"]["id"]

    def test_it_hands_in_the_ids_and_the_run_says_so(self):
        p = self.project("light")
        p.collect(p.started)
        uid = self.rule()
        p.write_it(p.choices()[1]["prompt"], learned=[uid])
        p.last_page()
        write(p.issue + "/evidence/design-tech-20261214-1200.md", "# The run\n")
        code, out = p.check()
        self.assertEqual(code, 0, out)
        self.assertIn("Drafted as a rule for other projects, and given to nobody yet: codes-are-limited.", out["pages"]["plain"])

    def test_at_most_two_and_only_what_was_drafted(self):
        p = self.project()
        done = {"status": "done", "says": "x", "product": "x", "approve": "y"}
        self.assertIn("no such rule was drafted", self.hand(p, {**done, "learned": ["nothing"]})["plain"])
        three = [self.rule(title="Rule %s" % n) for n in ("one", "two", "three")]
        self.assertIn("`learned` holds 3 rules, and at most 2", self.hand(p, {**done, "learned": three})["plain"])

    def test_every_role_is_given_the_command_and_no_role_may_open_what_another_learned(self):
        p = self.project()
        for role, job in (("tech-lead", "design"), ("fresh-eyes-reviewer", "review")):
            self.assertIn("context.py rule draft --role %s ..." % role, read(p.brief(role, job)[0]))
        limits = agent_brief.read_limits()
        self.assertIn(".garura/**/learning/rules/**", limits["kinds"]["working-files"]["paths"])
        self.assertTrue(all("working-files" in a["never"] for a in limits["agents"].values()))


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
        self.assertIn("**Status:** Proposed", read(".garura/product/arch/adr/001-java.md"))  # no person said yes to it
        self.assertEqual(stop_page.open_questions(p.issue + "/context/grounding-questions.md"), {"Q1": True})

    def test_an_answer_from_the_web_still_stops_the_run_for_exactly_that(self):
        p = self.project(settings=self.OFF)
        out = self.both(p)
        self.assertEqual(out["next"], "ask")
        self.assertIn("human.design-tech is off, and an answer from the model or the web still needs your yes", out["why"])
        page = read(out["page"])
        self.assertIn("### Q2: Data", page)
        self.assertNotIn("### Q1", page)
        self.assertEqual(p.choices()[1]["next"], "start")
        self.assertEqual([(s["q"], s["by"]) for s in handoff.read(p.run)["settled"]], [("Q1", "setting"), ("Q2", "person")])


class FromTheWorkToTheYes(Case):
    def test_S22_the_check_runs_by_itself_and_every_error_goes_to_one_new_lead_once_then_the_person_sees_what_fails(self):
        p = self.project()
        p.passes = False
        out = p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        self.assertEqual((out["next"], out["agent"], out["wake"]), ("start", "tech-lead", False))
        handed = json.loads(read(p.work + "/to-tech-lead-2.json"))["problems"]
        self.assertEqual(len(handed), len(json.loads(read(p.work + "/check.json"))["errors"]))  # every error at once
        self.assertGreater(len(handed), 1)
        self.assertIn("names no", read(p.work + "/to-tech-lead-2.json").replace("does not name", "names no"))
        self.assertIn("every point, at once", read(out["prompt"].split()[1]))
        stopped = p.fixed(out["prompt"])
        self.assertEqual(stopped["next"], "stop")  # one round of fixes, never a second
        self.assertEqual(len(stopped["errors"]), len(handed))
        self.assertIn("after one round of fixes", stopped["plain"])
        self.assertIn(stopped["errors"][0], stopped["plain"])
        p.close()
        p = self.project()
        self.assertEqual(p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])["next"], "go-on")
        self.assertTrue(json.loads(read(p.work + "/check.json"))["ok"])

    def rounds(self, manifest, failures):
        """What `checked` says after each of `failures` failed checks, for a command with this manifest."""
        run = unittest.mock.Mock(manifest=lambda: manifest)
        failed = subprocess.CompletedProcess([], 1, stdout=json.dumps({"ok": False, "errors": ["[size] Task 3 is L"]}), stderr="")
        state, out = {}, []
        with unittest.mock.patch.object(handoff, "script_of", return_value=failed), \
                unittest.mock.patch.object(handoff, "start_to_fix", return_value={"ok": True, "next": "start"}):
            for _ in range(failures):
                out.append(handoff.checked(run, state))
        return out

    def test_S22_shape_work_gets_three_rounds_then_stops(self):
        manifest = handoff.yaml.safe_load(read(os.path.join(HERE, "..", "shape-work", "reference", "run.yaml")))
        self.assertEqual(handoff.tries_of(manifest), 3)
        out = self.rounds(manifest, 4)
        self.assertEqual([o["next"] for o in out], ["start", "start", "start", "stop"])
        self.assertIn("after 3 rounds of fixes", out[-1]["plain"])
        self.assertIn("[size] Task 3 is L", out[-1]["plain"])

    def test_other_commands_keep_one_round(self):
        lead = {"role": "tech-lead", "job": "design", "work": ["x"], "task": "x", "cover": ["x"], "writes": [{"path": "x", "what": "x"}]}
        self.assertEqual(handoff.tries_of({"lead": lead}), 1)
        self.assertEqual(handoff.lead_problems({"lead": dict(lead, tries=3)}), [])
        out = self.rounds({"lead": lead}, 2)
        self.assertEqual([o["next"] for o in out], ["start", "stop"])
        self.assertIn("after one round of fixes", out[-1]["plain"])

    def test_findings_go_to_the_lead_and_nothing_else_of_the_reviewer_does(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        finding = {"where": ".garura/product/arch/DESIGN.md:3", "what": "No interface for cancelling.", "breaks": ".garura/product/product/fn-book.md:4"}
        out = p.review(finding)
        self.assertEqual((out["next"], out["agent"]), ("start", "tech-lead"))
        path = p.work + "/to-tech-lead-2.json"
        self.assertEqual(json.loads(read(path)), {"from": "a reviewer who saw only the work and what it must meet", "problems": [finding]})
        brief = read(out["prompt"].split()[1])
        self.assertIn("Job: fix", brief)
        self.assertIn("You start fresh", brief)
        self.assertEqual(p.fixed(out["prompt"])["next"], "go-on")

    def test_two_agents_of_one_role_at_once_are_told_apart_by_their_brief_and_neither_form_is_lost(self):
        p = self.project()
        first, _ = p.brief("fresh-eyes-reviewer", "review", "--input", "the work=.garura/product/product/fn-book.md")
        second, _ = p.brief("fresh-eyes-reviewer", "review", "--input", "the work=.garura/product/product/fn-book.md")
        self.assertIn("--role fresh-eyes-reviewer --brief %s <<'JSON'" % first, read(first))
        for path in (second, first):  # the later brief hands in first, as side by side they may
            out = p.cli("hand-in", "--role", "fresh-eyes-reviewer", "--brief", path, text={"status": "done", "says": "Read it from %s." % path})[1]
            self.assertTrue(out["ok"], out)
        forms = [f for f in handoff.read(p.run)["forms"] if f["role"] == "fresh-eyes-reviewer"]
        self.assertEqual(sorted(f["brief_file"] for f in forms), sorted([first, second]))
        self.assertIn("is no brief of the tech lead", p.cli("hand-in", "--role", "tech-lead", "--brief", first, text={"status": "done", "says": "x"})[1]["plain"].replace("-", " "))

    def test_a_reviewer_may_hand_in_more_findings_than_a_lead_may_words(self):
        with open(handoff.SCHEMA, encoding="utf-8") as fh:
            shape = json.load(fh)
        self.assertGreater(shape["words_for"]["code-reviewer"], shape["words"])
        self.assertNotIn("tech-lead", shape["words_for"])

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
        write(".garura/product/arch/adr/002-sign-in.md", ADR.replace("001", "002").replace("The back end is written in Java 21", "People sign in with a code"))
        form = p.done()
        form["decisions"].append({"decision": "People sign in with a code", "rests_on": [".garura/product/product/fn-book.md:3"], "record": ".garura/product/arch/adr/002-sign-in.md"})
        p.work_of(prompt, "tech-lead", [call_], form)
        out = p.cli("page")[1]
        self.assertEqual(out["accepted"], [".garura/product/arch/adr/001-java.md"])
        self.assertIn("**Decided by:** the product owner, who accepted the proposal", read(".garura/product/arch/adr/001-java.md"))
        self.assertIn("**Status:** Proposed", read(".garura/product/arch/adr/002-sign-in.md"))
        page = read(out["page"])
        for part in ("[the technical design](.garura/product/arch/DESIGN.md)", "[a decision record](.garura/product/arch/adr/002-sign-in.md)",
                     "You approved this already, as Q1 on the first page, so its record is accepted (ADR 001).", "Its record waits for this yes (ADR 002)."):
            self.assertIn(part, page)
        p.show(out["page"])
        p.say("yes, approved")
        said = run_check.record_stop(p.run, "yes, approved", projects=p.projects)
        self.assertEqual(said["accepted"], [".garura/product/arch/adr/002-sign-in.md"])
        self.assertRegex(read(".garura/product/arch/DESIGN.md"), r"Status: approved - \d{4}-\d\d-\d\d")
        self.assertRegex(read(".garura/product/arch/CONSTRAINTS.md"), r"Last reviewed: \d{4}-\d\d-\d\d by nobody")
        self.assertIn("Sign".lower(), read(".garura/product/arch/adr/_index.md").lower())


def owner(question, propose):
    """A point the product owner settles, handed in beside finished work."""
    return {"decides": "product", "question": question, "propose": propose, "matters": "The alerts reach nobody.", "example": "A shop, a school.", "rests_on": ".garura/product/product/README.md:1"}


FINDING = {"where": ".garura/product/arch/DESIGN.md:3", "what": "No interface for cancelling.", "breaks": ".garura/product/product/fn-book.md:4"}


class WhatIsLeftOpen(Case):
    """Every point a role hands in that needs a person reaches the last page; a note for the builder does not (#1108)."""

    def test_a_point_for_a_person_reaches_the_last_page_from_any_round_and_a_note_for_the_builder_does_not(self):
        p = self.project()
        prompt = (p.collect(p.started), p.choices()[1])[1]["prompt"]
        p.write_it(prompt, ask=[owner("Who receives the alerts?", "The clinic's owner, by email.")], notes=["The day page refreshes every minute."])
        out = p.review(FINDING)
        p.work_of(out["prompt"], "tech-lead", [], {"status": "done", "says": "Put right.", "ask": [owner("In which country is the clinic?", "Germany, so the data stays in Frankfurt.")]})
        page = p.cli("page")[1]["show"]
        for part in ("Who receives the alerts?", "The clinic's owner, by email.", "In which country is the clinic?", "Germany, so the data stays in Frankfurt."):
            self.assertIn(part, page)
        self.assertNotIn("refreshes every minute", page)
        self.assertNotIn("## Open questions\nNone.", page)

    def test_defect_many_long_open_points_each_stand_on_the_last_page_in_full(self):
        p = self.project()
        prompt = (p.collect(p.started), p.choices()[1])[1]["prompt"]
        many = [owner("Question %d about the clinic, said at some length so that it takes room?" % n, "Answer %d, which also takes some room on the page: %s" % (n, "and more of it, " * 8))
                for n in range(1, 13)]
        p.write_it(prompt, ask=many)
        page = p.cli("page")[1]["show"]
        for q in many:
            self.assertIn(q["question"], page)
            self.assertIn(q["propose"].rstrip(" ,."), page)
        self.assertEqual((page.count(many[0]["matters"]), page.count(many[0]["example"])), (12, 12))
        self.assertNotIn("Also open", page)

    def test_a_list_named_open_is_refused_so_nothing_for_a_person_hides_in_it(self):
        p = self.project()
        out = self.hand(p, {"status": "done", "says": "x", "open": ["Who receives the alerts is not named."]})
        self.assertIn("`open`, which no form has", out["plain"])


class OneNumberTwoQuestions(Case):
    def test_the_commands_own_question_and_an_agents_question_with_the_same_number_are_both_on_the_page(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        kept = ".garura/product/product/QUESTIONS.md"
        write(kept, "# Questions\n\n## Q1 — Late moves\n- Question: Is a late move counted?\n- Proposed answer: No.\n- Rests on: fn-book.md:3\n"
              "- Why it matters: a patient could move a visit late\n- Example: a clinic; a salon\n")
        ask = dict(owner("Who receives the alerts?", "The clinic's owner, by email."), q="Q1")
        page, ids = handoff.made_page(p.run, {"role": "tech-lead"}, ["# Approve: x", "", "## What you approve", "y"], [ask], [],
                                      [handoff.ready_file(p.run), kept])
        self.assertIn("Who receives the alerts?", page)
        self.assertIn("Is a late move counted?", page)
        self.assertEqual(ids, ["Q1", "Q1"])


class CodeInAPersonsWords(Case):
    def test_defect_a_correction_that_holds_code_reaches_the_last_page(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        said = "The page is wrong.\n\nhandlers[name](request) is called for a name nobody checked."
        out = p.cli("fix", "--say", said)[1]
        self.assertEqual(out["next"], "start", out)
        p.fixed(out["prompt"])
        out = p.cli("page")[1]
        refused = "" if out["next"] == "ask" else read(sorted(glob.glob(p.work + "/to-tech-lead-[0-9].json"))[-1])
        self.assertEqual(out["next"], "ask", "the page was refused and handed back: %s" % refused)
        self.assertIn("handlers[name](request) is called", out["show"].replace("\\", "").replace("`", ""))
        from test_manifest_support import as_written
        as_written(self, out["show"], said)

    def test_defect_an_assumption_of_two_paragraphs_that_holds_code_reaches_the_page(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        says = "One clinic only.\n\nhandlers[name](request) is called for a name nobody checked."
        out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()],
                            "assumptions": [{"says": says, "rests_on": ".garura/product/product/README.md:1"}]})
        self.assertTrue(out["ok"], out)
        out = p.cli("next")[1]
        self.assertEqual(out["next"], "ask", "the page was refused: %s" % out)
        from test_manifest_support import as_written
        as_written(self, out["show"], says.rstrip("."))  # the page puts the full stop after the source


class AfterTheYes(Case):
    def test_every_proposed_record_of_the_run_is_accepted_on_the_yes_whatever_round_wrote_it(self):
        p = self.project()
        prompt = (p.collect(p.started), p.choices()[1])[1]["prompt"]
        call_ = p.ask("tech-lead", project="in Java 21")
        p.write_files()
        write(".garura/product/arch/adr/002-sign-in.md", ADR.replace("001", "002").replace("The back end is written in Java 21", "People sign in with a code"))
        form = p.done()
        form["decisions"].append({"decision": "People sign in with a code", "rests_on": [".garura/product/product/fn-book.md:3"], "record": ".garura/product/arch/adr/002-sign-in.md"})
        p.work_of(prompt, "tech-lead", [call_], form)
        out = p.review(FINDING)
        # the round of fixes rewrites a record and writes one more, and hands in only what it changed, naming no record
        write(".garura/product/arch/adr/002-sign-in.md", read(".garura/product/arch/adr/002-sign-in.md") + "\nA code lasts ten minutes.\n")
        write(".garura/product/arch/adr/003-host.md", ADR.replace("001", "003").replace("The back end is written in Java 21", "It runs on one host"))
        p.work_of(out["prompt"], "tech-lead", [], {"status": "done", "says": "Put right.", "decisions": [{"decision": "A lock is taken first", "rests_on": [".garura/product/product/fn-book.md:3"]}]})
        self.assertEqual(p.cli("page")[1]["accepted"], [".garura/product/arch/adr/001-java.md"])
        said = p.last_page()
        self.assertTrue(said["ok"], said)
        self.assertEqual(said["accepted"], [".garura/product/arch/adr/002-sign-in.md", ".garura/product/arch/adr/003-host.md"])
        for path in (".garura/product/arch/adr/001-java.md", ".garura/product/arch/adr/002-sign-in.md", ".garura/product/arch/adr/003-host.md"):
            self.assertIn("**Status:** Accepted", read(path))


class WhoPutsItRight(Case):
    """An agent in the middle of its job is woken as its front matter says (always, never, at <tokens>); once it handed in `done`,
    a new one starts with files only. What the person said back and forth is never passed on: only what they decided, as data."""

    def holds(self, p, tokens):
        """The lead's last call, as Claude Code records it, read with this many tokens of context."""
        agent = sorted(glob.glob(os.path.join(p.session[:-6], "subagents", "agent-*.jsonl")))[-1]
        with open(agent, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"type": "assistant", "timestamp": "2026-12-14T10:00:00.000Z", "isSidechain": True, "message": {
                "id": "big", "model": "claude-opus-5-5", "role": "assistant", "content": [], "usage": {"input_tokens": 5, "cache_read_input_tokens": tokens - 5, "output_tokens": 9}}}) + "\n")

    def test_each_agent_says_how_it_is_woken_and_a_project_may_set_the_number(self):
        p = self.project()
        self.assertEqual(handoff.wake_rule(p.run, "tech-lead"), ("at", 600000))
        self.assertEqual(handoff.wake_rule(p.run, "fresh-eyes-reviewer"), ("never", None))
        write(".garura/core/config.yaml", read(".garura/core/config.yaml") + "agents:\n  wake-at: 1000\n")
        self.assertEqual(handoff.wake_rule(p.run, "tech-lead"), ("at", 1000))

    def test_in_the_middle_of_its_job_under_its_number_the_lead_is_woken(self):
        p = self.project()
        p.collect(p.started)
        self.holds(p, 599000)
        out = p.choices()[1]
        self.assertTrue(out["wake"])
        self.assertIn("earlier in this same conversation", read(out["prompt"].split()[1]))
        (run,) = json.loads(read(p.issue + "/checkpoint/design-tech-usage.json"))["runs"].values()
        self.assertEqual(run["starts"][-1]["context"], 599000)  # kept in the usage file, so a person sees it

    def test_over_its_number_a_new_lead_goes_on_from_the_handoff_with_files_and_no_chat(self):
        p = self.project()
        p.collect(p.started)
        self.holds(p, 601000)
        out = p.choices("yes, all of it, and hurry")[1]
        self.assertFalse(out["wake"])
        brief = read(out["prompt"].split()[1])
        handoff_md, decided = p.work + "/tech-lead/handoff.md", p.work + "/to-tech-lead-decided.json"
        for part in (handoff_md, decided, p.work + "/to-tech-lead-1.json", "Go on from there"):
            self.assertIn(part, brief)
        self.assertNotIn("earlier in this same conversation", brief)
        said = json.loads(read(decided))
        self.assertEqual([f["status"] for f in said["handed_in"]], ["needs-person"])
        self.assertEqual([a["q"] for a in said["answers"]], ["Q1"])
        for path in (decided, p.work + "/to-tech-lead-1.json"):
            self.assertNotIn("hurry", read(path))  # what the person typed stays with the command; what they decided goes on

    def test_always_and_never_whatever_the_size(self):
        for kind, wake in (("always", True), ("never", False)):
            with self.subTest(kind=kind):
                p = self.project()
                p.collect(p.started)
                self.holds(p, 900000)
                with unittest.mock.patch.object(handoff, "wake_rule", return_value=(kind, None)):
                    self.assertEqual(p.choices()[1]["wake"], wake)
                p.close()

    def test_stopping_in_the_middle_of_its_job_needs_a_handoff(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        out = p.cli("hand-in", "--role", "tech-lead", text={"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()]})[1]
        self.assertIn("handoff.md first", out["plain"])
        p.leave_handoff("tech-lead", "word " * 501)
        self.assertIn("at most 500", p.cli("hand-in", "--role", "tech-lead", text={"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()]})[1]["plain"])

    def test_after_done_a_new_lead_always_starts_with_files_and_no_handoff(self):
        p = self.project()
        p.collect(p.started)
        out = p.choices()[1]
        p.write_it(out["prompt"], wake=True, ask=[owner("Who receives the alerts?", "The clinic's owner, by email.")])
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            out = p.review(FINDING)
        self.assertFalse(out["wake"])
        brief = read(out["prompt"].split()[1])
        decided = p.work + "/to-tech-lead-decided.json"
        for part in (".garura/product/arch/DESIGN.md", ".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/adr/001-java.md", p.work + "/to-tech-lead-2.json", decided, "You start fresh"):
            self.assertIn(part, brief)
        self.assertNotIn("handoff.md", brief)
        said = json.loads(read(decided))
        self.assertEqual([d["record"] for d in said["decisions"]], [".garura/product/arch/adr/001-java.md"])
        self.assertEqual([q["question"] for q in said["asked"]], ["Who receives the alerts?"])
        p.fixed(out["prompt"])
        write("check.json", {"ok": False, "errors": [{"scenario": "S1", "problem": "no interface for x"}]})
        self.assertFalse(p.cli("fix", "--check", "check.json")[1]["wake"])
        self.assertFalse(p.cli("fix", "--say", "use two databases")[1]["wake"])


class TheModelAndTheEffortOfEachStart(Case):
    """S21: a script says on which model and at which effort each agent starts; the command never picks one."""

    holds = WhoPutsItRight.holds

    def models(self, p, text):
        write(".garura/core/config.yaml", read(".garura/core/config.yaml") + text)
        return [handoff.model_of(p.run, "tech-lead", step) for step in handoff.STEPS]

    def test_S21_every_step_of_the_lead_runs_on_opus_unless_the_config_names_another(self):
        p = self.project()
        self.assertEqual((p.started["model"], p.started["effort"]), ("opus", "medium"))  # the questions step, at the effort of its file
        self.assertEqual(handoff.STEPS, ("ask", "design", "fix"))
        self.assertEqual(self.models(p, ""), ["opus", "opus", "opus"])
        self.assertEqual(self.models(p, "models:\n  tech-lead-ask: sonnet\n  tech-lead-design: fable\n  tech-lead-fix: haiku\n"), ["sonnet", "fable", "haiku"])

    def test_S21_an_older_config_that_names_only_writer_gets_exactly_the_defaults(self):
        for writer in ("opus", "sonnet"):
            with self.subTest(writer=writer):
                p = self.project(config="evidence: full\nmodels:\n  writer: %s\n" % writer)
                self.assertEqual(self.models(p, ""), ["opus", "opus", "opus"])
                self.assertEqual(p.started["model"], "opus")
                p.collect(p.started)
                out = p.choices()[1]
                self.assertEqual((out["model"], out["effort"]), ("opus", "medium"))
                p.close()

    def test_S21_each_start_names_the_model_of_its_step_and_no_lead_is_woken_onto_another_model(self):
        p = self.project(config="evidence: full\nmodels:\n  tech-lead-ask: sonnet\n  tech-lead-fix: fable\n")
        self.assertEqual(p.started["model"], "sonnet")
        p.collect(p.started)
        self.holds(p, 1000)
        with unittest.mock.patch.object(handoff, "wake_rule", return_value=("always", None)):
            out = p.choices()[1]
        self.assertEqual((out["model"], out["wake"]), ("opus", False))  # the design runs on opus: a new lead, never the one on sonnet
        p.write_it(out["prompt"])
        out = p.review(FINDING)
        self.assertEqual((out["agent"], out["model"], out["effort"]), ("tech-lead", "fable", "medium"))

    def test_S21_every_agent_file_names_its_effort_and_the_skill_starts_each_on_what_the_script_prints(self):
        for name in sorted(os.listdir(os.path.join(HERE, "..", "..", "agents"))):
            self.assertRegex(read(os.path.join(HERE, "..", "..", "agents", name)).split("\n---", 1)[0], r"(?m)^effort: (low|medium|high)$", name)
        skill = read(os.path.join(HERE, "..", "design-tech", "SKILL.md"))
        self.assertIn("on the `model` and at the `effort` it\n  prints", skill)
        self.assertNotIn("models.writer", skill)


class WhatTheLastPageSays(Case):
    """The last page says which records were accepted when the person settled them and which wait for this yes, from the run, never from the lead's words (#1108)."""

    def test_the_lead_leaves_the_records_out_of_what_the_person_approves(self):
        p = self.project()
        prompt = (p.collect(p.started), p.choices()[1])[1]["prompt"]
        call_ = p.ask("tech-lead", project="in Java 21")
        p.write_files()
        p.agent("tech-lead", prompt, [("Read", {"file_path": prompt.split()[1]}), call_])
        for words in ("It is one service in Java. You also approve one decision record, still proposed until you say yes.", "It is one service in Java, and ADR 001 stays proposed."):
            with self.subTest(words=words):
                out = self.hand(p, p.done(approve=words))
                self.assertFalse(out["ok"])
                self.assertIn("leave the decision records out of `approve`", out["plain"])
        self.assertTrue(self.hand(p, p.done())["ok"])


class EveryProposalIsAnAnswer(Case):
    """A proposed answer is one a person can say yes to and the work goes on by; a plain yes settles it for the whole run (#1108)."""

    def test_a_proposal_that_asks_the_person_for_the_answer_is_refused(self):
        p = self.project()
        p.ask("tech-lead", "What is the back end built with?")
        for propose in ("Tell us the country; patient data stays in a data centre there.", "Which country is it?", "One that keeps data in the clinic's country, picked once it is known.",
                        "A test copy is built now; the real one waits for the country.", "To be confirmed by the clinic."):
            with self.subTest(propose=propose):
                out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice(), owner("In which country is the clinic?", propose)]})
                self.assertFalse(out["ok"])
                self.assertIn("asks the person for the answer", out["plain"])
                self.assertIn("what changes if they say otherwise", out["plain"])
        out = self.hand(p, {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice(), owner("In which country is the clinic?", "Germany, with data in Frankfurt.")]})
        self.assertTrue(out["ok"], out)

    def test_a_question_settled_by_a_plain_yes_is_never_asked_again(self):
        p = self.project()
        call_ = p.ask("tech-lead", "What is the back end built with?")
        country = owner("In which country is the clinic?", "Germany, with data in Frankfurt.")
        said = p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "x", "product": "a clinic's bookings", "ask": [p.choice(), country]})
        prompt = p.choices("yes to all")[1]["prompt"]
        self.assertTrue(said)
        call_ = p.ask("tech-lead", project="in Java 21")
        p.write_files()
        p.agent("tech-lead", prompt, [("Read", {"file_path": prompt.split()[1]}), call_])
        out = self.hand(p, p.done(ask=[owner("In which country is the clinic?", "Germany.")]))
        self.assertFalse(out["ok"])
        self.assertIn("was settled already", out["plain"])
        self.assertTrue(self.hand(p, p.done())["ok"])


class NoCountryFromAHint(Case):
    """A currency, a language or a phone format is no country: what rests on that only is a question (#1108)."""

    def test_an_assumption_or_a_reason_whose_only_ground_is_a_hint_is_refused(self):
        p = self.project()
        write(".garura/product/product/README.md", "# A clinic's bookings\n\nA visit costs 40 euros, texts go out in German to +49 numbers.\nThe clinic is in Berlin, Germany.\n")
        p.ask("tech-lead", "What is the back end built with?")
        form = {"status": "needs-person", "says": "x", "product": "x", "ask": [p.choice()], "assumptions": [{"says": "The clinic is in the EU; prices are in euros", "rests_on": ".garura/product/product/README.md:3"}]}
        out = self.hand(p, form)
        self.assertFalse(out["ok"])
        self.assertIn("a currency, a language or a phone format is no country", out["plain"])
        form["assumptions"] = []
        form["ask"] = [p.choice(because="Prices in euros mean the data stays in the EU.")]
        self.assertIn("a currency, a language or a phone format is no country", self.hand(p, form)["plain"])
        form["ask"] = [p.choice()]
        form["assumptions"] = [{"says": "The clinic is in Germany", "rests_on": ".garura/product/product/README.md:4"}]
        self.assertTrue(self.hand(p, form)["ok"])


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
                              ("approve --id mu-20261214-001 --by me", "it used `approve`"), ("rule submit --id x", "it used `rule submit`"),
                              ("answer --issue 9 --role tech-lead --source person --by me", "its own words to the context as those of a person"), ("trace --id c9-000000000000", "it used `trace`"),
                              ("used --issue 9 --role tech-lead --for-command design-tech --id c9-000000000000", "it used `used`")):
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
        self.incomplete(p, ".garura/product/arch/adr/001-java.md was written before a person settled")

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
                write(p.issue + "/evidence/design-tech-20261214-1200.md", "# The run\n")
                code, said = p.check()
                self.assertEqual(code, 0, said)
                (run,) = json.loads(read(p.issue + "/checkpoint/design-tech-usage.json"))["runs"].values()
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

    def test_what_the_role_rested_its_work_on_is_counted_once_when_the_run_is_whole(self):
        path = ".garura/core/context/learning/used.json"
        p = self.project("light")
        call_ = p.ask("tech-lead", "What is the back end built with?")
        p.work_of(p.started["prompt"], "tech-lead", [call_], {"status": "needs-person", "says": "x", "ask": [p.choice()]})
        self.assertEqual(p.check()[0], 1)
        self.assertFalse(os.path.exists(path))  # not finished yet
        p.close()
        p = self.project("light")
        p.whole(0)
        for _ in range(2):
            self.assertEqual(p.check()[0], 0)
            self.assertEqual(json.loads(read(path))["counts"], {"tech-lead": {"knowledge/technology/java.md": 1, "knowledge/technology/node.md": 1}})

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
        self.assertEqual(m["context"], 10 + 1000 + 100000)  # what it held at its last call, cached and not: no sum

    def test_every_run_leaves_one_file_with_each_start_and_the_command_itself(self):
        p = self.project("light")
        p.whole(0)
        p.check()
        data = json.loads(read(p.issue + "/checkpoint/design-tech-usage.json"))
        (run,) = data["runs"].values()
        self.assertEqual([(s["who"], s["job"]) for s in run["starts"]], [("the command itself", None), ("tech-lead", "design"), ("tech-lead", "design")])
        self.assertEqual(run["total"]["context_usd"], 0.02)  # the made-up finder says one cent for each request
        self.assertTrue(run["roles_collect"])
        self.assertEqual(set(run["total"]), set(usage.NUMBERS))
        self.assertTrue(all("context" in s for s in run["starts"]))

    def test_defect_a_finished_run_leaves_its_numbers_in_one_file_and_nothing_directly_in_the_project_folder(self):
        p = self.project("light")
        p.whole(0)
        code, out = p.check()
        self.assertEqual(code, 0, out)
        (run,) = json.loads(read(p.issue + "/checkpoint/design-tech-usage.json"))["runs"].values()
        self.assertEqual([s["who"] for s in run["starts"]], ["the command itself", "tech-lead", "tech-lead"])
        folder = ".garura/project"
        self.assertEqual([n for n in os.listdir(folder) if os.path.isfile(os.path.join(folder, n))], [])

    def starts_of(self, p):
        (run,) = json.loads(read(p.issue + "/checkpoint/design-tech-usage.json"))["runs"].values()
        return run["starts"]

    def test_a_session_that_did_not_do_the_run_is_never_counted(self):
        """A session named in the run that worked elsewhere (another project's folder, another root) is no part of it, however busy."""
        p = self.project("light")
        p.whole(0)
        other = os.path.join(p.projects, "-somewhere-else", "1111-outsider.jsonl")
        write(other, json.dumps(dict(self.turn(1, model="claude-opus-5-5", input_tokens=5, cache_read_input_tokens=744941), timestamp=run_check.stamp(time.time()), cwd="/somewhere/else")) + "\n")
        p.run.data["sessions"].insert(0, "1111-outsider")
        p.run.save()
        p.check()
        starts = self.starts_of(p)
        self.assertEqual([s["who"] for s in starts], ["the command itself", "tech-lead", "tech-lead"])
        self.assertTrue(all(s["largest"] < 744941 for s in starts), starts)

    def test_each_start_is_named_by_what_happened_when_claude_code_copied_the_background_in(self):
        """Claude Code copies what the person said before into a new agent's record, ahead of its brief: that is no start and no waking."""
        p = self.project("light")
        p.run.data["started"] -= 600
        p.run.save()
        p.whole(0)
        for path in sorted(glob.glob(os.path.join(p.session[:-6], "subagents", "agent-*.jsonl"))):
            lines = read(path)
            first = json.loads(lines.splitlines()[0])
            copied = {"type": "attachment", "isSidechain": True, "timestamp": run_check.stamp(time.time() - 300), "cwd": p.root,
                      "attachment": {"type": "queued_command", "prompt": "yes to all", "isMeta": True, "origin": {"kind": "unclassified"}}}
            self.assertNotIn("yes to all", lines)
            write(path, json.dumps(copied) + "\n" + lines)
            self.assertIn("briefs", first["message"]["content"])
        p.check()
        starts = self.starts_of(p)
        self.assertEqual([(s["who"], s["brief"], s.get("how")) for s in starts],
                         [("the command itself", None, None), ("tech-lead", "tech-lead-1", "started"), ("tech-lead", "tech-lead-2", "started")])
        self.assertTrue(all(s["seconds"] < 300 for s in starts[1:]), starts)


class TheLastPageAsItStands(unittest.TestCase):
    """S18 of /specify-product: the last page says what the model holds now, and every correction the person gave, in their own words."""

    def project(self):
        sys.path.insert(0, os.path.join(HERE, "..", "specify-product", "scripts"))
        import test_run_manifest as runs
        p = runs.ProductProject("specify-product", None, absent=runs.SpecifyProductRun.absent, level="standard", config="evidence: full\n", picks=runs.PICKS)
        self.addCleanup(p.close)
        p.started = p.start()
        p.collect(p.started)
        p.write_it(p.choices()[1]["prompt"])
        return p, runs.PRODUCT

    def correct(self, p, words):
        out = p.cli("fix", "--say", words)[1]
        self.assertEqual(out["next"], "start", out)
        return p.fixed(out["prompt"])

    def test_S18_two_corrections_show_in_the_persons_words_and_no_replaced_assumption(self):
        p, product = self.project()
        first = "Patients don't book on their phone. The front desk books for them, on the clinic's screen."
        self.correct(p, first)
        write(product + "/README.md", read(product + "/README.md").replace(
            "Patients of a physiotherapy clinic book their own visits, so the front desk stops taking the calls for it.",
            "Clinic visits lets the front desk book, move or cancel a patient's visit on the clinic's own screen."))
        write(product + "/ASSUMPTIONS.md", read(product + "/ASSUMPTIONS.md").replace("- A2 \u2014 a code", "- A2 \u2014 superseded: a code"))
        said = json.loads(read(p.work + "/analysis.json"))  # the analysis still says what the first round said, so nobody gets to approve it
        import features
        self.assertIn("A2, which was replaced", " ".join(features.analysis_problems(p.run)))
        write(p.work + "/analysis.json", dict(said, approve="The front desk books, moves or cancels a patient's visit on the clinic's own screen.", assumptions=said["assumptions"][:1]))
        for page in ("README.md", "intents/bi-1.md", "care/booking/book-visit.md"):  # no page leans on it any more
            write(product + "/" + page, read(product + "/" + page).replace(" (A2)", " (A1)").replace("A1, A2", "A1"))
        second = "Drop the code by email, the front desk knows each patient."
        self.correct(p, second)
        out = p.cli("page")[1]
        self.assertEqual(out["next"], "ask", features.analysis_problems(p.run))
        page = out["show"]
        approve = page.split("## What you approve\n", 1)[1].split("\n## ", 1)[0]
        self.assertTrue(approve.startswith("The front desk books, moves or cancels a patient's visit on the clinic's own screen.\n"), approve)
        self.assertNotIn("Patients book their own visits online", page)  # the first round's words, no longer what the model says
        changed = page.split("## What changed since last time\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn('You corrected the model 2 times, in your words:\n- "%s"\n- "%s"\nEach stands in full under Full files.' % (first, second), changed)
        self.assertNotIn("First time.", changed)
        assumptions = page.split("## Assumptions\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("A1", assumptions)
        self.assertNotIn("A2", assumptions)  # replaced, so left out
        self.assertIn("- [what you said, in full](%s/context/corrections/%s.md)" % (p.run.dir, p.run.command), page)

    def test_S18_a_long_correction_stands_whole_on_the_page_and_in_its_file(self):
        p, _ = self.project()
        said = " ".join("word%d" % n for n in range(1, 81))
        self.correct(p, said)
        page = p.cli("page")[1]["show"]
        self.assertIn('- "%s"' % said, page)
        kept = read(os.path.join(p.run.dir, "context", "corrections", p.run.command + ".md"))
        self.assertTrue(kept.startswith("# What you said, in full\n\n- "), kept)
        self.assertIn(', on the last page: "%s"' % said, kept)
        self.assertEqual([c["said"] for c in handoff.read(p.run)["corrections"]], [said])

    def test_S18_a_later_run_adds_its_corrections_after_the_earlier_ones(self):
        p, _ = self.project()
        handoff.note_correction(p.run, "said in the first run")
        handoff.forget(p.run)
        handoff.note_correction(p.run, "said in the second run")
        kept = read(handoff.corrections_file(p.run))
        self.assertLess(kept.index("said in the first run"), kept.index("said in the second run"))
        self.assertEqual([c["said"] for c in handoff.read(p.run)["corrections"]], ["said in the second run"])

    def test_S18_a_correction_is_kept_without_the_home_folder(self):
        p, _ = self.project()
        handoff.note_correction(p.run, "The brief is in %s/briefs/a.md\nand this stays." % os.path.expanduser("~"))
        kept = read(handoff.corrections_file(p.run))
        self.assertIn("The brief is in ~/briefs/a.md\nand this stays.", kept)

    def test_S18_a_correction_that_holds_a_secret_reaches_the_run_and_not_the_issues_records(self):
        p, _ = self.project()
        value = "Sup3r" + "SecretPass99"
        said = "The page is wrong: the clinic logs in with password=%s, not by email." % value
        out = p.cli("fix", "--say", said)[1]
        self.assertEqual(out["next"], "start", out)
        self.assertIn("not kept with the issue", out["notice"])
        self.assertNotIn(value, out["notice"])
        self.assertFalse(os.path.exists(handoff.corrections_file(p.run)))
        self.assertIn(said, read(os.path.join(p.run.work, "corrections.md")))  # git ignores this one
        given = "".join(read(f) for f in glob.glob(os.path.join(p.run.work, "*.json")))
        self.assertIn(value, given)
        p.fixed(out["prompt"])
        page = p.cli("page")[1]["show"]
        self.assertNotIn(value, page)
        self.assertIn("not kept with the issue", page)

    def test_S18_a_correction_is_never_written_through_a_link(self):
        p, _ = self.project()
        path = handoff.corrections_file(p.run)
        os.makedirs(os.path.dirname(path))
        write("mine.md", "mine\n")
        os.symlink(os.path.abspath("mine.md"), path)
        handoff.note_correction(p.run, "Bigger buttons.")
        self.assertEqual(read("mine.md"), "mine\n")
        self.assertIn("Bigger buttons.", read(os.path.join(p.run.work, "corrections.md")))
        self.assertIn("not kept with the issue", handoff.read(p.run)["corrections"][-1]["held"])

    def test_the_corrections_of_the_plan_stay_in_the_working_folder_which_git_ignores(self):
        """They may speak of the hidden eval, so they are never committed."""
        run = run_check.Run("design-tech", ".garura/project/issues/7")
        run.command = "shape-work"
        self.assertEqual(handoff.corrections_file(run), os.path.join(run.work, "corrections.md"))


class ALeadWithNoNamesScript(Case):
    def test_a_lead_with_no_names_script_keeps_its_own_approve(self):
        p = self.project()
        p.write_it((p.collect(p.started), p.choices()[1])[1]["prompt"])
        p.cli("fix", "--say", "use two databases")
        self.assertIsNone(handoff.lead_of(p.run.manifest()).get("names"))
        self.assertIsNone(handoff.names_of(p.run)["analysis"])
        page, _ = handoff.last_page(p.run, handoff.read(p.run))
        approve = page.split("## What you approve\n", 1)[1]
        self.assertTrue(approve.startswith("It is one service in Java that keeps its visits in one database."), approve[:120])
        self.assertIn('- "use two databases"', page)


if __name__ == "__main__":
    assert PICKS  # the made-up finder's answers are in test_manifest_support.py
    unittest.main()
