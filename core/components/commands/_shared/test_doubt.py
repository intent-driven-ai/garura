#!/usr/bin/env python3
"""doubt.py: the brief of the doubt on risky work, what it refuses, and the page the person answers.

    python3 test_doubt.py
"""
import json
import os
import sys
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import depth  # noqa: E402
import doubt  # noqa: E402
import run_check  # noqa: E402
import stop_page  # noqa: E402
from test_manifest_support import APPROACH, DELETES, DOUBT_PAGE, PAGE, Project, call, says_what_changed, write


class Doubt(unittest.TestCase):
    def project(self, command="build-work", level="standard", checks=""):
        p = Project(command, level=level, config="evidence: off\n" + checks)
        self.addCleanup(p.close)
        with open(".garura/project/issues/9/specs/plan.md", encoding="utf-8") as fh:
            plan = fh.read()
        write(".garura/project/issues/9/specs/plan.md", plan.replace("Task 2: Book a visit", "Task 2: Delete a visit"))
        p.start()
        self.place = p.work + ("/task-2" if command == "build-work" else "")
        write(self.place + "/approach.md", APPROACH)
        return p

    def ask(self, p, *more):
        task = ["--task", "2"] if p.command == "build-work" else []
        return call(doubt.main, ["brief", "--command", p.command, "--issue-dir", p.issue] + task + list(more))

    def text(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def test_the_brief_holds_the_approach_the_contract_its_feature_and_the_practice_and_no_more(self):
        p = self.project()
        code, out = self.ask(p)
        self.assertEqual((code, out["round"], out["effort"]), (0, 1, "medium"), out)
        label = run_check.read_json(agent_brief.label_of(out["brief"]))
        self.assertEqual((label["agent"], label["job"], label["task"]), ("fresh-eyes-reviewer", "doubt", "2"))
        self.assertEqual([i["path"] for i in label["inputs"]], [".garura/product/product/fn-book.md"])
        self.assertEqual(label["pages"], [])  # no page is copied: the reviewer asks for what its role must know (ADR 079)
        text = self.text(out["brief"])
        for part in ("A cancelled visit is marked", "a visit row is never removed", "Treat its author as overconfident", "Collect what you must know yourself",
                     "the conversation the work was made in", "the author's words about the change"):
            self.assertIn(part, text)

    def test_an_approach_that_claims_to_be_right_is_the_wrong_length_or_leaves_the_contract_out_is_refused(self):
        p = self.project()
        for text, said in ((APPROACH.replace("A second cancel", "I think a second cancel"), "leave that to the reviewer"),
                           (APPROACH.replace("The reminder of the visit is taken off the queue in the\nsame transaction. A second cancel of the "
                                             "same visit changes nothing.", ""), "three to five sentences"),
                           (APPROACH.replace("fn-book/criterion-1", "the criterion"), "leaves out fn-book/criterion-1"),
                           (APPROACH + "\n## Why\nIt is simple.\n", "two parts and nothing else")):
            write(self.place + "/approach.md", text)
            code, out = self.ask(p)
            self.assertEqual(code, 1, text)
            self.assertIn(said, out["plain"])
        self.assertFalse(os.path.isdir(p.issue + "/context/briefs/build-work") and [f for f in os.listdir(p.issue + "/context/briefs/build-work") if "fresh" in f])

    def test_keep_writes_what_the_reviewer_handed_in_where_the_author_reads_it(self):
        """What a look found reaches doubt.md, then doubt-2.md, from the reviewer's JSON; nobody copies it by hand."""
        p = self.project(level="deep")
        self.ask(p)
        finding = {"where": "src/visits.py:40", "what": "the reminder can go out before the cancel is stored", "breaks": "fn-book/criterion-1"}
        p.hand_in("fresh-eyes-reviewer", {"status": "done", "says": "One fault.", "findings": [finding]})
        code, out = call(doubt.main, ["keep", "--command", "build-work", "--issue-dir", p.issue, "--task", "2"])
        self.assertEqual((code, out["findings"]), (0, 1), out)
        self.assertIn("the reminder can go out before the cancel is stored", self.text(self.place + "/doubt.md"))
        self.assertEqual(self.ask(p)[1]["round"], 2)
        p.hand_in("fresh-eyes-reviewer", {"status": "done", "says": "Nothing wrong."})
        call(doubt.main, ["keep", "--command", "build-work", "--issue-dir", p.issue, "--task", "2"])
        self.assertEqual(self.text(self.place + "/doubt-2.md"), "I found no fault.\n")

    def test_keep_before_any_look_says_so(self):
        p = self.project()
        code, out = call(doubt.main, ["keep", "--command", "build-work", "--issue-dir", p.issue, "--task", "2"])
        self.assertEqual(code, 1)
        self.assertIn("No look was handed in yet", out["plain"])

    def test_once_is_one_look_also_when_the_approach_changed_after_it(self):
        p = self.project()
        self.assertEqual(self.ask(p)[1]["round"], 1)
        write(self.place + "/doubt.md", "The reminder can go out first.\n")
        write(self.place + "/approach.md", APPROACH.replace("changes nothing", "is refused"))
        self.assertIn("doubted once, and that is the most", self.ask(p)[1]["plain"])

    def test_twice_is_a_second_new_look_also_when_nothing_changed_and_there_is_no_third(self):
        for text in (APPROACH, APPROACH.replace("changes nothing", "says that it was cancelled already")):
            p = self.project(level="deep")
            self.ask(p)
            self.assertIn("what the first look found is not in", self.ask(p)[1]["plain"])  # two looks at once are not two looks
            write(self.place + "/doubt.md", "The reminder can go out first.\n")
            write(self.place + "/approach.md", text)
            code, out = self.ask(p)
            self.assertEqual((code, out["round"]), (0, 2), out)
            self.assertNotEqual(out["brief"], self.place)
            write(self.place + "/doubt-2.md", "I found no fault.\n")
            self.assertIn("doubted twice, and that is the most", self.ask(p)[1]["plain"])

    def test_the_second_reviewer_is_never_told_of_the_first_one(self):
        p = self.project(level="deep")
        self.ask(p)
        write(self.place + "/doubt.md", "The reminder can go out first.\n")
        out = self.ask(p)[1]
        text = self.text(out["brief"])
        for word in ("The reminder can go out first", "round 2", "doubt.md", "second look"):
            self.assertNotIn(word, text)
        for said in ("The reviewer found that a second cancel is open.", "After the first look the reminder goes first."):
            write(self.place + "/approach.md", APPROACH.replace("A second cancel of the same visit changes nothing.", said))
            self.assertIn("tells of an earlier look", "; ".join(doubt.problems(self.text(self.place + "/approach.md"))))

    def test_a_project_that_says_on_as_before_gets_one_look(self):
        p = self.project(level="deep", checks="checks:\n  doubt-check: on\n")
        self.assertEqual(self.ask(p)[1]["round"], 1)
        write(self.place + "/doubt.md", "x\n")
        self.assertIn("that is the most", self.ask(p)[1]["plain"])

    def test_at_light_no_brief_is_written_unless_the_person_turned_it_on(self):
        code, out = self.ask(self.project(level="light"))
        self.assertEqual((code, "checks.doubt-check is off" in out["plain"]), (1, True), out)
        self.assertEqual(self.ask(self.project(level="light", checks="checks:\n  doubt-check: once\n"))[0], 0)

    def test_a_review_of_what_is_risky_never_narrows_a_doubt(self):
        p = self.project(checks="checks:\n  fresh-review: risky\n")
        code, out = self.ask(p)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Read only what belongs to these features", self.text(out["brief"]))

    def test_a_fix_is_doubted_the_same_way(self):
        p = self.project("fix-work")
        write(p.work + "/report.md", "A deleted visit comes back.\n")
        write(p.work + "/analysis.json", {"feature": {"id": "fn-book"}})
        code, out = self.ask(p)
        self.assertEqual(code, 0, out)
        self.assertIn(".garura/product/product/fn-book.md", self.text(out["brief"]))

    def test_the_page_must_say_what_the_doubt_found_and_is_kept_beside_the_task(self):
        p = self.project()
        draft = self.place + "/stop-draft.md"
        argv = ["--command", "build-work", "--issue-dir", p.issue, "--draft", draft, "--doubt", "--task", "2"]
        write(draft, PAGE)
        code, out = call(stop_page.main, argv)
        self.assertEqual(code, 1)
        self.assertIn("What the doubt check found", out["errors"][0])
        write(draft, DOUBT_PAGE)
        self.assertEqual(call(stop_page.main, argv)[1]["page"], p.work + "/task-2/stop.md")

    def test_after_two_looks_the_page_says_what_each_one_found_and_the_yes_waits_for_both(self):
        p = self.project(level="deep")
        write(self.place + "/doubt.md", "x\n")
        draft = self.place + "/stop-draft.md"
        argv = ["--command", "build-work", "--issue-dir", p.issue, "--draft", draft, "--doubt", "--task", "2"]
        self.assertIn("doubt-2.md", run_check.record_beside(p.run, "yes, approved", "2")["plain"])
        write(self.place + "/doubt-2.md", "x\n")
        write(draft, DOUBT_PAGE)
        self.assertIn("what the first look and the second look found", call(stop_page.main, argv)[1]["errors"][0])
        write(draft, DOUBT_PAGE.replace("It found no fault.", "The first look found no fault. The second look found none either."))
        self.assertTrue(call(stop_page.main, argv)[1]["ok"])

    def test_risky_work_waits_for_a_yes_or_a_reason_and_only_while_the_check_is_on(self):
        p = self.project()
        on, words = depth.load(p.work + "/depth.json"), ["delete"]
        self.assertIn("no one said yes to its approach", doubt.unanswered(p.work, words, on, "2"))
        self.assertIsNone(doubt.unanswered(p.work, [], on, "2"))
        self.assertIsNone(doubt.unanswered(p.work, words, on, "2", "it removes a button, and no data"))
        self.assertEqual(json.loads(self.text(self.place + "/risk.json"))["touches"], False)
        self.assertIn("no one said yes", doubt.unanswered(p.work, words, on, "2"))  # a reason is given with the call, each time
        write(self.place + "/answer.json", {"words": "yes"})
        self.assertIsNotNone(doubt.unanswered(p.work, words, on, "2"), "a yes that does not say what it was given for let the task end")
        os.remove(self.place + "/answer.json")
        self.assertTrue(p.approve("2")["ok"])
        self.assertIsNone(doubt.unanswered(p.work, words, on, "2"))
        light = self.project(level="light")
        self.assertIsNone(doubt.unanswered(light.work, words, depth.load(light.work + "/depth.json"), "2"))


class TheYes(unittest.TestCase):
    """When a yes to the approach to risky work is taken, and what is asked again once the approach changed after it."""

    def project(self, command, level="standard"):
        p = Project(command, level=level, config="evidence: off\n")
        self.addCleanup(p.close)
        p.make_risky().start()
        self.task = "2" if command == "build-work" else None
        return p

    def test_with_the_check_off_a_yes_is_recorded_with_no_findings_to_wait_for(self):
        """fn-doubt-risky-approach criterion-4, fn-doubt-risky-fix criterion-5"""
        for command in ("build-work", "fix-work"):
            with self.subTest(command=command):
                p = self.project(command, "light")
                p.approach(task=self.task)
                self.assertTrue(p.show_page(self.task)["ok"])
                out = p.say_yes(self.task, "yes, go")
                self.assertTrue(out["ok"], out)
                with open(p.issue + "/evidence/approvals.md", encoding="utf-8") as fh:
                    self.assertIn('"yes, go"', fh.read())
                p.close()

    def test_a_yes_is_none_to_an_approach_that_changed_after_its_page_was_made(self):
        """fn-doubt-risky-approach never-4, fn-doubt-risky-fix never-4"""
        for command in ("build-work", "fix-work"):
            with self.subTest(command=command):
                p = self.project(command, "light")
                p.approach(task=self.task)
                p.show_page(self.task)
                p.approach(DELETES, self.task)
                out = p.say_yes(self.task)
                self.assertFalse(out["ok"], out)
                self.assertIn("changed after the page was made", out["plain"])
                self.assertFalse(os.path.exists(p.place_of(self.task) + "/answer.json"))
                p.show_page(self.task)
                self.assertTrue(p.say_yes(self.task)["ok"])
                p.close()

    def test_a_long_change_hides_no_other_one(self):
        """What the person reads names each part that changed."""
        p = self.project("build-work")
        self.assertTrue(p.approve("2")["ok"])
        said = "Every visit older than a month is dropped by a job that runs each night, whatever its state is and whoever made it, one after the other. "
        p.approach("## Approach\n" + said * 3 + "\n\n## Contract\n- fn-book/criterion-1: a person cancels their own visit.\n"
                   "- Design, Data: a visit row is removed after thirty days.\n", "2")
        p.change(".garura/product/product/fn-book.md", "the free times", "the taken times")
        plain = doubt.changed(p.work, "2")
        for name in ("(the approach) ", "(the contract) ", "(the feature page) "):
            self.assertEqual(plain.count(name), 2, plain)
        self.assertTrue(says_what_changed(plain, "never removed", "after thirty days"), plain)
        self.assertIn("taken times", plain)
        p.approach(APPROACH.replace("cancels their own visit.", "cancels their own visit, " + "and is told so in a message, " * 8 + "each time.")
                   .replace("a visit row is never removed", "a visit row is deleted"), "2")
        self.assertTrue(says_what_changed(doubt.changed(p.work, "2"), "never removed", "a visit row is deleted"))
        for old, new in (("A cancelled visit is marked as cancelled and", "A cancelled call is noted as cancelled, " + "with its reason, " * 12 + "and"),
                         ("A cancelled visit", "A log is written first. A cancelled visit")):
            p.approach(APPROACH.replace(old, new).replace("its row stays", "its row is deleted"), "2")
            self.assertTrue(says_what_changed(doubt.changed(p.work, "2"), "its row stays", "its row is deleted"))

    def test_the_same_computer_is_known_whatever_is_plugged_in(self):
        self.assertEqual(doubt.computer(), doubt.computer())
        with unittest.mock.patch("uuid.getnode", return_value=0x0200DEADBEEF):
            here = doubt.computer()
        self.assertEqual(here, doubt.computer())
        if sys.platform == "darwin":
            self.assertRegex(here, r"^[\w-]{30,}$")
        with unittest.mock.patch.object(doubt.subprocess, "run", side_effect=OSError), unittest.mock.patch.object(doubt.sys, "platform", "darwin"):
            self.assertIsNone(doubt.computer())
        with unittest.mock.patch.object(doubt.sys, "platform", "linux"), unittest.mock.patch.object(doubt.rollback, "read", return_value="abc\n"):
            self.assertEqual(doubt.computer(), "abc")

    def test_an_approach_that_changed_after_the_yes_is_doubted_anew_and_no_yes_is_taken_before_that_look(self):
        """fn-doubt-risky-approach never-4, fn-doubt-risky-fix never-1"""
        for command, started_again in (("build-work", []), ("build-work", ["--new"]), ("fix-work", [])):
            with self.subTest(command=command, started_again=started_again):
                p = self.project(command)
                self.assertTrue(p.approve(self.task)["ok"])
                p.again(*started_again)
                p.approach(DELETES, self.task)
                p.show_page(self.task)
                self.assertFalse(p.say_yes(self.task)["ok"], "a yes was taken with only the findings on the old approach")
                asked = p.ask_doubt(self.task)
                self.assertTrue(asked["ok"], asked)
                p.show_page(self.task)
                self.assertFalse(p.say_yes(self.task)["ok"], "a yes was taken before the new look was answered")
                p.answer_doubt(self.task)
                p.approach(DELETES.replace("changes nothing", "is refused"), self.task)  # put right by what the look found
                self.assertTrue(p.show_page(self.task)["ok"])
                out = p.say_yes(self.task)
                self.assertTrue(out["ok"], out)
                p.close()

    def test_the_page_of_the_new_question_says_when_they_said_yes_and_what_is_different(self):
        """fn-doubt-risky-approach never-4, fn-doubt-risky-fix never-4: the script puts it there, and not the writer of the page."""
        for command, level in (("build-work", "standard"), ("build-work", "light"), ("fix-work", "standard")):
            with self.subTest(command=command, level=level):
                p = self.project(command, level)
                p.approach(task=self.task)
                if level != "light":
                    p.ask_doubt(self.task)
                    p.answer_doubt(self.task)
                p.show_page(self.task)
                p.say_yes(self.task)
                p.approach(DELETES, self.task)
                if level != "light" and p.ask_doubt(self.task)["ok"]:
                    p.answer_doubt(self.task)
                page = p.show_page(self.task)
                self.assertTrue(page["ok"], page)
                with open(page["page"], encoding="utf-8") as fh:
                    text = fh.read()
                self.assertTrue(says_what_changed(text, "row stays", "deleted for good"), text)
                p.close()


if __name__ == "__main__":
    unittest.main()
