#!/usr/bin/env python3
"""Start a run of a command, record the person's answer at its stop, and prove at the end that the run
did every step and that each sub-agent got only what it may see. How much of this a run does is the
setting `evidence` (depth.py): off, summary or full.

Usage (from the project's root; <I> is the issue's folder, and <product>, <arch>, <specs>, <evidence>,
<checkpoint> and the other words of places.py are the places of Garura's work):
    python3 run_check.py start --command <name> [--issue <n> | --issue-dir <I>] [--new]
                               [--depth light|standard|deep] [--rc] [--mode <word>]
                               [--product <name>] [--first-word <the first word of the arguments>]
    python3 run_check.py stop  --command <name> --issue-dir <I> (--answer "<their words>" [--declined] | --skipped)
                               [--doubt [--task <id>] | --files]
    python3 run_check.py skip  --command <name> --issue-dir <I> --step <id> --why "<reason>"
    python3 run_check.py check --command <name> --issue-dir <I> [--record <run record> | --summary "<words>"]

start   the one call a run begins with, at every value of `evidence`. Without --issue-dir it finds the
        issue: the number given, else the one in the branch's name, else _unfiled. It notes when the run
        began, its session and the tasks already ticked in <I>/context/<command>/run.json, has depth.py
        decide the settings, copies every practice page the command must have into
        <I>/context/<command>/pages/ (gather.py) and writes the gatherer's brief. It prints the issue's
        folder, how a commit may name the issue (`named`, empty when it may not: issue_name.py), its places (`places`: each word of places.py and its path), the settings and what they come to in plain words, the stop, the models, the sentence to
        start the gatherer with (`gather`), and what the run begins with (`first`, build-work's next task). A
        run that never closed goes on from where it was; --new begins another one. --depth is the depth
        the person typed, --rc that they typed it (a release candidate: the whole test suite runs, depth.py),
        --mode a word the manifest asks for. When no tier of the context holds a page,
        start is not ok and "plain" names the page: the command stops there.
        The product (#1137): start first decides which product the run is on (places.product_of): --product, else
        --first-word when it names a product folder (`first_word` says "product" or "text", so the command knows
        whether the word is part of what the person gave), else the issue's remembered product, else the only one.
        It keeps the product for the issue and prints it as `product`, and `places` are that product's. With several
        products and none named, it refuses and names them. /specify-product makes the product it is told of; with
        no product yet and none named it is not ok, says `needs: product`, and `show` asks the person for a name,
        with the repository's folder name as `default`. Any other command told of a product that is not there is refused.
stop    records the person's answer at the command's stop, in their own words as typed, or that the
        stop was skipped because its setting (human.<command>) is off. It refuses a skip while the
        setting is on, an answer that decides nothing ("sounds good", "whatever you think"), and an
        answer with no page that passes stop_page.py. At `full` the page was kept by stop_page.py before
        it was shown; at `off` and `summary` this call checks <W>/stop-draft.md, the page that was shown.
        --declined says that the answer is a no to all of the page: it is kept with the run, and it approves nothing and settles
        no question. Every other answer also goes into <evidence>/approvals.md (approvals.py); the yes to a merge is written
        there by merge_run.py. At `off` and `summary` a stop whose setting is off needs no call. With --doubt it is
        the yes to the approach of risky work (doubt-check.md), which no setting skips: it is also kept in
        answer.json, in <W> or, with --task, in <W>/task-<id>, with what it was given to (doubt.py), the page and the sessions of
        the run. It is refused when what the page is about changed after the page was made. A new run keeps that yes only when the
        session records show that the person typed it after that page (else it is marked `unproven`), and the start of a fix says `approved` while it still counts.
        With --files it is the
        answer about uncommitted files nobody can place, which merge-work asks for before its review (<W>/files).
        With --choices it is the answer to the page on which a person settles what the work rests on, before the work:
        --change Q2="<what they want instead>" for each one they change, --refuse Q4 for an answer from outside they
        refuse, --remark "<their words>" for what they say about the questions themselves. It prints what comes next (handoff.py).
skip    records why a step the manifest calls optional was not done. Any other step is refused. Only
        `full` asks for it.
check   reads the command's manifest, reference/run.yaml, and closes the run: it writes the step
        "done" or "incomplete" to <checkpoint>/<command>.json, with what is missing. At `full` it adds a
        "## Run check" part to the run record --record names, and a "## Depth" part that names the
        settings used and everything that was raised. At `summary` it writes the run record itself, from
        the words of --summary and its own lines. At `off` it does nothing and
        says so.

A step that a setting turned off is never asked for, and "turned_off" and "plain" name each check a
person turned off.

What check proves, for each step of the manifest that applies to this run:
  - each output is there, was made in this run, and is not older than the step before it;
  - each agent of the step has a brief of this run that agent_brief.py wrote (its hash and its
    inputs are checked again), and an agent was started from it with no other words. A brief is matched
    to its step by its label (<brief>.json: agent, job, task), never by its words;
  - no such agent read what its limits forbid (agent_limits.yaml), as the Claude Code session record
    shows it. One that only listed the names there (ls, find, wc) is named as a warning. A file it made
    itself in this run is its own to read, and what that file shows is held to its limits;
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
        outputs: ["<ux>/screens/*.md"]
`context` holds the practice pages of the command (its keys are explained in gather.py). A command with no `context` works
the newer way: its roles collect their own context, and `lead` names the role that does the work (handoff.py).
`jobs` is the fixed list of what a brief of this command may be for: a name, and the agent (or a list)
that does it, or {agent, task: true (it is for one task), when: {setting, is} (only then is it for an
agent), mid: true (one step of the role's longer job: the agent hands in mid-job and may be woken, handoff.py)}. `before` lists the files the command makes just before it starts: they count for this run when
they are newer than the end of the run before. `first` names a script of the command, with its verb, that
start runs last: its answer is printed as `first`, the thing the run begins with.

A step holds one or more of:
  outputs   what it must leave. A path (a glob; <I>, <W>, <issue>, <task> and the words of places.py are filled in), or
            {path, key, is}: that JSON file holds that value at key (a.b, or lenses[lens=security].run);
            without "is", any value; with typed: true, words the person typed in the session;
            {status, is}: the same for the command's status file; {commit: <pattern>}: a commit made
            in this run has a message that matches; {commit: own}, inside for_each: one commit of
            this run ticks the task in <specs>/todo.md, and no other task; {ticked: true}: this run
            ticked something there. "page" beside a path: the folder of the page the person answered,
            unchanged since and shown to them. "predates: true" beside a path: it may be older
            than the run
  agent     the agent (or a list) the step starts, and "job", the job its brief was written for; "text"
            names a file beside the manifest that its brief must hold word for word; "briefs": N asks for
            at least N briefs of it in the run
  stop      the setting of the person's stop, human.<command>; "default" is its value when the
            config holds none; "page" is the page the person approves, <W>/stop.md
  when,     conditions, all of which must hold (when) or none (unless): {file: <glob>},
  unless    {path, key, is}, {status, is}, {setting, is}, {ticked: true} (a task was finished in this
            run), {task: setup} and {task: risky} (inside for_each; risky: its words name something build-work asks
            about first, or its approach was written). {setting, is} takes a stop (human.<command>) or a
            setting of depth.py (checks.test-writer, evidence): the task's own value inside for_each,
            else the most any part of the run needs. `is` can be a list
  optional  why the step may be left out; leaving it out must be recorded with skip
  after     the id of the one step it must follow (of a list, the one this run did); without it,
            the step before it in the list
  order     "free": later steps may change its outputs, so they are only checked to be of this run
  approved  true: a yes to the approach of risky work, given in an earlier run, meets the step while it still counts (doubt.py). Its
            words and its page are then looked for in the sessions of the run it was given in
  counts    "last": the next step must follow this step's last brief, not its first; "first": the step's time is its
            earliest output of this run, so a file added to its outputs later (a correction) moves nothing out of order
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
import approvals  # noqa: E402
import depth as depths  # noqa: E402
import gather  # noqa: E402
import handoff  # noqa: E402
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import session_reads  # noqa: E402
import stop_page  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import usage  # noqa: E402
import where  # noqa: E402

SLACK = 1.0  # seconds: two files this close together have no order
# what Garura's scripts keep among a run's files: never an agent's own, whoever wrote it
KEPT_BY_SCRIPTS = re.compile(r"(?:approvals\.md|run\.json|depth\.json|gather\.json|handoffs\.json|to-.*\.json|handoff\.md)$")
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


def ticked(root=".", issue_dir=None, repository=None):
    """The items that are done; with `repository`, those of its own work: a session answers for no other's."""
    try:
        todo = tasklist.parse_todo(tasklist.read(os.path.join(root, tasklist.todo_of(root, issue_dir=issue_dir))))
        plan = tasklist.parse_plan(tasklist.read(os.path.join(root, tasklist.plan_of(root, issue_dir=issue_dir)))) if repository else {"blocks": []}
    except OSError:
        return []
    others = {b["id"] for b in plan["blocks"] if not tasklist.is_of(b, repository)}
    return [i["id"] for i in todo["items"] if i["done"] and i["id"] not in others]


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else ""


class Run:
    """One run of a command: its folders, its run.json and its manifest."""

    def __init__(self, command, issue_dir, root=".", manifest=None, code=None):
        self.command, self.dir, self.root = command, issue_dir.rstrip("/"), root
        self.typed_code, self._place = code, None
        self.work = where.mine(os.path.join(places.path("context", root, issue_dir=self.dir), command), root, code)
        self.file = os.path.join(self.work, "run.json")
        self.status_file = where.mine(os.path.join(places.path("checkpoint", root, issue_dir=self.dir), command + ".json"), root, code)
        self.manifest_file = manifest or os.path.join(HERE, "..", command, "reference", "run.yaml")
        self.data = read_json(self.file) or {}

    @property
    def place(self):
        """The home and the code of this run (where.py): one folder, unless the home's config names the code's repositories."""
        if self._place is None:
            self._place = where.of_run(self.root, self.dir, self.typed_code, command=self.command)
        return self._place

    @property
    def code(self):
        """The folder git is asked about: the copy, or the home while there is none and the run made no commit yet."""
        return self.place.code or self.root

    def since(self):
        """The commit this run's own commits come after."""
        head = self.data.get("head")
        return head or (where.record(self.place)["start"] if self.place.apart and self.place.code else None)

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
        return places.fill_all(data, self.root, self.dir)

    def fill(self, text, task=None):
        issue = os.path.basename(self.dir)
        out = text.replace("<I>", self.dir).replace("<W>", self.work).replace("#<issue>", issue_id.shown(issue)).replace("<issue>", issue)
        out = where.mine(places.fill(out, self.root, self.dir), self.root, self.typed_code)
        return out.replace("<task>", str(task)) if task is not None else out

    def evidence(self):
        """What this run writes down about itself: off, summary or full, by the config and the depth."""
        return depths.now(depths.decide(self.command, self.dir, self.data.get("depth"), self.root), "evidence")

    def setting(self, name, default="on"):
        config = tracker.read_config(os.path.join(self.root, ".garura", "core", "config.yaml"))
        if isinstance(default, bool):
            default = "on" if default else "off"
        return tracker.human_stop(config, name, default or "on")


COUNTS = ("first", "last")
STEP_KEYS = {"id", "says", "outputs", "agent", "text", "stop", "default", "when", "unless", "optional", "order", "counts", "after",
             "page", "briefs", "job", "approved"}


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
    out += gather.block_problems(data) + handoff.lead_problems(data)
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
        for cond in as_list(step.get("when")) + as_list(step.get("unless")):
            name = cond.get("setting", "human.") if isinstance(cond, dict) else ""
            if not name.startswith("human.") and name not in depths.settings.AUTO:
                out.append("the step %s waits for a setting that does not exist" % step["id"])
        if "counts" in step and step["counts"] not in COUNTS:
            out.append('the step %s counts "%s"; counts is first or last' % (step["id"], step["counts"]))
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


def issue_dir(issue=None, root="."):
    """The issue's folder: the number given, else the one in the branch's name, else _unfiled (places.py)."""
    return places.issue_dir(issue, root)


def other_issue(command, issue, root="."):
    """None, or the refusal of a /build-work run whose typed #n is not the issue in the branch's name. On the default branch, or a
    branch whose name holds no number, the typed issue is used (S19 of build-work)."""
    ids = issue_id.of(root)
    typed = ids.value(issue)
    if command != "build-work" or typed is None or where.setting(root):  # with the code elsewhere no branch of the home holds an issue
        return None
    branch = places._git_branch(root)
    held = ids.in_branch(branch)
    if held in (None, typed):
        return None
    return {"ok": False, "next": "stop", "typed": typed, "branch_issue": held, "plain": (
        "You typed %s, but this branch, %s, holds the work of %s. Switch to %s's branch, or type /build-work without a number "
        "to build %s." % tuple(x if x == branch else issue_id.shown(x) for x in (typed, branch, held, typed, held)))}


CREATES_PRODUCT = "specify-product"


def choose_product(run, named=None, first_word=None):
    """Which product the run is on, kept for the issue (places.remember); not ok with the plain words when it cannot
    be decided. See `start` above."""
    root, out = run.root, {"ok": True}
    have = places.products(root)
    if first_word:
        out["first_word"] = "product" if first_word in have else "text"
        named = named or (first_word if first_word in have else None)
    if named and named not in have:
        if not places.is_name(named):
            return {"ok": False, "next": "stop", "plain": "%s is not a product name: use lower-case letters, digits and "
                    "hyphens, such as %s." % (named, places.name_of(named) or "shop")}
        if places.single(root):
            return {"ok": False, "next": "stop", "plain": "This repository's product model sits directly in %s, not in a "
                    "folder of its own: run the Garura install, which moves it into one." % settings_place(root)}
        if run.command != CREATES_PRODUCT:
            return {"ok": False, "next": "stop", "plain": "This repository holds no product %s; %s" % (
                named, "its products are %s." % ", ".join(have) if have else "/specify-product %s makes it." % named)}
        os.makedirs(os.path.join(root, settings_place(root), named), exist_ok=True)
    try:
        product = places.product_of(root, run.dir, name=named, strict=True)
    except places.NoProduct as exc:
        return {"ok": False, "next": "stop", "products": exc.names, "plain": str(exc)}
    if product is None and run.command == CREATES_PRODUCT and not places.single(root):
        default = places.name_of(os.path.basename(os.path.realpath(root))) or "product"
        show = ("This repository holds no product yet. What is the product called? Its name becomes the folder of its "
                "model; say yes to call it %s." % default)
        return {"ok": False, "next": "ask", "needs": "product", "default": default, "show": show, "plain": show}
    if product:
        places.remember(product, root, run.dir)
    out["product"] = product
    return out


def settings_place(root):
    return places.settings.places_of(root)["product"]


def draft_of(run):
    """The page the command wrote in this run and showed, or None."""
    path = os.path.join(run.root, run.work, "stop-draft.md")
    began = run.data.get("started") or 0
    return path if os.path.exists(path) and os.path.getmtime(path) + SLACK >= began else None


def asked_about(run):
    """What the person typed that a /learn-work run is about, or None: another range of commits is other work."""
    scope = read_json(os.path.join(run.root, run.work, "scope.json"))
    return {k: scope.get(k) for k in ("issue", "pr", "prs", "commits", "unfiled")} if scope else None


def made_in_run(run, name):
    """Is the file there in the run's working folder, and was it made since the run started?"""
    path = os.path.join(run.root, run.work, name)
    return os.path.exists(path) and os.path.getmtime(path) + SLACK >= (run.data.get("started") or 0)


def judged(run):
    """Are the lessons of this /learn-work run drafted and judged, about the work it was started for, do they still pass their check, and is
    nothing of them written, answered or turned down yet? Then its next step is their page, and no agent makes them again."""
    if run.command != "learn-work" or run.data.get("stops") or run.data.get("about") not in (None, asked_about(run)):
        return False
    if not (made_in_run(run, "lessons.json") and made_in_run(run, "judged.json")) or any(made_in_run(run, n) for n in ("proposed.json", "adrs.json")):
        return False
    outcome = (read_json(os.path.join(run.root, run.work, "outcome.json")) if made_in_run(run, "outcome.json") else None) or {}
    return not outcome.get("nothing") and not outcome.get("turned_down") and handoff.script_of(run, "check").returncode == 0


def start(run, projects=None, new=False, level=None, mode=None, rc=False, setup_yes=""):
    session = session_reads.current_session(projects, run.root)
    if run.place.whole:
        where.clones(run.root)  # a clone that is missing, or another repository, stops here and not in an agent's reading
        if run.place.issue != "_unfiled":
            where.chosen(run.place)
    if run.place.apart:
        where.chosen(run.place)
        where.settle(run.place, run.command)
        run = Run(run.command, run.dir, run.root, run.manifest_file, run.typed_code)
        if run.place.code:
            begun = read_json(where.mine(os.path.join(run.root, places.path("checkpoint", run.root, issue_dir=run.dir), "build-work-task.json"), run.root, run.place.repository)) or {}
            where.begin(run.place, going=run.command == "build-work" and bool(begun.get("head")) and not begun.get("ended"))
    going = bool(run.data.get("started")) and not run.data.get("closed") and not new
    asks = handoff.asks(run.manifest())
    waiting = going and not run.data.get("stops") and (draft_of(run) is not None or asks and handoff.open_page(run) is not None)
    # at `off` nothing closes a run, so only one that waits for the person, or whose lessons wait for their page, is gone on with
    resumed = going and (run.data.get("evidence") != "off" or waiting or judged(run))
    if not resumed:
        since = run.data.get("closed") or run.data.get("started") or 0
        run.data = {"command": run.command, "started": time.time(), "since": since, "sessions": [], "stops": [], "skips": [],
                    "head": git(run.place.code, "rev-parse", "HEAD").strip() or None if run.place.code else None, "ticked": ticked(run.root, run.dir, run.place.repository)}
        if run.command == "learn-work":
            run.data["about"] = asked_about(run)
        if run.place.apart:
            run.data["home_head"] = git(run.root, "rev-parse", "HEAD").strip() or None
        old_page = os.path.join(run.root, run.work, "stop.json")
        if os.path.exists(old_page):
            os.remove(old_page)  # a page of an earlier run was approved then, never now
        for place in ("", "task-*", "files"):
            for old in glob.glob(os.path.join(run.root, run.work, place, "answer.json")):
                kept = read_json(old) or {}
                if "covers" not in kept:
                    os.remove(old)
                    continue
                at, problem = os.path.getmtime(old), yes_problem(kept, run.root, projects)  # a yes to a risky approach may still count (doubt.py)
                if problem != kept.pop("unproven", None):
                    write_json(old, dict(kept, unproven=problem) if problem else kept)
                    os.utime(old, (at, at))  # it is still of the run it was given in
    if run.place.apart and run.command == "fix-work" and "home_pages" not in run.data:
        run.data["home_pages"] = handoff.home_pages(run.root)  # a fix changes none of them, and git in the code cannot say so
    if not run.data.get("approver"):  # who approves in this run, kept once (approvals.who)
        run.data["approver"] = approvals.who(run.root)
    if level:
        run.data["depth"] = depths.settings.level(level, "The command")
    if rc:
        run.data["rc"] = True
    if session and session not in run.data["sessions"]:
        run.data["sessions"].append(session)
    run.save()
    decided = depths.write(run.command, run.dir, root=run.root)
    evidence = run.data["evidence"] = depths.now(decided, "evidence")
    run.save()
    if run.command == "shape-work":
        approvals.carry(os.path.join(run.root, run.dir))
    status = read_json(os.path.join(run.root, run.status_file)) or {}
    if mode or evidence != "full" or not resumed and "mode" in status:
        if not resumed:
            status.pop("mode", None)  # an earlier run's way of working is not this one's
        status.update({"mode": mode} if mode else {})
        if evidence != "full" and not resumed:
            status.update(step="started", evidence=evidence, updated=datetime.datetime.now().isoformat(timespec="seconds"))
        write_json(os.path.join(run.root, run.status_file), status)
    out = {"ok": True, "resumed": resumed, "started": stamp(run.data["started"]), "run": run.file, "issue_dir": run.dir,
           "session": session, "stops": run.data["stops"], "depth": decided["plain"], "evidence": evidence,
           "settings": settings_line(decided)}
    if run.place.apart:
        out.update(where=run.place.says(), code=where.seen(run.place), repository=run.place.repository, work=run.work, status=run.status_file,
                   named_in_code=issue_name.said(run.place.issue, run.root, run.place))
    elif run.place.whole:
        out.update(repositories=sorted(where.setting(run.root)), where="Home: here. The code is in %s." % " and ".join(sorted(where.setting(run.root))))
    out.update(said_by_config(run, projects, session))
    import doubt
    approved = doubt.approved(os.path.join(run.root, run.work), root=run.root) if run.command == "fix-work" else None
    if approved:  # /build-work says it with each task (task_step.py)
        out["approved"] = approved
    if waiting and draft_of(run):
        out["waiting"] = "The last run stopped at the person's page, %s, and has no answer yet." % os.path.relpath(draft_of(run), run.root)
    pages = gather.gather_must(run, fresh=not resumed)
    out["pages"] = pages["pages"]
    if not pages["ok"]:
        out.update(ok=False, missing_pages=pages["missing"], plain=pages["plain"])
        return out
    first = run.manifest().get("first")
    if first:
        out["first"] = run_first(run, first, mode, setup_yes)
    if asks:
        if not out.get("first", {}).get("ok", True):
            out.update(ok=False, next="stop", plain=out["first"].get("plain") or "%s could not start." % run.command, **{
                k: out["first"][k] for k in ("needs", "show") if k in out["first"]})
            return out
        out.update({k: v for k, v in handoff.begin(run, resumed).items()})
        out["named"], out["places"] = named(run), places.words(run.root, run.dir)
        return {k: v for k, v in out.items() if k != "pages"}
    out["named"], out["places"] = named(run), places.words(run.root, run.dir)
    asked = gatherer(run)
    out["gather"] = asked["prompt"]
    if asked.get("effort"):
        out["gather_effort"] = asked["effort"]
    if asked.get("plain"):
        out["gather_note"] = asked["plain"]
    return out


def run_first(run, first, mode, setup_yes=""):
    """The answer of the command's own script that says what the run begins with, so it needs no call."""
    script, _, do = first.partition(" ")
    path = os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", script)
    p = subprocess.run([sys.executable, path] + do.split() + ["--issue-dir", run.dir] + (["--auto"] if mode == "auto" else []) +
                       (["--setup-yes", setup_yes] if setup_yes else []),
                       capture_output=True, text=True, cwd=run.root)
    try:
        return json.loads(p.stdout.splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "cannot_run": p.stderr.strip()[-300:] or "it gave no answer"}


def settings_line(decided):
    """{setting: its value, and the parts that differ} for the settings this command uses."""
    out = {}
    for name in depths.USES.get(decided["command"], ()):
        s = decided["settings"][name]
        differ = {p: v for p, v in s["parts"].items() if v != s["value"]}
        out[name] = dict({"now": s["now"], "ordinary": s["value"]}, **differ) if differ else s["now"]
    return out


def said_by_config(run, projects, session):
    """The stop, the models and the tries of this command. No command works in the session on a model of its own: each holds
    the workflow, and its roles run on theirs (ADR 079)."""
    data = depths.settings.config_of(run.root)
    block = lambda name: data.get(name) if isinstance(data.get(name), dict) else {}  # noqa: E731
    steps = stop_steps(run)
    out = {"stop": run.setting(steps[0]["stop"].replace("human.", "", 1), steps[0].get("default", "on")) if steps else None,
           "models": block("models")}
    if run.command in ("build-work", "fix-work"):
        tries = str(block(run.command).get("tries", ""))
        out["tries"] = int(tries) if tries.isdigit() and int(tries) else 3
    return out


def gatherer(run):
    """{"prompt": the sentence to start the context-gatherer with, or None, "plain": why there is none}."""
    step = next((s for s in all_steps(run.manifest()) if s.get("agent") == gather.GATHERER), None)
    if step is None or not Check(run, look=False).applies(step):
        return {"prompt": None, "plain": None}
    kept = gather.read_list(run.work, run.root)
    if kept and (kept.get("nothing_more") or any(not p.get("must") for p in kept["pages"])):
        return {"prompt": None, "plain": "The gatherer already chose the pages of this run."}
    try:
        out = gather.brief(run)
    except gather.NoWorkYet:
        return {"prompt": None, "plain": "What the work is is not written yet; the script that writes it prints this sentence."}
    if not out["ok"]:
        raise gather.BadGather(out["plain"])
    return {"prompt": out["prompt"], "plain": None, **({"effort": out["effort"]} if out.get("effort") else {})}


def stop_steps(run):
    return [s for s in all_steps(run.manifest()) if s.get("stop")]


def record_stop(run, answer=None, skipped=False, questions=None, projects=None, declined=False):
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
    about = None
    if not skipped and steps[0].get("page"):
        if run.evidence() != "full" and stop_page.standing(run.work)[0]:  # shown from its draft, unchecked: checked now
            draft = draft_of(run)
            if draft is None:
                return {"ok": False, "plain": "No answer was recorded: this run wrote no page at %s/stop-draft.md. Write the page, "
                        "show it and ask again." % run.work}
            page = stop_page.keep(run.command, run.dir, os.path.relpath(draft, run.root), questions, run.root)
            if not page["ok"]:
                return {"ok": False, "errors": page["errors"], "plain": "No answer was recorded, because the page that was shown is "
                        "not right: %s. Correct it, show it and ask again." % "; ".join(page["errors"])}
        problem, text = stop_page.standing(run.work)
        if problem:
            return {"ok": False, "plain": "No answer was recorded: %s. Write the page, show it and ask again." % problem}
        entry["page"] = stop_page.digest(text)
        about = (read_json(os.path.join(run.root, run.work, "stop.json")) or {}).get("covers")
        if about:  # the page of a fix shows its analysis, and the yes is given to that, word for word (doubt.py)
            import doubt
            if doubt.of_a_risky_fix(os.path.join(run.root, run.work), agent_brief.decision_of(os.path.join(run.root, run.work)), run.root):
                return {"ok": False, "plain": "No answer was recorded: this fix is risky, so the yes is given to an approach that was doubted. Do what the doubt "
                        "check says, show the page with what it found, and record the answer with --doubt."}
            if doubt.difference(about, doubt.covers(os.path.join(run.root, run.work), root=run.root)):
                return {"ok": False, "plain": "No answer was recorded: the analysis changed after the page was made. Make the page again, show it and ask again."}
        kept = (read_json(os.path.join(run.root, run.work, "stop.json")) or {}).get("analysis")
        if kept:
            import analysis
            try:
                same_words = analysis.digest(analysis.read(os.path.join(run.root, run.work, analysis.FILE))) == kept
            except analysis.Bad:
                same_words = False
            if not same_words:
                return {"ok": False, "plain": "No answer was recorded: the analysis changed after the page was made. Make the page again, show it and ask again."}
            if not declined:  # what this yes is given to, whatever page is made after it
                entry["analysis"] = kept
                analysis.keep_shown(run, analysis.read(os.path.join(run.root, run.work, analysis.FILE)), analysis.APPROVED)
        finding = (read_json(os.path.join(run.root, run.work, "finding.json")) or {}).get("id") if run.command == "fix-work" else None
        entry.update({"finding": finding} if finding else {})  # a yes to one finding is none to the next
    entry.update({"skipped": True} if skipped else {"answer": answer})
    if not skipped:
        entry.update(by=approvals.who(run.root, run.dir, run.command), on=stamp(entry["at"])[:19] + "Z", **({"declined": True} if declined else {}))
        parts = (read_json(os.path.join(run.root, run.work, "last-named.json")) or {}).get("confirm")
        entry.update({"parts": parts} if parts and not declined else {})
        if run.command != "merge-work" and not declined:  # the yes to a merge goes to the branch it lands on (merge_run.py)
            approvals.add(os.path.join(run.root, run.dir), approval_of(run.command, entry))
        if about and not declined:
            keep_yes(run, entry, text, projects)
        elif declined and run.command == "fix-work" and os.path.exists(os.path.join(run.root, run.work, "answer.json")):
            os.remove(os.path.join(run.root, run.work, "answer.json"))  # a no ends the yes that was there, also for the next run
    run.data["stops"].append(entry)
    run.save()
    usage.keep(run, projects)
    if not skipped and not declined and handoff.lead_of(run.manifest()):
        try:
            return {"ok": True, "stop": entry, **handoff.on_yes(run, entry["by"])}
        except handoff.Wrong as exc:
            return {"ok": False, "stop": entry, "plain": "The yes was recorded. %s" % exc}
    return {"ok": True, "stop": entry}


def given_to(run, text, projects=None, task=None):
    """What a yes is given to, beside the words of it: a later run takes it again only while all of that is the same (doubt.py)."""
    import doubt
    work = os.path.join(run.root, run.work)
    sessions = [*run.data["sessions"], session_reads.current_session(projects, run.root)]
    return {"risk": doubt.risk(work, task), "covers": doubt.covers(work, task, run.root), "computer": doubt.computer(), "shown": text,
            "started": run.data["started"], "sessions": [s for s in dict.fromkeys(sessions) if s]}


def keep_yes(run, entry, text, projects=None):
    """The yes to the analysis of a fix, beside its page, the way the yes to a risky approach is kept."""
    write_json(os.path.join(run.root, run.work, "answer.json"), {"words": entry["answer"], "at": entry["at"], "on": entry["on"], "by": entry["by"], "task": None,
                                                                 "page": entry["page"], **given_to(run, text, projects)})


def yes_problem(yes, root, projects=None):
    """What is missing of a yes that an earlier run was given, or None: the records of its sessions must hold the page as it was shown, and
    those words as the whole of the person's first reply to it. Where no record is found nobody can tell, and the person is asked."""
    try:
        session = session_reads.Session([s for s in yes["sessions"] if re.fullmatch(r"[\w-]+", s)], root, projects, stamp(yes["started"]))
        words, page = words_of(yes["words"]), words_of(yes["shown"])
        until = stamp(yes["at"] + SLACK)
        whole = bool(words and page) and stop_page.digest(yes["shown"]) == yes["page"]
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError):
        return "the earlier yes does not say where it was given; ask them again"
    if not session.found or not whole:
        return "no record shows that the person gave the earlier yes; ask them again"
    if not session.showed(page, words_of):
        return "the person was not shown the page of the earlier yes as it was; ask them again"
    return None if session.answered(page, words, words_of, until) else "the person typed no such words as the earlier yes in reply to its page; ask them again"


def record_beside(run, answer, task=None, files=False, projects=None):
    """An answer beside the command's own stop: the yes to the approach of risky work after the doubt check,
    which no setting skips, or what to do with uncommitted files nobody can place."""
    if not run.data.get("started"):
        return {"ok": False, "plain": "The run was never started; run `start` first."}
    if not words_of(answer) or words_of(answer) in DECIDES_NOTHING:
        return {"ok": False, "plain": "That reply decides nothing; ask again with what each choice changes."}
    place = stop_page.folder_of(run.command, run.dir, task, files)
    work = os.path.join(run.root, run.work)
    decided = agent_brief.decision_of(work)
    import doubt
    wanted = [] if files else [(n, "what the doubt check answered") for n in stop_page.answers_of(decided)]
    for name, what in wanted + [("stop.md", "the page the person approves")]:
        if not os.path.isfile(os.path.join(run.root, place, name)):
            return {"ok": False, "plain": "No answer was recorded: %s/%s, %s, is not there." % (place, name, what)}
        if name != "stop.md" and not doubt.is_found(work, name, task, run.root):
            return {"ok": False, "plain": "No answer was recorded: %s/%s is about the approach as it was at the last yes. Have the changed "
                    "approach doubted, show the new page and ask again." % (place, name)}
    problem, text = stop_page.standing(os.path.join(run.root, place))
    if problem:
        return {"ok": False, "plain": "No answer was recorded: %s. Write the page, show it and ask again." % problem}
    covers = None if files else doubt.covers(work, task, run.root)
    about = None if files else (read_json(os.path.join(run.root, place, "stop.json")) or {}).get("covers")
    if not files and (not about or doubt.difference(about, covers)):
        return {"ok": False, "plain": "No answer was recorded: what the page is about changed after the page was made. Make the page again, "
                "show it and ask again."}
    at = time.time()
    entry = {"words": answer, "at": at, "on": stamp(at)[:19] + "Z", "by": approvals.who(run.root, run.dir, run.command), "task": task,
             "page": stop_page.digest(text)}
    if not files:
        entry.update(given_to(run, text, projects, task))
    approvals.add(os.path.join(run.root, run.dir), {"at": entry["on"], "command": run.command, "words": answer,
                                                    "by": "%s, for %s" % (entry["by"], "task %s" % task if task else "files left uncommitted" if files else "a risky fix")})
    write_json(os.path.join(run.root, place, "answer.json"), entry)
    if not task and not files:  # fix-work shows one page for both, so this yes answers its own stop too
        run.data["stops"].append({"stop": "human." + run.command, "setting": run.setting(run.command, "off"), "at": at, "answer": answer,
                                  "by": entry["by"], "on": entry["on"], "page": entry["page"]})
        run.save()
    unread = not files and None in [*entry["covers"].values(), *entry["risk"].values()]
    return {"ok": True, "stop": entry, **({"plain": "The yes was recorded, and it counts for nothing: the approach, or what it is for, could not "
                                                    "be read. Put that right and ask again."} if unread else {})}


def record_choices(run, answer, changes=None, refused=(), remark=None):
    """The person settled what the work rests on (handoff.py). What was typed is kept, the tool is told, and the answer says what is next."""
    if not words_of(answer) or words_of(answer) in DECIDES_NOTHING:
        return {"ok": False, "plain": "That reply decides nothing; ask again with what each choice changes."}
    place = handoff.open_page(run)
    if place is None:
        return {"ok": False, "plain": "No page waits for an answer; run handoff.py next."}
    problem, text = stop_page.standing(os.path.join(run.root, place))
    if problem:
        return {"ok": False, "plain": "No answer was recorded: %s. Write the page, show it and ask again." % problem}
    who, at = approvals.who(run.root, run.dir, run.command), time.time()
    try:
        out = handoff.answer(run, answer, changes, refused, who, remark)
    except handoff.Wrong as exc:
        return {"ok": False, "plain": str(exc)}
    entry = {"words": answer, "at": at, "on": stamp(at)[:19] + "Z", "by": who, "page": stop_page.digest(text)}
    write_json(os.path.join(run.root, place, "answer.json"), entry)
    approvals.add(os.path.join(run.root, run.dir), {"at": entry["on"], "command": run.command, "words": answer, "by": "%s, for what the work rests on" % who})
    return out


def approval_of(command, entry):
    """What approvals.md keeps of a yes; with the parts of the product model it confirms, when the command's page named them."""
    return {"at": entry["on"], "command": command, "by": entry["by"] + (", for %s" % ", ".join(entry["parts"]) if entry.get("parts") else ""), "words": entry["answer"]}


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
    def __init__(self, run, projects=None, limits=agent_brief.LIMITS, look=True):
        self.run, self.limits, self.projects, self.yeses = run, limits, projects, {}
        data = run.manifest()
        self.steps, self.before = data["steps"], as_list(data.get("before"))
        self.started = run.data["started"]
        self.status = read_json(run.status_file) or {}
        self.session = session_reads.Session((run.data.get("sessions") or []) if look else [], run.root, projects, stamp(self.started))
        self.missing, self.out_of_order, self.leaks, self.stops, self.skipped = [], [], [], [], []
        self.warnings = []
        self.unseen = []
        self.previous = {"says": "the run's start", "at": self.started}
        self.times = {}
        self.depth = depths.decide(run.command, run.dir, run.data.get("depth"), run.root)
        self.evidence = depths.now(self.depth, "evidence")
        now = ticked(run.root, run.dir, run.place.repository)
        self.done = [i for i in now if i not in (run.data.get("ticked") or [])]
        self.setup, self.risky = set(), set()
        try:
            plan = tasklist.parse_plan(tasklist.read(os.path.join(run.root, tasklist.plan_of(run.root, issue_dir=run.dir))))
            self.setup = {b["id"] for b in plan["blocks"] if b["setup"]}
            self.risky = {b["id"] for b in plan["blocks"] if b["kind"] == "task" and depths.ask_words(b["section"])}
        except OSError:
            pass
        self.briefs = self.read_briefs()
        for b in self.briefs:  # an agent reads only the brief it was started from; None: the session cannot say
            b["read"] = self.was_read(b) if self.session.found else None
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
        if "ticked" in cond:
            return bool(self.done) == bool(cond["ticked"])
        if cond.get("task") == "risky":
            return task in self.risky or self.fresh("<W>/task-<task>/approach.md", task)
        if "task" in cond:
            return cond["task"] == "setup" and task in self.setup
        if "setting" in cond and not cond["setting"].startswith("human."):
            name = cond["setting"]
            return same(depths.value(self.depth, name, task) if task else depths.now(self.depth, name), cond["is"])
        if "setting" in cond:
            return same(self.run.setting(cond["setting"].replace("human.", "", 1)), "on" if cond["is"] is True else
                        "off" if cond["is"] is False else cond["is"])
        data, key = (self.status, cond["status"]) if "status" in cond else \
            (read_json(self.path(cond["path"], task)), cond.get("key"))
        there, value = at_key(data, key) if key else (data is not None, data)
        return there and ("is" not in cond or same(value, cond["is"]))

    def fresh(self, text, task=None):
        return any(os.path.getmtime(f) + SLACK >= self.began(text) for f in glob.glob(self.path(text, task), recursive=True))

    def began(self, text):
        """From when a file counts as made for this run: the run's start, or, for what the command writes
        just before it starts, the end of the run before."""
        made_before = any(text == b or text.startswith(b.rstrip("/") + "/") for b in self.before)
        return self.run.data.get("since", self.started) if made_before else self.started

    def applies(self, step, task=None):
        if step.get("when") and not self.holds(step["when"], task):
            return False
        unless = step.get("unless") or []
        return not any(self.holds(c, task) for c in (unless if isinstance(unless, list) else [unless]))

    def commit(self, pattern):
        """The time of a commit of this run whose message matches, or None."""
        head = self.run.since()
        for entry in git(self.run.code, "log", "--format=%ct%x1f%B%x1e", *(["%s..HEAD" % head] if head else [])).split("\x1e"):
            at, _, message = entry.strip().partition("\x1f")
            if at and int(at) + SLACK >= int(self.started) and re.search(pattern, message, re.M):
                return float(at)
        return None

    def own_commit(self, task):
        """(time, None) of the commit that ticks the task alone, or (None, what is wrong)."""
        head = self.run.data.get("home_head" if self.run.place.apart else "head")
        before = set(self.run.data.get("ticked") or [])
        log = git(self.run.root, "log", "--reverse", "--format=%H %ct", *(["%s..HEAD" % head] if head else []),
                  "--", tasklist.todo_of(self.run.root, issue_dir=self.run.dir))
        for line in log.splitlines():
            commit, at = line.split()
            items = tasklist.parse_todo(git(self.run.root, "show", "%s:%s" % (commit, tasklist.todo_of(self.run.root, issue_dir=self.run.dir))))["items"]
            now = {i["id"] for i in items if i["done"]}
            if self.run.place.apart:  # another repository's session ticks the same list, so a commit answers for its own change of it
                kept = git(self.run.root, "show", "%s^:%s" % (commit, tasklist.todo_of(self.run.root, issue_dir=self.run.dir)))
                before = {i["id"] for i in tasklist.parse_todo(kept)["items"] if i["done"]}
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
        times = [os.path.getmtime(f) for f in files]
        at = max(times)
        if step.get("counts") == "first":  # its earliest output of this run
            at = min([t for t in times if t + SLACK >= self.began(spec["path"])] or [at])
        if not spec.get("predates") and at + SLACK < self.began(spec["path"]):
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
        if spec.get("page"):
            place = self.run.fill(spec["page"], task)
            problem, text = stop_page.standing(os.path.join(self.run.root, place))
            if problem or stop_page.digest(text) != (read_json(files[0]) or {}).get("page"):
                self.lack(step, problem or "the page in %s changed after the person answered; show it and ask again" % place, task)
                return None
            if self.session.found and not self.session.showed(words_of(text), words_of):
                self.lack(step, "the person was not shown the page as it is; show %s/stop.md word for word and ask again" % place, task)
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

    def tail_of(self, brief):
        return os.path.join(os.path.basename(self.run.dir), os.path.relpath(agent_brief.folder_of(self.run.work), self.run.dir),
                            os.path.basename(brief["name"]))

    def told_of(self, agent, brief):
        """The words an agent was started with from a brief, or None. Where the roles collect their own context, the command may wake the same
        agent for the next brief of its role (handoff.py); else only the words it was started with count."""
        told = agent.told if handoff.asks(self.run.manifest()) else agent.told[:1]
        return next((t for t in told if self.tail_of(brief) in t), None)

    def was_read(self, brief):
        tail = self.tail_of(brief)
        return any(self.told_of(a, brief) for a in self.session.agents) or any(tail in p for p in self.session.asked())

    def read_one(self, brief):
        """Was an agent started from another brief for the same job, so this one was only written again?"""
        same_job = [b for b in self.briefs if (b["agent"], b["job"], b["task"]) == (brief["agent"], brief["job"], brief["task"])]
        return any(b["read"] for b in same_job if b is not brief)

    def agent_times(self, step, task=None, before=0.0):
        """(first, last) time of the step's briefs an agent was started from. A step done again after an earlier
        one was redone counts from its first brief after that."""
        times = []
        for name in as_list(step["agent"]):
            mine = [b for b in self.briefs
                    if (b["agent"], b["job"]) == (name, step["job"]) and (task is None or b["task"] == task)]
            mine = [b for b in mine if b["read"]] or mine  # one no agent read orders nothing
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
            if not b["read"] and self.read_one(b):
                self.warnings.append({"agent": b["agent"], "brief": b["name"], "path": b["name"],
                                      "what": "its brief was written again, and no agent was started from this one"})
                continue
            tail = self.tail_of(b)
            mine = [a for a in self.session.agents if self.told_of(a, b)]
            if not mine:
                if any(tail in prompt for prompt in self.session.asked()):
                    self.unseen.append("the session record holds no file for the agent started from %s" % b["name"])
                else:
                    step = next((s["id"] for s in all_steps({"steps": self.steps}) if b["agent"] in as_list(s.get("agent"))
                                 and s.get("job") == b["job"]), "agents")
                    self.missing.append({"step": step, "says": "each brief starts an agent",
                                         "what": "no agent was started from %s" % b["name"]})
            for agent in mine:
                self.check_agent(agent, b)
        known = agent_brief.read_limits(self.limits)["agents"]
        for agent in self.session.agents:
            if agent.told and re.search(r"/briefs/[\w@-]+/[\w-]+\.md\b", agent.told[0]):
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
        if not only.match(self.told_of(agent, brief)):
            leak("it was given other words than \"Read <brief> and do what it says\": %s" % self.told_of(agent, brief)[:160])
        for extra in agent.told[1:]:
            if any(self.told_of(agent, other) == extra and other["agent"] == brief["agent"] for other in self.briefs):
                continue  # it was woken for another brief of its own role, which is checked on its own
            leak("it was sent more words while it worked: %s" % extra[:160])
        limits = brief["limits"]
        if not limits:
            return
        own, folders = self.own_files([b for b in self.briefs if self.told_of(agent, b)])
        data = gather.read_list(self.run.work, self.run.root) or {"pages": []}
        shared = {os.path.realpath(os.path.join(self.run.root, gather.copy_of(self.run.work, p["page"]))) for p in data["pages"]}

        def place(path, cwd):
            return os.path.realpath(os.path.join(cwd or self.run.root, os.path.expanduser(path)))

        def its_own(files):
            """Did it make one of these files itself, and may it open each of the others?"""
            files = [os.path.realpath(f) for f in files]
            made = {f for f in files if self.made_itself(agent, f)}
            return bool(made) and all(f in made or f in own or f.startswith(folders) or not limits.why(f) for f in files)
        shown = [(p, cwd, "Read", False) for path, cwd, paths in agent.read_back if paths and self.made_itself(agent, place(path, cwd))
                 for p in paths]  # what a file of its own shows is no more its own than what a search shows
        for path, cwd, tool, listed in agent.opened + shown:
            if "$" in path:
                self.held_by_a_variable(agent, limits, path, cwd, tool, listed, leak, note, shared, its_own)
                continue
            full = place(path, cwd)
            reason = None if full in own or full.startswith(folders) else limits.why(path, cwd)
            if reason and its_own(glob.glob(full, recursive=True) or [full]):
                continue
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

    def own_files(self, briefs):
        """(files, folders) an agent may open whatever its limits say: each brief it was started from and its label, each input the
        label lists (a folder's files too, never the whole project), and each path a `to-*.json` it was handed names."""
        root = os.path.realpath(self.run.root)
        files, folders = set(), set()

        def add(path):
            full = os.path.realpath(os.path.join(self.run.root, path))
            if os.path.isdir(full):
                if full != root:
                    folders.add(full + os.sep)
            else:
                files.add(full)
            return full
        for b in briefs:
            add(b["path"])
            add(agent_brief.label_of(b["path"]))
            for item in b.get("inputs") or []:
                full = add(item.get("path") or "")
                if re.match(r"to-[\w-]+\.json$", os.path.basename(full)) and os.path.isfile(full):
                    with open(full, encoding="utf-8") as fh:
                        named = agent_brief.paths_in(fh.read())
                    for path in named:
                        if os.path.exists(os.path.join(self.run.root, path)):
                            add(path)
        return files, tuple(folders)

    def made_itself(self, agent, full):
        """Is this file the agent's own: a proof, a log or a note of this run that it made before it first opened it, that nobody else
        wrote to, and whose time of change fits (no upper limit when its last write went on in the background)? What the record does not show is no yes."""
        root, issue = self.run.root, self.run.dir

        def under(word):
            return full.startswith(os.path.realpath(os.path.join(root, places.path(word, root, issue_dir=issue))) + os.sep)
        if not (under("context") or under("evidence")) or any(under(w) for w in ("eval", "checkpoint", "review", "briefs")):
            return False
        *folders, name = os.path.relpath(full, os.path.realpath(os.path.join(root, issue))).split(os.sep)
        if KEPT_BY_SCRIPTS.match(name) or "handed-in" in folders or "pages" in folders:
            return False
        acts = agent.acts_on(full)
        if not acts or acts[0].how not in session_reads.MAKES:
            return False
        if any(act.how != "open" for other in self.session.main + self.session.agents if other is not agent for act in other.acts_on(full)):
            return False
        if not os.path.exists(full):
            return True
        last = [act for act in acts if act.how != "open"][-1]
        first, last, changed = acts[0].began, last.ended or last.began, os.path.getmtime(full)
        return bool(first and last) and first - SLACK <= changed <= last + SLACK

    def held_by_a_variable(self, agent, limits, path, cwd, tool, listed, leak, note, shared, its_own):
        """A path that still holds a shell variable names no file, so it cannot be judged by its name. Every
        file it can stand for that the agent may not open is judged by its words: shown, it is a leak; not
        shown, the path is a warning. In the hidden eval's folder the folder alone is enough."""
        reason = limits.why(path, cwd)
        if reason and reason == limits.says.get("eval") and not listed:
            return leak("it opened %s (%s)" % (reason, tool), limits.relative(path, cwd))
        pattern = re.sub(r"\$\{[^}]*\}|\$\([^)]*\)|\$\w+", "*", path)
        files = glob.glob(os.path.join(cwd or self.run.root, pattern)) if "/" in pattern and not pattern.startswith("*") else []
        if its_own(files):
            return None
        shown, closed = "\n".join(agent.shown), []
        for full in files:
            why = limits.why(full) if os.path.isfile(full) and not its_own([full]) else None
            if not why or os.path.realpath(full) in shared:  # a practice page holds nothing of this work
                continue
            closed.append(full)
            marks = gather.marks_of(full)
            if marks and sum(m in shown for m in marks) >= min(2, len(marks)):
                leak("it opened %s (%s)" % (why, tool), limits.relative(full))
                return None
        if closed or reason:
            note(self.warnings, "it named files through a shell variable, so which ones it opened cannot be told from the path; "
                 "none of those it may not see was shown to it", path)
        return None

    # a yes of an earlier run

    def earlier_yes(self, task=None):
        """The yes to this risky approach that an earlier run was given and that still counts, or None. It must stand in that run's
        sessions, as typed and under the page as it was shown then."""
        if task not in self.yeses:
            import doubt
            yes = doubt.yes_of(os.path.join(self.run.root, self.run.work), task, self.run.root)
            yes = self.yeses[task] = yes if yes and yes["counts"] and yes.get("started") not in (None, self.started) else None
            problem = yes_problem(yes, self.run.root, self.projects) if yes else None
            if problem:
                step = next(s for s in all_steps({"steps": self.steps}) if s.get("approved") and any(
                    isinstance(o, dict) and o.get("typed") for o in s.get("outputs") or []))  # the step of the yes itself
                self.lack(step, problem, task)
        return self.yeses[task]

    # the stop

    def check_stop(self, step):
        name = step["stop"].replace("human.", "", 1)
        setting = self.run.setting(name, step.get("default", "on"))
        mine = [s for s in self.run.data.get("stops") or [] if s["stop"] == "human." + name]
        entry = {"stop": "human." + name, "setting": setting}
        self.stops.append(entry)
        if not mine and self.evidence != "full" and setting == "off":
            entry.update(ok=True, skipped=True)
            return None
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
        if any(kept.get(k) != self.depth[k] for k in ("depth", "parts", "settings")):
            self.lack(step, "%s does not say what depth.py says now; run depth.py again and do the steps it names" % path)
        typed = self.run.data.get("depth")
        if typed and self.session.found and not any(
                " %s " % typed in " %s " % words_of(t) for t in self.session.typed(before_too=True)):
            self.lack(step, "the run worked at the level %s, and the person typed no such level" % typed)

    # the practice pages

    def check_pages(self):
        """The pages the command must have are there; only the gatherer called the tool; who read what."""
        if handoff.asks(self.run.manifest()):
            return handoff.proof(self)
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
        cited, problems = gather.record_rests(self.run) if self.evidence == "full" else ([], [])
        out = {"gathered": len(by), "opened": sum(bool(v) for v in by.values()) if self.session.found else "not checked",
               "by": {p: who for p, who in by.items() if who}, "not_opened": [p for p, who in by.items() if not who],
               "cited": cited, "not_cited": problems}
        out["plain"] = pages_in_words(out)
        return out

    # the whole

    def step(self, step, task=None):
        if not self.applies(step, task):
            return
        yes = self.earlier_yes(task) if step.get("approved") else None
        if yes:
            if step.get("stop"):
                self.stops.append({"stop": step["stop"], "setting": self.run.setting(step["stop"].replace("human.", "", 1), step.get("default", "on")),
                                   "ok": True, "answer": yes["words"], "approved": yes["day"]})
            return
        if any(s["step"] == step["id"] for s in self.run.data.get("skips") or []) and step.get("optional"):
            self.skipped.append(next(s for s in self.run.data["skips"] if s["step"] == step["id"]))
            return
        if self.evidence != "full":
            if all(self.run.fill(p["path"] if isinstance(p, dict) and "path" in p else str(p)).startswith(places.path("evidence", self.run.root, issue_dir=self.run.dir) + "/")
                   for p in step.get("outputs") or ["none"]):
                return  # the short run record is written by this check
            if step.get("optional") and not any(self.fresh(p["path"] if isinstance(p, dict) else p) for p in step["outputs"]):
                self.skipped.append({"step": step["id"], "why": step["optional"]})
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
        for entry in self.leaks + self.warnings:  # no record quotes a path as the machine holds it
            if entry.get("path"):
                entry["path"] = places.shown(entry["path"], self.run.root)
        ok = not (self.missing or self.out_of_order or self.leaks or any(not s["ok"] for s in self.stops))
        out = {"ok": ok, "missing": self.missing, "out_of_order": self.out_of_order, "leaks": leaks,
               "warnings": self.warnings, "stops": self.stops, "skipped": self.skipped, "depth": self.depth["plain"],
               "pages": pages, "evidence": self.evidence, "turned_off": depths.turned_off(self.depth)}
        asks = [r for _, r in stop_page.asks_of_run(self.run.dir, self.run.command, self.run.root)]
        out["asks"] = {"plain_search": sum(bool(r.get("degraded")) for r in asks), "not_answered": sum(not r.get("degraded") for r in asks)}
        out["plain"] = places.shown(in_words(out), self.run.root)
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
    if out.get("turned_off"):
        text += " Turned off by you, so not asked for: %s." % ", ".join(out["turned_off"])
    if out["skipped"]:
        text += " Left out: " + "; ".join("%s (%s)" % (s["step"], s["why"]) for s in out["skipped"]) + "."
    asks = out.get("asks") or {}
    if asks.get("plain_search") or asks.get("not_answered"):
        text += " Asks answered by the plain search: %d; not answered: %d." % (asks["plain_search"], asks["not_answered"])
    return text


def close(run, result, record=None):
    status = read_json(run.status_file) or {}
    status["step"] = "done" if result["ok"] else "incomplete"
    status["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    status["run_check"] = places.shown(result["plain"], run.root)
    write_json(run.status_file, status)
    # A run with a step missing can still do it and be checked again. A leak cannot be undone, so
    # that run ends here and the next start begins another.
    if result["ok"] or result["leaks"]["found"]:
        run.data["closed"] = time.time()
    run.save()
    if record:
        with open(record, encoding="utf-8") as fh:
            text = re.sub(r"\n+## (?:Depth|Practice pages|What each role was told|Run check)\n.*?(?=\n## |\Z)", "", fh.read(), flags=re.S).rstrip()
        if result.get("depth"):
            text += "\n\n## Depth\n\n%s" % result["depth"]
        if result.get("pages"):
            text += "\n\n## %s\n\n%s" % (result["pages"].get("title", "Practice pages"), result["pages"]["plain"])
            text += "".join("\n%s- %s" % ("" if i else "\n", d) for i, d in enumerate(result["pages"]["cited"]))
        with open(record, "w", encoding="utf-8") as fh:
            fh.write(places.shown("%s\n\n## Run check\n\n%s\n" % (text, result["plain"]), run.root))


def issues_of(run):
    """The issues a run is about: of a run of /learn-work over several, each one its scope names (#1303); else the one of its folder."""
    kept = (read_json(os.path.join(run.root, run.work, "scope.json")) or {}).get("issues") if run.command == "learn-work" else None
    return kept or [os.path.basename(run.dir)]


def listed(names):
    return " and ".join(filter(None, [", ".join(names[:-1]), names[-1]])) if names else ""


def named(run):
    """How a commit names them (issue_name.py)."""
    return listed([n for n in (issue_name.said(i, run.root) for i in issues_of(run)) if n])


def about(run):
    """The line that says what a fix is about, from the first line of the report it started with; [] when there is none."""
    try:
        with open(os.path.join(run.root, run.work, "report.md"), encoding="utf-8") as fh:
            first = next((line.strip("# \n") for line in fh if line.strip("# \n")), "")
    except OSError:
        first = ""
    return ["About: %s" % first[:200]] if run.command == "fix-work" and first and not secret_check.in_words(first) else []


def summary_file(run):
    """The short run record of this run: one file, however often the run is checked."""
    at = datetime.datetime.fromtimestamp(run.data["started"]).strftime("%Y%m%d-%H%M%S")
    return os.path.join(places.path("evidence", run.root, issue_dir=run.dir), "%s-%s.md" % (run.command, at))


def write_summary(run, words, result, decided):
    """The run record at `summary`: what the command says, the settings and what the check found."""
    raised = ", ".join(r["part"] for r in decided["raised"])
    lines = ["# /%s, %s" % (run.command, listed([issue_id.shown(i) for i in issues_of(run)])), " ".join(words.split()), *about(run),
             "Depth: %s%s." % (decided["depth"], ", and standard for %s" % raised if raised else "")]
    if result.get("turned_off"):
        lines.append("Turned off: %s." % ", ".join(result["turned_off"]))
    lines.append("Check: %s" % ("every step was done, in order." if result["ok"] else result["plain"]))
    if result["leaks"]["checked"] is not True:
        lines.append("What the agents opened was not checked.")
    if (result.get("pages") or {}).get("note"):  # what each role was told, and from where
        lines.append(result["pages"]["note"])
    path = os.path.join(run.root, summary_file(run))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(places.shown("\n\n".join(lines) + "\n", run.root))
    return summary_file(run)


def check(run, projects=None, record=None, limits=agent_brief.LIMITS, summary=None):
    evidence = run.evidence() if run.data.get("started") else "full"
    if evidence == "off":
        return {"ok": True, "evidence": "off", "missing": [], "out_of_order": [], "warnings": [], "stops": [], "skipped": [],
                "leaks": {"checked": "not checked", "why": "evidence is off", "found": []},
                "plain": "Evidence is off for this run, so no run record was written and nothing was checked."}
    if evidence == "summary" and not record:
        if not (summary or "").strip():
            return {"ok": False, "evidence": evidence, "plain": "Say with --summary what the run did, decided and left open. Nothing was checked yet."}
    if evidence == "full" and summary:
        return {"ok": False, "evidence": evidence, "plain": "Evidence is full for this run: write the whole run record and name it "
                "with --record. Nothing was checked yet."}
    if not run.data.get("started"):
        plain = "The run is incomplete. It was never started with run_check.py start, so nothing shows what it did."
        result = {"ok": False, "missing": [{"step": "start", "says": "the run is started", "what": run.file}], "out_of_order": [],
                  "leaks": {"checked": "not checked", "why": "the run was never started", "found": []}, "warnings": [],
                  "stops": [], "skipped": [], "plain": plain}
    else:
        session = session_reads.current_session(projects, run.root)
        if session and session not in run.data["sessions"]:
            run.data["sessions"].append(session)
        checker = Check(run, projects, limits)
        result = checker.result()
        if result["ok"] and handoff.asks(run.manifest()):
            handoff.count_used(run)
        if summary:
            result["record"] = write_summary(run, summary, result, checker.depth)
    close(run, result, record)
    result["usage"] = usage.keep(run, projects)
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description="Prove that a command's run did every step.")
    p.add_argument("do", choices=("start", "stop", "skip", "check"))
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir")
    p.add_argument("--issue", type=issue_id.typed_text)
    p.add_argument("--new", action="store_true")
    p.add_argument("--mode")
    p.add_argument("--summary")
    p.add_argument("--questions", action="append")
    p.add_argument("--depth")
    p.add_argument("--rc", action="store_true")
    p.add_argument("--answer")
    p.add_argument("--skipped", action="store_true")
    p.add_argument("--declined", action="store_true", help="the answer is a no to the whole page")
    p.add_argument("--doubt", action="store_true")
    p.add_argument("--task")
    p.add_argument("--files", action="store_true")
    p.add_argument("--choices", action="store_true")
    p.add_argument("--change", action="append", default=[], help="Q2=what the person wants in its place")
    p.add_argument("--refuse", action="append", default=[], help="the number of an answer from outside the person refused")
    p.add_argument("--remark", help="what the person says about the questions themselves")
    p.add_argument("--step")
    p.add_argument("--why")
    p.add_argument("--record")
    p.add_argument("--manifest")
    p.add_argument("--projects-dir")
    p.add_argument("--product")
    p.add_argument("--code", help="the code repository, where the home's config names several")
    p.add_argument("--setup-yes", default="", help="the person's words, after they were shown the line that sets a new copy up")
    p.add_argument("--first-word", dest="first_word")
    a = p.parse_args(argv)
    if not a.issue_dir and a.do != "start":
        p.error("--issue-dir is needed; start prints it as issue_dir")
    refused = where.refuse(a.command) or other_issue(a.command, a.issue) if a.do == "start" else None
    if refused:
        return emit(refused)
    try:
        run = Run(a.command, a.issue_dir or issue_dir(a.issue), manifest=a.manifest, code=a.code)
        if a.do == "start":
            chosen = choose_product(run, a.product, a.first_word)
            if not chosen["ok"]:
                return emit(chosen)
            run.manifest()
            if run.command == "merge-work" and run.place.apart:
                where.code_of(run.place)  # it lands what stands in a copy, and one that is gone has landed
            out = start(run, a.projects_dir, a.new, a.depth, a.mode, a.rc, a.setup_yes)
            return emit(dict(out, **{k: v for k, v in chosen.items() if k != "ok"}))
        if a.do == "stop" and (a.doubt or a.files):
            return emit(record_beside(run, a.answer, a.task, a.files, a.projects_dir))
        if a.do == "stop" and a.choices:
            return emit(record_choices(run, a.answer, dict(c.split("=", 1) for c in a.change if "=" in c), a.refuse, a.remark))
        if a.do == "stop":
            return emit(record_stop(run, a.answer, a.skipped, a.questions, a.projects_dir, a.declined))
        if a.do == "skip":
            return emit(record_skip(run, a.step, a.why))
        out = check(run, a.projects_dir, a.record, summary=a.summary)
        if run.place.apart and run.place.code:
            where.leave(run.place)  # what stays uncommitted in the copy is this work's own
        return emit(out)
    except where.Which as exc:
        return emit({"ok": False, "needs": "code", "show": str(exc), "plain": str(exc)})
    except (BadManifest, agent_brief.BadLimits, gather.BadGather, depths.BadDepth, places.settings.BadSetting, where.Stop, OSError) as exc:
        return emit({"ok": False, "cannot_run": str(exc), "plain": str(exc)}, 2)


if __name__ == "__main__":
    sys.exit(main())
