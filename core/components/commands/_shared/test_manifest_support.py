#!/usr/bin/env python3
"""What the run-check tests share: a project with a complete run of a command, made from the
command's own manifest, and the three things every command's manifest must prove.

Each command's scripts/test_run_manifest.py names its command and what is special about its run,
and inherits the tests of ManifestCase. Run on its own, this file checks that every command but
view-work, which only reads, has a manifest and that each agent in it has its limits.
"""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import depth as depths  # noqa: E402
import run_check  # noqa: E402
import session_reads  # noqa: E402
import stop_page  # noqa: E402

COMMANDS = os.path.dirname(HERE)
SESSION = "0000-session"
PLAN = """# The plan
Source spec: product/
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
- [the product model](product/fn-book.md)
"""
INDEX = "features: [{id: fn-book, stage: confirmed, page: fn-book.md}]\n"
FEATURE = """# Feature: Book a visit

## Intent
A person books a free time.

## Expectation
- What the person sees and enters: the free times
- What the product keeps: the visit
"""
TODO = "- [%s] Task 1: Install the tools\n- [%s] Task 2: Book a visit\n"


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


class Project:
    """A throwaway project with a run that did every step of a manifest, one minute apart."""

    def __init__(self, command, settings=None, status=None, files=None, text=None, absent=(), level=None):
        self.command, self.status, self.files = command, status or {}, files or {}
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.before = os.getcwd()
        os.chdir(self.root)
        os.environ["CLAUDE_CODE_SESSION_ID"] = SESSION
        self.projects = os.path.join(self.root + "-sessions", "projects")
        self.session = os.path.join(self.projects, session_reads.folder_of(self.root), SESSION + ".jsonl")
        write(self.session, "")
        write(".garura/core/config.yaml", "platform: local\n%shuman:\n" % ("depth: %s\n" % level if level else "") + "".join(
            "  %s: %s\n" % kv for kv in (settings or {command: "on"}).items()))
        write(".gitignore", "".join(".garura/project/issues/*/%s/\n" % name for name in ("context", "status", "briefs")))
        write("product/fn-book.md", FEATURE)
        write("product/_index.yaml", INDEX)
        write("design/DESIGN.md", "# Design\n")
        write("CONSTRAINTS.md", "# Constraints\n")
        write("src/book.py", "x = 1\n")
        write("tests/test_book.py", "def test_book(): assert True\n")
        write("tasks/plan.md", PLAN)
        write("tasks/todo.md", TODO % (" ", " "))
        for path in absent:
            os.remove(path)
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
        self.began = time.time() - 80000
        run_check.start(self.run, self.projects)
        self.run.data["started"] = self.began
        self.run.save()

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
        draft = self.work + "/stop-draft.md"
        write(draft, text)
        code, out = call(stop_page.main, ["--command", self.command, "--issue-dir", self.issue, "--draft", draft])
        assert code == 0, out
        if show:
            self.records.append({"type": "assistant", "timestamp": iso(self.now()), "message": {
                "role": "assistant", "content": [{"type": "text", "text": text}]}})
            write(self.session, "".join(json.dumps(r) + "\n" for r in self.records))

    def answer(self, words="yes, approved", page=True):
        if page:
            self.page()
        at = self.now()
        self.say(words, at)
        result = run_check.record_stop(self.run, words)
        assert result["ok"], result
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

    def do_step(self, step, task=None):
        """Leave what one step must leave."""
        depths.write(self.command, self.issue)
        checker = run_check.Check(self.run, self.projects)
        if not checker.applies(step, task):
            return
        names = step.get("agent") or []
        for name in names if isinstance(names, list) else [names]:
            more = ["--text", os.path.join(COMMANDS, self.command, step["text"])] if step.get("text") else []
            path, at = self.brief(name, step["job"], *(more + (["--task", task] if task else [])))
            self.agent(name, "Read %s and do what it says." % path, [("Read", {"file_path": path})], at)
        for spec in step.get("outputs") or []:
            spec = spec if isinstance(spec, dict) else {"path": spec}
            if "status" in spec:
                self.status[spec["status"]] = spec.get("is", "there")
                write(self.run.status_file, self.status)
            elif "ticked" in spec:
                pass
            elif spec.get("commit") == "own":
                with open("tasks/todo.md", encoding="utf-8") as fh:
                    todo = fh.read().replace("- [ ] Task %s:" % task, "- [x] Task %s:" % task)
                write("tasks/todo.md", todo)
                self.commit("feat: task %s" % task, self.now())
            elif not spec.get("predates") or not os.path.exists(self.run.fill(spec["path"], task)):
                path = self.run.fill(spec["path"], task).replace("/**", "").replace("*", "a")
                if path == "product/a.md":
                    path = "product/README.md"
                content = dict(self.files.get(os.path.basename(path), {}))
                if "key" in spec and "is" in spec:
                    content[spec["key"]] = spec["is"][0] if isinstance(spec["is"], list) else spec["is"]
                if spec.get("typed"):
                    self.say("accept it because %s" % content[spec["key"]])
                self.put(path, content or "words\n")
        if step.get("stop"):
            self.answer()
        if step.get("optional") and not step.get("outputs"):
            run_check.record_skip(self.run, step["id"], "not asked for")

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


class ManifestCase:
    """Mix this into a unittest.TestCase. `command` names the command; `settings`, `status` and
    `files` (a file's name to the JSON it holds) say what this run was like."""

    command = None
    page_scenario = None    # the scenario of the one page at the stop
    depth_scenario = None   # the scenario of what the depth changes; None when it changes no step
    settings = None
    status = {}
    files = {}
    not_here = ()   # steps this kind of run does not have, or that no file of its own shows
    absent = ()     # files of the project that this run is the first to write

    def project(self, level="standard"):
        p = Project(self.command, self.settings, dict(self.status), self.files, absent=self.absent, level=level)
        self.addCleanup(p.close)
        p.start()
        return p

    def fits(self, step, level):
        """Does this level have the step? A setup task is built the same way at every level."""
        wanted = next((c["depth"] for c in run_check.as_list(step.get("when")) if "depth" in c), None)
        return wanted is None or level in run_check.as_list(wanted)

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
        self.assertIn("600 words", self.ice(self.page_scenario))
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
        self.assertIn("run_check.py start --command %s --issue-dir <I> [--depth" % self.command, self.skill())
        changed = self.ids("light") != self.ids("standard") or self.ids("deep") != self.ids("standard")
        self.assertIn("depth", self.ice(self.depth_scenario)) if self.depth_scenario else self.assertFalse(changed)

    def test_the_command_is_wired_to_its_manifest(self):
        with open(os.path.join(COMMANDS, self.command, "SKILL.md"), encoding="utf-8") as fh:
            skill = " ".join(fh.read().split())
        for part in ("run_check.py start --command %s", "run_check.py stop --command %s", "run_check.py check --command %s"):
            self.assertIn(part % self.command, skill)
        self.assertIn("**incomplete**", skill)
        self.assertIn("Never write `done` by hand", skill)
        with open(os.path.join(COMMANDS, self.command, "reference", "run.yaml"), encoding="utf-8") as fh:
            steps = list(run_check.all_steps(run_check.yaml.safe_load(fh)))
        if any(s.get("agent") for s in steps):
            self.assertIn("agent_brief.py --agent", skill)
            self.assertIn("no other word", skill)
        for s in steps:
            if s.get("text"):
                self.assertTrue(os.path.isfile(os.path.join(COMMANDS, self.command, s["text"])), s["text"])
                self.assertIn("--text", skill)
                self.assertIn(s["text"], skill)


class EveryCommandHasAManifest(unittest.TestCase):
    def test_every_command_but_view_work_has_one_whose_agents_have_limits(self):
        known = agent_brief.read_limits()["agents"]
        for name in sorted(os.listdir(COMMANDS)):
            if name.startswith("_") or not os.path.isfile(os.path.join(COMMANDS, name, "SKILL.md")):
                continue
            path = os.path.join(COMMANDS, name, "reference", "run.yaml")
            if name == "view-work":
                self.assertFalse(os.path.exists(path))
                continue
            with open(path, encoding="utf-8") as fh:
                data = run_check.yaml.safe_load(fh)
            self.assertEqual(run_check.manifest_problems(data, name), [], name)
            for step in run_check.all_steps(data):
                agents = step.get("agent") or []
                for agent in agents if isinstance(agents, list) else [agents]:
                    self.assertIn(agent, known)


if __name__ == "__main__":
    unittest.main()
