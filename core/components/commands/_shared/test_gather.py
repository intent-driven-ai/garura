#!/usr/bin/env python3
"""The practice pages of a run: copied by script, chosen by the gatherer, read as copies by the parts
they are for, and proved by the run check.

    python3 test_gather.py
"""
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import gather  # noqa: E402
import run_check  # noqa: E402
import session_reads  # noqa: E402
from test_manifest_support import COMPONENTS, Project, call, empty_phoenix, lay_tool, write  # noqa: E402

TESTS, NAMES = "standards/rules/test-first.md", "standards/rules/git.md"
WATCH = "knowledge/review/observability.md"
MANIFEST = """command: demo
before: [.garura/product/arch/DESIGN.md, "<W>/report.md"]
jobs: {gather: context-gatherer, build: code-builder}
context:
  work: [.garura/product/arch/DESIGN.md, "<W>/report.md"]
  must:
    - {page: %s, for: [code-builder, author-code], why: how a test is written first}
    - {page: %s, for: [cut-branch], why: how a branch is named}
    - {page: standards/rules/increments.md, for: [code-builder], why: small pieces, when: {setting: checks.quality-bar, is: every-task}}
    - {page: standards/rules/commits.md, for: [commit-files], why: the form of a message, unless: {file: .garura/product/arch/DESIGN.md}}
  may:
    - {page: %s, for: [code-builder], when: the work adds an endpoint}
    - {shelf: knowledge/technology/, at_most: 1, for: [code-builder], when: it fits the stack}
steps:
  - id: pages
    says: the gatherer chose the pages
    agent: context-gatherer
    job: gather
    outputs: ["<W>/gather.json"]
    order: free
  - id: build
    says: the builder builds
    agent: code-builder
    job: build
    outputs: [{path: "<W>/green.json", key: ok, is: true}]
""" % (TESTS, NAMES, WATCH)


class Pages(unittest.TestCase):
    def setUp(self):
        self.p = p = Project("demo", text="run.yaml")
        self.addCleanup(p.close)
        write("run.yaml", MANIFEST)
        p.run.manifest_file = os.path.abspath("run.yaml")
        self.said = p.start()

    def cli(self, *argv):
        return call(gather.main, list(argv[:1]) + ["--command", "demo", "--issue-dir", self.p.issue, "--manifest",
                                                   self.p.run.manifest_file] + list(argv[1:]))

    def builder(self, *calls):
        path, at = self.p.brief("code-builder", "build")
        self.p.agent("code-builder", "Read %s and do what it says." % path, calls, at)
        return path

    def whole(self, *calls):
        self.p.gather()
        self.builder(*calls)
        self.p.put(self.p.work + "/green.json", {"ok": True})
        return self.p.check()

    def copy(self, page):
        return gather.copy_of(self.p.work, page)

    # what is gathered

    def test_the_must_pages_that_apply_are_copied_when_the_run_starts(self):
        self.assertEqual((self.said["ok"], self.said["pages"]), (True, 2))
        kept = gather.read_list(self.p.work)
        self.assertEqual([e["page"] for e in kept["pages"]], [TESTS, NAMES])
        with open(os.path.join(COMPONENTS, "context", TESTS), encoding="utf-8") as fh, open(self.copy(TESTS), encoding="utf-8") as mine:
            self.assertEqual(fh.read(), mine.read())

    def test_a_deeper_run_gets_the_pages_of_that_depth(self):
        out = run_check.start(self.p.run, self.p.projects, new=True, level="deep")
        self.assertEqual(out["pages"], 3)

    def test_the_gatherers_brief_names_the_work_the_list_and_how_to_look(self):
        code, out = self.cli("brief")
        self.assertEqual(code, 0, out)
        with open(out["brief"], encoding="utf-8") as fh:
            text = fh.read()
        for part in ("what the work is: `.garura/product/arch/DESIGN.md`", "the page `%s`, for code-builder: the work adds an endpoint" % WATCH,
                     "the shelf `knowledge/technology/`, at most 1 of its pages", "context.py search --issue 9",
                     "gather.py add --command demo --issue-dir %s" % self.p.issue, "the hidden eval of the work"):
            self.assertIn(part, text)
        self.assertNotIn("report.md", text)  # not written yet, so it says nothing
        self.assertEqual(agent_brief.read_brief(out["brief"])["job"], "gather")

    def test_the_gatherer_adds_only_what_the_list_holds_and_no_more_than_the_shelf_allows(self):
        code, out = self.cli("add", "--page", WATCH, "--why", "the work adds an endpoint for bookings")
        self.assertEqual(code, 0, out)
        entry = next(e for e in gather.read_list(self.p.work)["pages"] if e["page"] == WATCH)
        self.assertEqual((entry["for"], entry["must"], entry["why"]), (["code-builder"], False, "the work adds an endpoint for bookings"))
        for page, says in (("standards/rules/pr.md", "not on the list"), ("knowledge/technology/_index.md", "not on the list"),
                           ("../../secrets.md", "not on the list")):
            code, out = self.cli("add", "--page", page, "--why", "x")
            self.assertEqual(code, 1)
            self.assertIn(says, out["plain"])
        two = ("--page", "knowledge/technology/backend-nodejs.md", "--page", "knowledge/technology/backend-java-spring.md", "--why", "x")
        self.assertIn("more than 1", self.cli("add", *two)[1]["plain"])
        self.assertEqual(self.cli("add", *two[2:])[0], 0)
        self.assertEqual(self.cli("add", *two[2:])[0], 0)  # the same page again is no second page
        self.assertEqual(self.cli("add", *two[:2], "--why", "x")[0], 1)
        self.assertEqual(self.cli("add", "--page", WATCH)[0], 1)  # no reason given

    def test_a_choice_of_nothing_is_kept_with_its_reason(self):
        before = gather.read_list(self.p.work)["pages"]
        self.assertEqual(self.cli("none")[0], 1)  # no reason given
        code, out = self.cli("none", "--why", "the work adds nothing that runs")
        self.assertEqual(code, 0, out)
        with open(gather.list_file(self.p.work), encoding="utf-8") as fh:
            kept = json.load(fh)
        self.assertEqual((kept["nothing_more"], kept["pages"]), ("the work adds nothing that runs", before))
        self.assertTrue(gather.CALLS.search("python3 .claude/skills/_shared/gather.py none --why x"))

    def test_a_page_the_gatherer_made_up_is_named_and_not_copied(self):
        half = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, half, ignore_errors=True)
        lay_tool(phoenix=empty_phoenix(half))
        code, out = self.cli("add", "--page", "knowledge/technology/cobol.md", "--why", "x")
        self.assertEqual((code, out["missing"]), (1, ["knowledge/technology/cobol.md"]))
        self.assertFalse(os.path.exists(self.copy("knowledge/technology/cobol.md")))

    def test_with_no_context_tool_the_run_stops_and_says_so(self):
        shutil.rmtree(os.path.dirname(gather.TOOL))
        code, out = call(run_check.main, ["start", "--new", "--command", "demo", "--issue-dir", self.p.issue, "--manifest",
                                          self.p.run.manifest_file])
        self.assertEqual(code, 2)
        self.assertIn("install Garura here again", out["cannot_run"])

    # who gets which page

    def test_an_agents_brief_lists_the_pages_marked_for_it_and_no_other(self):
        with open(self.builder(), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("- `%s`: how a test is written first" % self.copy(TESTS), text)
        self.assertNotIn(NAMES, text)

    def test_no_brief_is_written_for_an_agent_whose_pages_were_not_gathered(self):
        os.remove(gather.list_file(self.p.work))
        code, out = call(agent_brief.main, ["--agent", "code-builder", "--job", "build", "--run", self.p.work, "--manifest",
                                            self.p.run.manifest_file])
        self.assertEqual(code, 1)
        self.assertIn("were not gathered", out["plain"])

    def test_a_label_cannot_open_a_working_file_by_calling_it_a_page(self):
        data = agent_brief.read_limits()
        page, notes = self.copy(TESTS), self.p.work + "/analysis.json"
        limits = agent_brief.Limits("code-builder", data, pages=[page, notes])
        self.assertIsNone(limits.why(page))
        self.assertIn("working files", limits.why(notes))
        self.assertIn("working files", agent_brief.Limits("code-builder", data).why(page))

    # what the run check proves

    def test_pages_that_came_with_the_install_are_named_at_the_start_and_in_the_run_record(self):
        home = os.path.dirname(gather.TOOL)
        shutil.copytree(os.path.join(COMPONENTS, "context"), "shipped")
        write("shipped/.garura-shipped.json", {"version": "v4.0.0", "files": []})
        write(os.path.join(home, "settings.json"), {"short-term": "../../../project/issues", "project": "../../..", "phoenix": "none",
                                                    "shipped": os.path.abspath("shipped")})
        said = run_check.start(self.p.run, self.p.projects, new=True)
        self.p.run.data["started"] = self.p.began
        self.p.run.save()
        self.assertEqual((said["ok"], said["pages"]), (True, 2), said)
        self.assertIn("2 of the pages came with this install (shipped-v4.0.0)", said["pages_note"])
        self.builder()
        self.p.put(self.p.work + "/green.json", {"ok": True})
        self.assertIn("2 of the pages came with this install (shipped-v4.0.0)", self.p.check()[1]["pages"]["plain"])
        self.assertIsNone(self.said.get("pages_note"))

    def test_the_run_record_says_how_many_pages_were_opened_and_by_whom(self):
        self.p.records.append({"type": "assistant", "timestamp": run_check.stamp(self.p.now()), "cwd": self.p.root, "message": {
            "content": [{"type": "tool_use", "id": "m", "name": "Bash", "input": {"command": "cat %s" % self.copy(NAMES)}}]}})
        self.p.say("go on")
        record = self.p.issue + "/runs/demo-1.md"
        self.p.put(record, "# Run\n")
        self.whole(("Read", {"file_path": os.path.join(self.p.root, self.copy(TESTS))}))
        code, out = self.p.check("--record", record)
        self.assertEqual(code, 0, out)
        self.assertEqual((out["pages"]["gathered"], out["pages"]["opened"]), (2, 2))
        self.assertEqual(out["pages"]["by"], {TESTS: ["code-builder"], NAMES: ["the command itself"]})
        with open(record, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(text.count("## Practice pages"), 1)
        self.assertIn("Code-builder read %s." % TESTS, text)

    def test_a_page_read_through_a_shell_variable_counts_as_read(self):
        with open(self.copy(NAMES), encoding="utf-8") as fh:
            words = fh.read()
        at = run_check.stamp(self.p.now())
        self.p.records += [
            {"type": "assistant", "timestamp": at, "cwd": self.p.root, "message": {"content": [
                {"type": "tool_use", "id": "v", "name": "Bash", "input": {"command": "cat $W/pages/standards/rules/*.md"}}]}},
            {"type": "user", "timestamp": at, "message": {"content": [{"type": "tool_result", "tool_use_id": "v", "content": words}]}}]
        self.p.say("go on")
        _, out = self.whole()
        self.assertEqual(out["pages"]["by"], {NAMES: ["the command itself"]})

    def test_the_gathered_pages_read_in_a_loop_over_a_variable_are_read_and_no_leak(self):
        with open(self.copy(TESTS), encoding="utf-8") as fh:
            words = fh.read()
        self.p.gather()
        path, at = self.p.brief("code-builder", "build")
        self.p.agent("code-builder", "Read %s and do what it says." % path,
                     [("Bash", {"command": "for p in test-first increments; do cat %s/pages/standards/rules/$p.md; done" % self.p.work})],
                     at, results=[(0, words)])
        self.p.put(self.p.work + "/green.json", {"ok": True})
        code, out = self.p.check()
        self.assertEqual((code, out["leaks"]["found"]), (0, []), out)
        self.assertEqual(out["pages"]["by"], {TESTS: ["code-builder"]})

    def test_a_run_with_no_issue_says_once_where_its_decisions_are_kept(self):
        run = self.p.run
        self.p.put(self.p.work + "/rests-on/author-code.json", [{"question": "a", "answer": "b", "page": TESTS, "lines": "1"}] * 2)
        with unittest.mock.patch.object(gather, "issue_of", return_value=None):
            done, problems = gather.record_rests(run)
        self.assertEqual((done, len(problems)), ([], 1))
        self.assertIn("rests-on/", problems[0])

    def test_a_page_nobody_opened_is_named_and_the_run_still_closes(self):
        code, out = self.whole(("Bash", {"command": "ls %s/pages/standards/rules" % self.p.work}))
        self.assertEqual((code, out["pages"]["opened"]), (0, 0), out)
        self.assertIn("Nobody opened %s" % TESTS, out["pages"]["plain"])

    def test_a_run_with_no_list_or_a_missing_or_changed_page_is_incomplete(self):
        self.whole()
        copy, kept = self.copy(TESTS), gather.list_file(self.p.work)
        with open(copy, encoding="utf-8") as fh:
            whole = fh.read()
        write(copy, whole + "changed by hand\n")
        self.assertIn("it is changed", self.p.check()[1]["missing"][0]["what"])
        write(copy, whole)
        data = gather.read_list(self.p.work)
        write(kept, dict(data, pages=data["pages"][1:]))
        self.assertIn("the page %s, which code-builder and author-code must have" % TESTS, self.p.check()[1]["missing"][0]["what"])
        os.remove(kept)
        self.assertIn("gather.json", " ".join(m["what"] for m in self.p.check()[1]["missing"]))

    def test_only_the_gatherer_may_call_the_context_tool(self):
        for command in ("python3 .garura/core/tools/context/context.py read --issue 9 --tier phoenix --path x.md",
                        "cd .garura/core/tools/context && python3 context.py find --glob '**'",
                        "T=.garura/core/tools/context/context.py; python3 $T search --pattern x",
                        "python3 .claude/skills/_shared/gather.py add --command demo --issue-dir x --page y --why z"):
            with self.subTest(command=command):
                self.setUp()
                code, out = self.whole(("Bash", {"command": command}))
                self.assertEqual(code, 1)
                self.assertIn("only the context-gatherer may", out["leaks"]["found"][0]["what"])
        for command in ("python3 test_context.py", "grep -n read .garura/core/tools/context/context.py", "python3 src/context.py.bak"):
            self.assertIsNone(gather.CALLS.search(command), command)

    def test_the_command_itself_may_not_call_it_either(self):
        self.p.records.append({"type": "assistant", "timestamp": run_check.stamp(self.p.now()), "message": {"content": [
            {"type": "tool_use", "id": "m", "name": "Bash", "input": {"command": "python3 %s find --glob '**'" % gather.TOOL}}]}})
        self.p.say("go on")
        code, out = self.whole()
        self.assertEqual((code, out["leaks"]["found"][0]["agent"]), (1, "the command itself"))

    def test_an_agent_that_opened_a_page_of_someone_else_is_named_and_the_run_still_closes(self):
        """A practice page is the same for every project and holds nothing of the work, so it is no leak;
        any other working file still is."""
        code, out = self.whole(("Read", {"file_path": self.copy(NAMES)}))
        self.assertEqual(code, 0, out)
        self.assertIn("a practice page gathered for another reader", str(out["warnings"]))
        self.setUp()
        self.p.put(self.p.work + "/notes.md", "what I think of it\n")
        _, out = self.whole(("Read", {"file_path": self.p.work + "/notes.md"}))
        self.assertIn("working files", out["leaks"]["found"][0]["what"])

    # what a decision rests on

    def test_a_decision_is_recorded_with_its_line_once_and_a_wrong_line_is_named(self):
        write(self.p.work + "/rests-on/author-code.json", [
            {"question": "When is a test written?", "answer": "Before the code.", "page": TESTS, "lines": "1-2"},
            {"question": "x", "answer": "y", "page": TESTS, "lines": "9000"},
            {"question": "x", "answer": "y", "page": "standards/rules/pr.md", "lines": "1"}])
        _, out = self.whole()
        self.assertEqual((out["ok"], len(out["pages"]["cited"]), len(out["pages"]["not_cited"])), (True, 1, 2), out)
        record = self.p.issue + "/runs/demo-1.md"
        self.p.put(record, "# Run\n")
        self.p.check("--record", record)
        with open(record, encoding="utf-8") as fh:  # the record is committed, so the trace is too
            self.assertIn("- When is a test written? Before the code. (author-code, %s, lines 1-2)" % TESTS, fh.read())
        with open(self.p.issue + "/context/citations.jsonl", encoding="utf-8") as fh:
            records = [json.loads(line) for line in fh]
        self.assertEqual(len(records), 1)
        self.assertEqual((records[0]["decided_by"], records[0]["play"], records[0]["trace"][0]["source"]["path"]),
                         ("author-code", "/demo", "context/" + TESTS))

    def test_a_wrong_context_block_is_a_wrong_manifest(self):
        for old, new in (("why: how a branch is named", "wy: x"), ("when: the work adds an endpoint", "when: {depth: deep}"),
                         ("  work: [.garura/product/arch/DESIGN.md, \"<W>/report.md\"]\n", "")):
            write("run.yaml", MANIFEST.replace(old, new))
            self.assertEqual(self.p.check()[0], 2, new)


class AuthorsWords(unittest.TestCase):
    def test_a_reviewer_may_see_a_commits_id_and_never_its_message(self):
        commands = agent_brief.read_limits()
        commands = next(v for k, v in walk(commands) if k == "author-words")["commands"]
        for command, told in (("git log --oneline | head", True), ("git log -1 --format=%H", False), ("git log --format='%h %s'", True),
                              ('git log --pretty="format:%H %ad" main..HEAD', False), ("git log -1 --format=oneline", True),
                              ("git log -3 && git diff --format=%H", True), ("git rev-parse HEAD", False)):
            self.assertEqual(any(re.search(c, command) for c in commands), told, command)


def walk(data):
    for key, value in data.items() if isinstance(data, dict) else []:
        yield key, value
        yield from walk(value)


class MainSession(unittest.TestCase):
    def test_what_the_command_did_before_the_run_is_not_its_work(self):
        p = Project("demo", text="run.yaml")
        self.addCleanup(p.close)
        call_of = lambda at: {"type": "assistant", "timestamp": run_check.stamp(at), "message": {"content": [  # noqa: E731
            {"type": "tool_use", "id": "m", "name": "Bash", "input": {"command": "cat a.md"}}]}}
        write(p.session, "".join(json.dumps(call_of(at)) + "\n" for at in (1000, 3000)))
        session = session_reads.Session(["0000-session"], ".", p.projects, run_check.stamp(2000))
        self.assertEqual([len(a.commands) for a in session.main], [1])


if __name__ == "__main__":
    unittest.main()
