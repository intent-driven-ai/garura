#!/usr/bin/env python3
"""What the run-check tests share: a project with a complete run of a command, made from the
command's own manifest, and the three things every command's manifest must prove.

Each command's scripts/test_run_manifest.py names its command and what is special about its run,
and inherits the tests of ManifestCase. Run on its own, this file checks that every command but
view-work and view-orchestrator, which work on no single issue, has a manifest and that each agent in it has its limits.
"""
import atexit
import contextlib
import glob
import io
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import types
import unittest
import unittest.mock
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import analysis  # noqa: E402
import depth as depths  # noqa: E402
import doubt
import gather  # noqa: E402
import handoff  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import session_reads  # noqa: E402
import stop_page  # noqa: E402

COMMANDS = os.path.dirname(HERE)
COMPONENTS = os.path.dirname(COMMANDS)
CONTEXT_TOOL = os.path.join(os.path.dirname(COMPONENTS), "tools", "context")
SESSION = "0000-session"
PLAN = """# The plan
Source spec: .garura/product/product/
Issue: #9

## Task 1: Install the tools
**Covers:** setup
**Check:**
- [ ] `true`
**Depends on:** none

## Task 2: Book a visit
**Covers:** fn-book/criterion-1
**Files likely touched:** src/book.py, tests/test_book.py
**Check:**
- [ ] Tests pass: `pytest -q tests/test_book.py`
**Depends on:** 1
"""
PAGE = """# Approve: patients book a visit

## What you approve
Patients book a free time by themselves.

## What changed since last time
First time.

## Assumptions that matter most
None.

## Open questions
None.

## Full files
- [the product model](.garura/product/product/fn-book.md)
"""
FILES_QUESTION = ("`stranger.txt` is a note with one line. I propose to leave it out, because no task names it. "
                  "Type: commit it, leave it out, or ignore it.\n")
DOUBT_PAGE = PAGE.replace("## Open questions", "## What the doubt check found\nIt found no fault.\n\n## Open questions")
APPROACH = """## Approach
A cancelled visit is marked as cancelled and its row stays. The reminder of the visit is taken off the queue in the
same transaction. A second cancel of the same visit changes nothing.

## Contract
- fn-book/criterion-1: a person cancels their own visit.
- Design, Data: a visit row is never removed.
- a data migration (db/migrations/2_x.sql): not known: decide before you merge how the stored data goes back
"""
DELETES = APPROACH.replace("its row stays", "its row is deleted for good")  # the same approach after the person's yes, and no longer what they approved
REPORT = "A deleted visit comes back.\n"
ANALYSIS = {"outcome": "fix", "summary": "A visit that was cancelled is listed again.",
            "cause": {"what": "the list reads every row", "why": "nothing leaves the cancelled ones out"},
            "feature": {"id": "fn-book", "page": "fn-book.md", "criterion": "a person books a free time"},
            "scope": [{"file": "src/book.py", "change": "cancelled visits are left out of the list"}],
            "title": "a cancelled visit stays off the list", "approve": "A visit that was cancelled is no longer listed.",
            "expectations": [{"id": "E1", "says": "A cancelled visit is not on the list."}],
            "context": {"today": "The list shows every visit.", "sources": [{"source": "src/book.py", "gave": "how the list is read"}]},
            "history": {"says": "The list never left one out.", "not_found": "The list was so from its first commit.", "looked": []},
            "intent": {"changes": False, "says": "It stays as it is."},
            "approach": {"should": "Only visits that stand are listed.", "gap": "Cancelled ones are not left out.", "says": "They are left out.", "rests_on": []},
            "blast_radius": {"reaches": "Nothing else reads the list.", "tests": [], "no_tests": "None covers the list.", "missed": "No test cancels a visit."},
            "assumptions": []}
RISKY_FIX = {"ok": True, "outcome": "fix", "errors": [], "warnings": [], "risky": True, "risk_words": ["deleted"], "revert_flags": []}
INDEX = "features: [{id: fn-book, stage: confirmed, page: fn-book.md}]\n"
FEATURE = """# Feature: Book a visit

## Intent
A person books a free time.

## Expectation
- What the person sees and enters: the free times
- What the product keeps: the visit
"""
TODO = "- [%s] Task 1: Install the tools\n- [%s] Task 2: Book a visit\n"


def shows_analysis(text, work):
    """The page as /fix-work has it: the seven parts of the analysis in place of the assumptions, and what a doubt found under Context."""
    said = analysis.read(os.path.join(work, "analysis.json"))
    found = stop_page.doubted(text)
    text = stop_page.without_doubt(text)
    parts = "\n\n".join("## %s\n%s%s" % (n, t, "\n\n### %s\n%s" % (stop_page.DOUBTED, found) if n == "Context" and found else "") for n, t in analysis.page_parts(said))
    text = text.replace("## What you approve\n", "## What you approve\n%s\n\n" % analysis.dot(said["approve"]), 1)
    return re.sub(r"(?ms)^## Assumptions that matter most\n.*?(?=^## )", lambda m: parts + "\n\n", text)


def as_written(case, page, *texts):
    """A page shows words that hold `[name](request)` as they were written: never as a link, which would hide `(request)`."""
    outside = re.sub(r"(?s)(`+)(?:(?!\n[ \t]*\n).)*?\1", "", page)  # what stands in backticks is shown as it is
    case.assertNotIn("[name](request)", outside, "the person would read a link in place of these characters")
    read = " ".join(page.replace("\\", "").replace("`", "").split())
    for text in texts:
        case.assertIn(" ".join(text.split()), read)


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text))


def iso(seconds):
    return run_check.stamp(seconds)


def call(main, argv):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = main(argv)
    return code, json.loads(out.getvalue())


APPROVED = "You approved this on "


def says_what_changed(text, then, now):
    """Does the text say when the person said yes, what they approved then and what it is now?"""
    return bool(re.search(r"You said yes on [^.]*\d[^.]*\. Then: .*%s.*Now: .*%s" % (re.escape(then), re.escape(now)), " ".join(text.split())))


@contextlib.contextmanager
def another_computer():
    """What a script finds when it asks which computer it runs on: another one, by its name, its address and its home."""
    name, real, seen = "the-other-computer", os.uname(), platform.uname()
    home = os.path.realpath(tempfile.mkdtemp())
    for tool in ("hostname", "scutil", "ioreg"):
        write(os.path.join(home, "bin", tool), "#!/bin/sh\necho %s\n" % name)
        os.chmod(os.path.join(home, "bin", tool), 0o755)
    patch = unittest.mock.patch
    try:
        with patch.object(socket, "gethostname", return_value=name), patch.object(socket, "getfqdn", return_value=name), \
                patch.object(platform, "node", return_value=name), patch.object(uuid, "getnode", return_value=0x020000000001), \
                patch.object(doubt, "computer", return_value=name), \
                patch.object(os, "uname", return_value=os.uname_result((real.sysname, name, real.release, real.version, real.machine))), \
                patch.object(platform, "uname", return_value=types.SimpleNamespace(
                    system=seen.system, node=name, release=seen.release, version=seen.version, machine=seen.machine, processor="")), \
                patch.dict(os.environ, HOME=home, HOSTNAME=name, PATH=os.path.join(home, "bin") + os.pathsep + os.environ["PATH"]):
            yield
    finally:
        shutil.rmtree(home, ignore_errors=True)


# The practice pages the tests read. Phoenix context is their only home, outside this repository, so the tests
# make their own small folder of them (fixture_pages) and never read Garura's source or a machine's copy.
STEP_LIBRARY = """schema: { name: eval-step-library, version: 1 }
kind: command-line
matches: ["command line", "command-line", "terminal", "cli"]
steps:
  - {id: setup, keyword: Given, text: "{name} is set up", does: run the setup the Names list gives for the name}
  - {id: file-holds, keyword: Given, text: "the file {value} holds {value}", does: write the text into the file}
  - {id: run, keyword: When, text: "I run {value}", does: run the command and wait for it to end}
  - {id: run-answer, keyword: When, text: "I run {value} and answer {value}", does: run the command and give each answer}
  - {id: exit-code, keyword: Then, text: "the exit code is {n}", does: compare the exit code with the number}
  - {id: output-has, keyword: Then, text: "the output contains {value}", does: look for the text in what it printed}
  - {id: output-lacks, keyword: Then, text: "the output does not contain {value}", does: check the text is not in what it printed}
  - {id: file-exists, keyword: Then, text: "the file {value} exists", does: check that the file is there}
  - {id: file-missing, keyword: Then, text: "the file {value} does not exist", does: check that the file is not there}
  - {id: file-has, keyword: Then, text: "the file {value} contains {value}", does: look for the text in the file}
  - {id: file-lacks, keyword: Then, text: "the file {value} does not contain {value}", does: check the text is not in the file}
  - {id: field-equals, keyword: Then, text: "the file {value} field {value} equals {value}", does: compare a field of a JSON or YAML file}
  - {id: field-count, keyword: Then, text: "the file {value} field {value} has {n} items", does: count the items of a field's list}
  - {id: folder-count, keyword: Then, text: "the folder {value} holds {n} files", does: count the files in the folder}
"""
TAXONOMY = """# PR Severity Taxonomy

**Classification table — first match wins, top to bottom (pure globs, no judgment):**

| Artifact type | Path globs |
|---|---|
| `stm-evidence` | `.garura/project/**`, `.garura/core/**` |
| `docs-planning` | `docs/**`, `**/*.md` |
| `runtime-code` | everything else (the default) |

## Severity Table

| Standard ID | Severity | Match Rule | Evidence Required |
|---|---|---|---|
| SEC-06 | P1 | `grep:(multer\\|upload\\|formidable\\|FileUpload)` | file, line, validation-snippet |
| SEC-08 | P1 | `grep:(password\\|secret\\|api_key)\\s*=` | file, line |
"""
FIXTURE_PAGES = {
    "standards/rules/test-first.md": "# Test first\n\n## When this applies\nAny change to code.\n\nWrite the test that fails before the code.\n",
    "standards/rules/git.md": "# Git\n\n## When this applies\nA branch is cut.\n\nName a branch feature/<n>-<slug>.\n",
    "standards/rules/increments.md": "# Increments\n\n## When this applies\nWork is built.\n\nCut the work into small pieces that each leave it working.\n",
    "standards/rules/commits.md": "# Commits\n\n## When this applies\nA commit is made.\n\nKeep the subject under 72 characters.\n",
    "standards/rules/pr.md": TAXONOMY,
    "knowledge/review/observability.md": "# Observability\n\n## When this applies\nThe work adds an endpoint.\n\nLog each refusal with its code.\n",
    "knowledge/technology/_index.md": "# Technology\n",
    "knowledge/technology/backend-nodejs.md": "# Node back end\n\n## When to choose\nThe team knows TypeScript.\n",
    "knowledge/technology/backend-java-spring.md": "# Java back end\n\n## When to choose\nThe team knows Java.\n",
    "standards/schemas/eval/steps-command-line.yaml": STEP_LIBRARY,
}
_FIXTURE = []


def fixture_pages(root=None):
    """A folder holding context/ with the practice pages the tests read; made once for this process unless `root` is
    given. Returns the folder that holds context/."""
    if root is None:
        if _FIXTURE:
            return _FIXTURE[0]
        root = os.path.realpath(tempfile.mkdtemp(prefix="pages-"))
        atexit.register(shutil.rmtree, root, ignore_errors=True)
        _FIXTURE.append(root)
    for page, text in FIXTURE_PAGES.items():
        write(os.path.join(root, "context", page), text)
    return root


def fixture_page(page):
    """The text of one fixture page."""
    with open(os.path.join(fixture_pages(), "context", page), encoding="utf-8") as fh:
        return fh.read()


def lay_tool(components=None, phoenix=None):
    """The real context tool in the current folder, as an install lays it, reading the pages of
    `components` (the tests' own fixture pages by default) as the project's context."""
    components = fixture_pages() if components is None else components
    home = os.path.dirname(gather.TOOL)
    shutil.copytree(CONTEXT_TOOL, home, dirs_exist_ok=True, ignore=lambda folder, names: [
        n for n in names if n.startswith("test_") or n in ("README.md", "GUIDE.md") or n in ("samples", "__pycache__", "v1.json", "v2.json", "v3.json", "v4.json")])
    os.environ["CONTEXT_FINDER_PREPARE"] = "off"  # no test starts a model in the background
    write(os.path.join(home, "settings.json"), {"short-term": "../../../project/issues", "project": os.path.realpath(components),
                                                "project_folders": ["context"], "phoenix": phoenix or "none", "phoenix_ref": "main"})


def empty_phoenix(path):
    """A global context that holds nothing the commands ask for."""
    write(os.path.join(path, "README.md"), "# Empty\n")
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.com"], ["config", "user.name", "test"],
                 ["add", "-A"], ["commit", "-q", "-m", "seed"]):
        subprocess.run(["git", "-C", path] + args, check=True, capture_output=True)
    return path


JAVA = """---
conditions:
  surface: backend-api
  stack: java-kotlin-spring
---
# Java back end

## When to choose
The group knows Java and the product is regulated.

## Recommendation
Use Spring Boot for the whole service.
"""
NODE = JAVA.replace("java-kotlin-spring", "node-typescript").replace("Java", "Node").replace("Spring Boot", "Fastify")
CONTRACTS = "# Interfaces\n\n## When this applies\nOne part calls another.\n\n## One error format\nGive every refusal one code and one message.\n"
DOUBT = "# Doubting work\n\n## When this applies\nSomeone reads what another one wrote.\n\n## How\nOpen the cited line yourself before you trust it.\n"
FAKE = """#!/usr/bin/env python3
import json, os, sys
said = sys.stdin.read()
picks = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "picks.json")))
role = said.split("Role: ")[1].split()[0]
pick = {"governs": [], "sections": [], "answers": {}, "technology": False, "open": [], **(picks[role].pop(0) if len(picks[role]) > 1 else picks[role][0])}
json.dump(picks, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "picks.json"), "w"))
print(json.dumps({"result": json.dumps(pick), "total_cost_usd": 0.01, "usage": {"input_tokens": 1, "output_tokens": 1}}))
"""
# what the made-up finder picks: the tech lead's first request asks for a choice, its second follows from it
PICKS = {"tech-lead": [{"sections": ["interfaces.1"], "asks": {"1": ["back end"]}, "options": ["java", "node"], "answers": {"1": []}}, {"sections": ["java.1"], "technology": True}],
         "fresh-eyes-reviewer": [{"sections": ["doubt.1"]}]}


def lay_phoenix(root, picks=None):
    """A small Phoenix context for the tool laid in the current folder, and a made-up `claude` that picks from it at no cost."""
    place, bin_ = os.path.join(root, "phoenix"), os.path.join(root, "bin")
    for name, text in (("technology/java", JAVA), ("technology/node", NODE), ("architecture/interfaces", CONTRACTS), ("review/doubt", DOUBT)):
        write(os.path.join(place, "knowledge", name + ".md"), text)
    empty_phoenix(place)
    write(os.path.join(bin_, "claude"), FAKE)
    os.chmod(os.path.join(bin_, "claude"), 0o755)
    write(os.path.join(bin_, "picks.json"), picks or PICKS)
    write(os.path.join(os.path.dirname(gather.TOOL), "settings.json"), {
        "short-term": "../../../project/issues", "project": "../../..", "project_folders": ["core/context"], "decisions": "../../../product/arch/adr",
        "phoenix": os.path.realpath(place), "phoenix_ref": "main"})
    return bin_


class Project:
    """A throwaway project with a run that did every step of a manifest, one minute apart."""

    def __init__(self, command, settings=None, status=None, files=None, text=None, absent=(), level=None, config="evidence: full\n"):
        self.command, self.status, self.files = command, status or {}, files or {}
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.before = os.getcwd()
        os.chdir(self.root)
        os.environ["CLAUDE_CODE_SESSION_ID"] = SESSION
        self.projects = os.path.join(self.root + "-sessions", "projects")
        self.session = os.path.join(self.projects, session_reads.folder_of(self.root), SESSION + ".jsonl")
        write(self.session, "")
        write(".garura/core/config.yaml", "platform: local\n%s%shuman:\n" % ("depth: %s\n" % level if level else "", config) + "".join(
            "  %s: %s\n" % kv for kv in (settings or {command: "on"}).items()))
        write(".gitignore", "".join(".garura/project/issues/*/%s/\n" % name for name in ("context", "checkpoint")))
        write(".garura/product/product/fn-book.md", FEATURE)
        write(".garura/product/product/README.md", "# A clinic's bookings\n")
        write(".garura/product/product/_index.yaml", INDEX)
        write(".garura/product/arch/DESIGN.md", "# Design\n")
        write(".garura/product/arch/CONSTRAINTS.md", "# Constraints\n")
        write("src/book.py", "x = 1\n")
        write("tests/test_book.py", "def test_book(): assert True\n")
        write(".garura/project/issues/9/specs/plan.md", PLAN)
        write(".garura/project/issues/9/specs/todo.md", TODO % (" ", " "))
        for path in absent:
            os.remove(path)
        lay_tool()
        for folder, _, names in os.walk("."):
            for name in names:
                os.utime(os.path.join(folder, name), (time.time() - 90000,) * 2)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "test")
        self.commit("start", time.time() - 90000)
        self.issue = ".garura/project/issues/9"
        self.run = run_check.Run(command, self.issue, manifest=text)
        self.work = self.run.work
        self.records, self.n, self.agents = [], 0, 0
        self.forms = {}  # what each role that collects its own context hands in, when not the plainest form

    def close(self):
        os.chdir(self.before)
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.root + "-sessions", ignore_errors=True)

    def git(self, *args, **env):
        subprocess.run(["git"] + list(args), check=True, capture_output=True, env=dict(os.environ, **env))

    def commit(self, message, at):
        self.git("add", "-A")
        stamp = "%d +0000" % at
        self.git("commit", "-q", "--allow-empty", "-m", message, GIT_COMMITTER_DATE=stamp, GIT_AUTHOR_DATE=stamp)

    def start(self):
        """Start the run, its must pages copied, and say what `start` said."""
        self.began = time.time() - 80000
        said = run_check.start(self.run, self.projects)
        self.run.data["started"] = self.began
        self.run.save()
        return said

    def now(self):
        self.n += 1
        return self.began + 60 * self.n

    def put(self, path, content="x\n", at=None):
        write(path, content)
        at = at or self.now()
        os.utime(path, (at, at))

    def say(self, words, at=None, **more):
        self.records.append(dict({"type": "user", "timestamp": iso(at or self.now()), "message": {"role": "user", "content": words}}, **more))
        write(self.session, "".join(json.dumps(r) + "\n" for r in self.records))

    def page(self, text=PAGE, show=True):
        """The page of a stop, checked by stop_page.py and shown to the person."""
        draft, text = self.work + "/stop-draft.md", self.with_screens(text)
        write(draft, text)
        code, out = call(stop_page.main, ["--command", self.command, "--issue-dir", self.issue, "--draft", draft])
        assert code == 0, out
        if show:
            self.records.append({"type": "assistant", "timestamp": iso(self.now()), "message": {
                "role": "assistant", "content": [{"type": "text", "text": text}]}})
            write(self.session, "".join(json.dumps(r) + "\n" for r in self.records))

    def with_screens(self, text):
        """The page of /design-ux links the screens the person looks at, and says how to open them; that of /fix-work shows the analysis."""
        if stop_page.parts_of(self.command, self.issue) is stop_page.ANALYSED and "## Expectations" not in text:
            if not os.path.exists(self.work + "/analysis.json"):
                write(self.work + "/analysis.json", ANALYSIS)
            text = shows_analysis(text, self.work)
        for path in (".garura/product/ux/index.html", ".garura/product/ux/SCREENS.md"):
            if self.command == "design-ux" and os.path.exists(path):
                text += "- [the screens](%s): double-click it to open it\n" % path
        return text

    def answer(self, words="yes, approved", page=True):
        if page:
            self.page()
        at = self.now()
        self.say(words, at)
        result = run_check.record_stop(self.run, words)
        assert result["ok"], result
        self.run.data["stops"][-1]["at"] = at
        self.run.save()

    def says_what_was_found(self, place):
        """The page before risky work, by the looks that were taken."""
        if os.path.exists(os.path.join(place, "doubt-2.md")):
            return DOUBT_PAGE.replace("It found no fault.", "The first look found no fault. The second look found none either.")
        return DOUBT_PAGE if os.path.exists(os.path.join(place, "doubt.md")) else DOUBT_PAGE.replace("It found no fault.", "Nobody doubted the approach.")

    def doubt_answer(self, task=None, words="yes, approved", page=DOUBT_PAGE, files=False, typed=None):
        """An answer beside the command's own stop (risky work, or files nobody can place): its page, checked
        and shown, and the answer. `typed` is what the person typed, when it is not what the run records."""
        place = stop_page.folder_of(self.command, self.issue, task, files)
        page = self.says_what_was_found(place) if page == DOUBT_PAGE else page
        page = FILES_QUESTION if files else page if task else self.with_screens(page)
        draft = os.path.join(place, "stop-draft.md")
        write(draft, page)
        more = ["--files"] if files else ["--doubt"] + (["--task", task] if task else [])
        code, out = call(stop_page.main, ["--command", self.command, "--issue-dir", self.issue, "--draft", draft] + more)
        assert code == 0, out
        self.records.append({"type": "assistant", "timestamp": iso(self.now()), "message": {
            "role": "assistant", "content": [{"type": "text", "text": page}]}})
        at = self.now()
        self.say(typed or words, at)
        out = run_check.record_beside(self.run, words, task, files)
        if not out["ok"] and not files and not os.path.exists(os.path.join(place, "approach.md")):
            return  # a run that skipped the approach has nothing a person can say yes to
        assert out["ok"], out
        for name in ("answer.json", "stop.md"):
            os.utime(os.path.join(place, name), (at, at))
        if not task and not files:
            self.run.data["stops"][-1]["at"] = at
            self.run.save()

    def brief(self, agent, job, *more):
        code, out = call(agent_brief.main, ["--agent", agent, "--job", job, "--run", self.work, "--manifest",
                                            self.run.manifest_file] + list(more))
        assert code == 0, out
        at = self.now()
        for path in (out["brief"], agent_brief.label_of(out["brief"])):
            os.utime(path, (at, at))
        return out["brief"], at

    # risky work, by the calls a run makes

    def task_of(self, task):
        return ["--task", task] if task else []

    def make_risky(self):
        """Task 1 is done, and what comes next touches a deletion: task 2, or the reported defect."""
        with open(".git/info/exclude", "a", encoding="utf-8") as fh:
            fh.write("__pycache__/\n")
        if self.command == "build-work":
            with open(self.issue + "/specs/plan.md", encoding="utf-8") as fh:
                plan = fh.read()
            write(self.issue + "/specs/plan.md", plan.replace("Task 2: Book a visit", "Task 2: Delete a visit\n**Description:** One visit at a time."))
            write(self.issue + "/specs/todo.md", (TODO % ("x", " ")).replace("Book a visit", "Delete a visit"))
            self.commit("chore: task 1", time.time() - 85000)
        else:
            self.report()
        return self

    def report(self, words=REPORT, analysis=None, check=None):
        """The defect of a run of /fix-work, and what the analyst found."""
        write(self.work + "/report.md", words)
        write(self.work + "/analysis.json", analysis or ANALYSIS)
        write(self.work + "/checks/analysis.json", check or RISKY_FIX)

    def place_of(self, task=None):
        return stop_page.folder_of(self.command, self.issue, task)

    def approach(self, text=APPROACH, task=None):
        write(self.place_of(task) + "/approach.md", text)

    def ask_doubt(self, task=None):
        return call(doubt.main, ["brief", "--command", self.command, "--issue-dir", self.issue] + self.task_of(task))[1]

    def answer_doubt(self, task=None):
        """The reviewer hands in that it found nothing, and the script keeps it."""
        self.hand_in("fresh-eyes-reviewer", {"status": "done", "says": "Nothing wrong."})
        out = call(doubt.main, ["keep", "--command", self.command, "--issue-dir", self.issue] + self.task_of(task))[1]
        assert out["ok"], out

    def change(self, path, old, new):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        assert old in text, (path, old)
        write(path, text.replace(old, new))

    def show_page(self, task=None):
        """What stop_page.py answers to the page of the approach, whose writer says nothing of an earlier yes."""
        draft = self.place_of(task) + "/stop-draft.md"
        page = self.says_what_was_found(self.place_of(task))
        write(draft, page if task else self.with_screens(page))
        out = call(stop_page.main, ["--command", self.command, "--issue-dir", self.issue, "--draft", draft, "--doubt"] + self.task_of(task))[1]
        if out["ok"]:
            with open(self.place_of(task) + "/stop.md", encoding="utf-8") as fh:
                self.records.append({"type": "assistant", "timestamp": iso(self.now()), "message": {
                    "role": "assistant", "content": [{"type": "text", "text": fh.read()}]}})
            write(self.session, "".join(json.dumps(r) + "\n" for r in self.records))
        return out

    def say_yes(self, task=None, words="yes, approved"):
        """What `run_check.py stop` answers to the person's yes to the approach."""
        self.say(words)
        out = call(run_check.main, ["stop", "--command", self.command, "--issue-dir", self.issue, "--doubt", "--answer", words] + self.task_of(task))[1]
        self.reload()
        return out

    def approve(self, task=None):
        """The approach, its look when the check is on, its page and the person's yes, as a run does it."""
        self.approach(task=task)
        if run_check.depths.now(depths.load(self.work + "/depth.json"), depths.DOUBT) != "off":
            asked = self.ask_doubt(task)
            assert asked["ok"], asked
            self.answer_doubt(task)
        page = self.show_page(task)
        assert page["ok"], page
        return self.say_yes(task)

    def reload(self):
        self.run = run_check.Run(self.command, self.issue, manifest=self.run.manifest_file)

    def again(self, *more):
        """The person starts the same command again, some time later. Returns what `start` printed, as text."""
        for folder, _, names in os.walk(self.work):
            for name in names:
                path = os.path.join(folder, name)
                os.utime(path, (os.path.getmtime(path) - 600,) * 2)
        code, out = call(run_check.main, ["start", "--command", self.command, "--issue-dir", self.issue, "--projects-dir", self.projects] + list(more))
        assert code == 0, out
        self.reload()
        return " ".join(json.dumps(out, ensure_ascii=False).replace("\\n", " ").split())

    def later_run(self, session=None):
        """A new run, long after the one before; `session` when the person begins it in another session of Claude Code."""
        if session:
            os.environ["CLAUDE_CODE_SESSION_ID"] = session
            self.session, self.records = os.path.join(os.path.dirname(self.session), session + ".jsonl"), []
            write(self.session, "")
        code, out = call(run_check.main, ["start", "--command", self.command, "--issue-dir", self.issue, "--projects-dir", self.projects, "--new"])
        assert code == 0, out
        self.reload()
        self.began, self.n = self.began + 30000, 0
        self.run.data["started"] = self.began
        self.run.save()

    def agent(self, kind, prompt, calls=(), at=None, told=(), results=()):
        """Write the record of one sub-agent: what it was told, and its tool calls."""
        self.agents += 1
        at = at or self.now()
        base = os.path.join(self.session[:-6], "subagents", "agent-%03d" % self.agents)
        write(base + ".meta.json", {"agentType": kind})
        common = {"timestamp": iso(at), "cwd": self.root, "isSidechain": True}
        lines = [dict(common, type="user", message={"role": "user", "content": prompt})]
        for i, (tool, given) in enumerate(calls):
            lines.append(dict(common, type="assistant", message={"role": "assistant", "content": [
                {"type": "tool_use", "id": "c%d" % i, "name": tool, "input": given}]}))
        for i, text in results:
            lines.append(dict(common, type="user", message={"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "c%d" % i, "content": text}]}))
        lines += [dict(common, type="attachment", attachment={"type": "queued_command", "prompt": t, "origin": {"kind": "coordinator"}})
                  for t in told]
        write(base + ".jsonl", "".join(json.dumps(r) + "\n" for r in lines))

    def started(self):
        """The meta file of each agent this run started."""
        return [run_check.read_json(f) for f in sorted(glob.glob(self.session[:-6] + "/subagents/*.meta.json"))]

    def gather(self, calls=()):
        """The gatherer's step: its brief, and an agent that looked with the context tool."""
        try:
            path = gather.brief(self.run)["brief"]
        except gather.BadGather:  # the step that says what the work is was left out on purpose
            path = self.brief(gather.GATHERER, gather.JOB)[0]
        at = self.now()
        for f in (path, agent_brief.label_of(path)):
            os.utime(f, (at, at))
        self.agent(gather.GATHERER, "Read %s and do what it says." % path, [
            ("Read", {"file_path": path}), ("Bash", {"command": "python3 %s find --issue 9 --glob 'knowledge/**'" % gather.TOOL})]
            + list(calls), at)

    def do_step(self, step, task=None):
        """Leave what one step must leave."""
        depths.write(self.command, self.issue)
        checker = run_check.Check(self.run, self.projects)
        if not checker.applies(step, task):
            return
        names = step.get("agent") or []
        for name in names if isinstance(names, list) else [names]:
            if name == gather.GATHERER:
                self.gather()
                continue
            more = ["--text", os.path.join(COMMANDS, self.command, step["text"])] if step.get("text") else []
            if step["job"] == "doubt" and os.path.exists(self.place_of(task) + "/approach.md"):
                path, at = self.ask_doubt(task)["brief"], self.now()
                for f in (path, agent_brief.label_of(path)):
                    os.utime(f, (at, at))
            else:
                path, at = self.brief(name, step["job"], *(more + (["--task", task] if task else [])))
            asks = handoff.asks(self.run.manifest())  # a role that collects its own context asks for it, and hands its work in
            self.agent(name, "Read %s and do what it says." % path, [("Read", {"file_path": path})] + (
                [("Bash", {"command": "python3 %s have --issue 9 --role %s" % (gather.TOOL, name)})] if asks else []), at)
            if asks:  # a step in the middle of a role's job hands in mid-job, with its handoff (hand_in)
                self.hand_in(name, self.forms.get(name), brief=path)
        for spec in step.get("outputs") or []:
            spec = spec if isinstance(spec, dict) else {"path": spec}
            if spec.get("page"):
                self.doubt_answer(task, files=spec["page"].endswith("/files"))
            elif "status" in spec:
                self.status[spec["status"]] = spec.get("is", "there")
                write(self.run.status_file, self.status)
            elif "ticked" in spec:
                pass
            elif spec.get("commit") == "own":
                with open(".garura/project/issues/9/specs/todo.md", encoding="utf-8") as fh:
                    todo = fh.read().replace("- [ ] Task %s:" % task, "- [x] Task %s:" % task)
                write(".garura/project/issues/9/specs/todo.md", todo)
                self.commit("feat: task %s" % task, self.now())
            elif not spec.get("predates") or not os.path.exists(self.run.fill(spec["path"], task)):
                path = self.run.fill(spec["path"], task).replace("/**", "").replace("*", "a")
                if os.path.basename(path) == "gather.json":
                    continue  # run_check.py start wrote it, and the gatherer's step is its brief and its agent
                if path == ".garura/product/product/a.md":
                    path = ".garura/product/product/README.md"
                content = dict(self.files.get(os.path.basename(path), ANALYSIS if os.path.basename(path) == "analysis.json" else {}))
                if "key" in spec and "is" in spec:
                    content[spec["key"]] = spec["is"][0] if isinstance(spec["is"], list) else spec["is"]
                if spec.get("typed"):
                    self.say("accept it because %s" % content[spec["key"]])
                self.put(path, content or (APPROACH if os.path.basename(path) == "approach.md" else "words\n"))
        if step.get("stop") and not os.path.exists(self.work + "/answer.json") and not (self.command == "fix-work" and doubt.of_a_risky_fix(
                self.work, depths.load(self.work + "/depth.json"))):  # the yes to a risky fix is that answer too, and no other counts for it
            self.answer()
        if step.get("optional") and not step.get("outputs"):
            run_check.record_skip(self.run, step["id"], "not asked for")

    def hand_in(self, role, form=None, brief=None):
        """What a role of a command with no lead hands in, and what `next` says to that."""
        argv = ["--command", self.command, "--issue-dir", self.issue, "--manifest", self.run.manifest_file]
        if form is None and handoff.mid_step(self.run, handoff.last_brief(self.run, role, brief)[0]["job"]):
            write(handoff.handoff_file(self.run, role), "Done: this step. Next: the step after it.\n")  # a step in the middle of the job
            form = {"status": "mid-job", "says": "This step is done."}
        with unittest.mock.patch("sys.stdin", io.StringIO(json.dumps(form or {"status": "done", "says": "Done."}))):
            code, out = call(handoff.main, ["hand-in", "--role", role] + argv + (["--brief", brief] if brief else []))
        assert code == 0, out
        return call(handoff.main, ["next", "--role", role] + argv)[1]

    def do_all(self, leave_out=None):
        write(self.run.status_file, self.status)
        steps = self.run.manifest()["steps"]
        for item in steps:
            if "for_each" in item:
                for task in ("1", "2"):
                    for step in item["steps"]:
                        if step["id"] != leave_out:
                            self.do_step(step, task)
            elif item["id"] != leave_out:
                self.do_step(item)

    def check(self, *more):
        return call(run_check.main, ["check", "--command", self.command, "--issue-dir", self.issue, "--projects-dir",
                                     self.projects, "--manifest", self.run.manifest_file] + list(more))

    def closed_as(self):
        return run_check.read_json(self.run.status_file)


def product_choice(case, command, word):
    """#1137, the shared scenario of the commands that write or read the product model: in a repository of two
    products, start refuses with the names when none is named, takes the one named, keeps it for the issue so the
    next run need not be told, and prints that product's place `word`. Returns what start printed for the product."""
    root = os.path.realpath(tempfile.mkdtemp())
    before = os.getcwd()
    case.addCleanup(shutil.rmtree, root, ignore_errors=True)
    case.addCleanup(os.chdir, before)
    os.chdir(root)
    for name in ("argus", "garura"):
        os.makedirs(".garura/product/product/" + name)
    issue = ".garura/project/issues/9"
    run = run_check.Run(command, issue)
    refused = run_check.choose_product(run)
    case.assertEqual((refused["ok"], refused["products"]), (False, ["argus", "garura"]))
    case.assertIn("argus, garura", refused["plain"])
    chosen = run_check.choose_product(run, first_word="argus")
    case.assertEqual((chosen["ok"], chosen["product"], chosen["first_word"]), (True, "argus", "product"))
    again = run_check.choose_product(run)
    case.assertEqual(again["product"], "argus")
    case.assertTrue(places.path(word, root, issue_dir=issue).startswith(".garura/product/"))
    case.assertIn("/argus", places.path(word, root, issue_dir=issue))
    return chosen


class ManifestCase:
    """Mix this into a unittest.TestCase. `command` names the command; `settings`, `status` and
    `files` (a file's name to the JSON it holds) say what this run was like."""

    command = None
    page_scenario = None    # the scenario of the one page at the stop
    pages_scenario = None   # the scenario of the practice pages gathered for the run
    depth_scenario = None   # the scenario of what the depth changes; None when it changes no step
    settings = None
    status = {}
    files = {}
    not_here = ()   # steps this kind of run does not have, or that no file of its own shows
    absent = ()     # files of the project that this run is the first to write

    def project(self, level="standard", config="evidence: full\n"):
        p = Project(self.command, self.settings, dict(self.status), self.files, absent=self.absent, level=level, config=config)
        self.addCleanup(p.close)
        p.start()
        return p

    def fits(self, step, level):
        """Does a run at this depth, with nothing risky in it, have the step?"""
        def holds(cond):
            name = cond.get("setting", "human.")
            if name.startswith("human.") or "task" in cond:
                return None
            now = depths.settings.for_level(name, level)
            return run_check.same(now if name != "evidence" else "full", cond["is"])
        return all(holds(c) is not False for c in run_check.as_list(step.get("when"))) and \
            not any(holds(c) for c in run_check.as_list(step.get("unless")))

    def ids(self, level="standard"):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        self.assertEqual(run_check.manifest_problems(data, self.command), [])
        return [s["id"] for s in run_check.all_steps(data) if s["id"] not in self.not_here and self.fits(s, level)]

    def test_a_run_that_did_every_step_closes_as_done_at_every_depth(self):
        for level in depths.LEVELS:
            with self.subTest(level=level):
                p = self.project(level)
                p.do_all()
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (0, True), out)
                self.assertEqual(out["leaks"], {"checked": True, "found": []})
                self.assertEqual(p.closed_as()["step"], "done")
                self.assertIn("Depth: %s, from the config." % level, out["depth"])
                p.close()

    def test_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
        standard = self.ids()
        others = [(level, i) for level in ("light", "deep") for i in self.ids(level) if i not in standard]
        for level, step in [("standard", i) for i in standard] + others:
            with self.subTest(step=step, level=level):
                p = self.project(level)
                p.do_all(leave_out=step)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (1, False), step)
                named = [m["step"] for m in out["missing"]] + [s["stop"] for s in out["stops"] if not s["ok"]]
                stops = [s for s in run_check.all_steps(p.run.manifest()) if s["id"] == step and s.get("stop")]
                self.assertIn(stops[0]["stop"] if stops else step, named)
                self.assertEqual(p.closed_as()["step"], "incomplete")
                p.close()

    def ice(self, scenario):
        with open(os.path.join(COMMANDS, self.command, "reference", "ice.md"), encoding="utf-8") as fh:
            return next(ln for ln in fh if ln.startswith("- Scenario: %s " % scenario))

    def skill(self):
        with open(os.path.join(COMMANDS, self.command, "SKILL.md"), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_no_answer_is_recorded_without_the_one_page_the_person_approves(self):
        self.assertIn("stop_page.py", self.ice(self.page_scenario))
        p = self.project()
        out = run_check.record_stop(p.run, "yes, approved")
        self.assertFalse(out["ok"])
        self.assertIn("stop_page.py", out["plain"])
        p.page()
        self.assertTrue(run_check.record_stop(p.run, "yes, approved")["ok"])
        skill = self.skill()
        self.assertIn("stop_page.py --command %s" % self.command, skill)
        self.assertIn("exactly as it is", skill)

    def test_the_depth_comes_from_the_script_and_changes_the_steps_it_says(self):
        self.assertRegex(self.skill(), r"run_check\.py start --command %s [^`]*\[--depth" % self.command)
        self.assertNotIn("depth.py", self.skill())  # start, and the check that learns more, ask it
        changed = self.ids("light") != self.ids("standard") or self.ids("deep") != self.ids("standard")
        self.assertIn("one script decides the settings", self.ice(self.depth_scenario)) if self.depth_scenario else self.assertFalse(changed)

    def block(self):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            return gather.block_of(run_check.yaml.safe_load(fh))

    def test_the_pages_the_run_must_have_are_copied_and_one_gatherer_adds_the_rest(self):
        scenario, skill, p = self.ice(self.pages_scenario), self.skill(), self.project()
        kept = gather.read_list(p.work)
        if not self.block()["may"]:  # a command with no page to choose starts no gatherer
            self.assertIn("no gatherer starts", scenario)
            self.assertIsNone(run_check.gatherer(p.run)["prompt"])
            if not self.block()["must"]:
                self.assertIsNone(kept)
                return
        else:
            self.assertIn("context-gatherer", scenario)
        must = [e["page"] for e in gather.must_of(p.run)]
        self.assertTrue(must)
        self.assertEqual(([e["page"] for e in kept["pages"]], kept["missing"]), (must, []))
        for e in kept["pages"]:
            with open(os.path.join(fixture_pages(), "context", e["page"]), encoding="utf-8") as fh:
                self.assertTrue(gather.fingerprint(fh.read()) == e["fingerprint"])
            self.assertTrue(os.path.isfile(gather.copy_of(p.work, e["page"])))
        self.assertNotIn("gather.py", skill)  # start, or the script that writes what the work is, prints the sentence
        if not self.block()["may"]:
            return
        self.assertRegex(skill, r"Start the `context-gatherer` agent with the `gather` line|start the `context-gatherer` agent with that line")
        self.assertIn("read no other context", self.skill())

    def test_a_must_page_no_tier_holds_stops_the_command_and_is_named(self):
        p = self.project()
        if not gather.must_of(p.run):
            return
        gone = gather.must_of(p.run)[0]["page"]
        half = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, half, ignore_errors=True)
        fixture_pages(half)
        os.remove(os.path.join(half, "context", gone))
        lay_tool(half, empty_phoenix(os.path.join(half, "phoenix")))
        out = run_check.start(p.run, p.projects, new=True)
        self.assertEqual((out["ok"], out["missing_pages"]), (False, [gone]))
        self.assertIn("/%s stops here. It must have %s" % (self.command, gone), out["plain"])
        self.assertIn(gone, " ".join(m["what"] for m in p.check()[1]["missing"]))

    def test_the_command_is_wired_to_its_manifest(self):
        with open(os.path.join(COMMANDS, self.command, "SKILL.md"), encoding="utf-8") as fh:
            skill = " ".join(fh.read().split())
        for part in ("run_check.py start --command %s", "run_check.py stop --command %s", "run_check.py check --command %s"):
            self.assertIn(part % self.command, skill)
        self.assertIn("**incomplete**", skill)
        self.assertIn("`_shared/keeping-records.md`", skill)
        with open(os.path.join(HERE, "keeping-records.md"), encoding="utf-8") as fh:
            self.assertIn("Never write `done` by hand", fh.read())
        for value in ("`off`", "`summary`", "`full`"):
            self.assertIn(value, skill)
        self.assertIn("run_check.py check --command %s --issue-dir <I> --summary" % self.command, skill)
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            steps = list(run_check.all_steps(run_check.yaml.safe_load(fh)))
        if any(s.get("agent") and s["agent"] != gather.GATHERER for s in steps):  # gather.py writes the gatherer's brief
            self.assertIn("agent_brief.py --agent", skill)
            self.assertIn("no other word", skill)
        for s in steps:
            if s.get("text"):
                self.assertTrue(os.path.isfile(os.path.join(COMMANDS, self.command, s["text"])), s["text"])
                self.assertIn("--text", skill)
                self.assertIn(s["text"], skill)


ADR = """# ADR 001 — The back end is written in Java 21

**Status:** Proposed
**Date:** 2026-12-14
**Level:** product
**Decided by:** — (proposed) · **Decided in:** #9 (design)
**Affects:** src/
**ICE impact:** none
**Business intent check:** none

## Context
A regulated product.

## Decision
Java 21.

## Consequences
Slower to start.

## Alternatives Considered
- **Node** — the group does not know it.
"""


WORKS = """# Design: bookings

Status: draft

## Stack
| Part | Choice and version | Why | Source |
|---|---|---|---|
| Runtime | Java 21 | settled | UNVERIFIED |

## Structure
One service.

## Data
None yet.

## Interfaces
None yet.

## Errors
| Code | Status | Refused when |
|---|---|---|

## Tests
Test command: `mvn test`
Build command: `mvn package`
Test files run apart: yes

## Watching it run
Nothing to watch: nothing runs yet here.

## Decisions
| Choice | Why | Link |
|---|---|---|
| Java 21 | settled | [ADR 001](adr/001-java.md) |

## Risks
None.
"""


class RoleProject(Project):
    """A run of a command whose roles collect their own context (handoff.py). The clock is the real one, the tool is the real one, and only
    the finder's model is made up."""

    def __init__(self, *args, picks=None, **more):
        super().__init__(*args, **more)
        self.outer = os.path.realpath(tempfile.mkdtemp())
        self.path_before, self.passes = os.environ["PATH"], True  # passes: does what the lead writes hold the command's own check?
        os.environ["PATH"] = lay_phoenix(self.outer, picks) + os.pathsep + self.path_before
        self.config_dir = os.environ.get("CLAUDE_CONFIG_DIR")
        os.environ["CLAUDE_CONFIG_DIR"] = os.path.dirname(self.projects)  # where the scripts read the session's record, as Claude Code keeps it
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "the tool")

    def close(self):
        super().close()
        os.environ["PATH"] = self.path_before
        os.environ.pop("CLAUDE_CONFIG_DIR", None) if self.config_dir is None else os.environ.update(CLAUDE_CONFIG_DIR=self.config_dir)
        shutil.rmtree(self.outer, ignore_errors=True)

    def now(self):
        return time.time()

    def start(self, **more):
        self.began = time.time() - 2
        said = run_check.start(self.run, self.projects, **more)
        self.lead = self.run.manifest()["lead"]["role"]
        return said

    def cli(self, *argv, text=None):
        import handoff
        argv = [argv[0], "--command", self.command, "--issue-dir", self.issue, "--manifest", self.run.manifest_file, *argv[1:]]
        with unittest.mock.patch("sys.stdin", io.StringIO(json.dumps(text) if text is not None else "")):
            return call(handoff.main, argv)

    def ask(self, role, *questions, work="design the bookings", project="a clinic's booking service; nothing is decided yet"):
        """What an agent does with the tool, and the command it is recorded with."""
        argv = ["python3", gather.TOOL, "ask", "--issue", "9", "--role", role, "--work", work, "--project", project, "--want", "technical-standards,engineering-practices"]
        for q in questions:
            argv += ["--question", q]
        out = subprocess.run([sys.executable] + argv[1:], capture_output=True, text=True)
        self.asked = json.loads(out.stdout)
        assert self.asked["ok"], self.asked
        return ("Bash", {"command": " ".join(argv)})

    def work_of(self, prompt, kind, calls, form, wake=False):
        """One start of an agent: its record in the session, and what it handed in. With `wake` the last agent goes on instead of a new one."""
        calls = [("Read", {"file_path": prompt.split()[1]})] + list(calls)
        self.wake(prompt, calls) if wake else self.agent(kind, prompt, calls)
        if form.get("status") == "needs-person":
            self.leave_handoff(kind)
        code, out = self.cli("hand-in", "--role", kind, text=form)
        assert code == 0, out
        return self.cli("next", "--role", kind)[1]

    def leave_handoff(self, role, text="Done: asked the context. Known: nothing is decided. Next: write the design once the back end is settled.\n"):
        """What an agent writes to itself when it stops in the middle of its job."""
        write(os.path.join(self.work, role, "handoff.md"), text)

    def wake(self, words, calls):
        """The command sends the agent it started last a message, as Claude Code records it."""
        path = sorted(glob.glob(os.path.join(self.session[:-6], "subagents", "agent-*.jsonl")))[-1]
        common = {"timestamp": iso(self.now()), "cwd": self.root, "isSidechain": True}
        lines = [dict(common, type="user", isMeta=True, origin={"kind": "coordinator"}, message={"role": "user", "content":
                 "The coordinator sent a message while you were working:\n%s\n\nAddress this before completing your current task." % words})]
        for i, (tool, given) in enumerate(calls):
            lines.append(dict(common, type="assistant", message={"role": "assistant", "content": [{"type": "tool_use", "id": "w%d" % i, "name": tool, "input": given}]}))
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in lines))

    def choice(self, **more):
        """The open back end, as the tech lead puts it to an architect."""
        (c,) = self.asked["choices"]
        java, node = sorted(c["options"], key=lambda o: "Java" not in o["option"])
        return {"decides": "back end", "decide": [{"what": "language", "take": "Java 21"}, {"what": "API style", "take": "REST"}], "recommend": "Java 21", "because": "The clinic is regulated.",
                "rejected": [{"name": "Node", "id": node["id"], "why": "the group does not know it"}], "revisit": "the team changes", "ids": [java["id"]], **more}

    def show(self, path):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.records.append({"type": "assistant", "timestamp": iso(self.now()), "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}})
        write(self.session, "".join(json.dumps(r) + "\n" for r in self.records))
        return text

    def choices(self, words="yes, all of it", *more, show=True, say=True):
        """The person answers the page on which the work's choices are settled."""
        page = self.cli("next")[1]
        if show:
            self.show(page["page"])
        if say:
            self.say(words)
        return call(run_check.main, ["stop", "--command", self.command, "--issue-dir", self.issue, "--manifest", self.run.manifest_file, "--choices", "--answer", words, *more])

    def collect(self, said):
        """The first start: the tech lead asks, finds an open choice and hands it in."""
        call_ = self.ask(self.lead, "What is the back end built with?")
        return self.work_of(said["prompt"], self.lead, [call_], {"status": "needs-person", "says": "One choice is open.", "product": "a clinic's bookings", "ask": [self.choice()]})

    def write_files(self):
        write(".garura/product/arch/DESIGN.md", WORKS if self.passes else "# Design: bookings\n\nStatus: draft\n")
        write(".garura/product/arch/CONSTRAINTS.md", "# Constraints\n\nLast reviewed: never by nobody\n\n## Floor\n\n## Enforced\n\n## Measured\n\n## Exceptions\n")
        write(".garura/product/arch/adr/001-java.md", ADR)

    def done(self, settles="Q1", **more):
        return {"status": "done", "says": "The design is there.", "product": "a clinic's bookings", "approve": "It is one service in Java that keeps its visits in one database.",
                "decisions": [{"decision": "The back end is Java 21, because the clinic is regulated", "rests_on": [self.asked["sections"][0]["id"]], "record": ".garura/product/arch/adr/001-java.md",
                               **({"settles": settles} if settles else {})}], **more}

    def write_it(self, prompt, wake=False, **more):
        """The second start: what follows from the answers is collected, and everything is written."""
        call_ = self.ask(self.lead, project="a clinic's booking service in Java 21")
        self.write_files()
        return self.work_of(prompt, self.lead, [call_], self.done(**more), wake)

    def review(self, *findings, n=1):
        text = os.path.join(COMMANDS, self.command, "reference", "review-questions.md")
        path, _ = self.brief("fresh-eyes-reviewer", "review", "--input", "the work=.garura/product/arch/DESIGN.md", "--text", text)
        call_ = self.ask("fresh-eyes-reviewer", work="find what is wrong in the design, round %d" % n)
        return self.work_of("Read %s and do what it says." % path, "fresh-eyes-reviewer", [call_], {
            "status": "done", "says": "I read it all.", **({"findings": list(findings)} if findings else {})})

    def fixed(self, prompt):
        return self.work_of(prompt, self.lead, [], {"status": "done", "says": "Put right."})

    def last_page(self, words="yes, approved", show=True):
        out = self.cli("page")[1]
        assert out["next"] == "ask", out
        if show:
            self.show(out["page"])
        self.say(words)
        return run_check.record_stop(self.run, words, projects=self.projects)

    def whole(self, rounds=1, leave_out=None):
        """Every step of a run, less the one named."""
        first = self.collect(self.started)
        said = self.choices()[1] if leave_out != "settle" else first
        if leave_out == "settle" or leave_out == "design":
            self.write_files()
        else:
            self.write_it(said["prompt"])
        for n in range(1, rounds + 1):
            if leave_out != ("review" if n == 1 else "second-review"):
                self.review(n=n)
        if leave_out == "check":
            os.remove(self.work + "/check.json")
        if leave_out in ("settle", "design"):
            return
        if leave_out != "stop":
            self.last_page()
        if leave_out == "bar":
            os.remove(".garura/product/arch/CONSTRAINTS.md")
        if leave_out == "fingerprint":
            os.remove(self.issue + "/checkpoint/%s-product.json" % self.command)
        if leave_out != "record":
            write(self.issue + "/evidence/%s-20261214-1200.md" % self.command, "# The run\n")


class RoleCase:
    """Mix this into a unittest.TestCase for a command whose roles collect their own context: what ManifestCase proves for the older way.
    A command whose lead is not the tech lead names its own project (`project_class`, a RoleProject that does its work), the files the
    run is the first to write (`absent`) and what the made-up finder picks for each role (`picks`)."""
    command = None
    steps = ()     # the steps of its manifest, and `settle`, with the number of reviews each depth has in `rounds`
    rounds = {"light": 0, "standard": 1, "deep": 2}
    project_class = RoleProject
    not_here = ()  # steps a run at the deep depth does not have, such as the one of a product with no screen
    absent = (".garura/product/arch/CONSTRAINTS.md", ".garura/product/arch/DESIGN.md")
    picks = None

    def project(self, level="standard", config="evidence: full\n", settings=None, picks=None):
        p = getattr(self, "project_class", RoleProject)(self.command, settings, absent=getattr(self, "absent", RoleCase.absent), level=level, config=config,
                                                        picks=picks or getattr(self, "picks", None))
        self.addCleanup(p.close)
        p.started = p.start()
        self.assertTrue(p.started["ok"], p.started)
        return p

    def test_a_run_that_did_every_step_closes_as_done_at_every_depth(self):
        for level, rounds in self.rounds.items():
            with self.subTest(level=level):
                p = self.project(level)
                p.whole(rounds)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (0, True), out)
                self.assertEqual(out["leaks"], {"checked": True, "found": []})
                self.assertIn("The %s was told" % p.lead.replace("-", " "), out["pages"]["plain"])
                self.assertIn("from Phoenix context at ", out["pages"]["plain"])
                p.close()

    def test_a_run_that_skipped_any_step_closes_as_incomplete_and_names_it(self):
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            data = run_check.yaml.safe_load(fh)
        self.assertEqual(run_check.manifest_problems(data, self.command), [])
        lead = next(s["id"] for s in data["steps"] if s.get("agent") == data["lead"]["role"] and s.get("job") == data["lead"]["job"])
        for step in [s["id"] for s in data["steps"] if s["id"] not in self.not_here] + ["settle"]:
            with self.subTest(step=step):
                p = self.project("deep")
                p.whole(2, leave_out=step)
                code, out = p.check()
                self.assertEqual((code, out["ok"]), (1, False), step)
                named = [m["step"] for m in out["missing"]] + ["stop" for s in out["stops"] if not s["ok"]]
                self.assertIn({"settle": lead, "review": "second-review"}.get(step, step), named, out["plain"])  # of two reviews, the one that is missing is the second
                self.assertEqual(p.closed_as()["step"], "incomplete")
                p.close()


class EveryCommandHasAManifest(unittest.TestCase):
    def test_every_command_that_works_on_one_issue_has_one_whose_agents_have_limits(self):
        known = agent_brief.read_limits()["agents"]
        for name in sorted(os.listdir(COMMANDS)):
            if name.startswith("_") or not os.path.isfile(os.path.join(COMMANDS, name, "SKILL.md")):
                continue
            path = os.path.join(COMMANDS, name, "reference", "run.yaml")
            if name in ("view-work", "view-orchestrator"):  # the two that work on no single issue (ADR 081)
                self.assertFalse(os.path.exists(path))
                continue
            with open(path, encoding="utf-8") as fh:
                data = run_check.yaml.safe_load(fh)
            self.assertEqual(run_check.manifest_problems(data, name), [], name)
            # an empty block says that no step reads a page; a lead, or the roles of the jobs, side by side or one after another, collect their own
            self.assertTrue("context" in data or data.get("lead") or data.get("jobs"), name)
            if gather.needs_gatherer(data):
                steps = [s for s in run_check.all_steps(data) if s.get("agent") == gather.GATHERER]
                self.assertEqual(len(steps), 1, name)
            for step in run_check.all_steps(data):
                agents = step.get("agent") or []
                for agent in agents if isinstance(agents, list) else [agents]:
                    self.assertIn(agent, known)


if __name__ == "__main__":
    unittest.main()
