#!/usr/bin/env python3
"""What goes from one step of a command to the next: the JSON every sub-agent hands in, what a person settles because
of it, and what the run can prove about it afterwards (#1108, ADR 079).

A command whose reference/run.yaml has no `context` list works this way. It holds the workflow only; the work is done
by the role its `lead` block names, which collects its own context and uses its own skills:

    lead:
      role: tech-lead                  the agent that does the work
      job: design                      one of the jobs; `fix` is the other one it does
      work: [<product>, "<W>/input"]   what says what the work is
      task: ...                        what it does, in a line or two, for the brief
      cover: [...]                     in plain words, what the work needs to know about. Never a page
      writes: [{path, what}]           the files it leaves, named for the person
      check: scripts/x.py check ...    (may be left out) the command's own check of the work; next runs it each time
      tries: 3                         (may be left out) the rounds of fixes the check gets in a run; one when left out (TRIES)
      approved: scripts/x.py approve   (may be left out) the command's own script that marks the files after the last yes
      asks: reference/asking.md        (may be left out) how the lead asks a person, a file beside the manifest, in place of the
                                       tech lead's way of asking an architect; `never`: it asks nobody before the last page
      questions: <product>/QUESTIONS.md  (may be left out) the file the work keeps its open questions in. The lead puts every
                                       point a person must settle there, not in `ask`, and the last page shows them in full
      assumes: never                   (may be left out) the lead assumes nothing: what it hands in with `assumptions` is refused
      writes entries may add `how`, words after the link on the last page, and `always: true`, listed when it is there,
      also when this run did not change it
      page: scripts/x.py page ...      (may be left out) the command's own script that writes the last page, <W>/stop-draft.md, in
                                       place of the one made from what the lead handed in; the lead then hands in no `product` or `approve`
      approves: and its tasks          (may be left out) what the title of the last page says after the product; ", and how it is built"
      names: scripts/x.py named ...    (may be left out) the command's own script that names, part by part, what the last yes
                                       confirms: JSON {"approve": [lines under "What you approve"], "files": [{what, path}]}. With
                                       "analysis": true the page shows the run's analysis of the change (analysis.py), whole, and takes
                                       nothing from what the lead handed in; "questions" is then the file of the questions it asks

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/<command>):
    python3 handoff.py hand-in --command <name> --issue-dir <I> --role <role>    an agent's JSON, on standard input
    python3 handoff.py next    --command <name> --issue-dir <I> [--role <role>]  what comes after an agent ended
    python3 handoff.py fix     --command <name> --issue-dir <I> (--check <file> | --say "<the person's words>")
    python3 handoff.py page    --command <name> --issue-dir <I>                  the last page a person approves
    python3 handoff.py end     --command <name> --issue-dir <I> --role <role>    the role's job is finished, by the command's word

hand-in   the agent runs it. The JSON has one schema for every role (handoff-schema.json; how to fill it is in
          _shared/handing-in.md) and a word limit, for what goes from one agent to the next: what lands on a page a person reads
          is not counted (FOR_A_PERSON). A form that leaves out a choice, a conflict, a new decision or an answer
          from outside that the role was given is refused, with what to correct; it is kept, and --form hands the corrected
          file in. The script adds which files changed.
next      the command runs it when an agent ended, and does what `next` says:
            ask     a person must settle something: show the file `page` names, exactly as it is, and wait
            start   start the agent `agent` with the line in `prompt`, on `model` and at `effort`. With `wake`, the same agent did the
                    step before and its job is not finished: when it is still there it is sent that line instead, so that it need not
                    read everything again. An agent that handed in `done` is never woken: a new one starts, and gets files only (see
                    may_wake). Nor is one woken for a step that runs on another model.
            go-on   the next step of the command
          Without --role, for a run that is picked up again, it goes on from what nobody dealt with yet, such as a reviewer's
          findings, and else from the lead's finished work, also when another role handed in after it.
            stop    the agent could not work, or the work still fails its check after its one round of fixes; `plain` says why
          A command with no lead (build-work, fix-work) runs its own checks: `next` says what the role handed in (`ask`,
          `decisions`, `findings`, `changed`) and `wake`, whether that agent may be woken when its job needs it again. A
          role's `needs-person` is `ask` with its questions, and the command asks them as its own stop does. A job of the
          manifest marked `mid: true` is one step of a longer job (a builder's task): the agent writes its handoff and hands
          in `mid-job`, never `done`, and is woken for the next step as its `wake:` allows. Only the step that ends the job
          hands in `done`, and an agent that did is never woken. When the end of the job is the command's to know (the
          person's yes, the task's commit), `end` finishes it.
          When an agent's work is done, the lead's check runs first. It names every problem at once, and all of them go to one new
          lead, once in a run unless the lead block's `tries` says more rounds (TRIES); when the check still fails after that, the command stops and shows what fails.
          The lead's model is a setting for each step of its job, models.<role>-<step> (STEPS); a step with none runs on opus.
          With the person's stop off (human.<command>) what Phoenix context proposes is taken and nobody is asked. An
          answer from the model or the web is still asked for, and `why` says so.
fix       the line to start the lead with, to correct what a check or a person found
page      accepts the records of what was settled, and makes <W>/stop.md. With the stop off it makes none.
answer()  run_check.py stop --choices calls it with the person's words, and prints what `next` would. It tells the tool which
          answers from outside were approved and which refused. Nothing else may.
          What the person changes, and what they say about the questions (--remark), also goes to the tool as their correction, so
          that the context can learn from it. fix --say on a page that waits is the same for a page whose questions are wrong: nothing
          is settled, and the lead asks again.
on_yes()  run_check.py stop calls it after the last yes: the records are accepted, and the command's own script marks the files.

What an agent is handed is a file too: <W>/to-<role>-<n>.json, written by this script, with the person's answers, the
findings or the result of a check. <W>/handoffs.json holds every form, what was settled and by whom.

Python 3 with PyYAML.
"""
import argparse
import contextlib
import datetime
import fnmatch
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import approvals  # noqa: E402
import changed_files  # noqa: E402
import gather  # noqa: E402
import issue_id  # noqa: E402
import keep_note  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import stop_page  # noqa: E402

RESEARCH = ("tech-lead", "code-builder", "test-engineer")  # who decides or writes may look outside; who reviews may not
ASKS_FIRST = ("tech-lead",)  # a lead that may hand back what an architect settles before it writes anything; another lead does the whole work at once
UNSEEN = ("eval-engineer",)  # roles whose points for a person reach the person, and never another role: what they wrote stays hidden
SCHEMA = os.path.join(HERE, "handoff-schema.json")
PAGES = "choices"  # the pages a person settles things on: <W>/choices, <W>/choices-2, ...
MOST_RECORDS = 4
MOST_AREAS = 4  # technical areas in one round of questions
FOR_A_PERSON = ("ask", "assumptions", "product", "approve", "decisions", "findings", "earlier", "checks", "not_checked", "skipped")  # of a form: it lands on a page or a comment a person reads
RECORDS = ("back end", "data", "deployment and runtime", "front end", "sign-in and security")  # the areas that are hard to undo, the hardest first
AREA_OF = {"structure": "deployment and runtime", "where it runs": "deployment and runtime"}  # a choice of the context tool -> the area of architecture it is part of
MOST_LEARNED = 2
FIX = "fix"
CALL = re.compile(r"context\.py[\"']?\s+(rule\s+[a-z]+|[a-z][a-z-]*)")
PART = re.compile(r"c(?:\d+|%s)-[0-9a-f]{12}$" % issue_id.KEY)  # the id of a part the context tool gave
MAY_CALL = {"offers", "have", "ask", "gaps", "answer", "rule draft", "rule-draft"}
A_PERSONS = re.compile(r"--source[= ]+[\"']?person|\"source\"\s*:\s*\"person\"")
PLACE = re.compile(r"\b(EU|EEA|UK|USA?|Europe\w*|[Cc]ountr(?:y|ies)|[Rr]egion\w*|[Jj]urisdiction|[Tt]ime ?zone)\b|\b(?:is|are|sits|based|located) in (?:the )?([A-Z][\w-]+)")
HINT = re.compile(r"[€$£¥₹]|\+\d{1,3}\b|(?i:\b(?:euros?|EUR|dollars?|USD|GBP|pounds?|yen|rupees?|currency|prices? in|language|English|German|French|Spanish|Italian|Dutch|"
                  r"Portuguese|Polish|Hindi|phone (?:number )?format|dialling code|country code)\b)")
NO_COUNTRY = "a currency, a language or a phone format is no country"
# a proposal that hands the question back: it asks, it tells the person to give the answer, or it puts the answer off
ASKS_BACK = re.compile(r"\?|^\W*(?:please\s+)?(?:tell|give|let us know|send|confirm|provide|specify|ask)\b|"
                       r"\b(?:once|when|after|until)\s+(?:it|that|this|they|the \w+)\s+(?:is|are|gets?)\s+(?:known|chosen|decided|confirmed|given|named|picked)\b|"
                       r"\b(?:to be|yet to be)\s+(?:decided|confirmed|chosen|named|known|agreed)\b|\bTB[DC]\b|\bwaits? for (?:the|your|a|an) \w+", re.I)
RECORD_WORDS = re.compile(r"\b(?:decision )?records?\b|\bADRs?\b", re.I)
ROLE = re.compile(r"--role[= ]+[\"']?([a-z][\w-]*)|\"role\"\s*:\s*\"([\w-]+)\"")


class Wrong(gather.BadGather):
    """Something the one who called can put right."""


def asks(manifest):
    """Do the roles of this command collect their own context? A command that still has its list of pages does not."""
    return isinstance(manifest, dict) and "context" not in manifest


def lead_of(manifest):
    return (manifest.get("lead") or None) if asks(manifest) else None


def lead_problems(manifest):
    said = manifest.get("lead")
    if said is None:
        return []
    if "context" in manifest:
        return ["it has a context list and a lead: a command works one way or the other"]
    need, known = {"role", "job", "work", "task", "cover", "writes"}, {"approved", "check", "tries", "asks", "questions", "page", "approves", "names", "ways", "assumes"}
    if not isinstance(said, dict) or set(said) - need - known or not all(said.get(k) for k in need):
        return ["its lead needs %s, with approved, check, tries, asks, questions, page, approves, names, ways and assumes beside them, and nothing else" % ", ".join(sorted(need))]
    return []


def asking(run):
    """How the lead asks a person: None for the tech lead's way (ARCHITECT), "never" when it asks nobody before the last page,
    else the text of the command's own file that says how."""
    said = (lead_of(run.manifest()) or {}).get("asks")
    if not said or said == "never":
        return said or None
    return read_text(os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", said)).strip()


def asks_a_person(run, role):
    """May the role hand in needs-person? Who decides or writes may, and the lead of a command whose lead block says how it asks."""
    try:
        lead = lead_of(run.manifest()) or {}
    except Exception:  # noqa: BLE001 - a brief of a command with no manifest of this kind has no lead of its own
        lead = {}
    if role == lead.get("role") and lead.get("asks"):
        return lead["asks"] != "never"
    return role in RESEARCH


def may_research(run, role):
    """May the role look outside for what nothing answers? Not the lead of a command that asks nobody: its work rests on what it was given."""
    lead = lead_or_none(run) or {}
    return role in RESEARCH and not (role == lead.get("role") and lead.get("asks") == "never")


# --- the state ----------------------------------------------------------------------------------

def file_of(run):
    return os.path.join(run.root, run.work, "handoffs.json")


def read(run):
    try:
        with open(file_of(run), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"forms": [], "settled": [], "pages": 0}


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def save(run, state):
    write_json(file_of(run), state)


def forget(run):
    """A new run starts with nothing handed over."""
    base = os.path.join(run.root, run.work)
    for path in [file_of(run), os.path.join(base, "handed-in"), *glob.glob(os.path.join(base, PAGES + "*")), *glob.glob(os.path.join(base, "to-*.json")), *glob.glob(os.path.join(base, "*", "handoff.md"))]:
        if os.path.isdir(path):
            shutil.rmtree(path)
        elif os.path.exists(path):
            os.remove(path)


def tool(run, command, **request):
    issue = gather.issue_of(run)
    if issue is not None and command in ("ask", "have", "answer", "used"):
        request["issue"] = issue
    return gather.ask(run.root, command, request)


literal = stop_page.literal  # an agent's or a person's words, as a page shows them


def text_of(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()


def same(text):
    return text_of(text).lower()


def seconds_of(stamp):
    return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


def given(run, role):
    """What the role was given in this run, oldest first; all it ever was given for this issue when this run only looked at what it had."""
    held = tool(run, "have", role=role)["held"]
    return [r for r in held if seconds_of(r["at"]) + 1 >= (run.data.get("started") or 0)] or held


def outside(run, role=None):
    """The answers from outside that were handed over for this piece of work: {id: {question, answer, source, state, role, links, at}}."""
    issue, out = gather.issue_of(run), {}
    for u in tool(run, "updates")["updates"]:
        if u["issue"] == issue and u["draft_source"] in ("web", "model") and "\n## Answer\n" in u["draft"] and role in (None, u["requested_by"]):
            said = u["draft"].split("\n## Answer\n", 1)[1]
            where = re.search(r"\n\n(?:Source, opened|No source was opened)", said)
            out[u["id"]] = {"question": u["missing"], "answer": said[:where.start()].strip() if where else said.strip(), "source": u["draft_source"], "role": u["requested_by"],
                            "at": u["requested_at"], "state": {"applied": "approved", "approved": "approved", "rejected": "refused"}.get(u["status"], "waiting"),
                            "links": re.findall(r"https?://\S+", said[where.start():]) if where else []}
    return out


def last_form(state, role=None, unused=False):
    for form in reversed(state["forms"]):
        if role in (None, form["role"]):
            return form if not (unused and form.get("used")) else None
    return None


def finished(form):
    """Did the form end its role's job? `done` does, and so does the command's `end`; `mid-job` and `needs-person` do not."""
    return form["status"] == "done" or bool(form.get("ended"))


def jobs_of(run):
    try:
        return run.manifest().get("jobs") or {}
    except Exception:  # noqa: BLE001 - a brief of a command with no manifest of this kind has no jobs
        return {}


def mid_step(run, job):
    """Is this job of the manifest one step of the role's longer job, after which the same agent goes on (`mid: true`)?"""
    said = jobs_of(run).get(job)
    return isinstance(said, dict) and said.get("mid") is True


def end_all(run):
    """The end of a task: every role's job of it is finished, so the next task starts new agents. Returns the roles it ended."""
    state, ended = read(run), []
    for form in reversed(state["forms"]):
        if form["role"] not in ended and form is last_form(state, form["role"]):
            if not finished(form):
                form["ended"] = time.time()
                if isinstance(form.get("next"), dict):
                    form["next"]["wake"] = False
            ended.append(form["role"])
    if state["forms"]:
        save(run, state)
    return ended


def end(run, role):
    """The command says the role's job is finished: its agent is never woken again, and the next one starts new, from files."""
    state = read(run)
    last = last_form(state, role)
    if last is None:
        return {"ok": True, "ended": None, "plain": "The %s handed nothing in, so it has no job to end." % role.replace("-", " ")}
    last["ended"] = time.time()
    if isinstance(last.get("next"), dict):
        last["next"]["wake"] = False
    save(run, state)
    return {"ok": True, "ended": role, "plain": "The %s's job is finished: a new one starts next time." % role.replace("-", " ")}


# --- what an agent is told -------------------------------------------------------------------------

def shown_place(run, name):
    """A shared file as the project names it: where the install laid it, or beside this script."""
    here = next((p for p in (os.path.join(HERE, name), os.path.join(HERE, "..", "..", "skills", "_shared", name)) if os.path.isfile(p)), os.path.join(HERE, name))
    full, root = os.path.realpath(here), os.path.realpath(run.root) + os.sep
    return full[len(root):] if full.startswith(root) else ".claude/skills/_shared/" + name


BUILT_WITH = ("package.json", "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "Gemfile", "composer.json", "pom.xml", "build.gradle",
              "build.gradle.kts", "Dockerfile")


def profile(run):
    """What the repository says the project is built with: what the command's first script found, else the names of the files that say it."""
    try:
        with open(os.path.join(run.root, run.work, "detected.json"), encoding="utf-8") as fh:
            found = {k: v for k, v in json.load(fh).items() if v}
        return "What a script found in the repository: %s." % json.dumps(found)
    except (OSError, ValueError):
        found = [p for p in BUILT_WITH if os.path.isfile(os.path.join(run.root, p))]
        return "These files of the repository say what it is built with: %s." % ", ".join(found) if found else "No file of the repository says what it is built with."


def words(run, agent, job):
    """The part of every brief that says how the agent learns what it must know, and how it hands its work in."""
    issue = gather.issue_of(run)
    flag = " --issue %s" % issue if issue is not None else ""
    step_job = job  # the job's name in the manifest
    job = job if job != FIX or lead_or_none(run) else "fix the code"  # only a lead's fix starts from what is wrong; a builder's `fix` is its own job
    first = ("Collect what you must know yourself. Read `%s` and `%s` before you start." % (shown_place(run, "collecting-context.md"), shown_place(run, "handing-in.md")) if job != FIX else
             "You start fresh: no conversation reaches you, only files. Read `%s`, the file that names what is wrong, and `to-%s-decided.json`, which holds what the person decided "
             "and what was handed in before. Read only the lines of the work each point needs. What the context gave your role for this work, `have` shows; "
             "ask only for what a point cannot be put right without." % (shown_place(run, "handing-in.md"), agent))
    lines = [first, "",
             "- Your role is `%s`; ask in no other." % agent,
             "- %s" % profile(run),
             "- You %s research what nothing answers." % ("may" if may_research(run, agent) else "may not"),
             *(["- Before each `needs-person`, write your handoff to `%s` for a new %s to go on from: what you did, what you know that no file holds, "
                "what you were about to do, which files matter; at most %d words." % (handoff_file(run, agent), agent.replace("-", " "), HANDOFF_WORDS)]
               if asks_a_person(run, agent) and job != FIX else []),
             *(["- This step is one part of your job, which goes on after it: write your handoff to `%s`, then hand in `mid-job`, never `done`. "
                "You may be woken for the next step." % handoff_file(run, agent)] if mid_step(run, step_job) else
               ["- This step ends your job: hand in `done`. Nobody wakes you after it."] if not lead_or_none(run) and step_job in jobs_of(run) else []),
             *(["- Before you hand in `done`, run `%s`: it names every problem at once. Put all of them right in one pass, keeping every heading and table "
                "row it reads, and run it again. What still fails after you hand in goes to one new %s, %s, then to a person."
                % (check_line(run, agent), agent.replace("-", " "), times(tries_of(run.manifest())))] if check_line(run, agent) else []),
             "- Your commands, and no other of the context tool:", "", "```"]
    for name in ("have", "offers", "ask") + (("answer",) if may_research(run, agent) else ()) + ("rule draft",):
        lines.append("python3 %s %s --role %s%s" % (gather.TOOL, name + ("" if name in ("offers", "rule draft") else flag), agent, " ..." if name in ("ask", "answer", "rule draft") else ""))
    return "\n".join(lines + [HAND_IN % (shown_place(run, "handoff.py"), run.command, run.dir, agent), "```"])


HAND_IN = "python3 %s hand-in --command %s --issue-dir %s --role %s <<'JSON'"  # agent_brief.py adds --brief, so that two agents of one role are told apart


def lead_or_none(run):
    try:
        return lead_of(run.manifest())
    except Exception:  # noqa: BLE001 - a brief of a command with no manifest of this kind has no lead
        return None


def check_line(run, agent):
    """The command that runs the lead block's check, as the lead types it from the project's root; None for another agent, or when there is no check."""
    try:
        lead = lead_of(run.manifest()) or {}
    except Exception:  # noqa: BLE001 - a brief of a command with no manifest of this kind has no check to run
        return None
    script, _, rest = run.fill(lead.get("check") or "").partition(" ") if agent == lead.get("role") else ("", "", "")
    if not script:
        return None
    full, root = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", script)), os.path.realpath(run.root) + os.sep
    shown = full[len(root):] if full.startswith(root) else ".claude/skills/%s/%s" % (run.command, script)
    return "python3 %s %s" % (shown, rest)


def start_line(run, job, say, more=(), step=None):
    """{"agent", "prompt", "model", "effort"}: how the command starts its lead; the brief is written by agent_brief.py. {} when there is no work."""
    import agent_brief
    lead = lead_of(run.manifest())
    work = [run.fill(w) for w in lead["work"] if os.path.exists(os.path.join(run.root, run.fill(w)))]
    if not work:
        return {}
    ways = lead.get("ways") or {}  # what holds in every job of a way of working, and what holds in every fix
    say = "\n\n".join([read_text(os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", ways[w])).strip()
                       for w in (mode_of(run), job) if w in ways] + [say])
    args = argparse.Namespace(agent=lead["role"], job=job, run=run.work, input=["what the work is=" + w for w in work] + ["%s=%s" % m for m in more], text=None, say=[say],
                              plain=None, task=None, plan=None, base=None, limits=agent_brief.LIMITS, manifest=run.manifest_file)
    out = agent_brief.write_brief(args, run.root)
    if not out["ok"]:
        raise Wrong(out["plain"])
    step = step or (FIX if job == FIX else "design")
    return {"agent": lead["role"], "prompt": out["prompt"], "model": model_of(run, lead["role"], step), "step": step, **({"effort": out["effort"]} if out.get("effort") else {})}


LAST_PAGE = ("Hand in `done` with `decisions`, every point a person must still settle in `ask` (each with the answer you propose), `notes` for the builder, "
             "and `product`, `approve` and `assumptions` for the last page.")


def last_words(run):
    """What the lead hands in at the end. A lead whose work keeps its own questions puts them there, and leaves `ask` out."""
    lead = lead_of(run.manifest()) or {}
    kept = lead.get("questions")
    if lead.get("assumes") == "never":
        return ("Hand in `done` with `decisions`, `notes` for whoever works on it next, and `product` and `approve` for the last page. You assume nothing, so "
                "leave `assumptions` out: what no source says, and changes what gets built, stands as a question in `%s`, with an answer only when something backs it. "
                "The last page shows the questions from there: leave `ask` out." % kept)
    if not kept:
        return LAST_PAGE
    return ("Hand in `done` with `decisions`, `notes` for whoever works on it next, and `product`, `approve` and `assumptions` for the last page. "
            "Every point a person must still settle stands in `%s`, each with the answer you propose, and the last page shows them from there: "
            "leave `ask` out." % kept)


def mode_of(run):
    try:
        with open(os.path.join(run.root, run.status_file), encoding="utf-8") as fh:
            return json.load(fh).get("mode")
    except (OSError, ValueError, AttributeError):
        return None


def way_asked(run):
    """The way of working the person asked for when they started the command (run_check.py start --mode), in a line; '' when none."""
    mode = mode_of(run)
    return "The person asked for this way of working: %s." % mode if mode else ""


# How the lead asks an architect: only the step that asks needs it, so it stands in that step's brief and in no page every step reads
ARCHITECT = (
    "**How to ask an architect,** with `needs-person`: one entry for each open area that is hard to undo, as one engineer to another, in the exact "
    "terms of the field, with an engineer's reason: the facts of the product and what follows from them for load, data, team, releases, security or "
    "running it. One round holds at most four areas; with more open, ask those hardest to undo and decide the others in "
    "your work. Write whole sentences that somebody understands at first reading, and never drop a sub-question or a real alternative.\n\n"
    "`{\"decides\": \"<area>\", \"decide\": [{\"what\": \"<sub-question>\", \"take\": \"<the answer>\"}], \"recommend\": \"<the whole "
    "area>\", \"because\": \"<whole sentences>\", \"rejected\": [{\"name\": \"<a real alternative>\", \"id\": \"<its id>\", "
    "\"why\": \"<why it lost>\"}], \"revisit\": \"<the change that reopens it>\", \"ids\": [\"<the id of each option you recommend>\"]}`\n\n"
    "`decides` is one of: front end (rendering, the shape of the app, whether search engines must find it, how many front ends, framework, how it is "
    "built and served); back end (language and framework, how the code is structured, the style of its interfaces, background work); data (the kind of "
    "store, who owns which data, consistency where two people change the same thing, migration, retention, backup); deployment and runtime (how the "
    "system is divided, how many deployables, where it runs, managed or self-run, environments, releases; the context's choices `structure` and `where "
    "it runs` belong here); sign-in and security (who proves who they are and how, sessions, who may do what, secrets, what the law asks for this data); "
    "operations (what must be seen while it runs, who reacts, how it recovers, which outside services it depends on); or other. `decide` holds every "
    "sub-question the area has for this product, also those no option of the context names, and `rejected` what an architect would really weigh, not "
    "only what the context listed. The options are the context's and the judgement is yours: never recommend or reject as if the context had said so.")


def first_start(run):
    lead, how = lead_of(run.manifest()), asking(run)
    mode = way_asked(run)
    head = [run.fill(lead["task"])] + (["", mode] if mode else []) + ["", "What you need to know covers at least:", ""] + ["- " + c for c in lead["cover"]]
    if not lead.get("asks") and lead["role"] not in ASKS_FIRST or how == "never" and lead.get("page"):
        return start_line(run, lead["job"], "\n".join(head + ["", "Do the whole work now. " + last_page_words(run)]), step="design")
    end = (["", "Ask no person before the end: do the whole work now. " + last_words(run)] if how == "never" else [
        "", "When a person must settle something first, hand in `needs-person` and write nothing. When nothing needs a person, do the whole work now. " + last_words(run),
        "", how or ARCHITECT])
    return start_line(run, lead["job"], "\n".join(head + end), step="ask")


def last_page_words(run):
    """What the lead hands in at the end: for the page made from it, or, when the command's own script makes the page, the rest."""
    if not lead_of(run.manifest()).get("page"):
        return last_words(run)
    return ("Hand in `done` with `decisions`, every point a person must still settle in `ask` (each with the "
            "answer you propose), and `notes` for whoever comes next.")


def strings_of(value):
    if isinstance(value, dict):
        return [t for v in value.values() for t in strings_of(v)]
    return [t for v in value for t in strings_of(v)] if isinstance(value, list) else [str(value)] if value is not None else []


def hand_over(run, state, what, who, job=None):
    """Write the file an agent is started with, and return its path. Words that name a file the lead may not open are refused:
    the agent would open it (Wrong). What it may open hangs on the `job` it is started for; the lead's first one when left out."""
    import agent_brief
    lead = lead_of(run.manifest())
    role = lead["role"]
    limits = agent_brief.Limits(role, agent_brief.read_limits(), run.root, job=job or lead["job"])
    refused = agent_brief.refusals(limits, [], strings_of(what))
    if refused:
        path = refused[0]["what"]
        raise Wrong("Nothing was handed over: the words name %s, and %s never receives %s. Hand over the words, never the file."
                    % (path, role, limits.why(path)))
    path = os.path.join(run.work, "to-%s-%d.json" % (role, 1 + len(glob.glob(os.path.join(run.root, run.work, "to-%s-[0-9]*.json" % role)))))
    write_json(os.path.join(run.root, path), dict({"from": who}, **what))
    return path


HANDOFF_WORDS = 500
# the steps of a thinking role's job, each with a model of its own: models.<role>-<step> in the config, else DEFAULT_MODEL. An older
# config's models.writer or models.think names no step of any role.
STEPS = ("ask", "design", "fix")  # ask: collect, and hand back what a person must settle; design: decide and write it all; fix: put right what was found
DEFAULT_MODEL = "opus"


def model_of(run, role, step):
    import settings
    said = (settings.config_of(run.root).get("models") or {}).get("%s-%s" % (role, step))
    return str(said).strip() if isinstance(said, str) and said.strip() else DEFAULT_MODEL


def handoff_file(run, role):
    """The handoff an agent writes to itself each time it hands back in the middle of its job, so that a new one of its role can go on."""
    return os.path.join(run.work, role, "handoff.md")


def wake_rule(run, role):
    """("always" | "never" | "at", tokens) from the agent's own front matter (`wake:`). A number in the project's config, agents.wake-at,
    replaces the agent's number for every agent that says `at`."""
    try:
        head = read_text(os.path.join(HERE, "..", "..", "agents", role + ".md")).split("\n---", 1)[0]
    except OSError:
        return "never", None
    said = re.search(r"(?m)^wake:\s*(always|never|at\s+(\d+))\s*$", head)
    if not said:
        return "never", None
    if not said[2]:
        return said[1], None
    import settings
    over = str((settings.config_of(run.root).get("agents") or {}).get("wake-at") or "").strip()
    return "at", int(over) if over.isdigit() and int(over) else int(said[2])


def held(run, role):
    """The tokens the role's last agent holds now: the input of its last call, cached and not, read from the session's record by
    usage.py, which keeps it in the usage file. None when the record shows no such agent."""
    import usage
    usage.keep(run)
    try:
        with open(os.path.join(run.root, places.path("checkpoint", run.root, issue_dir=run.dir), run.command + "-usage.json"), encoding="utf-8") as fh:
            runs = json.load(fh)["runs"]
        started = datetime.datetime.fromtimestamp(run.data["started"]).isoformat(timespec="seconds")
        mine = [s for s in runs[started]["starts"] if s["who"] == role]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return mine[-1].get("context") if mine else None


def may_wake(run, state, role, model=None):
    """The rule for every command. An agent that handed in `done` is never woken: its job is finished, and a new one starts from the
    files. Nor is one woken for a step that runs on another model than the one it runs on. One in the middle of its job is woken as
    its front matter says: always, never, or while it holds fewer tokens than `at`."""
    last = last_form(state, role)
    if not last or finished(last) or model and model_of(run, role, step_of(state, role)) != model:
        return False
    return wake_now(run, role)


def step_of(state, role):
    """The step of the job the role's last form came from: `fix` for a fix; `ask` for the first, or after a person said the questions were wrong; else `design`."""
    mine = [f for f in state["forms"] if f["role"] == role]
    if mine and mine[-1].get("job") == FIX:
        return FIX
    return "ask" if len(mine) < 2 or mine[-2].get("said") else "design"


def decided_file(run, state, role):
    """What a new agent is given in place of a conversation, as data: what the person decided, and what its role handed in so far.
    Never the words that went back and forth with the person."""
    form = whole(run, state) or {}
    path = os.path.join(run.work, "to-%s-decided.json" % role)
    hidden = [f for f in state["forms"] if f["role"] in UNSEEN and f["role"] != role]
    write_json(os.path.join(run.root, path), {
        "answers": [{"q": s["q"], "question": s["question"], "answer": s["chosen"] or "Refused, and nothing in its place.", "by": s["by"],
                     **{k: s[k] for k in ("decided", "rejected", "besides") if s.get(k)}} for s in state["settled"]],
        "decisions": form.get("decisions") or [], "asked": [{"q": e.get("q"), "question": asked(e), "propose": proposed(e)} for e in open_asks(dict(state, forms=[f for f in state["forms"] if f not in hidden]))],
        "notes": form.get("notes") or [], "assumptions": form.get("assumptions") or [],
        "handed_in": [{k: v for k, v in f.items() if k not in BOOKKEEPING} for f in state["forms"] if f["role"] == role]})
    return path


BOOKKEEPING = ("at", "brief", "brief_file", "words", "used", "next", "page", "shown", "said", "why_asked", "n")


def written(run):
    """The files of the work that are there, as the lead block names them."""
    lead = lead_of(run.manifest())
    return list(dict.fromkeys(os.path.relpath(f, run.root) for w in lead["writes"] for f in sorted(glob.glob(os.path.join(run.root, w["path"])))))


def start(run, job, say, more, state, step=None):
    lead = lead_of(run.manifest())
    role = lead["role"]
    step = step or (FIX if job == FIX else "design")
    wake = may_wake(run, state, role, model_of(run, role, step))
    last = last_form(state, role)
    if wake:
        say += "\n\nWhat you read or were told earlier in this same conversation still stands: do not read it again. When this is the first you hear, look first at the work, and at what you hold with `have`."
    elif state["forms"]:
        more = list(more) + [("what is written", w) for w in written(run)] + [("what was decided and handed in", decided_file(run, state, role))]
        if last and not finished(last) and os.path.isfile(os.path.join(run.root, handoff_file(run, role))):
            more.append(("where the last one stopped", handoff_file(run, role)))
            say = ("Another %s did this job up to a point and stopped for a person. Read `%s` first: it says what was done, what it knew that no file "
                   "holds, and what it was about to do. Go on from there.\n\n" % (role.replace("-", " "), handoff_file(run, role))) + say
    out = start_line(run, job, say, more, step)
    return {"ok": True, "next": "start", "wake": wake, **{k: v for k, v in out.items() if k != "step"}}


def start_after_answers(run, state):
    """The lead once more, with what was settled."""
    lead, settled = lead_of(run.manifest()), state["settled"]
    records = [s["q"] for s in to_record(settled)]
    path = hand_over(run, state, {"answers": [{"q": s["q"], "question": s["question"], "answer": s["chosen"] or "Refused, and nothing in its place.", "by": s["by"],
                                               **{k: s[k] for k in ("decided", "rejected", "besides", "correction") if s.get(k)}} for s in settled],
                                  "record": records}, "the person")
    how = asking(run)
    if how:  # a lead with a way of its own may ask again, one point at a time, before it writes
        say = [run.fill(lead["task"]), "", "`%s` holds what the person said, every answer so far. It goes before everything else you know." % path, "",
               "1. Go on with your job by the way of asking below: when it says to ask the person more, hand in `needs-person` again with that, and "
               "write nothing of the work.", "2. Otherwise collect what follows from the answers, and only that, and do the whole work. " + last_words(run), "", how]
        return start(run, lead["job"], "\n".join(say), [("what was settled", path)], state)
    say = [run.fill(lead["task"]), "", "`%s` holds what was settled. It goes before everything else you know." % path, "",
           "1. Collect what follows from the answers, and only that. Say the project again with what was settled in the place of what was open, "
           "and ask in one request for the practice of each technology, cloud and structure that was chosen. Ask for no choice that is settled.",
           "2. Do the whole work. %s" % ("Write a decision record for %s, each as proposed, and name it in `record` and the question in `settles`." % " and ".join(records) if records else "Nothing settled needs a decision record."),
           "3. " + LAST_PAGE + " An answer from outside now would stop the work once more: only when it cannot be done without."]
    return start(run, lead["job"], "\n".join(say), [("what was settled", path)], state)


def start_to_fix(run, state, problems, who):
    path = hand_over(run, state, {"problems": problems}, who, FIX)
    return start(run, FIX, "`%s` names what is wrong, as %s found it: every point, at once. Put all of them right in one pass, each in the file it stands in, and "
                 "change nothing else. A point "
                 "you do not agree with stays as it is: say so in `notes`. Hand in `done` with only what this round adds: new decisions, new points for a person in `ask`, "
                 "new notes. What earlier rounds handed in stands." % (path, who), [("what is wrong", path)], state)


def prepare_later(run):
    """Some facts about the context are worked out once for each of its versions, which takes minutes: start it, and never wait. A run works without."""
    if os.environ.get("CONTEXT_FINDER_PREPARE") == "off":
        return
    try:
        subprocess.Popen([sys.executable, gather.TOOL, "prepare", "--if-new"], cwd=run.root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


def begin(run, resumed):
    """For run_check.py start, after the command's first script ran: how the work starts."""
    if not os.path.isfile(os.path.join(run.root, gather.TOOL)):
        raise gather.BadGather("the context tool is not at %s; install Garura here again" % gather.TOOL)
    if not resumed:
        forget(run)
        prepare_later(run)
    lead = lead_of(run.manifest())
    if not lead:
        return {}
    if open_page(run):
        return {k: v for k, v in asked_for(run, last_form(read(run))).items() if k != "ok"}
    if read(run)["forms"]:
        return {"next": "look", "look": "An agent handed its work in already; run handoff.py next."}
    import run_check
    work = next((s for s in run.manifest()["steps"] if s.get("agent") == lead["role"] and s.get("job") == lead["job"]), None)
    if work and not run_check.Check(run, look=False).applies(work):  # nothing to do for the lead in this run: no brief, nobody started
        return {"next": "go-on", "plain": "The %s has nothing to do in this run: %s does not apply." % (lead["role"].replace("-", " "), work["id"])}
    out = first_start(run)
    if not out:
        return {"next": "stop"}
    return {"next": "start", "wake": False, **{k: v for k, v in out.items() if k != "step"}}


# --- the form ---------------------------------------------------------------------------------------

def schema_problems(value, shape, at="the form"):
    """What does not fit the schema, in plain words."""
    kinds = {"object": dict, "array": list, "string": str}
    if "if" in shape and isinstance(value, dict):  # one shape or the other, by the value of one field
        ((key, said),) = shape["if"]["properties"].items()
        shape = shape["then" if value.get(key) == said["const"] else "else"]
    if "enum" in shape:
        return [] if value in shape["enum"] else ["%s is %r, and it is one of %s" % (at, value, ", ".join(shape["enum"]))]
    if not isinstance(value, kinds[shape["type"]]):
        return ["%s is no %s" % (at, {"object": "object", "array": "list", "string": "text"}[shape["type"]])]
    if shape["type"] == "string":
        return [] if value.strip() else ["%s is empty" % at]
    if shape["type"] == "array":
        return [p for n, v in enumerate(value, 1) for p in schema_problems(v, shape["items"], "%s %d" % (at, n))]
    out = ["%s has no `%s`" % (at, k) for k in shape.get("required", ()) if k not in value]
    out += ["%s has `%s`, which no form has: leave it out" % (at, k) for k in value if k not in shape["properties"]]
    return out + [p for k, v in value.items() if k in shape["properties"] for p in schema_problems(v, shape["properties"][k], "`%s`" % k if at == "the form" else "%s, `%s`" % (at, k))]


def every_word(value):
    if isinstance(value, dict):
        return sum(every_word(v) for v in value.values())
    return sum(every_word(v) for v in value) if isinstance(value, list) else len(str(value).split())


def size_of(form):
    """The words of a form that only other agents read."""
    return every_word({k: v for k, v in form.items() if k not in FOR_A_PERSON}) if isinstance(form, dict) else every_word(form)


def parts_of(held):
    """What was given: the open choices, the conflicts, the new decisions, and where each part is from, by its id."""
    out = {"choices": [], "conflicts": [], "new": {}, "from": {}}
    for r in held:
        for part in r["sections"] + r["rules"] + [o for c in r["choices"] for o in c["options"]] + [s for c in r["conflicts"] for s in c["sides"]]:
            out["from"][part["id"]] = (part["from"], part["version"])
        out["choices"] += [c for c in r["choices"] if c["new_decision"]]
        out["conflicts"] += r["conflicts"]
        out["new"].update({s["id"]: s["subject"] for s in r["sections"] if s["new_decision"]})
    return out


def ids_of(entry):
    return [o["id"] for o in (entry.get("options") or []) + (entry.get("rejected") or []) if o.get("id")] + (entry.get("ids") or [])


def is_area(entry):
    """An area of architecture, for an architect; the other kind is a question for the product owner."""
    return entry["decides"] != "product"


def asked(entry):
    """What an entry puts to the person, in one line."""
    return "%s: %s" % (entry["decides"].capitalize(), ", ".join(d["what"] for d in entry["decide"])) if is_area(entry) else entry["question"]


def proposed(entry):
    return entry["recommend" if is_area(entry) else "propose"]


def reason(entry):
    return entry.get("because" if is_area(entry) else "why")


def unsettled(form, state, parts, waiting):
    """What the role was given that a person has to settle and that the form neither asks nor leaves."""
    known = {i for s in state["settled"] for i in s["ids"]} | {i for f in state["forms"] for e in f.get("leave") or [] for i in e["ids"]}
    closed = {s["decides"] for s in state["settled"] if s.get("chosen")}
    covered = known | {i for e in form.get("leave") or [] for i in e["ids"]} | {i for e in form.get("ask") or [] for i in ids_of(e) + (e.get("answers") or [])}
    missing = lambda ids: [i for i in ids if i not in covered]  # noqa: E731
    named = lambda pairs: "; ".join("%s (%s)" % p for p in pairs)  # noqa: E731
    out = ["the choice of the %s is neither asked nor left: %s" % (c["decides"], named((o["option"], o["id"]) for o in c["options"]))
           for c in parts["choices"] if AREA_OF.get(c["decides"], c["decides"]) not in closed and missing(o["id"] for o in c["options"])]
    out += ["the conflict about %s is neither asked nor left: %s" % (c["about"], named((s["subject"], s["id"]) for s in c["sides"])) for c in parts["conflicts"] if missing(s["id"] for s in c["sides"])]
    out += ["the new decision %s (%s) is neither asked nor left" % (parts["new"][i], i) for i in missing(parts["new"])]
    return out + ["the answer from outside %s waits, and is neither asked nor left: %s" % (i, waiting[i]["question"]) for i in missing(waiting)]


def cited_lines(run, rests_on):
    """The text of <product>/x.md:12 or :12-15; the whole file when no line is named; '' when there is none."""
    path, _, lines = rests_on.partition(":")
    try:
        text = read_text(os.path.join(run.root, path.strip())).splitlines()
    except OSError:
        return ""
    found = re.match(r"\s*(\d+)(?:\s*-\s*(\d+))?", lines)
    return "\n".join(text[int(found[1]) - 1:int(found[2] or found[1])] if found else text)


def place_from_a_hint(says, ground):
    """Does `says` name a place that `ground` never names, while a currency, a language or a phone format stands in for it?"""
    places = [a or b for a, b in PLACE.findall(says)]
    named = any(re.search(r"\b%s\b" % re.escape(p), ground, re.I) for p in places)
    return bool(places) and not named and bool(HINT.search(says + "\n" + ground))


def same_question(a, b):
    words = lambda t: re.sub(r"[^a-z0-9 ]", "", (t or "").lower()).split()  # noqa: E731
    return bool(words(a)) and words(a) == words(b)


def check_form(run, role, form, state):
    with open(SCHEMA, encoding="utf-8") as fh:
        shape = json.load(fh)
    wrong, count, most = schema_problems(form, shape), size_of(form), (shape.get("words_for") or {}).get(role, shape["words"])
    if count > most:
        wrong.append("it has %d words, and at most %d: name ids and files, and repeat nothing that stands in them" % (count, most))
    if schema_problems(form, shape):
        return wrong
    if form["status"] == "stopped":
        return wrong
    parts, waiting = parts_of(given(run, role)), {k: a for k, a in outside(run, role).items() if a["state"] == "waiting"}
    for n, e in enumerate(form.get("ask") or [], 1):
        what = "`ask` %d" % n
        names = [o["name"] for o in e.get("options") or []]
        wrong += ["%s names %s, which the context tool never gave this role" % (what, i) for i in ids_of(e) if i not in parts["from"]]
        wrong += ["%s names the answer %s, and no such answer waits for a person" % (what, i) for i in e.get("answers") or [] if i not in waiting]
        if names and e["propose"] not in names:
            wrong.append("%s proposes %r, which is not the name of one of its options" % (what, e["propose"]))
        if is_area(e):
            wrong += ["%s has an empty `%s`: %s" % (what, k, say) for k, say in (("decide", "name each thing to decide in this area, with what you recommend"),
                                                                                  ("rejected", "name each real alternative and why it lost")) if not e[k]]
        elif not (ids_of(e) or e.get("answers") or e.get("rests_on")):
            wrong.append("%s rests on nothing: give the ids of its options, the answer from outside, or `rests_on`" % what)
        if form["status"] in ("done", "mid-job") and (ids_of(e) or e.get("answers")):
            wrong.append("%s must be settled before the work, so the status is needs-person" % what)
    for n, e in enumerate(form.get("ask") or [], 1):
        if not is_area(e) and ASKS_BACK.search(e["propose"]):
            wrong.append("`ask` %d proposes %r, which asks the person for the answer: after a plain yes it must stand as the answer. Propose a real one you can work "
                         "with, such as a country by name, and say in `why` what changes if they say otherwise" % (n, e["propose"]))
        before = next((x for x in state["settled"] if x.get("by") == "person" and not is_area(e) and same_question(x.get("question"), e["question"])), None)
        if before:
            wrong.append("`ask` %d asks %r, which was settled already as %s (%r): work by that answer and leave it out of `ask`" % (n, e["question"], before["q"], before.get("chosen")))
    if form["status"] == "done" and RECORD_WORDS.search(form.get("approve") or ""):
        wrong.append("leave the decision records out of `approve`: the page names each record and says, from the run itself, whether it was accepted "
                     "when the person settled it or waits for this yes")
    areas = [e["decides"] for e in form.get("ask") or [] if is_area(e) and e["decides"] != "other"]
    wrong += ["%s stands in `ask` more than once: one entry holds the whole area" % a for a in sorted({a for a in areas if areas.count(a) > 1})]
    technical = sum(is_area(e) for e in form.get("ask") or [])
    if form["status"] == "needs-person" and technical > MOST_AREAS:
        wrong.append("ask at most four areas, those that are hardest to undo (`ask` holds %d technical ones), decide the others in your "
                     "work, and drop no sub-question and no real alternative of those you ask" % technical)
    for e in form.get("ask") or []:
        if is_area(e) and place_from_a_hint(e["because"], ""):
            wrong.append("`ask` about %s gives a place as a reason, and %s: ask the place as a question of `product`, with your proposed answer" % (e["decides"], NO_COUNTRY))
    lead = lead_of(run.manifest()) or {}
    if form.get("assumptions") and lead.get("assumes") == "never" and role == lead["role"]:
        return wrong + ["leave `assumptions` out: this work assumes nothing. Cite the source that says it, or ask it as a question in %s" % run.fill(lead.get("questions") or "`ask`")]
    for a in form.get("assumptions") or []:
        path = a["rests_on"].split(":")[0].strip()
        if os.path.isfile(os.path.join(run.root, path)) and place_from_a_hint(a["says"], cited_lines(run, a["rests_on"])):
            wrong.append("the assumption %r rests a place on a hint, and %s: ask it as a question of `product`, with your proposed answer" % (a["says"], NO_COUNTRY))
        if not os.path.isfile(os.path.join(run.root, path)):
            wrong.append("no file of the project supports the assumption %r (%s is no file): ask it as a question of `product`, or leave it out when it changes nothing" % (a["says"], a["rests_on"]))
    if form.get("learned"):
        there = {r["id"] for r in tool(run, "rule-status")["rules"]}
        wrong += ["`learned` names %s, and no such rule was drafted" % i for i in form["learned"] if i not in there]
        if len(form["learned"]) > MOST_LEARNED:
            wrong.append("`learned` holds %d rules, and at most %d: keep those another project can use" % (len(form["learned"]), MOST_LEARNED))
    wrong += unsettled(form, state, parts, waiting)
    if form["status"] == "needs-person" and not form.get("ask"):
        wrong.append("the status is needs-person, and `ask` holds nothing")
    kept = (lead_of(run.manifest()) or {}).get("questions") if role == (lead_of(run.manifest()) or {}).get("role") else None
    if form["status"] == "needs-person" and not asks_a_person(run, role):
        wrong.append("your role asks a person nothing: hand in `done`; a point a person must settle goes in %s, with the answer you propose" % ("`%s`" % kept if kept else "`ask`"))
    if form["status"] == "done" and kept and form.get("ask"):
        wrong.append("leave `ask` out: every point a person must settle stands in `%s`, with the answer you propose, and the last page shows it from there" % kept)
    for d in form.get("decisions") or []:
        if d.get("record") and not os.path.isfile(os.path.join(run.root, d["record"])):
            wrong.append("the record %s is not there" % d["record"])
    return wrong


def changed_apart(run, at):
    """The same with the code in a repository of its own: the files of the copy, as that repository names them, and the pages of the home
    this session's own agents wrote. Another executor writes in the home too, and what it changed is not this run's (fn-judge-executor-by-own-changes)."""
    import where
    code = [n for n in where.changed(run.place) if os.path.isfile(os.path.join(run.place.code, n))
            and os.path.getmtime(os.path.join(run.place.code, n)) + 1 >= at] if run.place.apart and run.place.code else []
    work = tuple(places.path(w, run.root) + "/" for w in ("product", "ux", "arch"))
    return sorted(code) + sorted(n for n in written_in_home(run, at) if n.startswith(work))


WRITES = re.compile(r"(?:^|[\s;&|(])(?:sed\s+-[a-zA-Z]*i|perl\s+-[a-zA-Z]*i|tee|mv|cp|rm|truncate|python3?|node|git\s+(?:checkout|restore|apply))\b|(?<![0-9&])>{1,2}\s*[\w./~<]")
IN_HOME = re.compile(r"\.garura/[\w./@-]+")


def home_pages(root):
    """{path: its fingerprint} of every page of the product model, the screens and the design in the home."""
    out = {}
    for word in ("product", "ux", "arch"):
        out.update(changed_files.listed(root, places.top(word, root)))
    return out


def pages_changed(run):
    """(the pages of the home this run's own agents changed since it began, those somebody else changed), with the code apart."""
    before, after = run.data.get("home_pages"), home_pages(run.root)
    if before is None:
        return [], []
    changed = set(changed_files.differ(before, after))
    ours = {p for p in changed if p in written_in_home(run, gone=True)}
    return sorted(ours), sorted(changed - ours)


def written_in_home(run, at=0, gone=False):
    """The files of the home the agents of this run wrote, as the session record shows it, changed since `at`: with their tools, or in a
    command that writes and names the file. With `gone`, also one that is no longer there."""
    import session_reads
    ids = run.data.get("sessions") or [session_reads.current_session(None, run.root)]
    root, out = os.path.realpath(run.root) + os.sep, set()
    session = session_reads.Session(ids, run.root)
    for agent in session.agents + session.main:
        for path, cwd in agent.wrote + [(p, None) for command in agent.commands if WRITES.search(command) for p in IN_HOME.findall(command)]:
            real = os.path.realpath(os.path.join(cwd or run.root, os.path.expanduser(path)))
            if real.startswith(root) and (gone or os.path.isfile(real) and os.path.getmtime(real) + 1 >= at):
                out.add(real[len(root):])
    return {n for n in out if not n.startswith(".garura/copies/")}


def changed_since(run, at):
    """The project's files an agent made or changed, as git and the clock see it: its code, and the product model, the screens and the
    design under .garura/. The run's own folders and Garura's install are left out."""
    if run.place.apart or run.place.whole:
        return changed_apart(run, at)
    done = subprocess.run(["git", "-C", run.root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames"], capture_output=True, text=True)
    names = [entry[3:] for entry in done.stdout.split("\0") if len(entry) > 3]
    full = lambda n: os.path.join(run.root, n)  # noqa: E731
    work = tuple(places.path(w, run.root) + "/" for w in ("product", "ux", "arch"))
    mine = lambda n: n.startswith(work) or not n.startswith((".garura/", ".claude/"))  # noqa: E731
    return sorted(n for n in names if mine(n) and os.path.isfile(full(n)) and os.path.getmtime(full(n)) + 1 >= at)


def last_brief(run, role, brief=None):
    """(the label of the brief, when it was written): the one named (--brief, so that two agents of one role at once are told apart), else
    the newest brief of the role."""
    import agent_brief
    paths = glob.glob(os.path.join(run.root, agent_brief.folder_of(run.work), role + "-*.json"))
    path = max(paths, key=lambda p: int(re.search(r"-(\d+)\.json$", p)[1])) if paths else None
    if brief:
        path = agent_brief.label_of(os.path.join(run.root, brief))
        if not os.path.isfile(path) or not os.path.basename(path).startswith(role + "-"):
            raise Wrong("%s is no brief of the %s" % (brief, role))
    if not path:
        raise Wrong("no brief was written for the %s, so it has nothing to hand in" % role)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh), os.path.getmtime(path)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def handoff_problems(run, role, brief_at):
    """An agent that stops in the middle of its job leaves its handoff.md, written since its brief, and short."""
    path = os.path.join(run.root, handoff_file(run, role))
    if not os.path.isfile(path) or os.path.getmtime(path) + 1 < brief_at:
        return ["write %s first: your handoff to whoever goes on with this job, maybe a new %s. What you have done, what you know that no "
                "file holds, what you were about to do, and which files matter, in at most %d words" % (handoff_file(run, role), role.replace("-", " "), HANDOFF_WORDS)]
    n = len(read_text(path).split())
    return ["%s has %d words, and at most %d" % (handoff_file(run, role), n, HANDOFF_WORDS)] if n > HANDOFF_WORDS else []


@contextlib.contextmanager
def held_alone(run):
    """Agents that work side by side hand in at the same time: one at a time reads and writes the forms."""
    import fcntl
    path = file_of(run) + ".lock"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def hand_in(run, role, text, brief=None):
    with held_alone(run):
        return handed_in(run, role, text, brief)


def handed_in(run, role, text, brief=None):
    state = read(run)
    try:
        form = json.loads(text)
    except ValueError as exc:
        raise Wrong("the form is not one JSON object: %s" % exc) from exc
    form = places.fill_all(form, run.root, run.dir)  # a place written as its word (<arch>/DESIGN.md) is its path
    label, at = last_brief(run, role, brief)
    wrong = check_form(run, role, form, state)
    kept = {**(form if not wrong else {}), "role": role, "job": label["job"], "at": time.time(), "brief": at, "words": 0 if wrong else size_of(form),
            **({"brief_file": brief} if brief else {})}
    is_lead = role == (lead_of(run.manifest()) or {}).get("role")
    mid = mid_step(run, label["job"])
    if not wrong and form["status"] == "done" and mid:
        wrong = ["this step is one part of your job, which goes on after it: write your handoff to %s, then hand in `mid-job`, never `done`" % handoff_file(run, role)]
    if not wrong and form["status"] == "mid-job" and not mid:
        wrong = ["this step is no part of a longer job: hand in `done` when the work is there, or `needs-person` when a person must settle something first"]
    if not wrong and form["status"] in ("needs-person", "mid-job"):
        wrong = handoff_problems(run, role, at)
    if not wrong and is_lead and form["status"] == "needs-person":
        page, waiting = page_of(run, number(run, kept), state)
        wrong = stop_page.check(page, waiting, run.root)["errors"]
    if not wrong and is_lead and form["status"] == "done" and label["job"] != FIX and not lead_of(run.manifest()).get("page"):
        wrong = ["`%s` is missing, for the last page" % k for k in ("product", "approve") if not form.get(k)] or last_page_problems(run, dict(state, forms=state["forms"] + [number(run, kept)]))
    if wrong:
        kept_at = os.path.join(run.work, "to-%s-form.json" % role)  # so a correction is one small edit, and not the whole form once more
        write_json(os.path.join(run.root, kept_at), form)
        return {"ok": False, "errors": wrong, "plain": "It was not taken: %s. What you handed in is kept in %s: change only what is wrong there, and run the same command with --form %s "
                "and no standard input." % ("; ".join(wrong), kept_at, kept_at)}
    if state["forms"] and state["forms"][-1]["role"] == role and not state["forms"][-1].get("used") and state["forms"][-1].get("brief_file") == kept.get("brief_file"):
        state["forms"].pop()  # handed in again, from the same brief, before anything came of it
    kept["changed"] = changed_since(run, at)
    if run.place.apart and run.place.code:
        import where
        where.leave(run.place)  # a run that ends before its check still knows its own files next time
    kept["n"] = 1 + sum(f["role"] == role for f in state["forms"])
    state["forms"].append(kept)
    save(run, state)
    write_json(os.path.join(run.root, run.work, "handed-in", "%s-%d.json" % (role, kept["n"])), kept)
    return {"ok": True, "plain": "Taken. Stop here, and answer with the one word: done."}


# --- the questions and the pages -----------------------------------------------------------------------

def questions_file(run):
    return os.path.join(run.root, run.dir, "context", "grounding-questions.md")


def number(run, form):
    """The form with a number for each question, after the highest one the issue already has."""
    try:
        with open(questions_file(run), encoding="utf-8") as fh:
            last = max([int(n) for n in re.findall(r"\bQ(\d+)\b", fh.read())] or [0])
    except OSError:
        last = 0
    out = json.loads(json.dumps(form))
    for n, entry in enumerate(out.get("ask") or [], last + 1):
        entry.setdefault("q", "Q%d" % n)
    return out


def came_from(entry, parts, answers):
    """What a proposal rests on, in words a person can check: the tier and its version, or what was found outside."""
    out = []
    for a in [answers[i] for i in entry.get("answers") or [] if i in answers]:
        out.append("the web, opened and read: " + ", ".join("[%s](%s)" % (re.sub(r"^https?://(?:www\.)?([^/]+).*", r"\1", u), u) for u in a["links"])
                   if a["source"] == "web" else "what the model knows; no source was opened")
    tiers = {}
    for i in ids_of(entry):
        if i in parts["from"]:
            tiers.setdefault(*parts["from"][i])
    names = {"phoenix": "Phoenix context, version %s", "this-project": "this project's own context", "this-issue": "this work's own notes"}
    out += [names[t] % v[:20] if "%s" in names[t] else names[t] for t, v in tiers.items()]
    return "; ".join(out) or entry.get("rests_on") or "nothing"


def source_of(entry, parts, answers, role):
    """Where an area's options come from and who recommends, so that nobody takes a recommendation for what the context says."""
    tiers = list(dict.fromkeys(parts["from"][i][0] for i in ids_of(entry) if i in parts["from"]))
    where = [{"phoenix": "Phoenix context", "this-project": "this project's context", "this-issue": "this work's notes"}[t] for t in tiers]
    found = came_from({"answers": entry.get("answers")}, parts, answers) if entry.get("answers") else ""
    return "%srecommendation by the %s%s" % ("options from %s, " % " and ".join(where) if where else "", role.replace("-", " "), "; %s" % found if found else "" if where else ", no context holds options")


def ready_file(run):
    """The file of the questions is there before a page links it."""
    if not os.path.exists(questions_file(run)):
        os.makedirs(os.path.dirname(questions_file(run)), exist_ok=True)
        with open(questions_file(run), "w", encoding="utf-8") as fh:
            fh.write("# The questions of this work, and their answers.\n")
    return os.path.relpath(questions_file(run), run.root)


def questions_part(run, form, full, elsewhere, written=()):
    """The part of a page with its questions: those in `full`, the blocks of `written` as they are, and those it does not ask, by name."""
    parts, answers = parts_of(given(run, form["role"])), outside(run, form["role"])
    blocks = []
    for e in full:
        if is_area(e):
            rows = (("To decide", "; ".join("**%s**: %s" % (d["what"], d["take"].rstrip(".")) for d in e["decide"])), ("Recommendation", e["recommend"]), ("Because", e["because"]),
                    ("Rejected", "; ".join("**%s**: %s" % (r["name"], r["why"].rstrip(".")) for r in e["rejected"])), ("Revisit when", e["revisit"]), ("Source", source_of(e, parts, answers, form["role"])))
            blocks.append("\n".join(["### %s: %s" % (e["q"], e["decides"].capitalize())] + ["- %s: %s." % (k, literal(v.rstrip("."), links=k == "Source")) for k, v in rows]))
            continue
        lines = ["### %s: %s" % (e["q"], literal(e["question"])), "- Answer (proposed): " + literal(e["propose"].rstrip(".") + "." + (" " + e["why"] if e.get("why") else ""))]
        if len(e.get("options") or []) > 1:
            lines.append("- Options, and when each fits: " + literal("; ".join("**%s**: %s" % (o["name"], o["fits"].rstrip(".")) for o in e["options"])) + ".")
        blocks.append("\n".join(lines + ["- Rests on: " + literal(came_from(e, parts, answers), links=True), "- Why it matters: " + literal(e["matters"]), "- Example: " + literal(e["example"])]))
    blocks += list(written)
    if elsewhere:
        blocks.append("Also open, and %s: %s." % ("asked on another page" if stops_to_ask(run, form["role"]) else "not asked on this page", ", ".join(elsewhere)))
    return "\n\n".join(blocks) or "None."


def made_page(run, form, head, shown, tail, files, elsewhere=()):
    """(the page, the ids of its open questions): between `head` and `tail` each question it holds, in full: those of `shown`, as an
    agent handed them in, and every other open one of the `files`. Those in `elsewhere` are not asked on this page, and only named."""
    ids, own = [e["q"] for e in shown], ready_file(run)
    # the run numbers what agents hand in, the work numbers its own file: one number in both is two questions
    written = [(q, block) for path in files for q, block in stop_page.questions_in_full(
        os.path.join(run.root, path), missing=stop_page.NOT_SAID if path == own else "").items() if path != own or q not in ids]
    also = [q for q, _ in written if q in elsewhere]
    part = questions_part(run, form, shown, also, [block for q, block in written if q not in also])
    return "\n".join(head + ["", "## Open questions", part] + tail) + "\n", ids + [q for q, _ in written if q not in also]


def question_files(run, named=None):
    """The files whose open questions the last page holds: this work's notes, and the file the work keeps its own questions in; of an
    analysis only the questions that belong to its change."""
    kept = (named or names_of(run))["questions"] or (lead_of(run.manifest()) or {}).get("questions")
    return list(dict.fromkeys([ready_file(run)] + ([kept] if kept else [])))


def written_questions(run):
    """(id, its block on the page) of each open question the work keeps in its own file, in the shape of the page."""
    kept = (lead_of(run.manifest()) or {}).get("questions")
    return list(stop_page.questions_in_full(os.path.join(run.root, kept)).items()) if kept else []


def listed(form):
    """The assumptions, named as what they are: they come from the one who did the work, and not from the product."""
    held = (form.get("assumptions") or [])[:3]
    return (["The %s's own reading, so say which one is wrong:" % form["role"].replace("-", " ")] if held else []) + [literal("- %s (%s)" % (literal(a["says"].rstrip(".")), a["rests_on"]), links=True) for a in held] or ["None."]


def page_of(run, form, state, items=None):
    """The page on which a person settles what the work rests on."""
    rest = [e for e in form["ask"] if e["decides"] == "product"]
    items = [e for e in form["ask"] if e not in rest] if items is None else items
    many, questions = len(items) + len(rest), ready_file(run)
    example = (items or rest)[0]["q"]
    count = lambda n, what: "%s %s%s" % ("One" if n == 1 else n, what, "" if n == 1 else "s")  # noqa: E731
    things = " and ".join(([count(len(items), "architecture decision")] if items else []) + ([count(len(rest), "question").replace("One", "one" if items else "One") + " about the product"] if rest else []))
    head = ["# Approve: %s%s" % (literal(form.get("product", "the product").rstrip(".")), ", its architecture" if items else ", what must be settled first"), "", "## What you approve",
            "%s must be settled before the work goes on: nothing in this project decides %s. The %s recommends, you decide%s. To change one, type for example "
            "\"%s: ..., the rest yes\". When a question itself is wrong, say what it should be." % (
                things, "it" if many == 1 else "them", form["role"].replace("-", " "),
                ", and what is hard to undo becomes a decision record" if any(e["decides"] in RECORDS for e in items) else "", example),
            "", "## What changed since last time", "You settled the earlier questions. These came up after that." if state["settled"] else "First time.",
            "", "## Assumptions that matter most"] + listed(form)
    readme = places.path("product", run.root, issue_dir=run.dir) + "/README.md"
    tail = ["", "## Full files"] + (["- [what the product must do](%s)" % readme] if os.path.exists(os.path.join(run.root, readme)) else []) + ["- [every question in full](%s)" % questions]
    others = [q for q in stop_page.open_questions(os.path.join(run.root, questions)) if q not in [e["q"] for e in items + rest]]
    return made_page(run, form, head, items + rest, tail, [questions], others)  # the last page holds them, or the setting took them


def whole(run, state):
    """The lead's last whole form, with what its later corrections changed."""
    role = (lead_of(run.manifest()) or {}).get("role")
    out = None
    for form in state["forms"]:
        if form["role"] == role and form["status"] == "done":
            out = merged(out, form) if out and form["job"] == FIX else form
    return out


ADDS = ("decisions", "ask", "notes", "learned", "changed")  # a round of fixes hands in what it adds to these; the rest it replaces


def merged(before, fix):
    out = dict(before, **{k: v for k, v in fix.items() if v and k not in ADDS})
    for key in ADDS:
        old = list(before.get(key) or [])
        for item in fix.get(key) or []:
            same_record = [o for o in old if isinstance(item, dict) and item.get("record") and isinstance(o, dict) and o.get("record") == item["record"]]
            old = [o for o in old if o not in same_record and o != item] + [item]
        if old:
            out[key] = old
    return out


def open_asks(state):
    """Every point for a person that a finished piece of work handed in, from any role and any round, and that nobody settled."""
    settled, seen, out = {s["q"] for s in state["settled"]}, set(), []
    for form in state["forms"]:
        if form["status"] not in ("done", "mid-job"):
            continue
        for e in form.get("ask") or []:
            key = e.get("q") or asked(e)
            if key not in settled and key not in seen:
                seen.add(key)
                out.append(e)
    return out


def adr_name(path):
    """ADR 001 for <arch>/adr/001-java.md: how a person names a record, with no file name."""
    found = re.match(r"(\d+)", os.path.basename(path))
    return "ADR %s" % found[1] if found else "its decision record"


def last_page_problems(run, state):
    """What is wrong with the last page as the lead's hand-in would make it. For a bug there is none (specify-product S8)."""
    parts, said = stop_page.parts_of(run.command, run.dir, run.root), None
    if parts is stop_page.ANALYSED:
        try:
            said = analysis.read(os.path.join(run.root, run.work, analysis.FILE))
        except analysis.Bad as exc:
            return [str(exc)]
        if analysis.is_bug(said):
            return []
    page, waiting = last_page(run, state)
    if said:
        parts = stop_page.parts_said(analysis.read(os.path.join(run.root, run.work, analysis.FILE)))  # a script wrote into it while the page was made
    return ["the last page: " + e for e in stop_page.check(page, waiting, run.root, parts=parts)["errors"]]


def approve_first(run, form, named):
    """What stands first under "What you approve": the opening of the analysis, which says what is asked and why; from
    code nothing beside what the yes confirms; else the lead's own words."""
    if named["analysis"]:
        return [analysis.opening(named["analysis"])]
    return [] if stop_page.parts_of(run.command, run.dir, run.root) is stop_page.FROM_CODE else [literal(form.get("approve", ""))]


def last_page(run, state):
    """The page a person approves at the end, from what the lead handed in and the files that are there."""
    form, lead, questions = whole(run, state), lead_of(run.manifest()), ready_file(run)
    settled = {s["q"]: s for s in state["settled"]}
    named = names_of(run)
    head = ["# Approve: %s%s" % (literal(form.get("product", "the product").rstrip(".")), lead.get("approves", ", and how it is built" if lead["role"] == "tech-lead" else "")), "",
            "## What you approve", *approve_first(run, form, named)] + ([""] + [literal(a) for a in named["approve"]] if named["approve"] else []) + [""]
    for d in [] if named["analysis"] else form.get("decisions") or []:
        yes = d.get("settles") in settled and settled[d["settles"]]["by"] == "person"
        if yes:
            first = " as %s on the %s page" % (d["settles"], "first" if settled[d["settles"]].get("page") == page_folder(1) else "earlier") if settled[d["settles"]].get("page") else ""
            record = ", so its record is %s (%s)." % ({"accepted": "accepted", "proposed": "still proposed"}.get(status_of(run, d["record"]), "not there"), adr_name(d["record"])) if d.get("record") else "."
            head.append("- %s You approved this already%s%s" % (literal(d["decision"].rstrip(".") + "."), "," + first if first else "", record))
        elif d.get("record"):
            head.append("- %s Its record waits for this yes (%s)." % (literal(d["decision"].rstrip(".") + "."), adr_name(d["record"])))
    if not head[-1]:
        head.pop()
    said = changed_lines(state)
    if named["analysis"]:  # why it is needed, and every line that changes; what the person saw before has its mark there
        for name, text in analysis.page_parts(named["analysis"]):
            head += ["", "## " + name, text]
    else:
        head += ["", "## What changed since last time"] + (["You settled what it rests on: %s." % ", ".join(settled)] if any(s["by"] == "person" for s in state["settled"]) else []) + (
            ["You corrected the model %d time%s, in your words:" % (len(said), "" if len(said) == 1 else "s")] + said + ["Each stands in full under Full files."] if said else [])
        if head[-1] == "## What changed since last time":
            head.append("First time.")
        if stop_page.parts_of(run.command, run.dir, run.root) is not stop_page.FROM_CODE:
            head += ["", "## Assumptions that matter most"] + listed(form)
    files = [(w, f) for w in lead["writes"] for f in sorted(glob.glob(os.path.join(run.root, w["path"])))
             if w.get("always") or os.path.getmtime(f) + 1 >= (run.data.get("started") or 0)]
    tail = ["", "## Full files"] + ["- [%s](%s)%s" % (w["what"], os.path.relpath(f, run.root), ": " + w["how"] if w.get("how") else "") for w, f in files] + [
        "- [%s](%s)" % (f["what"], f["path"]) for f in named["files"]] + (
        ["- [what you said, in full](%s)" % f for f in dict.fromkeys(
            local_corrections(run) if c.get("held") else corrections_file(run) for c in state["corrections"])] if said else []) + ["- [every question in full](%s)" % questions]
    return made_page(run, form, head, [e for e in open_asks(state) if e.get("q")], tail, question_files(run, named))


# their corrections are kept with the issue and committed; shape-work's stay in its working folder, since they may speak of the hidden eval
KEEPS_CORRECTIONS = ("specify-product", "design-ux", "design-tech")


def corrections_file(run):
    return "/".join((run.dir, "context", "corrections", run.command + ".md")) if run.command in KEEPS_CORRECTIONS else local_corrections(run)


def local_corrections(run):
    """In the working folder, which git ignores."""
    return os.path.join(run.work, "corrections.md")


NOT_KEPT = "One thing you said %s, so it is not kept with the issue. The run works by it all the same, and it stands only in this checkout's working folder."


def note_correction(run, said, on=None):
    """Keep what the person said is wrong, as typed: in the run's state, for the page that is shown next, and whole in
    corrections_file, after what earlier runs kept there, with no path as this machine holds it. That file is committed, so
    one that looks like it holds a secret, or that a link would take elsewhere, stays in the working folder, and `held` says so
    to the person. `on` is the capability whose page it was said on (from code); none for the last page (S18). Returns `held` or None."""
    state = read(run)
    c = {"said": str(said).strip(), "at": time.time(), **({"on": on} if on else {})}
    rel, words, why = corrections_file(run), places.shown(c["said"], run.root), None
    if rel != local_corrections(run):
        why = "looks like it holds a key or a password" if secret_check.in_words(words) else None if keep_note.own(run.root, rel) else "would have been written through a link"
    if why:
        rel, c["held"] = local_corrections(run), NOT_KEPT % why
    state.setdefault("corrections", []).append(c)
    save(run, state)
    path = os.path.join(run.root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("# What you said, in full\n\n" if new else "") + '- %s, on %s: "%s"\n' % (
            time.strftime("%Y-%m-%d %H:%M", time.localtime(c["at"])), "the page of %s" % on if on else "the last page", words))
    return c.get("held")


def changed_lines(state, on=None):
    """One line for each correction said on this page (`on`: a capability; none: the last page), whole, in the person's words."""
    out = []
    for c in state.get("corrections") or []:
        if c.get("on") == on:
            if c.get("held"):
                out.append("- " + c["held"])
                continue
            out.append('- "%s"' % literal(text_of(c["said"])))
    return out


def names_of(run):
    """What the command's own script (the lead's `names`) says the last yes confirms, part by part, or nothing; and the analysis of
    the change, when the page shows one."""
    done = script_of(run, "names")
    if done is None:
        return {"approve": [], "files": [], "analysis": None, "questions": None}
    try:
        said = json.loads(done.stdout) if done.returncode == 0 else None
    except ValueError:
        said = None
    if not isinstance(said, dict):
        raise Wrong("the command's own script could not name what the last page confirms: %s" % (done.stderr.strip() or done.stdout.strip())[-300:])
    if not said.get("ok", True):
        raise Wrong(said.get("plain") or "the last page cannot be made")
    return {"approve": list(said.get("approve") or []), "files": list(said.get("files") or []), "questions": said.get("questions"),
            "analysis": analysis.read(os.path.join(run.root, run.work, analysis.FILE)) if said.get("analysis") else None}


def entry_of(e, command, role, rests_on):
    quoted = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    said = "; ".join("%s: %s" % (o["name"], o["fits"]) for o in e.get("options") or []) or "; ".join("rejected %s: %s" % (r["name"], r["why"]) for r in e.get("rejected") or [])
    given_back = "%s%s" % (proposed(e).rstrip(".") + ".", " " + reason(e) if reason(e) else "")
    given_back += " Decided with it: %s." % "; ".join("%s: %s" % (d["what"], d["take"].rstrip(".")) for d in e["decide"]) if is_area(e) else ""
    rows = [("id", e["q"]), ("asked_at", now()), ("topic", e["decides"]), ("question", asked(e)), ("source", "/%s, the %s" % (command, role.replace("-", " "))), ("options", said or None),
            ("proposed_answer", given_back), ("basis", rests_on), ("impact_if_unknown", "Revisit when: " + e["revisit"] if is_area(e) else e["matters"]), ("example", e.get("example")),
            ("blocking", True), ("user_decision", None), ("user_answer", None), ("resolved_at", None)]
    return "- " + "\n  ".join("%s: %s" % (k, quoted(v)) for k, v in rows) + "\n"


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def keep_questions(run, form):
    """Put the questions of a form in the issue's file: as items of its list, or in a block of their own when the file is written in prose."""
    parts, answers = parts_of(given(run, form["role"])), outside(run, form["role"])
    new = "".join(entry_of(e, run.command, form["role"], source_of(e, parts, answers, form["role"]) if is_area(e) else came_from(e, parts, answers)) for e in form.get("ask") or [])
    path = os.path.join(run.root, ready_file(run))
    if not new:
        return
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    try:
        in_list = isinstance(yaml.safe_load(text), (list, type(None)))
    except yaml.YAMLError:
        in_list = False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.rstrip("\n") + ("\n\n" + new if in_list else "\n\n```yaml\n" + new + "```\n"))


def close_question(run, q, decision, answer):
    path = questions_file(run)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    def closed(m):
        block = m.group(0)
        for key, value in (("user_decision", decision), ("user_answer", answer), ("resolved_at", now())):
            block = block.replace("  %s: null" % key, "  %s: %s" % (key, json.dumps(value, ensure_ascii=False)))
        return block
    text = re.sub(r'(?ms)^- id: "%s"\n.*?(?=^- id: |^```|\Z)' % q, closed, text)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


# --- what comes next ------------------------------------------------------------------------------------

def page_folder(n):
    return PAGES if n == 1 else "%s-%d" % (PAGES, n)


def open_page(run):
    """The folder of the page on which something waits to be settled, or None."""
    form = last_form(read(run))
    return os.path.join(run.work, form["page"]) if form and form.get("page") and not form.get("used") else None


def settled_entry(e, by, chosen, **more):
    settled = {"q": e["q"], "decides": e["decides"], "question": asked(e), "why": reason(e), "ids": ids_of(e), "answers": e.get("answers") or [], "chosen": chosen, "by": by, "at": time.time(), **more}
    return dict(settled, decided={d["what"]: d["take"] for d in e["decide"]}, rejected=e["rejected"]) if is_area(e) and chosen else settled


def to_record(settled):
    """What was settled and is hard to undo: at most four, the hardest first."""
    return sorted((s for s in settled if s.get("chosen") and s["decides"] in RECORDS), key=lambda s: RECORDS.index(s["decides"]))[:MOST_RECORDS]


def stops_for_a_person(run):
    step = next((s for s in run.manifest()["steps"] if s.get("stop")), {})
    return run.setting(run.command, step.get("default", "on")) == "on"


def stops_to_ask(run, role):
    """Does the role's round of questions wait for a person? A lead with a way of asking of its own (an interview) asks whatever the
    stop at the end says."""
    lead = lead_of(run.manifest()) or {}
    return stops_for_a_person(run) or lead.get("asks") not in (None, "never") and role == lead.get("role")


def where_it_stands(run, state, role, picked_up):
    """The form the run goes on from when the lead (`role`) is not the last who handed in: first one that nobody dealt with yet, such
    as a reviewer's findings, and else the lead's finished work. None when the lead was started since and handed nothing in; a run that
    is picked up then gets the line that started it."""
    last, own = last_form(state), last_form(state, role)
    if not last or last is own:
        return last
    since = state["forms"][[f is own for f in state["forms"]].index(True) + 1:] if own else state["forms"]
    waits = [f for f in since if not f.get("used")]
    if waits:
        return next((f for f in waits if f.get("findings")), waits[0])
    if (last.get("next") or {}).get("next") == "start":
        return last if picked_up else None
    try:
        started_again = last_brief(run, role)[1] > own["at"] if own else False
    except Wrong:  # no brief of it is there any more
        started_again = False
    return None if started_again else own


def next_step(run, role=None):
    state, lead = read(run), lead_of(run.manifest())
    form = last_form(state)
    if lead and role in (None, lead["role"]):
        form = where_it_stands(run, state, lead["role"], picked_up=role is None)
        role = form["role"] if form else lead["role"]
    if not form or form["role"] != role:
        raise Wrong("the %s handed nothing in; start the agent again with the same line" % (role or "agent"))
    if form.get("next"):
        return form["next"]  # asked twice, answered the same
    if form["status"] == "stopped":
        return {"ok": True, "next": "stop", "plain": "The %s could not work: %s" % (role.replace("-", " "), form["says"])}
    if form["status"] == "needs-person" and not lead:
        return mid_job(run, state, form, {"next": "ask", "ask": form["ask"], "handoff": handoff_file(run, role),
                                          "plain": "The %s needs a person's answer before it goes on." % role.replace("-", " ")})
    if form["status"] == "needs-person":
        return form_to_settle(run, state, form)
    if form.get("ask") and "q" not in form["ask"][0]:
        state["forms"][next(n for n, f in enumerate(state["forms"]) if f is form)] = form = number(run, form)
        keep_questions(run, form)
    if form.get("findings") and lead and role != lead["role"]:
        out = start_to_fix(run, state, form["findings"], "a reviewer who saw only the work and what it must meet")
    else:
        out = checked(run, state) or {"ok": True, "next": "go-on", "says": form["says"], "changed": form["changed"], **({"notes": form["notes"]} if form.get("notes") else {})}
    if not lead:
        return mid_job(run, state, form, dict(out, handoff=handoff_file(run, role)) if form["status"] == "mid-job" else out)
    form["used"], form["next"] = time.time(), out
    save(run, state)
    return out


def mid_job(run, state, form, out):
    """For a command with no lead, whose roles each do one step of a longer job (a builder and its task): what the role
    handed in, with `wake`, whether the agent may be woken when the same job needs it again. An agent that handed in `done`
    finished its job and is never woken; one in the middle of it is woken as its own `wake:` allows now."""
    out = {"ok": True, **{k: form.get(k) for k in ("ask", "decisions", "findings", "notes") if form.get(k)}, "changed": form.get("changed") or [],
           **out, "wake": not finished(form) and wake_now(run, form["role"])}
    form["used"], form["next"] = time.time(), out
    save(run, state)
    return out


def wake_now(run, role):
    """May the role's last agent be woken now, by its own `wake:` and the tokens it holds? The job's state is not asked."""
    kind, most = wake_rule(run, role)
    if kind != "at":
        return kind == "always"
    size = held(run, role)
    return size is not None and size < most


def script_of(run, name):
    """Run one of the command's own scripts that the lead block names; None when it names none."""
    script, _, rest = run.fill(lead_of(run.manifest()).get(name) or "").partition(" ")
    if not script:
        return None
    return subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", script)] + rest.split(), capture_output=True, text=True, cwd=run.root)


TRIES = 1  # rounds of fixes for the check in a run, unless the lead block's `tries` says more: what it names goes to one new lead, all at once


def tries_of(manifest):
    """The rounds of fixes the command's check gets in a run: the lead block's `tries`, else TRIES."""
    said = (manifest.get("lead") or {}).get("tries") if isinstance(manifest.get("lead"), dict) else None
    return said if isinstance(said, int) and not isinstance(said, bool) and said > 0 else TRIES


def times(n):
    return "once" if n == 1 else "up to %d times" % n


def checked(run, state):
    """None when the command's own check passes; else what comes next: one new lead puts every problem right, or, once it had its round, the
    command stops and shows the person what fails."""
    done = script_of(run, "check") if lead_of(run.manifest()) else None
    if done is None or done.returncode == 0:
        return None
    try:
        said = json.loads(done.stdout)
        problems = said.get("errors") or [said["error"]]
    except (ValueError, KeyError, AttributeError) as exc:
        raise gather.BadGather("the check of the work could not run: %s" % (done.stderr.strip() or done.stdout.strip())[-300:]) from exc
    state["tries"] = state.get("tries", 0) + 1
    rounds = tries_of(run.manifest())
    if state["tries"] > rounds:
        said = [e if isinstance(e, str) else e.get("problem", str(e)) for e in problems]
        return {"ok": True, "next": "stop", "errors": said, "plain": "The work still fails its check after %s of fixes, so it stops here for you. What fails (%d): %s" % (
            "one round" if rounds == 1 else "%d rounds" % rounds, len(said), "; ".join(said))}
    return start_to_fix(run, state, problems, "a script")


def checked_again(run, state):
    """The command's own check once more before its last page: the work may have passed under an earlier version, or before the project changed.
    None when it still holds; else what comes next, kept as the answer to the lead's last form, so that a run picked up later goes on from it."""
    form = last_form(state, lead_of(run.manifest())["role"])
    if (form.get("next") or {}).get("next") == "go-on":
        state["tries"] = 0  # it had passed: what fails now is new, and gets its own round
    out = checked(run, state)
    if out and out["next"] == "start":
        out["plain"] = "The work was checked again before its page and does not pass any more, so nobody is asked yet: a new %s puts it right first." % form["role"].replace("-", " ")
    if out:
        form["next"] = out
        save(run, state)
    return out


def form_to_settle(run, state, form):
    if form.get("page"):
        return asked_for(run, form)
    state["forms"][next(n for n, f in enumerate(state["forms"]) if f is form)] = form = number(run, form)
    stops = stops_to_ask(run, form["role"])
    owner = [e for e in form["ask"] if e["decides"] == "product"]
    items = [e for e in form["ask"] if e not in owner and (stops or e.get("answers"))]
    keep_questions(run, form)
    for e in form["ask"]:
        if not stops and e not in items:  # what Phoenix context proposes, with the person's stop off: taken, and still open for the person
            state["settled"].append(settled_entry(e, "setting", proposed(e)))
    if not items and not (owner and stops):
        form["used"] = time.time()
        form["next"] = out = start_after_answers(run, state)
        save(run, state)
        return out
    state["pages"] += 1
    form["page"], form["shown"] = page_folder(state["pages"]), [e["q"] for e in items + (owner if stops else [])]
    draft = os.path.join(run.work, form["page"], "stop-draft.md")
    os.makedirs(os.path.dirname(os.path.join(run.root, draft)), exist_ok=True)
    with open(os.path.join(run.root, draft), "w", encoding="utf-8") as fh:
        text, ids = page_of(run, form if stops else dict(form, ask=items), state, items)
        fh.write(text)
    others = [q for q in stop_page.open_questions(os.path.join(run.root, ready_file(run))) if q not in ids]
    kept = stop_page.keep(run.command, run.dir, draft, questions=[ready_file(run)], root=run.root, beside=form["page"], elsewhere=others)
    if not kept["ok"]:
        raise Wrong("the page is not right: %s" % "; ".join(kept["errors"]))
    if not stops:
        form["why_asked"] = "human.%s is off, and an answer from the model or the web still needs your yes." % run.command
    save(run, state)
    return asked_for(run, form)


def asked_for(run, form):
    path = os.path.join(run.work, form["page"], "stop.md")
    return {"ok": True, "next": "ask", "page": path, "show": read_text(os.path.join(run.root, path)), **({"why": form["why_asked"]} if form.get("why_asked") else {})}


def correction(run, form, question, right, before, who):
    """What a person said is right, handed to the context tool, which keeps it and can make a rule of it. Returns its id."""
    return tool(run, "answer", role=form["role"], question=question, answer=right, source="person", by=who, instead_of=before)["answer"]["id"]


def answer(run, said, changes=None, refused=(), who="the person at the keyboard", remark=None):
    """The person answered the page: tell the tool about each answer from outside, close each question, and say what is next."""
    state = read(run)
    form = last_form(state) or {}
    if not open_page(run):
        raise Wrong("no page waits for an answer; run handoff.py next")
    changes, shown = changes or {}, {e["q"]: e for e in form["ask"] if e["q"] in form["shown"]}
    unknown = [q for q in [*changes, *refused] if q not in shown]
    if unknown:
        raise Wrong("the page has no %s" % ", ".join(unknown))
    nothing = [q for q in refused if not shown[q].get("answers")]
    if nothing:
        raise Wrong("%s is a choice: say with --change what the person wants in its place" % ", ".join(nothing))
    waits = outside(run, form["role"])
    for q, e in shown.items():
        no = q in changes or q in refused
        for uid in [i for i in e.get("answers") or [] if waits.get(i, {}).get("state") == "waiting"]:
            tool(run, "refuse" if no else "approve", id=uid, by=who, reason="Decided in its place: %s" % changes[q] if q in changes else said)
        chosen = changes.get(q) or (None if no else proposed(e))
        more = {"why": "The person chose it.", "correction": correction(run, form, asked(e), changes[q], "Recommended: %s" % proposed(e), who)} if q in changes else {}
        if more and is_area(e):
            more["besides"] = "What these words leave open in this area stays as you recommended it (`decided`)."
        state["settled"].append(settled_entry(e, "person", chosen, who=who, page=form["page"], **more))
        close_question(run, q, "replaced_with" if q in changes else "out_of_scope" if no else "in_scope", chosen or "No. %s" % said)
    if remark:
        correction(run, form, about_the_questions(form), HOW_TO_ASK + remark, as_asked(form), who)
    form["used"] = time.time()
    form["next"] = out = start_after_answers(run, state)
    save(run, state)
    return out


HOW_TO_ASK = "This says how to ask, and decides nothing by itself. "  # the sentence an answer opens with is what a project takes on (the tool's library.py)


def about_the_questions(form):
    return "What the %s asks a person before the work: %s" % (form["role"].replace("-", " "), "; ".join(e["decides"] for e in form["ask"]))


def as_asked(form):
    return " | ".join(asked(e) for e in form["ask"])


def ask_again(run, say):
    """The person says that the questions are wrong. Nothing is settled; their words go to the context, and the lead asks again by them."""
    state, who, at = read(run), approvals.who(run.root, run.dir, run.command), time.time()
    form, page = last_form(state), open_page(run)
    uid = correction(run, form, about_the_questions(form), HOW_TO_ASK + say, as_asked(form), who)
    for q in form["shown"]:
        close_question(run, q, "asked_again", say)
    write_json(os.path.join(run.root, page, "answer.json"), {"words": say, "at": at, "by": who, "page": stop_page.digest(read_text(os.path.join(run.root, page, "stop.md")))})
    path = hand_over(run, state, {"said": say, "correction": uid, "asked": form["ask"]}, "the person")
    text = ["`%s` holds your questions and what the person said about them. Nothing on that page is settled yet, and what they said goes before everything else you know." % path, "",
            "1. Look at every question again in the light of their words, not only the one they named. What their words answer is what you recommend now.",
            "2. Ask the context for what you lack to ask it well. Write nothing of the work.",
            "3. Hand in `needs-person` again, whole.", "", asking(run) or ARCHITECT]
    form["used"], form["said"] = at, say
    form["next"] = out = start(run, lead_of(run.manifest())["job"], "\n".join(text), [("what the person said", path)], state, step="ask")
    save(run, state)
    return out


def fix(run, check=None, say=None):
    held = note_correction(run, say) if not check and text_of(say) else None  # first of all, so the last page shows it whichever way it goes (S18)
    out = fix_it(run, check, say)
    return dict(out, notice="Tell the person: " + held) if held else out


def fix_it(run, check, say):
    state = read(run)
    if check:
        with open(check, encoding="utf-8") as fh:
            found = json.load(fh)
        if found.get("ok"):
            return {"ok": True, "next": "go-on"}
        problems, who = [text_of(e) if isinstance(e, str) else e for e in found.get("errors") or [found]], "a script"
    else:
        problems, who = [text_of(say)], "the person"
        if problems[0] and open_page(run):
            return ask_again(run, say.strip())
    if not any(problems):
        raise Wrong("say what is wrong")
    return start_to_fix(run, state, problems, who)


# --- the records and the last page ----------------------------------------------------------------------

def adr(run, *argv):
    """author-decision's script, which alone changes the status of a record."""
    place = next((p for p in (os.path.join(HERE, "..", "author-decision", "scripts", "adr.py"), os.path.join(HERE, "..", "..", "skills", "author-decision", "scripts", "adr.py"))
                  if os.path.isfile(p)), None)
    if place is None:
        raise Wrong("the script that accepts a decision record is not installed")
    done = subprocess.run([sys.executable, place, *argv], capture_output=True, text=True, cwd=run.root)
    if done.returncode != 0:
        raise Wrong("a decision record could not be changed: %s" % (done.stdout.strip() or done.stderr.strip())[-300:])


def status_of(run, path):
    with open(os.path.join(run.root, path), encoding="utf-8") as fh:
        found = re.search(r"^\*\*Status:\*\*\s*(\w+)", fh.read(), re.M)
    return found[1].lower() if found else ""


def accept(run, records):
    """Accept each proposed record: {path: who said yes}. Older records it replaces get their pointer, and the index is written anew."""
    records = {p: who for p, who in records.items() if os.path.isfile(os.path.join(run.root, p)) and status_of(run, p) == "proposed"}
    for path, who in records.items():
        adr(run, "accept", "--adr", path, "--by", who, "--date", datetime.date.today().isoformat())
        with open(os.path.join(run.root, path), encoding="utf-8") as fh:
            text = fh.read()
        for word, kind in (("Supersedes", "superseded"), ("Amends", "amended")):
            for line in re.findall(r"^\*\*%s:\*\*(.*)$" % word, text, re.M):
                for part in line.split(" · "):
                    old = re.search(r"ADR[ -]?0*(\d{1,3})", part)
                    older = glob.glob(os.path.join(run.root, os.path.dirname(path), "%03d-*.md" % int(old[1]))) if old else []
                    if older:
                        what = re.sub(r"^.*?ADR[ -]?\d+(?:\]\([^)]*\))?\s*[—:(-]*\s*", "", part).strip(" ).")
                        adr(run, "pointer", "--older", os.path.relpath(older[0], run.root), "--newer", path, "--kind", kind, "--what", "full" if what in ("", "in full") else what)
    for folder in {os.path.dirname(p) for p in records}:
        adr(run, "index", "--dir", folder, "--out", os.path.join(folder, "_index.md"))
    return sorted(records)


def records_of_run(run, state):
    """Every record this run wrote, whatever round wrote it: those a form names, and those a form's files show changed (accept() keeps the proposed ones)."""
    lead = lead_of(run.manifest())
    named = [d["record"] for f in state["forms"] for d in f.get("decisions") or [] if d.get("record")]
    changed = [c for f in state["forms"] for c in f.get("changed") or [] if any(fnmatch.fnmatch(c, w["path"]) for w in lead["writes"])]
    return list(dict.fromkeys(named + changed))


def records_settled(run, state):
    """{record: who said yes} for what a person settled before the work."""
    by = {s["q"]: s for s in state["settled"] if s["by"] == "person"}
    return {d["record"]: by[d["settles"]]["who"] for d in (whole(run, state) or {}).get("decisions") or [] if d.get("record") and d.get("settles") in by}


def page(run):
    """The records of what a person settled are accepted, and the last page is made and kept."""
    state = read(run)
    if not whole(run, state):
        raise Wrong("the work was not handed in yet")
    accepted = accept(run, records_settled(run, state))
    again = checked_again(run, state) if lead_of(run.manifest()).get("page") else None
    if again:
        return dict(again, accepted=accepted)
    asks = stops_for_a_person(run)
    off = {"ok": True, "next": "go-on", "accepted": accepted, "plain": "human.%s is off, so nobody is asked. What no person approved stays proposed." % run.command}
    if not asks and stop_page.parts_of(run.command, run.dir, run.root) is not stop_page.ANALYSED:
        return off
    analysed = stop_page.parts_of(run.command, run.dir, run.root) is stop_page.ANALYSED
    wrong = checked(run, state) if analysed else None  # what the person reads is checked each time it is shown, also after an earlier yes
    if wrong:
        return dict(wrong, accepted=accepted)
    draft = os.path.join(run.work, "stop-draft.md")
    own = script_of(run, "page")
    if own is not None and own.returncode != 0:
        try:
            said = json.loads(own.stdout.strip().splitlines()[-1])["plain"]
        except (ValueError, IndexError, KeyError, TypeError):
            said = "the command's own script could not make the last page: %s" % (own.stdout.strip() or own.stderr.strip())[-300:]
        raise Wrong(said)
    if own is None:
        with open(os.path.join(run.root, draft), "w", encoding="utf-8") as fh:
            fh.write(last_page(run, state)[0])
    kept = stop_page.keep(run.command, run.dir, draft, questions=question_files(run), root=run.root)
    if not kept["ok"] and own is not None:
        raise Wrong("the last page the command's own script made is not right: %s" % "; ".join(kept["errors"]))
    if not kept["ok"]:
        return dict(start_to_fix(run, state, ["The last page is not right: %s" % e for e in kept["errors"]], "a script"), accepted=accepted)
    if analysed:
        analysis.keep_shown(run, analysis.read(os.path.join(run.root, run.work, analysis.FILE)))
    if not asks:  # the analysis of a change is shown whatever the setting says, and nobody is waited for
        return dict(off, page=kept["page"], show=read_text(os.path.join(run.root, kept["page"])), plain=off["plain"] + " Show the page and go on.")
    return {"ok": True, "next": "ask", "page": kept["page"], "show": read_text(os.path.join(run.root, kept["page"])), "accepted": accepted}


def on_yes(run, who):
    """The last yes: each open question of the page is settled as proposed, every record is accepted, and the command's script marks the files."""
    state = read(run)
    form = whole(run, state)
    if not form:
        return {}
    for e in open_asks(state):
        if e.get("q"):
            close_question(run, e["q"], "in_scope", proposed(e))
    out = {"accepted": accept(run, {p: who for p in records_of_run(run, state)})}
    done = script_of(run, "approved")
    if done is not None and done.returncode != 0:
        raise Wrong("the files could not be marked as approved: %s" % (done.stdout.strip() or done.stderr.strip())[-300:])
    return out


# --- what the run can prove ------------------------------------------------------------------------------------

def proof(check):
    """For run_check.py at the end. It adds to the check what is missing and what leaked, and returns what each role was told and from where."""
    run, session, state = check.run, check.session, read(check.run)
    step = {"id": "collect", "says": "each role asked for what it must know, and handed its work in"}
    lack = lambda what: check.lack(step, what)  # noqa: E731
    leak = lambda who, what, path=None: check.leaks.append({"agent": who, "brief": None, "what": what, **({"path": path[:160]} if path else {})})  # noqa: E731
    for agent in session.main + session.agents:
        main = agent in session.main
        mine = None if main else next((b for b in check.briefs if check.told_of(agent, b)), None)
        calls = [(c, verb) for c in agent.commands for verb in CALL.findall(c)]
        if mine is None:
            if calls:
                leak("the command itself" if main else (agent.type or "an agent").split(":")[-1], "it called the context tool itself; only a role asks", calls[0][0])
            continue
        for command, verb in [(c, " ".join(v.split())) for c, v in calls]:
            roles = {a or b for a, b in ROLE.findall(command)} - {mine["agent"]}
            if verb not in MAY_CALL or verb == "answer" and not may_research(run, mine["agent"]):
                leak(mine["agent"], "it used `%s` of the context tool, which is not for a role" % verb, command)
            elif verb == "answer" and A_PERSONS.search(command):
                leak(mine["agent"], "it handed its own words to the context as those of a person", command)
            elif roles:
                leak(mine["agent"], "it asked in the role %s" % ", ".join(sorted(roles)), command)
        if not main and (mine["job"] != FIX or not lead_of(run.manifest())) and not {"ask", "have"} & {verb for _, verb in calls}:
            lack("the %s never asked what it must know" % mine["agent"])
    handed = {(f["role"], f["job"]) for f in state["forms"]}
    for b in check.briefs:
        if b["agent"] and (b["agent"], b["job"]) not in handed:
            lack("what the %s hands in (%s)" % (b["agent"], b["job"]))
    lead, last = lead_of(run.manifest()), last_form(state, (lead_of(run.manifest()) or {}).get("role"))
    work = next((s for s in run.manifest()["steps"] if s.get("agent") == lead["role"] and s.get("job") == lead["job"]), step) if lead else step
    if lead and (not last or last["status"] != "done") and check.applies(work):
        check.lack(work, "the finished work of the %s%s" % (lead["role"], "; it stopped for a person, and was not started again" if last else ""))
    settled_right(check, state, lack)
    told = [line for role in dict.fromkeys(f["role"] for f in state["forms"]) if (line := told_to(run, state, role))]
    learned = list(dict.fromkeys(i for f in state["forms"] for i in f.get("learned") or []))
    told += ["Drafted as a rule for other projects, and given to nobody yet: %s." % ", ".join(learned)] if learned else []
    cited, not_cited = record_rests(run, state) if check.evidence == "full" else ([], [])
    plain = " ".join(told) + (" Not recorded: %s." % "; ".join(not_cited) if not_cited else "")
    return {"title": "What each role was told", "plain": plain, "note": plain or None, "cited": cited, "not_cited": not_cited}


def told_to(run, state, role):
    tiers, seen = {}, set()
    for r in given(run, role):
        for part in r["sections"] + r["rules"]:
            if part["id"] not in seen:
                seen.add(part["id"])
                key = (part["from"], part["version"][:20] if part["from"] == "phoenix" else "")
                tiers[key] = tiers.get(key, 0) + 1
    where = {"phoenix": "Phoenix context at %s", "this-project": "this project%s", "this-issue": "this issue%s"}
    return "The %s was told %d parts: %s." % (role.replace("-", " "), len(seen), ", ".join("%d from %s" % (n, where[t] % v) for (t, v), n in tiers.items())) if seen else ""


def settled_right(check, state, lack):
    """Every page was shown and answered in the person's own words, everything new had its yes, and no work was written before it."""
    run, lead = check.run, lead_of(check.run.manifest())
    paths = [w["path"] for w in (lead or {}).get("writes") or []]
    for form in state["forms"]:
        if form.get("page"):
            spec = {"path": "<W>/%s/answer.json" % form["page"], "key": "words", "typed": True, "page": "<W>/" + form["page"]}
            check.output({"id": "settle", "says": "a person settled what the work rests on"}, spec)
        early = [c for c in form["changed"] if any(fnmatch.fnmatch(c, p) for p in paths)] if form["status"] == "needs-person" else []
        if early:
            lack("%s was written before a person settled what it rests on" % ", ".join(early))
    by_person = {i for s in state["settled"] if s["by"] == "person" for i in s.get("answers") or []}
    for uid, a in outside(run).items():
        fresh = seconds_of(a["at"]) + 1 >= check.started
        if fresh and a["state"] == "approved" and uid not in by_person:
            lack("a page on which a person said yes to the answer from outside %s" % uid)
        if fresh and a["state"] == "waiting" and not open_page(run):
            lack("a person's word on the answer from outside %s" % uid)
    if any(s["by"] == "setting" for s in state["settled"]) and stops_for_a_person(run):
        lack("a person's yes: something was taken by the setting, and human.%s is on" % run.command)
    if lead and state["forms"] and not open_page(run):
        for what in unsettled({}, state, parts_of(given(run, lead["role"])), {}):
            lack(what)


def count_used(run):
    """For run_check.py, once a run is whole: the parts each role weighed or rested its work on are counted by the tool, so that a later search brings them to that role.
    It only helps a later search, so a run never fails for it."""
    used = {}
    for f in read(run)["forms"]:
        ids = [i for d in f.get("decisions") or [] for i in d["rests_on"]] + [i for e in f.get("ask") or [] for i in ids_of(e)]
        used.setdefault(f["role"], []).extend(i for i in ids if PART.match(i))
    for role, ids in used.items():
        if ids:
            with contextlib.suppress(gather.BadGather):
                tool(run, "used", role=role, for_command=run.command, ids=list(dict.fromkeys(ids)))


def record_rests(run, state):
    """Record, through the tool, each decision that rests on a part the role was given."""
    done, problems = run.data.setdefault("cited", {}), []
    rows = [(f["role"], d, i) for f in state["forms"] for d in f.get("decisions") or [] for i in d["rests_on"] if PART.match(i)]
    if gather.issue_of(run) is None:
        return [], ["the work has no issue yet, so what its decisions rest on stays in %s" % os.path.relpath(file_of(run), run.root)] if rows else []
    for role, d, i in rows:
        key = "%s %s" % (i, d["decision"])
        if key in done:
            continue
        try:
            found = tool(run, "trace", id=i)
            s = found["source"]
            if not found["still_there"]:
                raise Wrong("the source of %s changed" % i)
            gather.ask(run.root, "cite", {"issue": gather.issue_of(run), "play": "/" + run.command, "question": found["says"], "answer": d["decision"], "decided_by": role, "trace": [{
                "asked": found["says"], "found": d["decision"], "source": {"tier": s["tier"], "path": s["path"], "start": s["start"], "end": s["end"], "fingerprint": gather.fingerprint(s["text"])}}]})
            done[key] = "%s (%s, %s)" % (d["decision"], role, i)
        except (gather.BadGather, KeyError, TypeError) as exc:
            problems.append("%s: %s" % (i, exc))
    return list(done.values()), problems


def main(argv=None):
    import agent_brief
    import depth
    import run_check
    p = argparse.ArgumentParser(description="What goes from one step of a command to the next.")
    p.add_argument("do", choices=("hand-in", "next", "fix", "page", "end"))
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--role")
    p.add_argument("--form", help="a form that was refused and corrected in its file")
    p.add_argument("--brief", help="the brief the agent was started from, when two of one role work at once")
    p.add_argument("--check")
    p.add_argument("--say")
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    run = run_check.Run(a.command, a.issue_dir, manifest=a.manifest)
    try:
        if not asks(run.manifest()):
            raise Wrong("/%s still has its list of pages and works the older way" % a.command)
        if a.do in ("hand-in", "end") and not a.role:
            raise Wrong("say which role, with --role")
        out = hand_in(run, a.role, read_text(a.form) if a.form else sys.stdin.read(), a.brief) if a.do == "hand-in" else next_step(run, a.role) if a.do == "next" else fix(run, a.check, a.say) if a.do == "fix" else end(run, a.role) if a.do == "end" else page(run)
    except Wrong as exc:
        out = {"ok": False, "plain": str(exc)}
    except (gather.BadGather, run_check.BadManifest, agent_brief.BadLimits, depth.BadDepth, run_check.where.Stop, OSError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc), "plain": str(exc)}))
        return 2
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
