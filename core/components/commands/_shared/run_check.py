#!/usr/bin/env python3
"""Prove that a command's run did every step, and that each sub-agent got only what it may see.

Usage (from the project's root; <I> is the issue's folder):
    python3 run_check.py start --command <name> --issue-dir <I> [--new] [--depth light|standard|deep]
    python3 run_check.py stop  --command <name> --issue-dir <I> (--answer "<their words>" | --skipped)
    python3 run_check.py skip  --command <name> --issue-dir <I> --step <id> --why "<reason>"
    python3 run_check.py check --command <name> --issue-dir <I> [--record <run record>]

start   notes when the run began, its session, and the tasks already ticked, in
        <I>/context/<command>/run.json. A run that never closed goes on from where it was; --new
        begins another one. --depth is the level the person typed; start has depth.py decide the depth
        of the run and prints it. Then it copies every practice page the command must have into
        <I>/context/<command>/pages/ (gather.py). When no tier of the context holds one, start is not
        ok and "plain" names the page and what to do: the command stops there.
stop    records the person's answer at the command's stop, in their own words as typed, or that the
        stop was skipped because its setting (human.<command>) is off. It refuses a skip while the
        setting is on, an answer that decides nothing ("sounds good", "whatever you think"), and an
        answer when the step names a page and stop_page.py has not written it.
skip    records why a step the manifest calls optional was not done. Any other step is refused.
check   reads the command's manifest, reference/run.yaml, and closes the run: it writes the step
        "done" or "incomplete" to <I>/status/<command>.json, with what is missing, and adds a
        "## Run check" part to the run record when --record names it, and a "## Depth" part that
        names the depth used and everything that was raised.

What check proves, for each step of the manifest that applies to this run:
  - each output is there, was made in this run, and is not older than the step before it;
  - each agent of the step has a brief of this run that agent_brief.py wrote (its hash and its
    inputs are checked again), and an agent was started from it with no other words. A brief is matched
    to its step by its label (<brief>.json: agent, job, task), never by its words;
  - no such agent read what its limits forbid (agent_limits.yaml), as the Claude Code session record
    shows it. One that only listed the names there (ls, find, wc) is named as a warning;
  - the person's stop was answered, in words the session record holds, or skipped by its setting;
  - an answered stop has its page (stop_page.py), unchanged since the answer, and the session record
    shows that the page was shown as it is;
  - depth.json is what depth.py says now, so a level no person and no setting chose changes nothing;
  - each practice page the command must have was gathered in this run and is unchanged, and no one but
    the context-gatherer called the context tool. How many of the pages were opened, and by whom, goes
    into the run record ("## Practice pages"), and each decision that rests on one is recorded.

It prints one line of JSON and exits 0 when the run may close as done, 1 when not, 2 when the
manifest cannot be read:
    {"ok": false, "missing": [...], "out_of_order": [...],
     "leaks": {"checked": true, "found": [...]}, "warnings": [...], "stops": [...], "skipped": [...],
     "plain": "..."}
When the session record cannot be read, leaks say {"checked": "not checked", "why": ...}. That is
not a pass: the command says it to the person.

The manifest, reference/run.yaml
--------------------------------
    command: design-ux
    jobs: {review: fresh-eyes-reviewer}
    steps:
      - id: design                     an id, and "says": the step in plain words
        says: the design is written
        outputs: ["design/ux/flows/*.md"]
`context` holds the practice pages of the command (its keys are explained in gather.py).
`jobs` is the fixed list of what a brief of this command may be for: a name, and the agent (or a list)
that does it, or {agent, task: true (it is for one task), depth: [...] (the only levels it is for)}.

A step holds one or more of:
  outputs   what it must leave. A path (a glob; <I>, <W>, <issue> and <task> are filled in), or
            {path, key, is}: that JSON file holds that value at key (a.b, or lenses[lens=security].run);
            without "is", any value; with typed: true, words the person typed in the session;
            {status, is}: the same for the command's status file; {commit: <pattern>}: a commit made
            in this run has a message that matches; {commit: own}, inside for_each: one commit of
            this run ticks the task in tasks/todo.md, and no other task; {ticked: true}: this run
            ticked something there. "predates: true" beside a path: it may be older
            than the run
  agent     the agent (or a list) the step starts, and "job", the job its brief was written for; "text"
            names a file beside the manifest that its brief must hold word for word; "briefs": N asks for
            at least N briefs of it in the run
  stop      the setting of the person's stop, human.<command>; "default" is its value when the
            config holds none; "page" is the page the person approves, <W>/stop.md
  when,     conditions, all of which must hold (when) or none (unless): {file: <glob>},
  unless    {path, key, is}, {status, is}, {setting, is}, {ticked: true} (a task was finished in this
            run), {task: setup} (inside for_each), {depth: light} or a list of levels: the task's own level
            inside for_each, else the deepest level any part of the run needs
  optional  why the step may be left out; leaving it out must be recorded with skip
  after     the id of the one step it must follow (of a list, the one this run did); without it,
            the step before it in the list
  order     "free": later steps may change its outputs, so they are only checked to be of this run
  counts    "last": the next step must follow this step's last brief, not its first
{for_each: task, steps: [...]} repeats its steps for each task this run ticked, wrote a brief for, or
left a result for in <W>/task-<id>/; its briefs are those written with --task <id>.

Python 3 with PyYAML.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import depth as depths  # noqa: E402
import gather  # noqa: E402
import session_reads  # noqa: E402
import stop_page  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402

SLACK = 1.0  # seconds: two files this close together have no order
DECIDES_NOTHING = {"sounds good", "whatever you think", "looks reasonable", "looks good", "i guess", "maybe",
                   "sure", "fine", "up to you", "your call", "you decide", "if you think so"}


class BadManifest(Exception):
    pass


def emit(result, code=None):
    print(json.dumps(result))
    return code if code is not None else (0 if result.get("ok") else 1)


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")


def words_of(text):
    return " ".join(re.findall(r"[^\W_]+", str(text or "").lower()))


def plain_value(value):
    """on/off written without quotes in YAML arrive as true/false; compare them as words."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value).strip().lower()


def same(found, wanted):
    if isinstance(wanted, list):
        return any(same(found, w) for w in wanted)
    return plain_value(found) == plain_value(wanted)


def at_key(data, key):
    """(is it there, its value) for a key like "a.b"."""
    for part in str(key).split("."):
        item = re.match(r"^([\w-]+)\[([\w-]+)=([^\]]+)\]$", part)
        if item:
            rows = data.get(item.group(1)) if isinstance(data, dict) else None
            data = next((r for r in rows or [] if isinstance(r, dict) and same(r.get(item.group(2)), item.group(3))), None)
            if data is None:
                return False, None
        elif isinstance(data, list) and part.isdigit() and int(part) < len(data):
            data = data[int(part)]
        elif isinstance(data, dict) and part in data:
            data = data[part]
        else:
            return False, None
    return True, data


def ticked(root="."):
    try:
        todo = tasklist.parse_todo(tasklist.read(os.path.join(root, tasklist.TODO)))
    except OSError:
        return []
    return [i["id"] for i in todo["items"] if i["done"]]


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else ""


class Run:
    """One run of a command: its folders, its run.json and its manifest."""

    def __init__(self, command, issue_dir, root=".", manifest=None):
        self.command, self.dir, self.root = command, issue_dir.rstrip("/"), root
        self.work = os.path.join(self.dir, "context", command)
        self.file = os.path.join(self.work, "run.json")
        self.status_file = os.path.join(self.dir, "status", command + ".json")
        self.manifest_file = manifest or os.path.join(HERE, "..", command, "reference", "run.yaml")
        self.data = read_json(self.file) or {}

    def save(self):
        write_json(self.file, self.data)

    def manifest(self):
        try:
            with open(self.manifest_file, encoding="utf-8") as fh:
                data = yaml.safe_load(fh)
        except (OSError, yaml.YAMLError) as exc:
            raise BadManifest("the manifest of %s cannot be read: %s" % (self.command, exc)) from exc
        problems = manifest_problems(data, self.command)
        if problems:
            raise BadManifest("the manifest of %s is wrong: %s" % (self.command, "; ".join(problems)))
        return data

    def fill(self, text, task=None):
        out = text.replace("<I>", self.dir).replace("<W>", self.work).replace("<issue>", os.path.basename(self.dir))
        return out.replace("<task>", str(task)) if task is not None else out

    def setting(self, name, default="on"):
        config = tracker.read_config(os.path.join(self.root, ".garura", "core", "config.yaml"))
        if isinstance(default, bool):
            default = "on" if default else "off"
        return tracker.human_stop(config, name, default or "on")


STEP_KEYS = {"id", "says", "outputs", "agent", "text", "stop", "default", "when", "unless", "optional", "order", "counts", "after",
             "page", "briefs", "job"}


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def all_steps(data):
    for item in data.get("steps") or []:
        yield from item.get("steps") or [] if isinstance(item, dict) and "for_each" in item else [item]


def manifest_problems(data, command=None):
    if not isinstance(data, dict) or not isinstance(data.get("steps"), list) or not data["steps"]:
        return ["it holds no steps"]
    out, seen, jobs = [], set(), agent_brief.jobs_in(data)
    if command and data.get("command") != command:
        out.append("it names the command %s" % data.get("command"))
    out += gather.block_problems(data)
    for step in all_steps(data):
        if not isinstance(step, dict) or not step.get("id") or not step.get("says"):
            out.append("a step has no id or no says")
            continue
        if step["id"] in seen:
            out.append("the step %s is there twice" % step["id"])
        seen.add(step["id"])
        unknown = set(step) - STEP_KEYS
        if unknown:
            out.append("the step %s has the unknown key %s" % (step["id"], ", ".join(sorted(unknown))))
        for other in as_list(step.get("after")):
            if other not in {s.get("id") for s in all_steps(data) if isinstance(s, dict)}:
                out.append("the step %s follows %s, which is not a step" % (step["id"], other))
        if not any(step.get(k) for k in ("outputs", "agent", "stop")):
            out.append("the step %s leaves nothing to check" % step["id"])
        if step.get("agent") and not set(as_list(step["agent"])) <= set(jobs.get(step.get("job"), {}).get("agents", [])):
            out.append("the step %s starts an agent for no job of the list" % step["id"])
        if step.get("stop") and not step.get("page"):
            out.append("the step %s stops for a person and names no page" % step["id"])
    return out


# --- start, stop, skip -------------------------------------------------------------------------

def stamp(seconds):
    at = datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc)
    return at.strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (at.microsecond // 1000)


def start(run, projects=None, new=False, level=None):
    session = session_reads.current_session(projects, run.root)
    resumed = bool(run.data.get("started")) and not run.data.get("closed") and not new
    if not resumed:
        run.data = {"command": run.command, "started": time.time(), "sessions": [], "stops": [], "skips": [],
                    "head": git(run.root, "rev-parse", "HEAD").strip() or None, "ticked": ticked(run.root)}
        old_page = os.path.join(run.work, "stop.json")
        if os.path.exists(old_page):
            os.remove(old_page)  # a page of an earlier run was approved then, never now
    if level:
        run.data["depth"] = depths.level(level, "the command")
    if session and session not in run.data["sessions"]:
        run.data["sessions"].append(session)
    run.save()
    decided = depths.write(run.command, run.dir, root=run.root)
    out = {"ok": True, "resumed": resumed, "started": stamp(run.data["started"]), "run": run.file,
           "session": session, "stops": run.data["stops"], "depth": decided["plain"]}
    pages = gather.gather_must(run, fresh=not resumed)
    out["pages"] = pages["pages"]
    if not pages["ok"]:
        out.update(ok=False, missing_pages=pages["missing"], plain=pages["plain"])
    return out


def stop_steps(run):
    return [s for s in all_steps(run.manifest()) if s.get("stop")]


def record_stop(run, answer=None, skipped=False):
    steps = stop_steps(run)
    if not run.data.get("started"):
        return {"ok": False, "plain": "The run was never started; run `start` first."}
    if not steps:
        return {"ok": False, "plain": "%s has no stop for a person." % run.command}
    name = steps[0]["stop"].replace("human.", "", 1)
    setting = run.setting(name, steps[0].get("default", "on"))
    if skipped and setting == "on":
        return {"ok": False, "plain": "human.%s is on, so the stop waits for the person; it cannot be skipped." % name}
    if not skipped and (not words_of(answer) or words_of(answer) in DECIDES_NOTHING):
        return {"ok": False, "plain": "That reply decides nothing; ask again with what each choice changes."}
    entry = {"stop": "human." + name, "setting": setting, "at": time.time()}
    if not skipped and steps[0].get("page"):
        problem, text = stop_page.standing(run.work)
        if problem:
            return {"ok": False, "plain": "No answer was recorded: %s. Write the page, show it and ask again." % problem}
        entry["page"] = stop_page.digest(text)
    entry.update({"skipped": True} if skipped else {"answer": answer})
    run.data["stops"].append(entry)
    run.save()
    return {"ok": True, "stop": entry}


def record_skip(run, step_id, why):
    step = next((s for s in all_steps(run.manifest()) if s["id"] == step_id), None)
    if not run.data.get("started"):
        return {"ok": False, "plain": "The run was never started; run `start` first."}
    if step is None or not step.get("optional"):
        return {"ok": False, "plain": "%s is not an optional step of %s; do it." % (step_id, run.command)}
    if not words_of(why):
        return {"ok": False, "plain": "Say why the step was left out."}
    run.data["skips"].append({"step": step_id, "why": why})
    run.save()
    return {"ok": True, "skipped": step_id}


# --- check -------------------------------------------------------------------------------------

class Check:
    def __init__(self, run, projects=None, limits=agent_brief.LIMITS):
        self.run, self.limits = run, limits
        self.steps = run.manifest()["steps"]
        self.started = run.data["started"]
        self.status = read_json(run.status_file) or {}
        self.session = session_reads.Session(run.data.get("sessions") or [], run.root, projects, stamp(self.started))
        self.missing, self.out_of_order, self.leaks, self.stops, self.skipped = [], [], [], [], []
        self.warnings = []
        self.unseen = []
        self.previous = {"says": "the run's start", "at": self.started}
        self.times = {}
        self.depth = depths.decide(run.command, run.dir, run.data.get("depth"), run.root)
        now = ticked(run.root)
        self.done = [i for i in now if i not in (run.data.get("ticked") or [])]
        self.setup = set()
        try:
            plan = tasklist.parse_plan(tasklist.read(os.path.join(run.root, tasklist.PLAN)))
            self.setup = {b["id"] for b in plan["blocks"] if b["setup"]}
        except OSError:
            pass
        self.briefs = self.read_briefs()
        # the tasks of the run, in the order they were built: by the first brief or the first result of
        # each. A task with one of them and no tick was begun, so it counts too
        first = {}
        begun = [(b["task"], b["at"]) for b in self.briefs if b["task"]]
        begun += [(os.path.basename(os.path.dirname(f))[5:], os.path.getmtime(f))
                  for f in glob.glob(os.path.join(run.root, run.work, "task-*", "*.json"))]
        for task, at in begun:
            if at + SLACK >= self.started:
                first[task] = min(at, first.get(task, at))
        self.tasks = [i for i in self.done if not i.startswith("checkpoint")]
        self.tasks += [t for t in first if t not in self.tasks]
        self.tasks.sort(key=lambda i: first.get(i, float("inf")))

    def path(self, text, task=None):
        return os.path.join(self.run.root, self.run.fill(text, task))

    def lack(self, step, what, task=None):
        self.missing.append({"step": step["id"], "says": step["says"] + (" (task %s)" % task if task else ""), "what": what})

    # what a condition or an output asks

    def holds(self, cond, task=None):
        if isinstance(cond, list):
            return all(self.holds(c, task) for c in cond)
        held = cond.get("file") or cond.get("path") or ""
        if held.startswith("<W>") and not self.fresh(held, task):
            return False  # an answer of an earlier run says nothing about this one
        if "file" in cond:
            return bool(glob.glob(self.path(cond["file"], task), recursive=True))
        if "depth" in cond:
            return same(depths.of(self.depth, task), cond["depth"])
        if "ticked" in cond:
            return bool(self.done) == bool(cond["ticked"])
        if "task" in cond:
            return cond["task"] == "setup" and task in self.setup
        if "setting" in cond:
            return same(self.run.setting(cond["setting"].replace("human.", "", 1)), "on" if cond["is"] is True else
                        "off" if cond["is"] is False else cond["is"])
        data, key = (self.status, cond["status"]) if "status" in cond else \
            (read_json(self.path(cond["path"], task)), cond.get("key"))
        there, value = at_key(data, key) if key else (data is not None, data)
        return there and ("is" not in cond or same(value, cond["is"]))

    def fresh(self, text, task=None):
        return any(os.path.getmtime(f) + SLACK >= self.started for f in glob.glob(self.path(text, task), recursive=True))

    def applies(self, step, task=None):
        if step.get("when") and not self.holds(step["when"], task):
            return False
        unless = step.get("unless") or []
        return not any(self.holds(c, task) for c in (unless if isinstance(unless, list) else [unless]))

    def commit(self, pattern):
        """The time of a commit of this run whose message matches, or None."""
        head = self.run.data.get("head")
        for entry in git(self.run.root, "log", "--format=%ct%x1f%B%x1e", *(["%s..HEAD" % head] if head else [])).split("\x1e"):
            at, _, message = entry.strip().partition("\x1f")
            if at and int(at) + SLACK >= int(self.started) and re.search(pattern, message, re.M):
                return float(at)
        return None

    def own_commit(self, task):
        """(time, None) of the commit that ticks the task alone, or (None, what is wrong)."""
        head = self.run.data.get("head")
        before = set(self.run.data.get("ticked") or [])
        log = git(self.run.root, "log", "--reverse", "--format=%H %ct", *(["%s..HEAD" % head] if head else []),
                  "--", tasklist.TODO)
        for line in log.splitlines():
            commit, at = line.split()
            items = tasklist.parse_todo(git(self.run.root, "show", "%s:%s" % (commit, tasklist.TODO)))["items"]
            now = {i["id"] for i in items if i["done"]}
            if task in now and task not in before:
                others = sorted(i for i in now - before - {task} if not i.startswith("checkpoint"))
                if others:
                    return None, "a commit of its own (one commit ticks it together with task %s)" % ", ".join(others)
                return float(at), None
            before |= now
        return None, "a commit that holds its tick"

    def output(self, step, spec, task=None):
        """The time of one output, or None after naming what is missing."""
        if isinstance(spec, dict) and spec.get("commit") == "own":
            at, wrong = self.own_commit(task)
            if wrong:
                self.lack(step, wrong, task)
            return at
        if isinstance(spec, dict) and "ticked" in spec:
            if not self.done:
                self.lack(step, "no task or checkpoint was ticked in this run", task)
            return None
        if isinstance(spec, dict) and "commit" in spec:
            at = self.commit(self.run.fill(spec["commit"], task))
            if at is None:
                self.lack(step, "a commit of this run with the message %s" % self.run.fill(spec["commit"], task), task)
            return at
        if isinstance(spec, dict) and "status" in spec:
            if not self.holds(spec, task):
                self.lack(step, "%s%s in the status file" % (spec["status"], " = %s" % spec["is"] if "is" in spec else ""), task)
            return None
        spec = spec if isinstance(spec, dict) else {"path": spec}
        name = self.run.fill(spec["path"], task)
        files = [f for f in glob.glob(self.path(spec["path"], task), recursive=True)]
        if not files:
            self.lack(step, name, task)
            return None
        at = max(os.path.getmtime(f) for f in files)
        if not spec.get("predates") and at + SLACK < self.started:
            self.lack(step, "%s was not made in this run; it is from an earlier one" % name, task)
            return None
        if "key" in spec and not self.holds(spec, task):
            there, value = at_key(read_json(files[0]), spec["key"])
            self.lack(step, "%s does not say %s%s (it says %s)" % (
                name, spec["key"], " = %s" % plain_value(spec["is"]) if "is" in spec else "",
                plain_value(value) if there else "nothing"), task)
            return None
        if spec.get("typed") and self.session.found:
            wanted = words_of(at_key(read_json(files[0]), spec["key"])[1])
            if not wanted or not any(" %s " % wanted in " %s " % words_of(t) for t in self.session.typed(before_too=True)):
                self.lack(step, "the person typed no such words as the %s of %s; record them exactly as typed"
                          % (spec["key"], name), task)
                return None
        return None if spec.get("predates") else at

    # the agents

    def read_briefs(self):
        out = []
        for path in sorted(glob.glob(os.path.join(self.run.root, agent_brief.folder_of(self.run.work), "*.md"))):
            at = os.path.getmtime(path)
            if at + SLACK < self.started:
                continue
            brief = agent_brief.read_brief(path, self.limits, self.run.root)
            brief["at"], brief["name"] = at, os.path.relpath(path, self.run.root)
            out.append(brief)
        return sorted(out, key=lambda b: b["at"])

    def agent_times(self, step, task=None, before=0.0):
        """(first, last) time of the step's briefs. A step done again after an earlier one was redone
        counts from its first brief after that."""
        times = []
        for name in as_list(step["agent"]):
            mine = [b for b in self.briefs
                    if (b["agent"], b["job"]) == (name, step["job"]) and (task is None or b["task"] == task)]
            if step.get("text"):
                with open(os.path.join(os.path.dirname(self.run.manifest_file), "..", step["text"]), encoding="utf-8") as fh:
                    asked = agent_brief.text_hash(fh.read())
                held = [b for b in mine if asked in [t["hash"] for t in b["texts"]]]
                if mine and not held:
                    self.lack(step, "the brief of %s does not hold %s word for word" % (name, step["text"]), task)
                    continue
                mine = held
            if not mine:
                self.lack(step, "a brief for %s with the job %s, written by agent_brief.py" % (name, step["job"]), task)
                continue
            if len(mine) < int(step.get("briefs") or 1):
                self.lack(step, "%d briefs for %s, written by agent_brief.py (it has %d)" % (step["briefs"], name, len(mine)), task)
                continue
            at = [b["at"] for b in mine]
            times.append([t for t in at if t + SLACK >= before] or at)
        if not times:
            return None
        return min(t[0] for t in times), max(t[-1] if step.get("counts") == "last" else t[0] for t in times)

    def check_briefs(self):
        """Every brief of the run is whole, an agent was started from it, and it opened nothing else."""
        for b in self.briefs:
            for problem in b["problems"]:
                self.leaks.append({"agent": b["agent"], "brief": b["name"], "what": problem})
            if not self.session.found:
                continue
            tail = os.path.join(os.path.basename(self.run.dir), "briefs", self.run.command, os.path.basename(b["name"]))
            mine = [a for a in self.session.agents if a.told and tail in a.told[0]]
            if not mine:
                if any(tail in prompt for prompt in self.session.asked()):
                    self.unseen.append("the session record holds no file for the agent started from %s" % b["name"])
                else:
                    self.missing.append({"step": "agents", "says": "each brief starts an agent",
                                         "what": "no agent was started from %s" % b["name"]})
            for agent in mine:
                self.check_agent(agent, b)
        known = agent_brief.read_limits(self.limits)["agents"]
        for agent in self.session.agents:
            if agent.told and re.search(r"/briefs/[\w-]+/[\w-]+\.md\b", agent.told[0]):
                continue  # it started from a brief: of this run, checked above, or of another command
            if (agent.type or "").split(":")[-1] in known:
                self.leaks.append({"agent": agent.type, "brief": None,
                                   "what": "it was started without a brief of this run, so nothing shows what it was given"})

    def check_agent(self, agent, brief):
        def note(into, what, path=None):
            entry = {"agent": brief["agent"], "brief": brief["name"], "what": what}
            if path:
                entry["path"] = path
            if entry not in into:
                into.append(entry)

        def leak(what, path=None):
            note(self.leaks, what, path)
        if agent.type == "fork":
            leak("it was started as a fork, so it holds the whole conversation")
        only = re.compile(r"^\W*Read\s+\S*%s\W*\s+and do what it says\W*$" % re.escape(os.path.basename(brief["name"])))
        if not only.match(agent.told[0]):
            leak("it was given other words than \"Read <brief> and do what it says\": %s" % agent.told[0][:160])
        for extra in agent.told[1:]:
            leak("it was sent more words while it worked: %s" % extra[:160])
        limits = brief["limits"]
        if not limits:
            return
        own = {os.path.realpath(p) for p in (brief["path"], agent_brief.label_of(brief["path"]))}
        data = gather.read_list(self.run.work, self.run.root) or {"pages": []}
        shared = {os.path.realpath(os.path.join(self.run.root, gather.copy_of(self.run.work, p["page"]))) for p in data["pages"]}
        for path, cwd, tool, listed in agent.opened:
            full = os.path.realpath(os.path.join(cwd or self.run.root, os.path.expanduser(path)))
            reason = None if full in own else limits.why(path, cwd)
            if reason and listed:
                note(self.warnings, "it listed names, and read no text, in %s (%s)" % (reason, tool), limits.relative(path, cwd))
            elif reason and full in shared:  # general practice, the same for every project: it holds nothing of this work
                note(self.warnings, "it read a practice page gathered for another reader", limits.relative(path, cwd))
            elif reason:
                leak("it opened %s (%s)" % (reason, tool), limits.relative(path, cwd))
        for command in agent.commands:
            reason = limits.why_command(command)
            if reason:
                leak("it read %s" % reason, command[:160])

    # the stop

    def check_stop(self, step):
        name = step["stop"].replace("human.", "", 1)
        setting = self.run.setting(name, step.get("default", "on"))
        mine = [s for s in self.run.data.get("stops") or [] if s["stop"] == "human." + name]
        entry = {"stop": "human." + name, "setting": setting}
        self.stops.append(entry)
        if not mine:
            entry.update(ok=False, why="neither an answer nor a skip was recorded")
            return None
        last = mine[-1]
        if last.get("skipped"):
            entry.update(ok=setting == "off", skipped=True)
            if setting == "on":
                entry["why"] = "it was skipped, and its setting is on"
            return last["at"]
        entry.update(ok=True, answer=last.get("answer"))
        text = None
        if step.get("page"):
            problem, text = stop_page.standing(self.run.work)
            if problem or stop_page.digest(text) != last.get("page"):
                entry.update(ok=False, why=problem or "the page changed after the person answered; show it and ask again")
                return last["at"]
        if not self.session.found:
            entry["in_session"] = "not checked"
            return last["at"]
        if text and not self.session.showed(words_of(text), words_of):
            entry.update(ok=False, why="the person was not shown the page as it is; show %s word for word and ask again"
                         % self.run.fill(step["page"]))
            return last["at"]
        wanted = words_of(last.get("answer"))
        entry["in_session"] = any(" %s " % wanted in " %s " % words_of(t) for t in self.session.typed())
        if not entry["in_session"]:
            entry.update(ok=False, why="the person typed no such words in this run; record the reply exactly as they typed it")
        return last["at"]

    # the depth

    def check_depth(self):
        """depth.json, which the other scripts worked by, says what depth.py says now."""
        path = depths.file_of(self.run.dir, self.run.command)
        kept = read_json(os.path.join(self.run.root, path)) or {}
        step = {"id": "depth", "says": "the depth is decided by depth.py"}
        if any(kept.get(k) != self.depth[k] for k in ("depth", "parts")):
            self.lack(step, "%s does not say what depth.py says now; run depth.py again and do the steps it names" % path)
        typed = self.run.data.get("depth")
        if typed and self.session.found and not any(
                " %s " % typed in " %s " % words_of(t) for t in self.session.typed(before_too=True)):
            self.lack(step, "the run worked at the level %s, and the person typed no such level" % typed)

    # the practice pages

    def check_pages(self):
        """The pages the command must have are there; only the gatherer called the tool; who read what."""
        block = gather.block_of(self.run.manifest())
        for agent in self.session.main + self.session.agents:
            if agent in self.session.main:
                name = "the command itself"
            else:
                name = (agent.type or "an agent").split(":")[-1]
            if name == gather.GATHERER:
                continue
            for command in agent.commands:
                if gather.CALLS.search(command):
                    self.leaks.append({"agent": name, "brief": None, "path": command[:160],
                                       "what": "it looked in the context itself; only the context-gatherer may"})
                    break
        if not block["must"] and not block["may"]:
            return None
        for what in gather.standing(self.run, self.started - SLACK):
            self.lack({"id": "pages", "says": "the practice pages are gathered"}, what)
        readers = [("the command itself", a.opened, a.shown) for a in self.session.main]
        readers += [((a.type or "an agent").split(":")[-1], a.opened, a.shown) for a in self.session.agents
                    if not (a.type or "").endswith(gather.GATHERER)]
        by = gather.opened_by(self.run, readers)
        cited, problems = gather.record_rests(self.run)
        out = {"gathered": len(by), "opened": sum(bool(v) for v in by.values()) if self.session.found else "not checked",
               "by": {p: who for p, who in by.items() if who}, "not_opened": [p for p, who in by.items() if not who],
               "cited": cited, "not_cited": problems}
        out["plain"] = pages_in_words(out)
        return out

    # the whole

    def step(self, step, task=None):
        if not self.applies(step, task):
            return
        if any(s["step"] == step["id"] for s in self.run.data.get("skips") or []) and step.get("optional"):
            self.skipped.append(next(s for s in self.run.data["skips"] if s["step"] == step["id"]))
            return
        firsts, lasts = [], []
        before = self.previous
        if step.get("after"):
            before = next((t for t in (self.times.get((i, w)) for i in as_list(step["after"]) for w in (task, None)) if t),
                          None)
        if step.get("agent"):
            times = self.agent_times(step, task, before["at"] if before else 0.0)
            if times:
                firsts.append(times[0])
                lasts.append(times[1])
        outputs = [self.output(step, spec, task) for spec in step.get("outputs") or []]
        outputs = [t for t in outputs if t is not None]
        if lasts and outputs and min(outputs) + SLACK < lasts[0]:
            self.out_of_order.append({"step": step["id"], "says": step["says"],
                                      "what": "its output is older than the brief it answers"})
        firsts, lasts = firsts or ([min(outputs)] if outputs else []), lasts + outputs
        if step.get("stop"):
            at = self.check_stop(step)
            if at:
                firsts, lasts = [at], [at]
        if not firsts or step.get("order") == "free":
            return
        if before and firsts[0] + SLACK < before["at"]:
            self.out_of_order.append({"step": step["id"], "says": step["says"] + (" (task %s)" % task if task else ""),
                                      "what": "it was done before: %s" % before["says"]})
        now = {"says": step["says"] + (" (task %s)" % task if task else ""), "at": max(lasts)}
        self.times[(step["id"], task)] = now
        if not step.get("after"):
            self.previous = now

    def result(self):
        for item in self.steps:
            if "for_each" in item:
                for task in self.tasks:
                    for step in item["steps"]:
                        self.step(step, task)
            else:
                self.step(item)
        self.check_briefs()
        self.check_depth()
        pages = self.check_pages()
        if not self.session.found:
            leaks = {"checked": "not checked", "why": "the Claude Code session record cannot be read", "found": self.leaks}
        elif self.unseen:
            leaks = {"checked": "not checked", "why": "; ".join(self.unseen), "found": self.leaks}
        else:
            leaks = {"checked": True, "found": self.leaks}
        ok = not (self.missing or self.out_of_order or self.leaks or any(not s["ok"] for s in self.stops))
        out = {"ok": ok, "missing": self.missing, "out_of_order": self.out_of_order, "leaks": leaks,
               "warnings": self.warnings, "stops": self.stops, "skipped": self.skipped, "depth": self.depth["plain"],
               "pages": pages}
        out["plain"] = in_words(out)
        return out


def pages_in_words(out):
    if not out["gathered"]:
        return "No practice page was needed at this depth."
    text = "%d practice pages were gathered" % out["gathered"]
    if out["opened"] == "not checked":
        text += "; who opened them was not checked."
    else:
        text += " and %d were opened." % out["opened"]
        readers = {}
        for page, who in out["by"].items():
            for name in who:
                readers.setdefault(name, []).append(page)
        text += "".join(" %s read %s." % (name[0].upper() + name[1:], ", ".join(pages)) for name, pages in readers.items())
        if out["not_opened"]:
            text += " Nobody opened %s." % ", ".join(out["not_opened"])
    if out["cited"]:
        text += " Decisions recorded with the lines they rest on: %d." % len(out["cited"])
    if out["not_cited"]:
        text += " Not recorded: %s." % "; ".join(out["not_cited"])
    return text


def in_words(out):
    if out["ok"]:
        text = "Every step of the run was done, in order."
    else:
        parts = ["%s: %s" % (m["says"], m["what"]) for m in out["missing"] + out["out_of_order"]]
        parts += ["%s: %s%s" % (f["agent"], f["what"], " - " + f["path"] if f.get("path") else "") for f in out["leaks"]["found"]]
        parts += ["%s: %s" % (s["stop"], s["why"]) for s in out["stops"] if not s["ok"]]
        text = "The run is incomplete. " + "; ".join(parts) + "."
    if out["warnings"]:
        text += " Warning: " + "; ".join("%s: %s - %s" % (w["agent"], w["what"], w["path"]) for w in out["warnings"]) + "."
    if out["leaks"]["checked"] is not True:
        text += " What the agents opened was not checked: %s." % out["leaks"]["why"]
    elif out["ok"]:
        text += " No agent read what it may not see."
    if out["skipped"]:
        text += " Left out: " + "; ".join("%s (%s)" % (s["step"], s["why"]) for s in out["skipped"]) + "."
    return text


def close(run, result, record=None):
    status = read_json(run.status_file) or {}
    status["step"] = "done" if result["ok"] else "incomplete"
    status["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    status["run_check"] = result["plain"]
    write_json(run.status_file, status)
    # A run with a step missing can still do it and be checked again. A leak cannot be undone, so
    # that run ends here and the next start begins another.
    if result["ok"] or result["leaks"]["found"]:
        run.data["closed"] = time.time()
    run.save()
    if record:
        with open(record, encoding="utf-8") as fh:
            text = re.sub(r"\n+## (?:Depth|Practice pages|Run check)\n.*?(?=\n## |\Z)", "", fh.read(), flags=re.S).rstrip()
        if result.get("depth"):
            text += "\n\n## Depth\n\n%s" % result["depth"]
        if result.get("pages"):
            text += "\n\n## Practice pages\n\n%s" % result["pages"]["plain"]
            text += "".join("\n%s- %s" % ("" if i else "\n", d) for i, d in enumerate(result["pages"]["cited"]))
        with open(record, "w", encoding="utf-8") as fh:
            fh.write("%s\n\n## Run check\n\n%s\n" % (text, result["plain"]))


def check(run, projects=None, record=None, limits=agent_brief.LIMITS):
    if not run.data.get("started"):
        plain = "The run is incomplete. It was never started with run_check.py start, so nothing shows what it did."
        result = {"ok": False, "missing": [{"step": "start", "says": "the run is started", "what": run.file}], "out_of_order": [],
                  "leaks": {"checked": "not checked", "why": "the run was never started", "found": []}, "warnings": [],
                  "stops": [], "skipped": [], "plain": plain}
    else:
        session = session_reads.current_session(projects, run.root)
        if session and session not in run.data["sessions"]:
            run.data["sessions"].append(session)
        result = Check(run, projects, limits).result()
    close(run, result, record)
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description="Prove that a command's run did every step.")
    p.add_argument("do", choices=("start", "stop", "skip", "check"))
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--new", action="store_true")
    p.add_argument("--depth")
    p.add_argument("--answer")
    p.add_argument("--skipped", action="store_true")
    p.add_argument("--step")
    p.add_argument("--why")
    p.add_argument("--record")
    p.add_argument("--manifest")
    p.add_argument("--projects-dir")
    a = p.parse_args(argv)
    run = Run(a.command, a.issue_dir, manifest=a.manifest)
    try:
        if a.do == "start":
            run.manifest()
            return emit(start(run, a.projects_dir, a.new, a.depth))
        if a.do == "stop":
            return emit(record_stop(run, a.answer, a.skipped))
        if a.do == "skip":
            return emit(record_skip(run, a.step, a.why))
        return emit(check(run, a.projects_dir, a.record))
    except (BadManifest, agent_brief.BadLimits, gather.BadGather, depths.BadDepth, OSError) as exc:
        return emit({"ok": False, "cannot_run": str(exc)}, 2)


if __name__ == "__main__":
    sys.exit(main())
