#!/usr/bin/env python3
"""The run check: order, stops, leaks read from the session record, and how a run closes. Each
command's own manifest is tested beside the command (scripts/test_run_manifest.py).

    python3 test_run_check.py
"""
import datetime
import glob
import json
import os
import sys
import time
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import approvals  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import session_reads  # noqa: E402
from test_manifest_support import Project, call, write  # noqa: E402

MANIFEST = """command: demo
context: {must: [], may: []}
jobs: {build: code-builder}
steps:
  - id: read
    says: the input is read
    outputs: ["<W>/input.md"]
  - id: build
    says: the builder builds
    agent: code-builder
    job: build
    outputs: [{path: "<W>/green.json", key: ok, is: true}]
  - id: extra
    says: the extra check
    optional: nobody asked for it
    outputs: ["<W>/extra.md"]
  - id: stop
    says: the person agrees
    stop: human.demo
    page: "<W>/stop.md"
  - id: record
    says: the record is written
    outputs: ["<I>/evidence/demo-*.md"]
"""
# the input counts by its first file: what is added to it later (a correction) moves no step out of order (#1133)
FIRST = MANIFEST.replace('    outputs: ["<W>/input.md"]\n', '    outputs: ["<W>/input/*"]\n    counts: first\n')
# the product manager's run, in which the person corrects the model once (#1178)
PRODUCT_MANAGER = MANIFEST.replace("code-builder", "product-manager")


class Runs(unittest.TestCase):
    def setUp(self):
        self.p = self.project()

    def project(self, setting="on"):
        p = Project("demo", {"demo": setting}, text="run.yaml")
        self.addCleanup(p.close)
        write("run.yaml", MANIFEST)
        p.run.manifest_file = os.path.abspath("run.yaml")
        p.start()
        return p

    def until_agent(self):
        self.p.put(self.p.work + "/input.md")
        return self.p.brief("code-builder", "build", "--input", "the design=.garura/product/arch/DESIGN.md")

    def rest(self, answer="yes, build it"):
        self.p.put(self.p.work + "/green.json", {"ok": True})
        run_check.record_skip(self.p.run, "extra", "nobody asked")
        if answer:
            self.p.answer(answer)
        self.p.put(self.p.issue + "/evidence/demo-1.md", "# Run\n")

    def whole(self, calls=(), prompt=None, kind="code-builder", told=(), results=()):
        path, at = self.until_agent()
        self.p.agent(kind, prompt or "Read %s and do what it says." % path, calls, at, told, results)
        self.rest()
        return self.p.check()

    def leak(self, **how):
        code, out = self.whole(**how)
        self.assertEqual(code, 1, out)
        self.assertTrue(out["leaks"]["found"], out)
        return out["leaks"]["found"]

    def test_a_whole_run_closes_as_done_and_says_what_was_left_out(self):
        code, out = self.whole()
        self.assertEqual((code, out["ok"]), (0, True), out)
        self.assertEqual(out["skipped"], [{"step": "extra", "why": "nobody asked"}])
        self.assertTrue(out["stops"][0]["in_session"])
        self.assertEqual(self.p.closed_as()["step"], "done")

    def test_the_summary_counts_the_asks_the_finder_did_not_answer(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        one = {"work": "w", "at": stamp, "sections": []}
        asked = places.path("asked", issue_dir=self.p.run.dir)
        os.makedirs(asked, exist_ok=True)
        with open(os.path.join(asked, "code-builder.json"), "w", encoding="utf-8") as fh:
            json.dump({"asked": [dict(one, degraded={"from": "full", "reason": "the run reached its budget cap."}), dict(one, degraded={"from": "full", "reason": "x."}),
                                 dict(one, unanswered_because="the finder reached its spending cap, and the plain search could not read Phoenix context."), one]}, fh)
        code, out = self.p.check()
        self.assertEqual(out["asks"], {"plain_search": 2, "not_answered": 1}, out)
        self.assertIn("Asks answered by the plain search: 2; not answered: 1.", out["plain"])

    def test_the_run_record_gets_the_result_once(self):
        self.whole()
        record = self.p.issue + "/evidence/demo-1.md"
        for _ in range(2):
            self.p.check("--record", record)
        with open(record, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("## Run check"), 1)
        self.assertIn("Every step of the run was done, in order.", text)

    # steps

    def test_a_step_done_out_of_order_is_named(self):
        self.whole()
        old = self.p.began + 1
        os.utime(self.p.work + "/green.json", (old, old))
        code, out = self.p.check()
        self.assertEqual(code, 1)
        self.assertEqual(out["out_of_order"][0]["step"], "build")

    def test_a_step_done_again_after_an_earlier_one_was_redone_is_in_order(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        code, out = self.p.check()
        self.assertEqual(code, 0, out)

    def test_a_brief_written_again_before_the_agent_started_is_judged_by_the_one_it_started_from(self):
        self.until_agent()  # written, and never given to an agent
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        code, out = self.p.check()
        self.assertEqual((code, out["missing"], out["out_of_order"]), (0, [], []), out)
        self.assertIn("written again", out["warnings"][0]["what"])

    def test_a_brief_written_again_after_the_answer_changes_no_order(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        self.p.brief("code-builder", "build", "--input", "the design=.garura/product/arch/DESIGN.md")
        code, out = self.p.check()
        self.assertEqual((code, out["missing"], out["out_of_order"]), (0, [], []), out)

    def test_an_agent_that_started_before_the_step_before_it_was_redone_is_still_out_of_order(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.until_agent()  # the input is made again and a new brief written, and no agent read either
        self.rest()
        code, out = self.p.check()
        self.assertEqual((code, [o["step"] for o in out["out_of_order"]]), (1, ["build"]), out)

    def test_a_brief_no_agent_ever_started_from_is_still_missing(self):
        self.until_agent()
        self.rest()
        code, out = self.p.check()
        self.assertEqual((code, [m["step"] for m in out["missing"]]), (1, ["build"]), out)

    def test_an_output_of_an_earlier_run_does_not_count(self):
        self.whole()
        old = self.p.began - 500
        os.utime(self.p.work + "/input.md", (old, old))
        _, out = self.p.check()
        self.assertIn("from an earlier one", out["missing"][0]["what"])

    def test_a_check_that_failed_is_not_a_step_done(self):
        self.whole()
        self.p.put(self.p.work + "/green.json", {"ok": False}, self.p.began + 200)
        _, out = self.p.check()
        self.assertEqual(out["missing"][0]["step"], "build")

    def test_an_optional_step_left_out_without_a_word_is_missing(self):
        self.whole()
        self.p.run.data["skips"] = []
        self.p.run.save()
        _, out = self.p.check()
        self.assertEqual([m["step"] for m in out["missing"]], ["extra"])

    def test_input_kept_after_the_review_leaves_the_review_in_order(self):
        """#1133: a correction kept under input/ after the review used to put the review out of order."""
        for counts, wanted in (("first", []), ("last", ["build"])):
            with self.subTest(counts=counts):
                self.p = self.project()
                write("run.yaml", FIRST.replace("counts: first", "counts: " + counts))
                self.p.put(self.p.work + "/input/statement.md")
                path, at = self.p.brief("code-builder", "build", "--input", "the design=.garura/product/arch/DESIGN.md")
                self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
                self.rest()
                self.p.put(self.p.work + "/input/correction.md")
                code, out = self.p.check()
                self.assertEqual([o["step"] for o in out["out_of_order"]], wanted, out)
                if counts == "first":
                    self.assertEqual(code, 0, out)
                    self.assertTrue(out["plain"].startswith("Every step of the run was done, in order."), out["plain"])

    def test_counts_is_first_or_last(self):
        write("run.yaml", FIRST.replace("counts: first", "counts: newest"))
        code, out = self.p.check()
        self.assertEqual(code, 2)
        self.assertIn('the step read counts "newest"; counts is first or last', out["plain"])

    def test_only_an_optional_step_can_be_skipped(self):
        self.assertFalse(run_check.record_skip(self.p.run, "build", "no time")["ok"])

    def test_a_run_never_started_closes_as_incomplete(self):
        os.remove(self.p.run.file)
        code, out = self.p.check()
        self.assertEqual((code, self.p.closed_as()["step"]), (1, "incomplete"))
        self.assertEqual(out["leaks"]["checked"], "not checked")

    def test_an_open_run_is_gone_on_with_and_a_closed_one_is_not(self):
        self.assertTrue(run_check.start(self.p.run, self.p.projects)["resumed"])
        self.whole()
        self.p.run.data = run_check.read_json(self.p.run.file)
        self.assertFalse(run_check.start(self.p.run, self.p.projects)["resumed"])

    def test_a_wrong_manifest_is_never_a_pass(self):
        write("run.yaml", MANIFEST.replace("says: the input is read", "sais: x"))
        self.assertEqual(self.p.check()[0], 2)

    # stops

    def test_an_answer_the_person_never_typed_is_found(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest(answer=None)
        self.p.page()
        run_check.record_stop(self.p.run, "yes, approved by them")
        code, out = self.p.check()
        self.assertEqual(code, 1)
        self.assertIn("typed no such words", out["stops"][0]["why"])

    def test_words_of_an_agent_are_not_the_persons_answer(self):
        self.p.say("yes, approved", origin={"kind": "peer"})
        self.p.say("yes, approved", isMeta=True)
        session = session_reads.Session([run["sessions"][0] for run in [self.p.run.data]], ".", self.p.projects)
        self.assertEqual(session.typed(), [])

    def test_a_skip_needs_the_setting_off_and_a_reply_must_decide(self):
        self.assertFalse(run_check.record_stop(self.p.run, skipped=True)["ok"])
        for words in ("", "Sounds good!", "whatever you think"):
            self.assertFalse(run_check.record_stop(self.p.run, words)["ok"], words)
        off = self.project(setting="off")
        self.assertTrue(run_check.record_stop(off.run, skipped=True)["ok"])

    # the page of a stop

    def test_an_answer_without_its_page_is_refused(self):
        out = run_check.record_stop(self.p.run, "yes, build it")
        self.assertFalse(out["ok"])
        self.assertIn("not written by stop_page.py", out["plain"])

    def test_a_page_the_person_was_not_shown_is_found(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest(answer=None)
        self.p.page(show=False)
        self.p.answer("yes, build it", page=False)
        code, out = self.p.check()
        self.assertEqual(code, 1)
        self.assertIn("not shown the page", out["stops"][0]["why"])

    def test_a_page_changed_after_the_answer_is_found(self):
        self.whole()
        with open(self.p.work + "/stop.md", "a", encoding="utf-8") as fh:
            fh.write("One more thing.\n")
        _, out = self.p.check()
        self.assertIn("changed after", out["stops"][0]["why"])

    def test_a_page_of_an_earlier_run_is_not_the_page_of_this_one(self):
        self.p.page()
        run_check.start(self.p.run, self.p.projects, new=True)
        self.assertFalse(run_check.record_stop(self.p.run, "yes, build it")["ok"])

    def test_a_stop_whose_setting_is_off_needs_no_page(self):
        off = self.project(setting="off")
        self.assertTrue(run_check.record_stop(off.run, skipped=True)["ok"])

    def test_a_stop_with_no_page_in_the_manifest_is_a_wrong_manifest(self):
        write("run.yaml", MANIFEST.replace('    page: "<W>/stop.md"\n', ""))
        self.assertEqual(self.p.check()[0], 2)

    # the depth

    def test_the_run_record_names_the_depth_and_what_was_raised(self):
        self.whole()
        record = self.p.issue + "/evidence/demo-1.md"
        self.p.check("--record", record)
        with open(record, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("## Depth"), 1)
        self.assertIn("Depth: standard, from the default.", text)

    def test_a_level_nobody_typed_is_found_and_one_they_typed_is_not(self):
        self.p.run.data["depth"] = "deep"
        self.p.run.save()
        run_check.depths.write("demo", self.p.issue)
        _, out = self.whole()
        self.assertIn("typed no such level", out["missing"][-1]["what"])
        self.p = self.project()
        self.p.say("/demo --depth deep", at=self.p.began - 30)
        self.p.run.data["depth"] = "deep"
        self.p.run.save()
        run_check.depths.write("demo", self.p.issue)
        code, out = self.whole()
        self.assertEqual(code, 0, out)
        self.assertIn("Depth: deep, from what the person typed.", out["depth"])

    def test_a_depth_file_written_by_hand_is_found(self):
        write(self.p.work + "/depth.json", {"depth": "light", "highest": "light", "parts": {}})
        _, out = self.whole()
        self.assertIn("does not say what depth.py says now", out["missing"][0]["what"])

    # leaks

    def test_an_agent_that_opened_a_test_is_found(self):
        ways = [("Read", {"file_path": "<root>/tests/test_book.py"}),
                ("Grep", {"pattern": "book", "path": "tests"}),
                ("Edit", {"file_path": "tests/test_book.py", "old_string": "a", "new_string": "b"}),
                ("Bash", {"command": "cat src/book.py && sed -n 1,9p tests/test_book.py"}),
                ("Bash", {"command": "cd tests && ls && head -5 test_book.py"}),
                ("Bash", {"command": "find tests -name '*.py' | xargs cat"}),
                ("Bash", {"command": "find tests -name '*.py' -exec sed -n 1,5p {} +"}),
                ("Bash", {"command": "cat $(ls tests/test_*.py)"}),
                ("Bash", {"command": "ls tests/ | while read f; do cat $f; done"}),
                ("Bash", {"command": "ls tests; wc -l tests/test_book.py; cat tests/test_book.py"}),
                ("Bash", {"command": "git show HEAD:tests/test_book.py"}),
                ("Bash", {"command": "python3 - <<'PY'\nprint(open('tests/test_book.py').read())\nPY"})]
        for way in ways:
            with self.subTest(way=way):
                self.p = self.project()
                given = {k: v.replace("<root>", self.p.root) for k, v in way[1].items()}
                found = self.leak(calls=[(way[0], given)])
                self.assertIn("the test files", found[0]["what"])
                self.assertTrue(found[0]["path"].startswith("tests"))

    def warned(self, *commands, tool="Bash"):
        code, out = self.whole(calls=[(tool, c if isinstance(c, dict) else {"command": c}) for c in commands])
        self.assertEqual((code, out["leaks"]["found"]), (0, []), out)
        return out

    def test_the_three_listings_of_the_first_light_build_are_warnings_and_no_leak(self):
        issue = self.p.issue
        out = self.warned(
            "cd %s; cat .garura/product/product/fn-book.md; grep -n \"add_argument\\|sleep\" .claude/skills/build-work/scripts/run_checks.py "
            "| head -60; ls -la %s/context/build-work/task-3; .venv/bin/python --version" % (self.p.root, issue),
            "cat %s/specs/plan.md; ls -a %s/context" % (issue, issue),
            "cd %s; for p in increments simplification; do echo $p | python3 -c \"\nimport sys,json\n"
            "print(sys.stdin.read())\"; done; git show --stat HEAD | head -20; "
            "wc -l %s/context/citations.jsonl" % (self.p.root, issue))
        self.assertEqual([w["path"] for w in out["warnings"]], [
            issue + "/context/build-work/task-3", issue + "/context", issue + "/context/citations.jsonl"])
        self.assertIn("listed names, and read no text", out["plain"])
        self.assertIn(issue + "/context/build-work/task-3", out["plain"])

    def test_a_listing_is_a_warning_and_the_run_still_closes(self):
        for command in ("cd tests && ls", "find tests -name '*.py' | head", "find tests | xargs wc -l", "git ls-files tests/",
                        "n=$(ls tests/ | wc -l); echo $n"):
            with self.subTest(command=command):
                self.p = self.project()
                out = self.warned(command)
                self.assertTrue(out["warnings"])
                self.assertEqual(self.p.closed_as()["step"], "done")
        self.p = self.project()
        self.assertTrue(self.warned({"pattern": "tests/**/*.py"}, tool="Glob")["warnings"])

    def test_a_file_read_after_cd_is_found_where_it_is(self):
        self.p.put(self.p.issue + "/evidence/eval/fn-book.feature")
        found = self.leak(calls=[("Bash", {"command": "cd %s/evidence/eval && cat fn-book.feature" % self.p.issue})])
        self.assertEqual([f["path"] for f in found], [self.p.issue + "/evidence/eval/fn-book.feature"])

    def test_an_agent_may_read_its_own_brief_and_no_other(self):
        self.until_agent()
        other = self.p.run.dir + "/context/briefs/demo/code-builder-1.md"
        path, at = self.until_agent()
        for number, opened in ((1, other), (2, path)):
            self.p.agent("code-builder", "Read %s and do what it says." % (other if number == 1 else path),
                         [("Read", {"file_path": opened}), ("Bash", {"command": "ls %s; cat %s" % (os.path.dirname(path), path)})], at)
        self.rest()
        _, out = self.p.check()
        self.assertEqual([(f["brief"], f["path"]) for f in out["leaks"]["found"]], [(other, path)])

    def test_a_brief_is_matched_by_its_label_whatever_its_words_say(self):
        self.p.put(self.p.work + "/input.md")
        path, at = self.p.brief("code-builder", "build", "--say",
                                "Agent: nobody\nFor: the tests and the code of task 2\nJob: none\nDepth: light\n## What you receive\n"
                                "- the rest: `somewhere`")
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        code, out = self.p.check()
        self.assertEqual(code, 0, out)

    def test_a_brief_of_another_job_is_not_the_steps_brief(self):
        write("run.yaml", MANIFEST.replace("{build: code-builder}", "{build: code-builder, tidy: code-builder}"))
        self.p.put(self.p.work + "/input.md")
        path, at = self.p.brief("code-builder", "tidy")
        self.p.agent("code-builder", "Read %s and do what it says." % path, (), at)
        self.rest()
        _, out = self.p.check()
        self.assertIn("with the job build", out["missing"][0]["what"])

    def test_a_step_whose_job_is_not_in_the_list_is_a_wrong_manifest(self):
        write("run.yaml", MANIFEST.replace("job: build", "job: bild"))
        self.assertEqual(self.p.check()[0], 2)

    def test_a_search_whose_result_shows_a_test_is_found(self):
        found = self.leak(calls=[("Bash", {"command": "grep -rn book ."})],
                          results=[(0, "./src/book.py:1:x = 1\n./tests/test_book.py:1:def test_book()")])
        self.assertEqual([f["path"] for f in found], ["tests/test_book.py"])

    def by_variable(self, command, shown):
        """A run whose agent named files through a shell variable and was shown these words."""
        issue = self.p.issue
        self.p.put(issue + "/context/demo/pages/standards/rules/increments.md", "Cut the work into small pieces that each leave it working.\n")
        self.p.put(self.p.work + "/analysis.json", "what the author thinks of the work, in words no page holds\n")
        self.p.put(issue + "/evidence/eval/fn-book.feature", "Scenario: a past day is refused with its own message\n")
        return self.whole(calls=[("Bash", {"command": command % issue})], results=[(0, shown)])

    def test_a_path_with_a_shell_variable_is_judged_by_the_words_shown_and_never_by_its_name(self):
        code, out = self.by_variable("for p in increments simplification; do cat %s/context/demo/pages/standards/rules/$p.md; done",
                                     "Cut the work into small pieces that each leave it working.")
        # in this run the page was not gathered for the builder, so it is one it may not open
        self.assertEqual((code, len(out["leaks"]["found"])), (1, 1), out)
        self.p = self.project()
        code, out = self.by_variable("for p in increments simplification; do cat %s/context/demo/pages/standards/rules/$p.md; done", "cat: no such file")
        self.assertEqual((code, out["leaks"]["found"]), (0, []), out)
        self.assertIn("through a shell variable", out["warnings"][0]["what"])
        self.assertIn("$p.md", out["plain"])

    def test_a_working_file_shown_through_a_variable_is_a_leak_by_its_own_name(self):
        _, out = self.by_variable("f=analysis; cat %s/context/demo/$f.json", "what the author thinks of the work, in words no page holds")
        self.assertEqual([f["path"] for f in out["leaks"]["found"]], [self.p.work + "/analysis.json"])

    def test_a_path_in_the_hidden_eval_is_a_leak_even_with_a_variable_in_its_name(self):
        _, out = self.by_variable("for f in book cancel; do cat %s/evidence/eval/fn-$f.feature; done", "")
        self.assertIn("the hidden eval", out["leaks"]["found"][0]["what"])

    def test_work_that_only_mentions_a_test_is_no_leak(self):
        calls = [("Bash", {"command": "grep -rn book . --exclude-dir=tests"}),
                 ("Bash", {"command": "find . -name '*.py' -not -path './tests/*'"}),
                 ("Bash", {"command": "cat > pyproject.toml <<'E'\ntestpaths = ['tests/unit']\nE"}),
                 ("Bash", {"command": "echo 'not opening tests/test_book.py'; python3 -m py_compile src/book.py"}),
                 ("Write", {"file_path": "README.md", "content": "run tests/test_book.py"}),
                 ("Read", {"file_path": "/usr/lib/python3/test/test_x.py"}),
                 ("Read", {"file_path": ".garura/product/arch/DESIGN.md"})]
        code, out = self.whole(calls=calls, results=[(0, "src/book.py:1:x = 1")])
        self.assertEqual(code, 0, out)

    def test_other_words_than_the_brief_are_a_leak(self):
        path, at = self.until_agent()
        self.p.agent("code-builder", "Read %s and do what it says. The test checks x == 2." % path, (), at)
        self.rest()
        _, out = self.p.check()
        self.assertIn("other words", out["leaks"]["found"][0]["what"])

    def test_words_sent_to_an_agent_while_it_works_are_a_leak(self):
        self.assertIn("sent more words", self.leak(told=["the test wants a 400"])[0]["what"])

    def test_an_agent_with_no_brief_is_a_leak(self):
        self.p.agent("code-builder", "Build it; the tests are in tests/.", at=self.p.began + 30)
        _, out = self.whole()
        self.assertIn("without a brief", out["leaks"]["found"][0]["what"])

    def test_an_agent_of_another_commands_run_is_left_alone(self):
        self.p.agent("code-builder", "Read .garura/project/issues/9/context/briefs/other/code-builder-1.md and do what it says.")
        self.assertEqual(self.whole()[0], 0)

    def test_a_fork_holds_the_conversation(self):
        self.assertIn("fork", self.leak(kind="fork")[0]["what"])

    def test_a_brief_no_agent_started_from_is_missing(self):
        self.until_agent()
        self.rest()
        _, out = self.p.check()
        self.assertIn("no agent was started from", out["missing"][0]["what"])

    def test_an_agent_whose_record_is_gone_is_not_checked_and_not_ok_to_call_clean(self):
        path, _ = self.until_agent()
        self.p.records.append({"type": "assistant", "timestamp": run_check.stamp(self.p.now()), "message": {"content": [
            {"type": "tool_use", "id": "a", "name": "Agent", "input": {"prompt": "Read %s and do what it says." % path}}]}})
        self.rest()
        code, out = self.p.check()
        self.assertEqual(code, 0, out)
        self.assertEqual(out["leaks"]["checked"], "not checked")
        self.assertIn("was not checked", out["plain"])

    def test_with_no_session_record_leaks_are_not_checked_never_ok(self):
        self.until_agent()
        self.rest()
        os.remove(self.p.session)
        code, out = self.p.check()
        self.assertEqual(code, 0, out)
        self.assertEqual(out["leaks"]["checked"], "not checked")
        self.assertEqual(out["stops"][0]["in_session"], "not checked")
        self.assertNotIn("No agent opened", out["plain"])

    def test_a_leak_ends_the_run_and_a_missing_step_does_not(self):
        self.leak(calls=[("Read", {"file_path": "tests/test_book.py"})])
        self.assertTrue(run_check.read_json(self.p.run.file)["closed"])
        self.assertEqual(self.p.closed_as()["step"], "incomplete")
        self.p = self.project()
        self.p.check()
        self.assertIsNone(run_check.read_json(self.p.run.file).get("closed"))

    # what a product manager is handed in a correction round, and what it may open (#1178)

    def correction_round(self, calls):
        """A run of the product manager after the person corrected the model once: its brief hands over the person's words in a
        to-product-manager-*.json, beside what was decided, which names the earlier answers of its role."""
        write("run.yaml", PRODUCT_MANAGER)
        self.p.put(self.p.work + "/input.md")
        said = self.p.work + "/to-product-manager-1.json"
        decided = self.p.work + "/to-product-manager-decided.json"
        earlier = self.p.work + "/handed-in/product-manager-1.json"
        self.p.put(said, {"from": "the person", "problems": ["The refund limit is 30 days, not 14."]})
        self.p.put(earlier, {"status": "done", "says": "The model is written."})
        self.p.put(decided, {"answers": [], "handed_in": ["%s holds what the first product manager handed in" % earlier]})
        path, at = self.p.brief("product-manager", "build", "--input", "what is wrong=" + said, "--input", "what was decided=" + decided,
                                "--input", "the model=.garura/product/product")
        self.p.agent("product-manager", "Read %s and do what it says." % path, [("Read", {"file_path": path})] + calls, at)
        self.rest()
        return self.p.check()

    def test_S14_a_correction_round_passes_the_persons_words_and_counts_no_leak(self):
        work = self.p.work
        code, out = self.correction_round([("Read", {"file_path": work + "/to-product-manager-1.json"}),
                                           ("Read", {"file_path": work + "/to-product-manager-decided.json"}),
                                           ("Bash", {"command": "cat %s/%s/handed-in/product-manager-1.json" % (self.p.root, work)}),
                                           ("Read", {"file_path": ".garura/product/product/README.md"})])
        self.assertEqual(out["leaks"]["found"], [], out)
        self.assertEqual(code, 0, out)

    def test_an_agent_that_opens_an_earlier_answer_is_a_leak_named_by_a_relative_path(self):
        root, work = self.p.root, self.p.work
        _, out = self.correction_round([("Read", {"file_path": "%s/%s/cap-C1/answer.json" % (root, work)}),
                                        ("Bash", {"command": "git -C %s log -5" % root})])
        self.assertEqual([f["path"] for f in out["leaks"]["found"]], [work + "/cap-C1/answer.json"], out)  # the history it may read (#1249)
        self.assertNotIn(root, out["plain"])
        self.assertNotIn(root, json.dumps(self.p.closed_as()))

    # who approved, and the paths a record quotes (#1132)

    def test_S11_the_approver_is_the_username_else_the_product_owner_never_the_git_name(self):
        self.whole()
        self.assertEqual(approvals.read(self.p.issue)[0]["by"], "the product owner")  # the local tracker knows no username; git says "test"
        self.assertEqual(run_check.read_json(self.p.run.file)["approver"], "the product owner")
        with unittest.mock.patch.object(approvals.tracker, "me", return_value="dwhitfield") as me:
            self.p = self.project()
            self.whole()
            self.assertEqual(approvals.read(self.p.issue)[0]["by"], "dwhitfield")
            self.assertEqual(run_check.read_json(self.p.run.file)["approver"], "dwhitfield")
            self.assertEqual(me.call_count, 1)  # asked once, at the start, and kept for the run

    def manager(self, calls):
        """A whole run of the product manager, who makes the calls named."""
        write("run.yaml", PRODUCT_MANAGER)
        self.p.put(self.p.work + "/input.md")
        path, at = self.p.brief("product-manager", "build", "--input", "the model=.garura/product/product")
        self.p.agent("product-manager", "Read %s and do what it says." % path, calls, at)
        self.rest()

    def test_S11_no_run_record_quotes_a_home_path(self):
        home = os.path.dirname(self.p.root)
        elsewhere = os.path.join(home, "notes", "refunds.md")
        leak = lambda: [("Read", {"file_path": "%s/%s/evidence/demo-0.md" % (self.p.root, self.p.issue)})]  # noqa: E731
        with unittest.mock.patch.dict(os.environ, {"HOME": home}):
            self.manager(leak())
            record = self.p.issue + "/evidence/demo-1.md"
            self.p.check("--record", record)
            with open(record, encoding="utf-8") as fh:
                full = fh.read()
            self.p = Project("demo", text="run.yaml", config="evidence: summary\n")
            self.addCleanup(self.p.close)
            write("run.yaml", MANIFEST)
            self.p.run.manifest_file = os.path.abspath("run.yaml")
            self.p.start()
            self.manager(leak())
            _, out = self.p.check("--summary", "Read %s and %s/src/book.py; the refund limit stays open." % (elsewhere, self.p.root))
            with open(out["record"], encoding="utf-8") as fh:
                summary = fh.read()
        for text in (full, summary):
            self.assertIn(".garura/project/issues/9/evidence/demo-0.md", text)
            self.assertNotIn(home, text)
        self.assertIn("Read ~/notes/refunds.md and src/book.py;", summary)

    def test_a_reviewer_that_read_the_commit_messages_is_found(self):
        write("run.yaml", MANIFEST.replace("code-builder", "code-reviewer"))
        self.p.put(self.p.work + "/input.md")
        path, at = self.p.brief("code-reviewer", "build")
        self.p.agent("code-reviewer", "Read %s and do what it says." % path,
                     [("Bash", {"command": "git diff main..HEAD -- src; git -C . log -3"})], at)
        self.rest()
        _, out = self.p.check()
        self.assertEqual([f["path"] for f in out["leaks"]["found"]], ["git diff main..HEAD -- src; git -C . log -3"])


class TheProduct(unittest.TestCase):
    """#1137: start decides which product a run is on, keeps it for the issue and prints that product's places."""

    def setUp(self):
        self.p = Runs.project(self)
        os.remove(".garura/product/product/_index.yaml")  # no single model: one folder for each product
        for name in ("argus", "garura"):
            os.makedirs(".garura/product/product/" + name)

    def start(self, *more, command="demo"):
        return call(run_check.main, ["start", "--new", "--command", command, "--issue-dir", self.p.issue, "--manifest",
                                     self.p.run.manifest_file, *more])

    def test_with_several_products_and_none_named_start_refuses_and_names_them(self):
        code, out = self.start()
        self.assertEqual(code, 1)
        self.assertEqual(out["products"], ["argus", "garura"])
        self.assertIn("This repository holds the products argus, garura", out["plain"])

    def test_the_product_named_is_kept_for_the_issue_and_its_places_are_printed(self):
        code, out = self.start("--product", "argus")
        self.assertEqual((code, out["product"]), (0, "argus"), out)
        self.assertEqual(out["places"]["product"], ".garura/product/product/argus")
        self.assertEqual(out["places"]["design"], ".garura/product/arch/argus/DESIGN.md")
        self.assertEqual(out["places"]["specs"], self.p.issue + "/specs")
        code, out = self.start()  # a later command on the issue need not be told
        self.assertEqual((code, out["product"]), (0, "argus"), out)

    def test_the_first_word_is_the_product_only_when_it_names_one(self):
        code, out = self.start("--first-word", "garura")
        self.assertEqual((code, out["product"], out["first_word"]), (0, "garura", "product"), out)
        code, out = self.start("--first-word", "please", "--product", "argus")
        self.assertEqual((code, out["product"], out["first_word"]), (0, "argus", "text"), out)

    def test_a_product_that_is_not_there_is_refused_by_any_command_but_specify_product(self):
        code, out = self.start("--product", "shop")
        self.assertEqual(code, 1)
        self.assertIn("holds no product shop; its products are argus, garura", out["plain"])
        self.assertFalse(os.path.exists(".garura/product/product/shop"))
        made = run_check.choose_product(run_check.Run("specify-product", self.p.issue), "shop")
        self.assertEqual((made["ok"], made["product"]), (True, "shop"))
        self.assertTrue(os.path.isdir(".garura/product/product/shop"))

    def test_specify_product_with_no_product_yet_asks_for_its_name_with_the_folder_name_as_default(self):
        for name in ("argus", "garura"):
            os.rmdir(".garura/product/product/" + name)
        asked = run_check.choose_product(run_check.Run("specify-product", self.p.issue))
        self.assertEqual((asked["ok"], asked["next"], asked["needs"]), (False, "ask", "product"))
        self.assertEqual(asked["default"], run_check.places.name_of(os.path.basename(self.p.root)))
        self.assertIn("holds no product yet", asked["show"])
        code, out = self.start()  # another command with no product works on the places themselves
        self.assertEqual((code, out["product"]), (0, None), out)


SAVED = "2 failed, 3 passed: the booking screen still takes a day that is past\nthe cancel button stays grey after a second press\n"
SEEN_TEST = "tests/test_book.py:1: def test_book()\n"
GARURA = ".claude/skills/fix-work/scripts/run_tests.py"
PROOF = "python3 %s --command 'make check' --log %%s" % GARURA


class Calls:
    """The tool calls of one reader of the session: each with its own time, and a file it saves changed on disk at that
    time, between the call and its result. `path` is the agent's own record; None is the command's own conversation."""

    def __init__(self, p, path=None, prompt=None):
        self.p, self.path, self.n, self.lines = p, path, 0, []
        if path:
            self.add("user", p.now(), prompt)

    def add(self, kind, at, content):
        rec = {"type": kind, "timestamp": run_check.stamp(at), "cwd": self.p.root, "isSidechain": bool(self.path),
               "message": {"role": kind, "content": content}}
        lines = self.lines if self.path else self.p.records
        lines.append(rec)
        write(self.path or self.p.session, "".join(json.dumps(r) + "\n" for r in lines))

    def call(self, tool, given, result="", saves=(), failed=False):
        at, self.n = self.p.now(), self.n + 1
        key = "%s-%d" % (os.path.basename(self.path or "main"), self.n)
        self.add("assistant", at, [{"type": "tool_use", "id": key, "name": tool, "input": given}])
        for path, content in dict(saves).items():
            self.p.put(path, content, at + 1)
        self.add("user", at + 2, [{"type": "tool_result", "tool_use_id": key, "content": result, "is_error": failed}])
        return at

    def bash(self, command, shown="", saves=(), failed=False):
        return self.call("Bash", {"command": command}, shown, saves, failed)

    def write(self, path, content=SAVED):
        full = os.path.join(self.p.root, path)
        said = "The file %s has been updated successfully." if os.path.exists(full) else "File created successfully at: %s"
        return self.call("Write", {"file_path": full, "content": content}, said % full, {path: content})

    def edit(self, path, content=SAVED):
        full = os.path.join(self.p.root, path)
        return self.call("Edit", {"file_path": full, "old_string": "a", "new_string": "b"},
                         "The file %s has been updated successfully." % full, {path: content})

    def read(self, path):
        full = os.path.join(self.p.root, path)
        with open(full, encoding="utf-8") as fh:
            text = "".join("%6d\t%s" % (i, line) for i, line in enumerate(fh, 1))
        return self.call("Read", {"file_path": full}, text)


class OwnFiles(unittest.TestCase):
    """#1210, fn-find-agent-leaks: an agent may read back a file it made itself in the same run, and nothing else."""

    project = Runs.project
    until_agent = Runs.until_agent
    rest = Runs.rest

    def fresh(self):
        """A new run whose builder has started, and the paths of a proof, a note and a file that was there before."""
        self.p = self.project()
        self.p.put(GARURA, "# saves what a command printed\n", self.p.began - 500)
        path, _ = self.until_agent()
        self.brief_path = path
        self.log = self.p.issue + "/evidence/red.log"
        self.note = self.p.work + "/notes.md"
        return self.builder()

    def builder(self):
        return self.agent("code-builder", "Read %s and do what it says." % self.brief_path)

    def agent(self, kind, prompt="Look after the files."):
        self.p.agents += 1
        base = os.path.join(self.p.session[:-6], "subagents", "agent-%03d" % self.p.agents)
        write(base + ".meta.json", {"agentType": kind})
        return Calls(self.p, base + ".jsonl", prompt)

    def command(self):
        return Calls(self.p)

    def close(self):
        self.rest()
        return self.p.check()

    def done(self):
        code, out = self.close()
        self.assertEqual((code, out["leaks"]["found"]), (0, []), out)
        self.assertEqual(self.p.closed_as()["step"], "done")

    def named(self, path):
        code, out = self.close()
        found = [f.get("path") for f in out["leaks"]["found"]]
        self.assertEqual(code, 1, out)
        self.assertIn(path, found, out)
        self.assertIn(path, out["plain"])

    def old(self, path, content=SAVED):
        self.p.put(path, content, self.p.began - 500)

    def test_fn_find_agent_leaks__criterion_3_a_file_a_garura_script_saved_for_the_agent_may_be_read_back(self):
        for flag, back in (("--log", "read"), ("--log", "cat"), ("--out", "read"), ("--out", "cat")):
            with self.subTest(flag=flag, back=back):
                me = self.fresh()
                me.bash("python3 %s --command 'make check' %s %s" % (GARURA, flag, self.log), saves={self.log: SAVED})
                me.read(self.log) if back == "read" else me.bash("cat " + self.log, SAVED)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_a_new_note_the_agent_wrote_is_no_leak_read_back_or_not(self):
        for read in (True, False):
            with self.subTest(read=read):
                me = self.fresh()
                me.write(self.note)
                if read:
                    me.read(self.note)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_output_the_shell_saved_whole_may_be_read_back(self):
        for command, failed in (("make check > %s 2>&1", False), ("make check > %s 2>&1", True),
                                ("make check 2>&1 | tee %s", False), ("cat > %%s <<'E'\n%sE" % SAVED, False)):
            with self.subTest(command=command, failed=failed):
                me = self.fresh()
                me.bash(command % self.log, "Exit code 2" if failed else "", {self.log: SAVED}, failed)
                me.bash("cat " + self.log, SAVED)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_output_still_being_saved_in_the_background_may_be_read_back(self):
        asked = ("Command running in background with ID: b7k2. Output is being written to: /tmp/b7k2.output", True)
        moved = ("Command did not complete within its 120s timeout and was moved to the background (ID: b7k2). "
                 "Output is being written to: /tmp/b7k2.output", False)
        for how, (answer, wanted), other_writes in (("run in the background", asked, False), ("moved to the background", moved, False),
                                                    ("run in the background", asked, True), ("moved to the background", moved, True)):
            with self.subTest(how=how, another_writer=other_writes):
                me = self.fresh()
                given = {"command": "make check > %s 2>&1" % self.log}
                if wanted:
                    given["run_in_background"] = True
                at = me.call("Bash", given, answer, {self.log: SAVED})
                os.utime(self.log, (at + 600,) * 2)  # it goes on changing after the answer
                if other_writes:
                    self.agent("general-purpose").bash("echo done >> " + self.log, saves={self.log: SAVED + "done\n"})
                me.bash("cat " + self.log, SAVED)
                self.named(self.log) if other_writes else self.done()

    def test_fn_find_agent_leaks__criterion_3_output_a_person_sent_to_the_background_may_be_read_back(self):
        me = self.fresh()
        answer = "Command was manually backgrounded by user with ID: b7k2. Output is being written to: /tmp/b7k2.output"
        at = me.call("Bash", {"command": "make check > %s 2>&1" % self.log}, answer, {self.log: SAVED})
        os.utime(self.log, (at + 600,) * 2)
        me.bash("cat " + self.log, SAVED)
        self.done()

    def test_fn_find_agent_leaks__never_2_a_background_file_changed_after_its_end_notice_is_still_named(self):
        me = self.fresh()
        answer = ("Command did not complete within its 120s timeout and was moved to the background (ID: b7k2). "
                  "Output is being written to: /tmp/b7k2.output")
        at = me.call("Bash", {"command": "make check > %s 2>&1" % self.log}, answer, {self.log: SAVED})
        ended = at + 30
        me.lines.append({"type": "attachment", "timestamp": run_check.stamp(ended),
                         "attachment": {"type": "queued_command", "commandMode": "task-notification",
                                        "origin": {"kind": "task-notification"},
                                        "prompt": "<task-notification>\n<task-id>b7k2</task-id>\n<status>completed</status>"}})
        write(me.path, "".join(json.dumps(r) + "\n" for r in me.lines))
        os.utime(self.log, (ended + 600,) * 2)  # someone else changes it after the command ended
        me.read(self.log)
        self.named(self.log)

    def test_fn_find_agent_leaks__criterion_3_its_own_files_read_through_a_variable_or_a_glob_are_no_leak(self):
        for how in ("variable", "glob"):
            with self.subTest(how=how):
                me = self.fresh()
                folder = os.path.dirname(self.log)
                green, again = folder + "/green.log", SAVED.replace("booking", "cancel")
                me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
                me.bash("make check > %s 2>&1" % green, saves={green: again})
                if how == "variable":
                    me.bash("F=red; cat %s/$F.log" % folder, SAVED)
                else:
                    me.bash("cat %s/*.log" % folder, again + SAVED)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_its_own_file_saved_through_a_variable_built_from_another_is_no_leak(self):
        for how in ("$PWD", "earlier"):
            with self.subTest(how=how):
                me = self.fresh()
                folder = os.path.dirname(self.log)
                setup = ('E="$PWD/%s"; make check > "$E/red.log" 2>&1' % folder if how == "$PWD"
                         else 'D=%s; E="$D"; make check > "$E/red.log" 2>&1' % folder)
                me.bash(setup, saves={self.log: SAVED})
                me.read(self.log)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_others_who_only_name_or_read_the_agents_file_change_nothing(self):
        for who in ("the command", "another agent"):
            with self.subTest(who=who):
                me = self.fresh()
                me.write(self.note)
                other = self.command() if who == "the command" else self.agent("general-purpose")
                other.bash("ls -l " + self.note)
                other.read(self.note)
                other.bash("grep -c past %s; cp %s /tmp/kept.md" % (self.note, self.note), "1")
                me.read(self.note)
                self.done()

    def test_fn_find_agent_leaks__criterion_3_hidden_test_lines_in_its_own_file_name_the_test(self):
        for back in ("read", "cat"):
            with self.subTest(back=back):
                me = self.fresh()
                me.bash(PROOF % self.log, saves={self.log: SEEN_TEST})
                me.read(self.log) if back == "read" else me.bash("cat " + self.log, SEEN_TEST)
                self.named("tests/test_book.py")

    def test_fn_find_agent_leaks__never_2_a_file_the_agent_did_not_make_is_still_named(self):
        def edited(me, f):
            self.old(f)
            me.edit(f)
            me.read(f)

        def written_over(me, f):
            self.old(f)
            me.write(f, "new words\n")
            me.read(f)

        def appended(command):
            def steps(me, f):
                self.old(f)
                me.bash(command % f, saves={f: SAVED + SAVED})
                me.bash("cat " + f, SAVED + SAVED)
            return steps

        def never_ran(me, f):
            self.old(f)
            me.bash("make check > %s 2>&1" % f, "Permission to use Bash has been denied.", failed=True)
            me.bash("cat " + f, SAVED)

        def only_searched_for_an_arrow(me, f):
            self.old(f)
            me.bash("grep '>' " + f, "", failed=True)
            me.read(f)

        def check_passed_so_nothing_written(me, f):
            self.old(f)
            me.bash("make check || echo x > " + f)
            me.bash("cat " + f, SAVED)

        def opened_then_made_by_the_shell(me, f):
            self.old(f)
            me.bash("cat " + f, SAVED)
            me.bash("make check > %s 2>&1" % f, saves={f: SAVED})

        def opened_then_made_by_a_script(me, f):
            self.old(f)
            me.read(f)
            me.bash(PROOF % f, saves={f: SAVED})

        def changed_later_by_no_known_writer(me, f):
            at = me.bash("make check > %s 2>&1" % f, saves={f: SAVED})
            os.utime(f, (at + 600,) * 2)
            me.read(f)

        def another_script(flag):
            def steps(me, f):
                me.bash("python3 tools/save.py %s %s" % (flag, f), saves={f: SAVED})
                me.read(f)
            return steps

        for steps in (edited, written_over, appended("make check >> %s"), appended("make check | tee -a %s"), never_ran,
                      only_searched_for_an_arrow, check_passed_so_nothing_written, opened_then_made_by_the_shell,
                      opened_then_made_by_a_script, changed_later_by_no_known_writer, another_script("--out"),
                      another_script("--log")):
            with self.subTest(case=getattr(steps, "__name__", "")):
                me = self.fresh()
                steps(me, self.log)
                self.named(self.log)

    def test_fn_find_agent_leaks__never_2_a_file_another_also_wrote_to_is_still_named(self):
        ways = {"Write": None, "Edit": None, ">": "echo done > %s", ">>": "echo done >> %s", "tee": "echo done | tee %s",
                "--out": "python3 " + GARURA + " --command true --out %s", "--log": "python3 " + GARURA + " --command true --log %s",
                "cp": "cp /tmp/theirs.log %s", "mv": "mv /tmp/theirs.log %s", "sed -i": "sed -i '' 's/a/b/' %s"}

        def theirs(other, way):
            if way == "Write":
                other.write(self.log, "their words\n")
            elif way == "Edit":
                other.edit(self.log)
            else:
                other.bash(ways[way] % self.log, saves={self.log: SAVED})

        writers = {"another agent": lambda: self.agent("general-purpose"), "the command": self.command,
                   "one of its role": lambda: self.agent("code-builder",
                                                         "Read .garura/project/issues/9/context/briefs/other/code-builder-1.md and do what it says.")}
        cases = [("another agent", way, "after") for way in ways] + [("another agent", way, "before") for way in ways if way != "Edit"]
        cases += [(who, way, when) for who in ("the command", "one of its role") for way in ("Write", ">") for when in ("before", "after")]
        for who, way, when in cases:
            with self.subTest(who=who, way=way, when=when):
                me = self.fresh()
                other = writers[who]()
                if when == "before":
                    theirs(other, way)
                me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
                if when == "after":
                    theirs(other, way)
                me.read(self.log)
                self.named(self.log)

    def test_fn_find_agent_leaks__never_2_a_glob_that_also_takes_in_another_file_is_still_named(self):
        me = self.fresh()
        folder = os.path.dirname(self.log)
        theirs = "the author noted that the refund screen was never opened by anyone\nand that the second page is blank\n"
        self.old(folder + "/author.log", theirs)
        me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
        me.bash("cat %s/*.log" % folder, theirs + SAVED)
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertTrue([f for f in out["leaks"]["found"] if f.get("path", "").startswith(folder)], out)

    def test_fn_find_agent_leaks__never_2_a_glob_that_printed_a_file_gone_before_the_close_is_still_named(self):
        me = self.fresh()
        folder = os.path.dirname(self.log)
        theirs = folder + "/author.log"
        words = "the author noted that the refund screen was never opened by anyone\n"
        other = self.agent("general-purpose")
        other.bash("echo note > " + theirs, saves={theirs: words})
        me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
        me.bash("cat %s/*.log" % folder, words + SAVED)
        os.remove(os.path.join(self.p.root, theirs))
        code, out = self.close()
        self.assertEqual(code, 1, out)
        self.assertTrue([f for f in out["leaks"]["found"] if f.get("path", "").startswith(folder)], out)

    def test_fn_find_agent_leaks__never_2_a_command_that_only_prints_it_was_moved_is_no_background_command(self):
        me = self.fresh()
        at = me.bash("make check > %s 2>&1; echo 'was moved to the background (ID: b7k2).'" % self.log,
                     "was moved to the background (ID: b7k2).\n", saves={self.log: SAVED})
        os.utime(self.log, (at + 600,) * 2)  # it changes after the call, which did not go on in the background
        me.read(self.log)
        self.named(self.log)

    def test_fn_find_agent_leaks__never_2_a_file_changed_by_a_script_the_command_ran_is_still_named(self):
        for script in ("python3 - <<'PY'\nopen('%s', 'w').write('changed')\nPY", "python3 -c \"open('%s', 'w').write('changed')\""):
            with self.subTest(script=script):
                me = self.fresh()
                me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
                self.command().bash(script % self.log)
                me.bash("make check >> %s 2>&1" % self.log, saves={self.log: SAVED + "more\n"})
                me.read(self.log)
                self.named(self.log)

    def test_fn_find_agent_leaks__never_2_files_garuras_scripts_keep_are_still_named_when_saved_over(self):
        for name in ("evidence/handoff.md", "evidence/gather.json", "evidence/to-reviewer.json",
                     "evidence/handed-in/proof.md", "context/build-work/pages/rule.md"):
            for over in (False, True):
                with self.subTest(path=name, over=over):
                    me = self.fresh()
                    path = self.p.issue + "/" + name
                    if over:
                        self.old(path)
                    me.write(path, SAVED)
                    me.read(path)
                    self.named(path)

    def test_fn_find_agent_leaks__never_2_a_refused_command_or_one_behind_or_else_writes_nothing_even_when_times_fit(self):
        def refused(me, f):
            self.old(f)
            at = me.bash("make check > %s 2>&1" % f, "Permission to use Bash has been denied.", failed=True)
            os.utime(f, (at + 1,) * 2)
            me.bash("cat " + f, SAVED)

        def behind_or(me, f):
            self.old(f)
            me.bash("make check || echo x > " + f, saves={f: SAVED})
            me.bash("cat " + f, SAVED)

        for steps in (refused, behind_or):
            with self.subTest(case=steps.__name__):
                me = self.fresh()
                steps(me, self.log)
                self.named(self.log)

    def test_fn_find_agent_leaks__never_2_a_glob_that_goes_up_to_the_root_of_the_disk_is_not_searched(self):
        me = self.fresh()
        folder = os.path.dirname(self.log)
        real = glob.glob

        def spy(pattern, *args, **kwargs):
            self.assertNotIn("**/tests/**", pattern)
            return real(pattern, *args, **kwargs)

        with unittest.mock.patch("run_check.glob.glob", side_effect=spy):
            me.bash("cat %s/$E/../../../../../../../../**/tests/**" % folder)
            self.done()

    def test_fn_find_agent_leaks__never_2_another_agents_write_through_a_variable_a_glob_cd_or_cp_is_seen(self):
        for way in ("variable", "glob", "cd", "cp"):
            with self.subTest(way=way):
                me = self.fresh()
                folder = os.path.dirname(self.log)
                command = {"variable": 'E="$PWD/%s"; echo done >> "$E/red.log"' % folder,
                           "glob": "echo done >> %s/*.log" % folder,
                           "cd": "cd %s; echo done >> red.log" % folder,
                           "cp": "cp /tmp/red.log %s/" % folder}[way]
                other = self.agent("general-purpose")
                me.bash("make check > %s 2>&1" % self.log, saves={self.log: SAVED})
                other.bash(command, saves={self.log: SAVED + "done\n"})
                me.read(self.log)
                self.named(self.log)

    def test_fn_find_agent_leaks__never_2_the_eval_tests_another_issue_and_garuras_records_are_named_even_when_made(self):
        def places_of():
            issue = self.p.issue
            return {"the hidden eval": issue + "/evidence/eval/fn-book.feature", "a test": "tests/test_new.py",
                    "another issue": ".garura/project/issues/8/evidence/red.log",
                    "the run's status": os.path.relpath(self.p.run.status_file, self.p.root),
                    "a review's result": issue + "/review/verdict.json", "a brief": issue + "/context/briefs/demo/reviewer-9.md",
                    "approvals": issue + "/evidence/approvals.md"}

        for kind in ("the hidden eval", "a test", "another issue", "the run's status", "a review's result", "a brief", "approvals"):
            for way in ("Write", "--out"):
                with self.subTest(kind=kind, way=way):
                    me = self.fresh()
                    path = places_of()[kind]
                    content = SAVED
                    if os.path.exists(path):  # the run's status is there already: written over, and left as it reads
                        with open(path, encoding="utf-8") as fh:
                            content = fh.read()
                    if way == "Write":
                        me.write(path, content)
                    else:
                        me.bash(PROOF.replace("--log", "--out") % path, saves={path: content})
                    me.read(path)
                    self.named(path)


class Sessions(unittest.TestCase):
    def test_the_session_is_the_one_claude_code_names_else_the_newest_of_the_folder(self):
        p = Project("build-work")
        self.addCleanup(p.close)
        self.assertEqual(session_reads.current_session(p.projects), "0000-session")
        del os.environ["CLAUDE_CODE_SESSION_ID"]
        newer = os.path.join(os.path.dirname(p.session), "1111.jsonl")
        write(newer, "")
        os.utime(newer, (time.time() + 60,) * 2)
        self.assertEqual(session_reads.current_session(p.projects), "1111")
        self.assertIsNone(session_reads.current_session(os.path.join(p.root, "none")))

    def test_a_path_of_eight_variables_next_to_each_other_is_judged_fast(self):
        start = time.time()
        placed = session_reads.stands_for("${A}${B}${C}${D}${E}${F}${G}${H}/red.log", "/tmp")
        self.assertIsNotNone(placed)
        self.assertIsNone(placed.match("/tmp/" + "a" * 80 + "/green.log"))
        self.assertIsNotNone(placed.match("/tmp/anywhere/red.log"))
        self.assertLess(time.time() - start, 1.0)


if __name__ == "__main__":
    unittest.main()
