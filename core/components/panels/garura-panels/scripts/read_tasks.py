#!/usr/bin/env python3
"""What the executor panel shows: the work of an issue as six phases and their tasks, each in one state that rests on proof.

    python3 read_tasks.py read   --root R --project P [--session S] [--named "<the session's name>"] [--issue N ...]
                                 [--agents <type> ...] [--busy] [--asks]
    python3 read_tasks.py ask    --root R --project P --issue N ...     what the tracker says; the panel asks once a minute
    python3 read_tasks.py phase  --root R --project P [--session S] [--issue N] --name design [--by person|claude]
    python3 read_tasks.py shipped --root R --project P --issue N        the person says that it is in use

R is the folder the session works in (its worktree), P the project's main folder. The issue is the one given, else that of the
command this session runs, else those in the session's name, else the one in the branch's name. --agents are the sub-agents that
run now, --busy says that Claude works, --asks that the coding tool shows a question of its own.

What a task's state rests on
----------------------------
Each command lists its steps in reference/run.yaml, with what each must leave. run_check.py reads that at the end of a run; this
script asks the same reader and records nothing for the command. The build tasks come from the plan and the task list, the
questions from the page that waits, the findings from what the reviewers handed in. A task is

    doing     its agent runs, or it is the first unfinished one of the running command
    yours     it waits for the person: a page, a question, or a builder whose tries ran out
    later     it cannot start before a task that waits for the person
    held      it waits for another issue, as the list of the project's work says
    planned   known, and not started
    done      what proves it is there, everything before it is done, and the agent that made it has ended
    again     done, and an earlier phase changed after it
    out       a setting or the person's answer left it out

and a phase may be none (this kind of work skips it) or skipped (a later phase is done and it left no record).

The panel's own notes stand in <checkpoint>/executor.json of the issue, in the project's main folder: git ignores that folder and
no command reads the file. They hold the times, the phase somebody named, the tasks Claude wrote down, and every task that was
done, so that all of it is still there when the worktree is gone. Nothing else is written, and the hidden eval is never opened.

It prints one line of JSON: {"ok", "issues": [...], "loose": [...], "notes": [...]}. Exit 0, or 1 with "plain". Python 3 with PyYAML.
"""
import argparse
import datetime
import functools
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "view-work", "scripts"))
import approvals  # noqa: E402
import handoff  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402
import review_record as rr  # noqa: E402
import run_check as rc  # noqa: E402
import stop_page  # noqa: E402
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402
import view  # noqa: E402

# One look asks the shared scripts the same few things for every page of the product model: the branch, the settings, the
# features. None of them changes within a look, so each is read once. A look takes a tenth of the time.
places._git_branch = functools.lru_cache(None)(places._git_branch)
places.settings.config_of = functools.lru_cache(None)(places.settings.config_of)
rc.depths.feature_risks = functools.lru_cache(None)(rc.depths.feature_risks)
if hasattr(yaml, "CSafeLoader"):
    yaml.safe_load = lambda text: yaml.load(text, Loader=yaml.CSafeLoader)

PHASES = os.path.join(HERE, "..", "phases.yaml")
YOURS = "you"
SCRIPT = "Garura"
REVIEWERS = ("code-reviewer", "security-auditor", "coverage-reviewer", "fresh-eyes-reviewer")
shown = issue_id.shown
PAGE_ASKS = re.compile(r"(?ms)^###\s+(?:Q\d+|[A-Z]\d+)?[:.]?\s*([^\n]+)\n(.*?)(?=^#|\Z)")
PROPOSED = re.compile(r"(?mi)^\s*(?:[-*]\s+)?\**(?:Answer(?:\s*\(proposed\))?|Proposed(?: answer)?)\**:\**\s*(.+)$")


class Wrong(Exception):
    """Something to say to the person in plain words."""


# --- small readers ------------------------------------------------------------------------------

def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def read_json(path):
    return rc.read_json(path)


def time_of(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def seconds(text):
    """A time as the records write it (UTC with a Z, else local), in seconds, or None."""
    try:
        at = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
        return at.timestamp()
    except ValueError:
        return None


def git(root, *args):
    ran = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return ran.stdout if ran.returncode == 0 else ""


def ids_in(text, ids):
    """The issues a session's name says it has: all it starts with, else the first it names. Only what is an id in this project counts."""
    start = re.match(r"(?:%s[\s,:]*)+" % ids.reference, text or "")
    return [str(n) for n in (ids.named(start.group(0)) if start else ids.named(text)[:1])]


def sentence(text, most=90):
    text = " ".join(str(text or "").split())
    return text if len(text) <= most else text[:most - 1].rstrip() + "…"


# --- the notes ----------------------------------------------------------------------------------

def notes_file(project, issue):
    return os.path.join(project, view.where.mine(os.path.join(places.path("checkpoint", project, issue=issue), "executor.json"), project))


def keep(path, notes):
    """The whole file or nothing of it, through a file of its own, so that no link somebody laid there is written through."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    handle, own = tempfile.mkstemp(dir=os.path.dirname(path), prefix="executor.json-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            json.dump(notes, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        os.replace(own, path)
    except BaseException:
        os.unlink(own)
        raise


# --- which issue --------------------------------------------------------------------------------

def runs_of(root, session):
    """[(started, issue, command)] of the runs of this session that are not closed, the newest first."""
    out = []
    for path in glob.glob(os.path.join(root, places.path("issues", root), "*", places.in_issue("context", root), "*", "run.json")):
        data = read_json(path) or {}
        if session and session in (data.get("sessions") or []) and not data.get("closed"):
            folder, command = os.path.split(os.path.dirname(path))
            out.append((data.get("started") or 0, os.path.basename(os.path.dirname(folder)), command.split("@")[0]))
    return sorted(out, reverse=True)


def issues_of(root, session, named, given):
    if given:
        return list(dict.fromkeys(str(g).lstrip("#") for g in given))
    ids = issue_id.of(root)
    mine = ids_in(named, ids)
    running = next((i for _at, i, _c in runs_of(root, session) if not i.startswith("_")), None)
    if running:
        return mine if running in mine else [running]
    if mine:
        return mine
    branch = ids.in_branch(git(root, "branch", "--show-current").strip())
    return [str(branch)] if branch else []


def asks_on(page):
    """[(question, the answer it proposes)] of a page that waits for the person."""
    out = []
    for q, body in PAGE_ASKS.findall(page or ""):
        proposed = PROPOSED.search(body)
        out.append([sentence(q, 200), sentence(proposed.group(1), 300) if proposed else ""])
    return out


# --- one command's steps, as tasks ----------------------------------------------------------------

class Part:
    """A command's part of an issue's work: its run when there is one, and the tasks its steps make."""

    def __init__(self, work, command, conf):
        self.work, self.command, self.conf = work, command, conf
        run = rc.Run(command, work.folder, work.root)
        self.has_run = "started" in run.data
        if not self.has_run:  # a run that begins later than anything that is there: nothing of it is done
            typed = work.depth_typed
            run.data = {"started": time.time() + 3600, "ticked": rc.ticked(work.root, work.folder, work.place and work.place.repository), **({"depth": typed} if typed else {})}
        self.run, self.check = run, rc.Check(run, look=False)
        status = read_json(run.status_file) or {}
        self.is_closed = self.has_run and bool(run.data.get("closed") or status.get("step") == "done")
        self.is_stopped = self.has_run and status.get("step") == "stopped"  # it ended, and did not do what it was started for
        self.is_mine = self.has_run and work.session in (run.data.get("sessions") or [])
        self.w = os.path.join(work.root, run.work)
        self.forms = handoff.read(run).get("forms") or [] if self.has_run and os.path.exists(handoff.file_of(run)) else []

    def job_now(self, role):
        """The job of the brief the role was given last."""
        mine = [b for b in self.check.briefs if b["agent"] == role]
        return mine[-1]["job"] if mine else None

    def runs_now(self, step):
        return self.is_active() and any(a in self.work.agents and self.job_now(a) in (None, step.get("job")) for a in rc.as_list(step.get("agent")))

    def is_active(self):
        return self.work.active is self

    # what a step left

    def proof(self, step):
        """(is it done, when) by the reader that checks a run at its end."""
        if self.runs_now(step):
            return False, None
        missing, stops = len(self.check.missing), len(self.check.stops)
        times = [self.check.output(step, spec) for spec in step.get("outputs") or []]
        lacks = len(self.check.missing) > missing
        del self.check.missing[missing:]
        if step.get("stop"):
            at = self.check.check_stop(step)
            entry = self.check.stops[-1]
            del self.check.stops[stops:]
            if not entry.get("ok"):
                return False, None
            times.append(at)
        if step.get("agent") and handoff.lead_of(self.run.manifest()) and not lacks and not self.handed_in(step):
            return False, None  # its pages are there, and the agent that writes them has not ended
        if not step.get("outputs") and not step.get("stop"):
            return False, None
        times = [t for t in times if t]
        return not lacks, max(times) if times else None

    def handed_in(self, step):
        forms = [f for f in self.forms if f.get("role") in rc.as_list(step["agent"]) and f.get("job") == step.get("job")]
        return any(f.get("status") == "done" for f in forms)

    def set_off(self, step):
        """The words for a step a person's own setting leaves out, or None when it only does not apply."""
        if step.get("stop"):
            name = step["stop"].replace("human.", "", 1)
            if step.get("default", "on") == "on" and self.run.setting(name, "on") == "off":
                return "this stop is off in the project's settings"
            return None
        for cond in rc.as_list(step.get("when")):
            name = cond.get("setting", "") if isinstance(cond, dict) else ""
            if name and not name.startswith("human.") and not self.check.holds(cond):
                came = rc.depths.entry(self.check.depth, name).get("from", "")
                if came not in ("the depth", "the default"):
                    return "%s is off in the project's settings" % name
        return None

    def is_usual(self, step):
        """A step to expect before the run can say so: what only the run knows counts as yes when it is a reason to leave the step
        out, and as no when it is a reason to do it, unless phases.yaml calls the step usual."""
        for cond in rc.as_list(step.get("when")):
            if "setting" in cond:
                if not self.check.holds(cond):
                    return False
            elif step["id"] not in (self.conf.get("usual") or []):
                return False
        unless = step.get("unless")
        return not any("setting" in c and self.check.holds(c) for c in rc.as_list(unless) if isinstance(c, dict))

    # the pages that wait for the person

    def waits(self, place, answered=None):
        """The page in a folder when it was shown and nobody answered it yet."""
        kept = read_json(os.path.join(place, "stop.json")) or {}
        if not kept.get("ok") or time_of(os.path.join(place, "stop.md")) + rc.SLACK < self.run.data["started"]:
            return None
        if answered is None:
            answered = (read_json(os.path.join(place, "answer.json")) or {}).get("page")
        return None if answered == kept.get("sha256") else read_text(os.path.join(place, "stop.md"))

    def last_page(self):
        stops = self.run.data.get("stops") or []
        return self.waits(self.w, (stops[-1].get("page") or "") if stops else "")

    # the tasks

    def tasks(self):
        steps, out = [], []
        for item in self.check.steps:
            steps += [None] if "for_each" in item else [item]
        quiet = self.conf.get("quiet") or []
        for step in steps:
            if step is None:
                out += self.build_tasks()
                continue
            if step["id"] in quiet:
                if self.is_active() and self.failed(step):
                    out.append(self.task(step["id"], sentence(step["says"]), "doing", SCRIPT, detail="this check failed, and is being put right"))
                continue
            made = self.of_step(step)
            if made:
                out.append(made)
        out = self.found(out)
        return self.in_order(out) if self.has_run and not self.is_closed else out

    def task(self, ident, name, state, who, **more):
        return dict({"id": "%s/%s" % (self.command, ident), "name": name, "command": self.command, "part": self.conf.get("part", ""),
                     "phase": self.conf["phase"], "state": state, "who": who}, **{k: v for k, v in more.items() if v})

    def of_step(self, step):
        conf = (self.conf.get("steps") or {}).get(step["id"])
        name, phase = (conf["name"], conf.get("phase")) if isinstance(conf, dict) else (conf or sentence(step["says"]), None)
        who = YOURS if step.get("stop") or any(isinstance(o, dict) and o.get("typed") for o in step.get("outputs") or []) else \
            " and ".join("the " + a.replace("-", " ") for a in rc.as_list(step.get("agent"))) or SCRIPT
        who = YOURS if name.startswith("Your ") else conf.get("who", who) if isinstance(conf, dict) else who
        more = {"phase": phase} if phase else {}
        applies = self.check.applies(step)
        off = self.set_off(step)
        if off and self.has_run:
            return dict(self.task(step["id"], name, "out", who, detail=off), **more)
        if step.get("stop") and self.run.setting(step["stop"].replace("human.", "", 1), step.get("default", "on")) == "off":
            return None
        is_done, at = self.proof(step) if applies and self.has_run else (False, None)
        if is_done or applies and self.is_closed and not step.get("optional"):
            return dict(self.task(step["id"], name, "done", who, ended=at or self.run.data.get("closed"), proof=self.proved_by(step)), **more)
        if self.is_closed:
            return dict(self.task(step["id"], name, "out", who, detail=step["optional"]), **more) if step.get("optional") else None
        if not (applies if self.has_run and not step.get("when") else self.is_usual(step) or self.has_run and applies):
            return None
        return dict(self.task(step["id"], name, "planned", who, free=step.get("order") == "free", proof=self.proved_by(step), agent=self.runs_now(step),
                              tries=self.tries_ran_out(step)), **more)

    def proved_by(self, step):
        if step.get("stop"):
            return "your yes, in your own words"
        return sentence(re.sub(r"\s*\(S\d+\)", "", step["says"]), 200)

    def failed(self, step):
        """A housekeeping check of this run that says no."""
        return any(isinstance(o, dict) and "key" in o and self.check.fresh(o["path"]) and not self.check.holds(o) for o in step.get("outputs") or [])

    def tries_ran_out(self, step):
        return any((read_json(self.check.path(o["path"])) or {}).get("stop_and_ask") for o in step.get("outputs") or []
                   if isinstance(o, dict) and "path" in o and self.check.fresh(o["path"]))

    def in_order(self, out):
        """What a run that goes on makes of its tasks: one is done only behind done ones, and what waits for the person holds the rest."""
        mine = [t for t in out if t["state"] != "out"]
        page = self.last_page()
        is_running = any(t.get("agent") for t in mine) or any(t["state"] == "doing" for t in mine)
        first = True
        for t in mine:
            if t["state"] == "yours":
                first = False
            elif t["state"] == "doing":
                first = False
            elif t["state"] == "done" and not first and not t.get("free") and not t.get("stays"):
                t["state"] = "planned"
                t.pop("ended", None)
            if t["state"] != "planned":
                continue
            is_stop = t["id"].endswith("/stop")
            if t.get("agent"):
                t["state"], first = "doing", False
            elif t.get("tries"):
                t.update(state="yours", question="The builder's tries ran out. Say in the chat what comes next.")
                first = False
            elif is_stop and page and not is_running and self.is_mine:
                t.update(state="yours", question=self.asks_of(page), asks=asks_on(page))
                first = False
            elif first and not is_running and self.is_active():
                if self.work.asks:
                    t.update(state="yours", question="A question stands in the chat.")
                elif self.work.busy:
                    t["state"] = "doing"
                    if t["who"] == YOURS:
                        t["who"] = "Claude prepares it"
                else:
                    t.update(state="yours", question="Claude stopped here. Answer in the chat, or say \"go on\".")
                first = False
            elif first and not self.is_active():
                first = False
        if any(t["state"] == "yours" for t in mine):
            behind = False
            for t in mine:
                behind = behind or t["state"] == "yours"
                if behind and t["state"] == "planned":
                    t["state"] = "later"
        return out

    @staticmethod
    def asks_of(page):
        """What a page asks, in one line: its questions, else its title."""
        asked = asks_on(page)
        title = re.search(r"(?m)^#\s+(?:Approve:\s*)?(.+)$", page)
        if asked:
            return "; ".join(q for q, _a in asked)
        return sentence(title.group(1), 160) if title else "The page in the chat waits for your yes."

    # what the work itself brings up

    def found(self, out):
        if not self.has_run:
            return out
        for place in sorted(glob.glob(os.path.join(self.w, "choices*")), key=time_of):
            if time_of(os.path.join(place, "stop.md")) + rc.SLACK < self.run.data["started"]:
                continue
            form = next((f for f in self.forms if f.get("page") == os.path.basename(place)), {})
            page = self.waits(place, "" if not form.get("used") else (read_json(os.path.join(place, "stop.json")) or {}).get("sha256"))
            text = page or read_text(os.path.join(place, "stop.md"))
            areas = list(dict.fromkeys(str(e.get("area")) for e in form.get("ask") or [] if e.get("area")))
            name = "Settle what is still open: %s" % ", ".join(areas) if areas else sentence("Answer: " + self.asks_of(text), 80)
            made = self.task(os.path.basename(place), name, "yours" if page else "done", YOURS, ended=None if page else form.get("used"), stays=True,
                             question=self.asks_of(text) if page else None, asks=asks_on(page), proof="your answer")
            if self.command == "specify-product":
                made["phase"] = "product"
            at = next((i for i, t in enumerate(out) if t["phase"] == made["phase"] and t["state"] != "done"), len(out))
            out.insert(at, made)
        # a page for each capability takes the place of the step that asks for all of them
        for step, folders in (("capabilities", "cap-*"), ("features", "features-*")):
            pages = [p for p in glob.glob(os.path.join(self.w, folders)) if os.path.exists(os.path.join(p, "stop.md"))]
            out[:] = [t for t in out if not pages or t["id"] != "%s/%s" % (self.command, step)]
        for place in sorted(glob.glob(os.path.join(self.w, "cap-*")) + glob.glob(os.path.join(self.w, "features-*"))):
            page = self.waits(place)
            text = page or read_text(os.path.join(place, "stop.md"))
            if not text:
                continue
            title = re.search(r"(?m)^#\s+(?:Approve:\s*)?(.+)$", text)
            out.append(self.task(os.path.basename(place), "Your yes: " + sentence(title.group(1) if title else os.path.basename(place), 70),
                                 "yours" if page else "done", YOURS, ended=None if page else time_of(os.path.join(place, "answer.json")), stays=True,
                                 question=("; ".join(q for q, _a in asks_on(page)) or "The page in the chat waits for your answer.") if page else None, asks=asks_on(page),
                                 proof="your answer"))
        self.review_fixes(out)
        self.records(out)
        self.findings(out)
        self.failures(out)
        return out

    def review_fixes(self, out):
        """Putting right what fresh eyes found is a task of its own."""
        for n, form in enumerate(self.forms):
            if form.get("role") != "fresh-eyes-reviewer" or not form.get("findings"):
                continue
            after = [f for f in self.forms[n + 1:] if f.get("role") != "fresh-eyes-reviewer" and f.get("status") == "done"]
            lead = (handoff.lead_of(self.run.manifest()) or {}).get("role")
            runs = self.is_active() and lead in self.work.agents and self.job_now(lead) != "write" and not after
            made = self.task("fix-%s" % form.get("n", n), "Put right what fresh eyes found (%d)" % len(form["findings"]),
                             "done" if after or self.is_closed else "doing" if runs else "planned", "the %s" % (lead or "agent").replace("-", " "),
                             ended=after[0].get("at") if after else None, stays=True, proof="what was handed in after the review")
            step = "%s/%s" % (self.command, "second-review" if form.get("n") == 2 else "review")
            at = next((i for i, t in enumerate(out) if t["id"] == step), len(out) - 1)
            out.insert(at + 1, made)

    def records(self, out):
        """A decision that is hard to undo has a record of its own."""
        if self.command not in ("design-tech", "learn-work"):
            return
        for path in sorted(glob.glob(os.path.join(self.work.root, places.path("adr", self.work.root, issue_dir=self.work.folder), "[0-9]*.md"))):
            if time_of(path) + rc.SLACK >= self.run.data["started"]:
                title = re.search(r"(?m)^#\s+(?:ADR\s+\S+\s*[—:-]\s*)?(.+)$", read_text(path))
                out.append(self.task("record-" + os.path.basename(path)[:3], "Record: " + sentence(title.group(1) if title else os.path.basename(path), 70),
                                     "done", "the " + ("tech lead" if self.command == "design-tech" else "lessons analyst"), ended=time_of(path), stays=True,
                                     proof=os.path.basename(path)))

    def findings(self, out):
        """Each finding of the review that has to be fixed, until a commit fixes it or the person accepts it."""
        review = read_json(os.path.join(self.w, "review.json")) or {}
        if self.command != "review-work" or not review.get("findings"):
            return
        fixed = rr.fixed_since(self.work.answer, review.get("sha") or review.get("head") or "", "HEAD") if review.get("sha") or review.get("head") else {}
        for f in review["findings"]:
            label = f.get("label") or f.get("severity")
            if label not in ("Critical", "Required"):
                continue
            out.append(self.task("finding-%s" % f.get("id"), "Fix %s: %s" % (f.get("id"), sentence(f.get("what"), 70)),
                                 "out" if f.get("accepted") else "done" if f.get("id") in fixed else "planned", "the code builder", stays=True,
                                 detail="you accepted it as it is" if f.get("accepted") else sentence(f.get("fix"), 200), proof="a commit that names it"))

    def failures(self, out):
        verdict = read_json(os.path.join(self.w, "verdict.json")) or {}
        if self.command != "validate-work" or not self.check.fresh("<W>/verdict.json"):
            return
        for lens in verdict.get("lenses") or []:
            if isinstance(lens, dict) and str(lens.get("verdict") or lens.get("result")).lower() == "fail":
                out.append(self.task("failure-%s" % lens.get("lens"), "Put right: %s" % lens.get("lens"), "planned", "/fix-work", stays=True))

    # the tasks of the plan

    def build_tasks(self):
        items = self.work.items
        if not items:
            return [self.task("each", "Build each task of the plan", "planned", "the code builder")]
        now = read_json(os.path.join(self.work.root, places.path("checkpoint", self.work.root, issue_dir=self.work.folder), "build-work-task.json")) or {}
        # one that began in an earlier run and never ended is resumed by the next
        begun = str(now.get("task")) if self.has_run and not self.is_closed and now.get("task") and not now.get("ended") else None
        out, done = [], {i["id"] for i in items if i["done"]}
        for i in items:
            block = i.get("block") or {}
            size = (tasklist.field_text(block, "size") or "").split(" ")[0].strip("*.,:") if block else ""
            delivers = tasklist.field_text(block, "delivers") if block else ""
            waits = [d for d in i["depends_on"] if d not in done] if i["kind"] == "task" else []
            name = "%s %s" % (i["id"], i["title"]) if i["kind"] == "task" else "Checkpoint: %s" % i["title"]
            made = self.task(i["id"], name, "done" if i["done"] else "planned", "the code builder" if i["kind"] == "task" else SCRIPT, size=size,
                             delivers=re.sub(r"\s*\(<[^)]*\)", "", delivers or ""), kind=i["kind"], stays=True, proof="its commit, with its tick" if i["kind"] == "task" else "the tests and the quality bar",
                             waits=["task %s" % w for w in waits])
            place = os.path.join(self.w, "task-%s" % i["id"])
            if i["id"] == begun and not i["done"]:
                red, green = (read_json(os.path.join(place, n + ".json")) or {} for n in ("red", "green"))
                made["parts"] = [["tests", bool(red.get("ok"))], ["code", bool(green.get("ok"))], ["commit", False]]
                page = self.waits(place)
                if page:
                    made.update(state="yours", question=self.asks_of(page), asks=asks_on(page))
                elif green.get("stop_and_ask"):
                    made.update(state="yours", question="The builder's tries ran out. Say in the chat what comes next.")
                elif self.is_active() and (self.work.busy or self.work.agents):
                    made["state"] = "doing"
                elif self.is_active():
                    made.update(state="yours", question="Claude stopped here. Answer in the chat, or say \"go on\".")
            out.append(made)
        return out


def place_of(root, issue):
    """Where the issue's code is, when it is in a repository of its own, else None (_shared/where.py)."""
    try:
        return view.place_of(root, issue)
    except (view.CannotRead, view.where.Stop, places.settings.BadSetting):
        return None  # the commands say what is wrong with the folder; the panel shows the rest


# --- one issue ------------------------------------------------------------------------------------

class Work:
    def __init__(self, a, issue, conf):
        self.root, self.project, self.issue, self.conf = a.root, a.project, str(issue), conf
        self.session, self.busy, self.asks = a.session, a.busy, a.asks
        self.agents = [x.split(":")[-1] for x in a.agents]
        self.began = time.time()
        self.folder = places.issue_dir(self.issue, self.root)
        self.notes_at = notes_file(self.project, self.issue)
        self.notes = read_json(self.notes_at) or {"issue": self.issue, "tasks": {}}
        self.notes.setdefault("tasks", {})
        self.says = self.notes.get("tracker") or {}
        self.place = place_of(self.root, self.issue)
        self.code = self.place.code or self.place.team if self.place else self.root  # where git knows the work's commits
        kept = view.where.record(self.place) if self.place else {}
        self.branch = (kept.get("branch") or "") if self.place else git(self.root, "branch", "--show-current").strip()
        self.commits = kept.get("commits") or []
        self.given = approvals.read(os.path.join(self.root, self.folder)) or []
        try:
            todo, plan = (os.path.join(self.root, f(self.root, issue_dir=self.folder)) for f in (tasklist.todo_of, tasklist.plan_of))
            self.has_plan = os.path.exists(plan)
            self.items = [i for i in tasklist.load(todo, plan if self.has_plan else None)["items"] if tasklist.is_of(i, self.place and self.place.repository)]
        except OSError:
            self.items = []
        self.kind = "bug" if self.says.get("kind") == "bug" or not self.says and self.branch.startswith("fix/") else "feature"
        self.depth_typed, self.active = None, None

    def own(self, *names):
        """A command's own file, of this session's repository where the code is in several (_shared/where.py)."""
        return view.where.mine(os.path.join(places.path("context", self.root, issue_dir=self.folder), *names), self.root)

    def answer(self, *args):
        ran = subprocess.run(["git", "-C", self.code] + list(args), capture_output=True, text=True)
        return ran.returncode, ran.stdout

    def yes_at(self, command):
        return max([seconds(g["at"]) or 0 for g in self.given if g["command"].lstrip("/") == command] or [0]) or None

    def recorded(self, command):
        """When a command's run left its record, or the person's yes, although its working folder is gone; else None."""
        if command == "merge-work":
            return self.merged() or None
        if command == "shape-work" and self.has_plan:
            return self.yes_at(command) or time_of(os.path.join(self.root, tasklist.plan_of(self.root, issue_dir=self.folder)))
        records = glob.glob(os.path.join(self.root, places.path("evidence", self.root, issue_dir=self.folder), command + "-[0-9]*.md"))
        return self.yes_at(command) or max([time_of(r) for r in records] or [0]) or None

    def merged(self):
        pr = self.says.get("pr") or {}
        kept = read_json(os.path.join(self.root, self.own("merge-work", "merge.json"))) or {}
        return self.says.get("at", time.time()) if pr.get("state") == "merged" or kept.get("merged") else 0

    # all of it

    def read(self):
        conf, kind = self.conf, self.conf["kinds"][self.kind]
        parts = {}
        for command, c in conf["commands"].items():
            parts[command] = Part(self, command, c)
        typed = [p for p in parts.values() if p.has_run]
        self.depth_typed = next((p.run.data.get("depth") for p in sorted(typed, key=lambda p: -p.run.data["started"]) if p.run.data.get("depth")), None)
        if self.depth_typed:
            parts = {c: p if p.has_run else Part(self, c, p.conf) for c, p in parts.items()}
        found = self.found_by_the_fix(parts)
        kind = dict(kind, **found.get("kind", {}))
        open_ones = [p for p in parts.values() if p.has_run and not p.is_closed and not p.is_stopped and p.is_mine and not (found and p.command == "fix-work")]
        self.active = max(open_ones, key=lambda p: p.run.data["started"]) if open_ones else None
        tasks = []
        for command, part in parts.items():
            tasks += self.of_command(command, part, kind)
        cause = next((t for t in tasks if t["id"] == "fix-work/analysis"), None)
        if cause and "cause" in found:
            cause.update(found["cause"])
        # a run whose every task is done has ended, also when the setting for run records is off and nothing says so
        if self.active and not self.agents and all(t["state"] in ("done", "out") for t in tasks if t["command"] == self.active.command):
            self.active = None
        tasks = self.extras(tasks, kind)
        self.held(tasks)
        self.hand(tasks)
        self.changed_since(tasks, parts)
        phases = self.phases(tasks, kind)
        if (self.notes.get("phase") or {}).get("at", 0) < max([p.run.data["started"] for p in parts.values() if p.has_run] or [0]):
            self.notes.pop("phase", None)  # a command typed later says where the work is
        now, named = (found["phase"], "work") if found.get("phase") and not self.active and not self.notes.get("phase") else self.phase_now(phases, tasks, kind)
        self.times(tasks)
        here = next(p for p in phases if p["id"] == now)
        for p in phases:  # the work stands in one phase, also between two commands
            if p is here and p["state"] == "planned":
                p["state"] = "doing"
            elif p is not here and p["state"] == "doing" and not any(t["state"] == "doing" for t in p["tasks"]):
                p["state"] = "planned"
        self.notes.update(kind=self.kind, now=now, phases={p["id"]: p["state"] for p in phases}, title=self.says.get("title"))
        self.notes["summary"] = {"phase": here["name"], "done": here["done"], "total": here["total"], "yours": sum(p["yours"] for p in phases)}
        # a number nobody has confirmed gets no folder: where issues are files, that folder would make it one
        if self.says.get("title") or any(os.path.isdir(os.path.join(at, places.issue_dir(self.issue, at))) for at in (self.root, self.project)):
            keep(self.notes_at, self.notes)
            os.utime(self.notes_at, (self.began, self.began))  # what changes while this look goes on is newer than it
        runs = [t for p in phases for t in p["tasks"] if t["state"] == "doing"] if self.busy or self.agents else []
        return {"number": self.issue, "id": shown(self.issue), "title": self.says.get("title") or "", "kind": self.kind, **({"notes_at": self.notes_at} if self.place else {}), "now": now, "named_by": named,
                "phases": phases, "running": "/" + self.active.command if self.active else "", "tasks_now": [t["id"] for t in runs],
                "next": self.next(phases, parts, found.get("next")), "is_clear": bool(self.active or any(p.has_run for p in parts.values()) or self.given or self.items),
                "asked_tracker": self.says.get("at"), "problem": self.says.get("problem")}

    def found_by_the_fix(self, parts):
        """What /fix-work found instead of a fix: a need nobody wrote down goes back to Spec, a design that has to change to Design, and
        the rest waits for the person. It holds until that was done, or until the fix is tried again."""
        part = parts["fix-work"]
        analysis = read_json(os.path.join(part.w, "analysis.json")) if part.has_run and not part.is_closed and part.check.fresh("<W>/analysis.json") else None
        outcome, stop = (analysis or {}).get("outcome"), (analysis or {}).get("stop") or {}
        started = part.run.data["started"]
        if outcome == "new_need" and (self.yes_at("specify-product") or 0) < started:
            says = "It is a new need, not a defect: %s" % sentence(analysis.get("new_need"), 200)
            return {"kind": {"not_needed": ["design"]}, "phase": "spec", "next": ("specify-product", "the fix found a need that no page of the model says"),
                    "cause": {"state": "done", "detail": says}}
        if outcome == "needs_design" and (self.yes_at("design-tech") or 0) < started:
            return {"kind": {"not_needed": ["spec"]}, "phase": "design", "next": ("design-tech", "the fix needs a change of the design"),
                    "cause": {"state": "done", "detail": sentence(stop.get("reason") or "The fix needs a change of the design.", 200)}}
        if outcome in ("cannot_reproduce", "needs_decision"):
            return {"cause": {"state": "yours", "question": sentence(stop.get("question") or stop.get("reason") or "The analyst needs your answer in the chat.", 200)}}
        return {"cause": {"state": "done"}} if outcome in ("new_need", "needs_design") else {}  # that was done since: the fix starts anew

    def of_command(self, command, part, kind):
        kept = [t for t in self.notes["tasks"].values() if t.get("command") == command]
        at = self.recorded(command)
        if part.has_run:
            made = part.tasks()
            if command == "build-work" and part.is_closed and any(t["state"] == "planned" for t in made if t.get("kind") == "task"):
                made = [dict(t, state="planned") if t["id"] == "build-work/bar" else t for t in made]  # an earlier run's; more is to be built
            return made
        if kept and any(t.get("state") == "done" for t in kept) and command != "build-work":
            return [dict(t) for t in kept]
        if command in kind["leaves_out"] and not at and not (command == "build-work" and self.items):
            return []
        made = part.tasks()
        if command == "build-work":
            return made
        return [dict(t, state="done", ended=self.yes_at(command) if t["id"].endswith("/stop") else at) if at else t for t in made if t["state"] != "out"]

    def extras(self, tasks, kind):
        def make(ident, state, who, **more):
            conf = self.conf["extra"][ident]
            return dict({"id": ident, "name": conf["name"], "phase": conf["phase"], "part": conf.get("part", ""), "command": "", "state": state, "who": who}, **more)
        is_there = not self.says.get("problem")
        out = [make("issue", "done" if is_there else "planned", YOURS, proof="the issue, in the project's tracker")]
        for t in tasks:
            if t["id"].startswith("shape-work/") and not any(x["id"] == "branch" for x in out):
                has = bool(self.branch) if self.place else bool(re.search(r"(?:^|/)%s-" % re.escape(self.issue), self.branch)) or bool(git(self.root, "branch", "-a", "--list", "*/%s-*" % self.issue).strip())
                out.append(make("branch", "done" if has else "planned", SCRIPT, proof="a branch with the issue's number"))
            out.append(t)
        fixes = [n for n, t in enumerate(out) if t["command"] == "fix-work"]
        if fixes:
            done = all(out[n]["state"] in ("done", "out") for n in fixes)
            head = (read_json(os.path.join(self.root, self.own("fix-work", "run.json"))) or {}).get("head")
            span = self.commits[-1:] if self.place else ["%s..HEAD" % head] if head else []
            at = git(self.code, "log", "-1", "--format=%ct", *span).strip() if span and done else ""
            has = bool(at) or done and not head and not self.place
            state = "done" if has else "later" if any(out[n]["state"] in ("yours", "later") for n in fixes) else "planned"
            out.insert(fixes[-1] + 1, make("commit-fix", state, SCRIPT, proof="the fix's commit", **({"ended": float(at)} if at else {})))
        ship = make("ship", "done" if self.notes.get("shipped") else "planned", YOURS, proof="you say so: no command ships yet",
                    **({"ended": self.notes["shipped"]} if self.notes.get("shipped") else {}))
        at = next((n for n, t in enumerate(out) if t["phase"] == "run"), len(out))
        return out[:at] + [ship] + out[at:]

    def held(self, tasks):
        """Another issue has to land first: the list of the project's work says so."""
        folder = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "work-tracker")
        data = read_json(os.path.join(folder, re.sub(r"[^A-Za-z0-9]+", "-", self.project) + ".json")) or {}
        if os.path.realpath(data.get("project") or self.project) != os.path.realpath(self.project):
            return  # the list of another folder with almost the same name
        parent = (data.get("under") or {}).get(self.issue)
        first = next((t for t in tasks if t["phase"] == "code" and t["state"] == "planned"), None)
        if parent and first and not self.active:
            why = str((data.get("why") or {}).get(self.issue) or "")
            first.update(state="held", waits=[shown(parent)], detail="Needs %s on main%s" % (shown(parent), ": " + why if why else ""))

    def of_active(self, role):
        """Is this reviewer a step of the command that runs? Then that step shows it."""
        return bool(self.active) and any(role in rc.as_list(s.get("agent")) for s in self.active.check.steps)

    def hand(self, tasks):
        """The tasks Claude wrote down for work no command does. They stay in the notes when Claude Code drops them."""
        phase = self.notes.get("phase") or {}
        kept = self.notes.setdefault("hand", {})
        if not self.active:
            for t in loose_tasks(self.session, set(), self.notes.get("before") or []):
                old = kept.get(t["key"], {})
                kept[t["key"]] = dict({"phase": phase.get("id")}, **old, name=t["name"], state=t["state"])
        for role in REVIEWERS:  # a review the session started itself: it is a task of its own, and it ends when its reviewer does
            key, runs = "review-" + role, role in self.agents
            if runs and not self.of_active(role) and kept.get(key, {}).get("state") != "doing":
                kept[key] = {"phase": phase.get("id") or "code", "name": "Review: " + role.replace("-", " "), "state": "doing", "since": time.time()}
            elif key in kept and not runs and kept[key]["state"] == "doing":
                kept[key].update(state="done", ended=time.time())
        for key, t in kept.items():
            if key.startswith("review-"):
                tasks.append({"id": "hand/" + key, "name": t["name"], "phase": t["phase"], "part": "Review", "command": "", "state": t["state"], "who": "a fresh reviewer",
                              "since": t["since"], "ended": t.get("ended"), "proof": "its reviewer has ended"})
                continue
            tasks.append({"id": "hand/" + key, "name": t["name"], "phase": t.get("phase") or phase.get("id") or self.conf["kinds"][self.kind]["starts"],
                          "part": "By hand", "command": "", "state": t["state"], "who": "Claude", "proof": "Claude's own task list"})

    def changed_since(self, tasks, parts):
        """Design and Code are to be checked again when what they were made from changed after their yes."""
        def last(*commands):
            at = [self.yes_at(c) or 0 for c in commands]
            at += [parts[c].run.data["started"] for c in commands if parts[c].has_run and not parts[c].is_closed]
            return max(at)
        spec = self.notes["spec_at"] = max(last("specify-product"), self.notes.get("spec_at") or 0)
        edited = [time_of(os.path.join(self.root, l[3:].strip('"'))) for l in git(self.root, "status", "--porcelain", "--", places.path("product", self.root, issue_dir=self.folder)).splitlines()]
        if any(self.yes_at(c) for c in ("design-tech", "design-ux", "shape-work")):
            spec = self.notes["spec_at"] = max([spec] + edited)
        design = last("design-ux", "design-tech")
        if self.merged():
            return
        for t in tasks:
            made = self.yes_at(t["command"]) if t["command"] in ("design-ux", "design-tech", "shape-work") else self.yes_at("shape-work") if t["command"] == "build-work" else None
            source = max(spec, design) if t["phase"] == "code" else spec
            if t["state"] == "done" and made and source > made + rc.SLACK:
                t.update(state="again", detail="What it was made from changed after it was done.")

    def phases(self, tasks, kind):
        out, merged = [], self.merged()
        for conf in self.conf["phases"]:
            mine = [t for t in tasks if t["phase"] == conf["id"]]
            if conf["id"] in kind["not_needed"] and all(t["state"] in ("planned", "out") or t["id"].startswith("hand/") for t in mine):
                mine = [t for t in mine if t["id"].startswith("hand/")]  # this kind of work skips it, but for what is done by hand
            if conf["id"] == "code" and merged:
                for t in mine:
                    if t["state"] not in ("done", "out"):
                        t.update(state="out", detail="never ticked" if t.get("kind") else "it left no record, and the work is merged")
            count = [t for t in mine if t["state"] != "out"]
            p = {"id": conf["id"], "name": conf["name"], "says": conf["says"], "tasks": mine, "total": len(count), "done": sum(t["state"] == "done" for t in count),
                 "yours": sum(t["state"] == "yours" for t in count), "note": ""}
            states = {t["state"] for t in count}
            began = states & {"done", "doing", "yours", "again", "later"} or any(t["id"].startswith("hand/") for t in mine)
            states -= {"done"} if not any(t["state"] == "done" and t["id"] not in ("issue", "branch") for t in mine) else set()
            if conf["id"] in kind["not_needed"] and not began:
                p.update(state="none", tasks=[], total=0)
            elif conf["id"] == "code" and merged or count and {t["state"] for t in count} == {"done"}:
                p["state"] = "done"
            else:
                p["state"] = next((s for s in ("yours", "doing", "held", "again") if s in states), "doing" if "done" in states and conf["id"] != "product" else "planned")
            build = [t for t in mine if t.get("kind") == "task"]
            if build:
                left = [t.get("size") for t in build if t["state"] not in ("done", "out") and t.get("size")]
                sizes = ", ".join("%d %s" % (left.count(s), s) for s in ("L", "M", "S", "XS") if s in left)
                p["note"] = "Build: %d of %d done%s" % (sum(t["state"] == "done" for t in build), len(build), ", left: " + sizes if sizes else "")
            out.append(p)
        # the design's last yes is the technical one: a product with no screens has no other
        design = next(p for p in out if p["id"] == "design")
        if self.recorded("design-tech") and design["state"] == "doing" and not self.active:
            design["state"] = "done"
            for t in design["tasks"]:
                if t["state"] == "planned":
                    t.update(state="out", detail="it left no record")
            design["total"] = design["done"]
        for n, p in enumerate(out):
            later = any(x["state"] == "done" or any(t["state"] in ("done", "doing", "yours") and not t["id"].startswith("hand/") for t in x["tasks"]) for x in out[n + 1:])
            if p["id"] == "product" and p["state"] != "yours" and later or p["id"] == "product" and self.kind == "bug" and p["tasks"][0]["state"] == "done":
                p["state"] = "done"
                for t in p["tasks"]:
                    if t["state"] == "planned":
                        t.update(state="out", detail="it left no record")
                p["total"] = p["done"]
            elif p["state"] == "planned" and any(x["state"] == "done" for x in out[n + 1:]) and not p["done"]:
                p.update(state="skipped", tasks=[], total=0)
        return out

    def phase_now(self, phases, tasks, kind):
        """(the phase the work is in, who says so)."""
        named = self.notes.get("phase") or {}
        if self.active and not named:
            lively = next((t for t in tasks if t["command"] == self.active.command and t["state"] in ("doing", "yours")), None)
            return (lively or {"phase": self.active.conf["phase"]})["phase"], "work"
        if named:
            return named["id"], named["by"]
        if not any(t["state"] in ("done", "doing", "yours") and t["id"] != "issue" for t in tasks):
            return kind["starts"], "kind"
        reached = max(n for n, p in enumerate(phases) if n == 0 or any(t["state"] in ("done", "doing", "yours", "again") and t["id"] != "branch" for t in p["tasks"]) or p["state"] == "done")
        return next((p["id"] for p in phases[reached:] if p["state"] not in ("done", "none", "skipped")), phases[-1]["id"]), "work"

    def times(self, tasks):
        """When each task started and ended stays, and so does every done one."""
        old, now = self.notes["tasks"], time.time()
        for t in tasks:
            was = old.get(t["id"], {})
            if t["state"] in ("doing", "yours"):
                t["since"] = was.get("since") if was.get("state") == t["state"] and was.get("since") else t.get("since") if t["id"].startswith("hand/review-") else now
            elif was.get("since"):
                t["since"] = was["since"]
            if t["state"] == "done" and not t.get("ended"):
                t["ended"] = was.get("ended") or (now if was.get("state") in ("doing", "yours") else None)
            for gone in ("agent", "tries", "free", "stays"):
                t.pop(gone, None)
        self.notes["tasks"] = {t["id"]: {k: t[k] for k in ("id", "name", "phase", "part", "command", "state", "who", "since", "ended", "size", "kind", "proof", "detail") if t.get(k)}
                               for t in tasks if not t["id"].startswith("hand/")}

    def next(self, phases, parts, found=None):
        """The command that fits next, or None while one runs."""
        if self.active:
            return None
        if found:
            return {"command": "/%s %s" % (found[0], shown(self.issue)), "why": found[1]}
        state = {p["id"]: p["state"] for p in phases}
        has = {c: bool(self.recorded(c) or parts[c].is_closed or parts[c].has_run and all(t["state"] in ("done", "out") for p in phases for t in p["tasks"] if t["command"] == c))
               for c in parts}
        say = lambda command, why: {"command": "/%s %s" % (command, shown(self.issue)), "why": why}  # noqa: E731
        if not self.merged():
            if self.kind == "bug" and not self.items:
                if not has["fix-work"]:
                    return say("fix-work", "the defect is reported and not fixed")
            elif not self.items:
                if state["spec"] not in ("done", "none", "skipped") and not has["specify-product"]:
                    return say("specify-product", "what it must do is not written yet")
                if not has["design-tech"]:
                    return say("design-tech", "the screens are there, and how to build it is not decided") if has["design-ux"] else \
                        say("design-ux", "the spec is approved and nothing is designed")
                return say("shape-work", "the design is approved and there is no plan")
        facts = {"has_plan": True, "open_tasks": sum(1 for i in self.items if i["kind"] == "task" and not i["done"]), "pr": self.says.get("pr"),
                 "validate": self.says.get("validate"), "not_checked": None, "learned": bool(self.says.get("learned") or has["learn-work"])}
        if self.merged() and not facts["pr"]:
            facts["pr"] = {"state": "merged"}
        command, why, row = view.next_command(facts)
        if row == "no pull request" and not self.items:
            why = "the fix is committed and has not landed"
        return say(command, why.split(";")[0]) if command else None  # the table gives more words than a panel has room for


def loose_tasks(session, seen, before):
    """The tasks in the session's own list, as Claude Code keeps it."""
    folder = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "tasks", session or "none")
    out = []
    for path in glob.glob(os.path.join(folder, "*.json")):
        t = read_json(path) or {}
        key = "%s-%s" % ((session or "")[:8], t.get("id"))
        if t.get("subject") and key not in seen and key not in before and t.get("status") != "deleted":
            state = {"completed": "done", "in_progress": "doing"}.get(t.get("status"), "planned")
            out.append({"key": key, "id": "hand/" + key, "name": sentence(t["subject"]), "state": state, "who": "Claude", "phase": "", "part": "", "command": "", "order": int(t["id"]) if str(t.get("id")).isdigit() else 0})
    return sorted(out, key=lambda t: t["order"])


# --- the verbs --------------------------------------------------------------------------------------

def ask(a, issue):
    """What only the tracker knows: the title, the kind, the pull request and the verdicts."""
    path = notes_file(a.project, issue)
    says = {"at": time.time()}
    try:
        config_file = os.path.join(a.project, ".garura", "core", "config.yaml")
        client = tracker.Tracker(tracker.read_config(config_file, a.project))
        found = client.view_issue(int(issue) if str(issue).isdigit() else issue)
        if not found:
            raise Wrong("%s was not found in %s, where this project's setting says its issues are." % (
                shown(issue), {"github": "GitHub", "gitlab": "GitLab", "local": "the files of this repository"}.get(client.issues_on, client.issues_on)))
        labels = [str(l).lower() for l in found.get("labels") or []]
        says.update(title=found["title"], state=found["state"], kind="bug" if str(found.get("type") or "").lower() == "bug" or {"bug", "defect"} & set(labels) else "feature")
        problems = []
        repo = view.Repo(a.root)
        repo.place = place_of(a.root, issue)
        seen = view.gather(repo, client, issue, None, git(a.root, "branch", "--show-current").strip() or None, problems, known=found,
                           config=tracker.parse_config(read_text(config_file)))
        says.update(pr=seen["facts"]["pr"], validate=seen["facts"]["validate"], learned=seen["facts"]["learned"])
    except Wrong as exc:
        says["problem"] = str(exc)
    except (tracker.HostError, tracker.Unsupported, ValueError, OSError, KeyError) as exc:
        says["problem"] = "The tracker could not be read: %s" % sentence(exc, 160)
    notes = read_json(path)
    if "title" not in says:
        if notes is None:
            return says  # an issue that is not there keeps nothing
        says = dict(notes.get("tracker") or {}, problem=says["problem"])  # what was read before stays
    notes = notes or {"issue": str(issue), "tasks": {}}
    notes["tracker"] = says
    keep(path, notes)
    return says


def name_phase(a, issue, conf):
    known = {p["name"].lower(): p["id"] for p in conf["phases"]}
    word = a.name.strip().lower()
    if word not in known:
        raise Wrong("\"%s\" is no phase. The phases are %s." % (a.name, ", ".join(p["name"] for p in conf["phases"])))
    path = notes_file(a.project, issue)
    notes = read_json(path) or {"issue": issue, "tasks": {}}
    old = notes.get("phase") or {}
    if a.by == "claude" and old.get("by") == "person":
        raise Wrong("The person named the phase themselves: %s. It stays." % old["id"].capitalize())
    notes["phase"] = {"id": known[word], "by": a.by, "at": time.time()}
    keep(path, notes)


def main(argv=None):
    p = argparse.ArgumentParser(description="An issue's work as phases and tasks.")
    p.add_argument("do", choices=("read", "ask", "phase", "shipped"))
    p.add_argument("--root", default=".")
    p.add_argument("--project")
    p.add_argument("--session", default=os.environ.get("CLAUDE_CODE_SESSION_ID", ""))
    p.add_argument("--named", default="")
    p.add_argument("--issue", nargs="*", default=[])
    p.add_argument("--agents", nargs="*", default=[])
    p.add_argument("--busy", action="store_true")
    p.add_argument("--asks", action="store_true")
    p.add_argument("--name", default="")
    p.add_argument("--by", choices=("person", "claude"), default="claude")
    a = p.parse_args(argv)
    a.root = git(a.root, "rev-parse", "--show-toplevel").strip() or os.path.realpath(a.root)
    common = git(a.root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    a.project = a.project or (common[:-len("/.git")] if common.endswith("/.git") else a.root)
    out, stood, asked = {"ok": True, "issues": [], "loose": [], "notes": []}, os.getcwd(), os.environ.get("CLAUDE_CODE_SESSION_ID")
    if a.session:  # the repository of a session is known by its id (_shared/where.py)
        os.environ["CLAUDE_CODE_SESSION_ID"] = a.session
    try:
        os.chdir(a.root)  # the commands' reader takes its paths from the project it stands in
        conf = yaml.safe_load(read_text(PHASES))
        issues = issues_of(a.root, a.session, a.named, a.issue)
        if a.do != "read" and not issues:
            raise Wrong("There is no issue yet. Give its number: /view-executor #14")
        for issue in issues:
            if a.do == "ask":
                out["issues"].append(dict(ask(a, issue), number=str(issue)))
            elif a.do == "phase":
                name_phase(a, issue, conf)
            elif a.do == "shipped":
                path = notes_file(a.project, issue)
                keep(path, dict(read_json(path) or {"issue": issue, "tasks": {}}, shipped=time.time()))
            else:
                out["issues"].append(Work(a, issue, conf).read())
        if a.do == "read" and not issues:
            out["loose"] = loose_tasks(a.session, set(), [])
    except (Wrong, rc.BadManifest, OSError) as exc:
        out = {"ok": False, "plain": str(exc), "issues": [], "loose": [], "notes": []}
    finally:
        os.chdir(stood)
        os.environ.pop("CLAUDE_CODE_SESSION_ID", None) if asked is None else os.environ.__setitem__("CLAUDE_CODE_SESSION_ID", asked)
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
