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
      approved: scripts/x.py approve   (may be left out) the command's own script that marks the files after the last yes
      writer: {role, cover}            (may be left out) a higher model thinks, a lower one writes: the lead decides and hands in an
                                       `outline` of each file of `writes` (which may say its `skill` and what it is written `after`), and a
                                       new agent of this role writes each one from it, side by side when nothing waits, and decides nothing

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/<command>):
    python3 handoff.py hand-in --command <name> --issue-dir <I> --role <role>    an agent's JSON, on standard input
    python3 handoff.py next    --command <name> --issue-dir <I> [--role <role>]  what comes after an agent ended
    python3 handoff.py fix     --command <name> --issue-dir <I> (--check <file> | --say "<the person's words>")
    python3 handoff.py page    --command <name> --issue-dir <I>                  the last page a person approves

hand-in   the agent runs it. The JSON has one schema for every role (handoff-schema.json; how to fill it is in
          _shared/handing-in.md) and a word limit. A form that leaves out a choice, a conflict, a new decision or an answer
          from outside that the role was given is refused, with what to correct; it is kept, and --form hands the corrected
          file in. The script adds which files changed.
next      the command runs it when an agent ended, and does what `next` says:
            ask     a person must settle something: show the file `page` names, exactly as it is, and wait
            start   start the agent `agent` with the line in `prompt`. With `wake`, the same agent did the step before and its job is
                    not finished: when it is still there it is sent that line instead, so that it need not read everything again.
                    An agent that handed in `done` is never woken: a new one starts, and gets files only (see may_wake)
            go-on   the next step of the command
            stop    the agent could not work; `plain` says why
          When an agent's work is done, the lead's check runs first; what it names goes back to the lead, at most three times.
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
import approvals  # noqa: E402
import gather  # noqa: E402
import places  # noqa: E402
import stop_page  # noqa: E402

RESEARCH = ("tech-lead", "code-builder", "test-engineer")  # who decides or writes may look outside; who reviews may not
SCHEMA = os.path.join(HERE, "handoff-schema.json")
PAGES = "choices"  # the pages a person settles things on: <W>/choices, <W>/choices-2, ...
MOST_RECORDS = 4
RECORDS = ("back end", "data", "deployment and runtime", "front end", "sign-in and security")  # the areas that are hard to undo, the hardest first
AREA_OF = {"structure": "deployment and runtime", "where it runs": "deployment and runtime"}  # a choice of the context tool -> the area of architecture it is part of
MOST_LEARNED = 2
FIX = "fix"
WRITE, CORRECT = "write", "correct"  # the scriber's jobs: write a document from the lead's outline, and put right what a check or a reviewer found
OUTLINE_WORDS = 1500  # the outline of every document the scribers write, beside the 500 words of the rest of the form
CALL = re.compile(r"context\.py[\"']?\s+(rule\s+[a-z]+|[a-z][a-z-]*)")
PART = re.compile(r"c\d+-[0-9a-f]{12}$")  # the id of a part the context tool gave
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


def scriber_of(manifest):
    """The role that writes the lead's documents from its outline, when the lead block names one (`writer`): a higher model thinks, a lower one writes."""
    return ((lead_of(manifest) or {}).get("writer") or {}).get("role")


def lead_problems(manifest):
    said = manifest.get("lead")
    if said is None:
        return []
    if "context" in manifest:
        return ["it has a context list and a lead: a command works one way or the other"]
    need, known = {"role", "job", "work", "task", "cover", "writes"}, {"approved", "check", "writer"}
    if not isinstance(said, dict) or set(said) - need - known or not all(said.get(k) for k in need):
        return ["its lead needs %s, with approved and check beside them, and nothing else" % ", ".join(sorted(need))]
    return []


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
    flag = " --issue %d" % issue if issue is not None else ""
    first = ("Collect what you must know yourself. Read `%s` and `%s` before you start." % (shown_place(run, "collecting-context.md"), shown_place(run, "handing-in.md")) if job not in (FIX, CORRECT) else
             "You start fresh: no conversation reaches you, only files. Read `%s` and the file that names what is wrong. Read only the lines of the work each point "
             "needs. What the context gave your role for this work, `have` shows; ask only for what a point cannot be put right without." % shown_place(run, "handing-in.md") if job == CORRECT else
             "You start fresh: no conversation reaches you, only files. Read `%s`, the file that names what is wrong, and `to-%s-decided.json`, which holds what the person decided "
             "and what was handed in before. Read only the lines of the work each point needs. What the context gave your role for this work, `have` shows; "
             "ask only for what a point cannot be put right without." % (shown_place(run, "handing-in.md"), agent))
    lines = [first, "",
             "- Your role is `%s`. Ask in that role and in no other: what another role was told is not for you." % agent,
             "- %s" % profile(run),
             "- You %s research what nothing answers." % ("may" if agent in RESEARCH else "may not"),
             *(["- Each time you hand in `needs-person`, first write `%s`, your handoff: what you have done, what you know that no file holds, "
                "what you were about to do, and which files matter, in at most %d words. A new %s may go on from it." % (handoff_file(run, agent), HANDOFF_WORDS, agent.replace("-", " "))]
               if agent in RESEARCH and job != FIX else []),
             "- Your commands, and no others of the context tool:", "", "```"]
    for name in ("have", "offers", "ask") + (("answer",) if agent in RESEARCH else ()) + ("rule draft",):
        lines.append("python3 %s %s --role %s%s" % (gather.TOOL, name + ("" if name in ("offers", "rule draft") else flag), agent, " ..." if name in ("ask", "answer", "rule draft") else ""))
    unit = " --unit <the document your brief names>" if job in (WRITE, CORRECT) else ""  # the scriber's jobs
    return "\n".join(lines + ["python3 %s hand-in --command %s --issue-dir %s --role %s%s <<'JSON'" % (shown_place(run, "handoff.py"), run.command, run.dir, agent, unit), "```"])


def start_line(run, job, say, more=(), agent=None):
    """The line the command starts its lead (or another of its roles) with; the brief is written by agent_brief.py."""
    return start_brief(run, job, say, more, agent)["prompt"]


def start_brief(run, job, say, more=(), agent=None):
    import agent_brief
    lead = lead_of(run.manifest())
    work = [run.fill(w) for w in lead["work"] if os.path.exists(os.path.join(run.root, run.fill(w)))]
    if not work:
        return {"prompt": None}
    args = argparse.Namespace(agent=agent or lead["role"], job=job, run=run.work, input=["what the work is=" + w for w in work] + ["%s=%s" % m for m in more], text=None, say=[say],
                              plain=None, task=None, plan=None, base=None, limits=agent_brief.LIMITS, manifest=run.manifest_file)
    out = agent_brief.write_brief(args, run.root)
    if not out["ok"]:
        raise Wrong(out["plain"])
    return out


LAST_PAGE = ("Hand in `done` with `decisions`, every point a person must still settle in `ask` (each with the answer you propose), `notes` for the builder, "
             "and `product`, `approve` and `assumptions` for the last page.")
OUTLINE = ("Write no file of the work: a scriber writes each document from your `outline`. For each document, give its sections, the points each must "
           "hold and which of your decisions (D1 is the first) goes where; a decision record has an entry of its own, named in its decision's `record`. "
           "A document that needs nothing written before it says `after: []`; otherwise the design is written first.")


def first_start(run):
    lead = lead_of(run.manifest())
    return start_line(run, lead["job"], "\n".join(
        [run.fill(lead["task"]), "", "What you need to know covers at least:", ""] + ["- " + c for c in lead["cover"]] + [
            "", "When a person must settle something first, hand in `needs-person` and write nothing. When nothing needs a person, %s " % (
                "decide everything now. " + OUTLINE if scriber_of(run.manifest()) else "do the whole work now.") + LAST_PAGE]))


def hand_over(run, state, what, who, role=None):
    """Write the file an agent is started with, and return its path."""
    role = role or lead_of(run.manifest())["role"]
    path = os.path.join(run.work, "to-%s-%d.json" % (role, 1 + len(glob.glob(os.path.join(run.root, run.work, "to-%s-[0-9]*.json" % role)))))
    write_json(os.path.join(run.root, path), dict({"from": who}, **what))
    return path


HANDOFF_WORDS = 500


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


def may_wake(run, state, role):
    """The rule for every command. An agent that handed in `done` is never woken: its job is finished, and a new one starts from the
    files. One in the middle of its job is woken as its front matter says: always, never, or while it holds fewer tokens than `at`."""
    last = last_form(state, role)
    if not last or last["status"] == "done":
        return False
    kind, most = wake_rule(run, role)
    if kind != "at":
        return kind == "always"
    size = held(run, role)
    return size is not None and size < most


def decided_file(run, state, role):
    """What a new agent is given in place of a conversation, as data: what the person decided, and what its role handed in so far.
    Never the words that went back and forth with the person."""
    form = whole(run, state) or {}
    path = os.path.join(run.work, "to-%s-decided.json" % role)
    write_json(os.path.join(run.root, path), {
        "answers": [{"q": s["q"], "question": s["question"], "answer": s["chosen"] or "Refused, and nothing in its place.", "by": s["by"],
                     **{k: s[k] for k in ("decided", "rejected", "besides") if s.get(k)}} for s in state["settled"]],
        "decisions": form.get("decisions") or [], "asked": [{"q": e.get("q"), "question": asked(e), "propose": proposed(e)} for e in open_asks(state)],
        "notes": form.get("notes") or [], "assumptions": form.get("assumptions") or [],
        "handed_in": [{k: v for k, v in f.items() if k not in BOOKKEEPING} for f in state["forms"] if f["role"] == role]})
    return path


BOOKKEEPING = ("at", "brief", "words", "used", "next", "page", "shown", "said", "why_asked", "n")


def written(run):
    """The files of the work that are there, as the lead block names them."""
    lead = lead_of(run.manifest())
    return list(dict.fromkeys(os.path.relpath(f, run.root) for w in lead["writes"] for f in sorted(glob.glob(os.path.join(run.root, w["path"])))))


def fingerprints(run):
    """{file: its hash} of the files of the work that are there."""
    import hashlib
    out = {}
    for f in written(run):
        with open(os.path.join(run.root, f), "rb") as fh:
            out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


def start(run, job, say, more, state):
    lead = lead_of(run.manifest())
    role = lead["role"]
    state["lead_saw"] = fingerprints(run)  # what the lead may not change: it decides, and a scriber writes
    wake = may_wake(run, state, role)
    last = last_form(state, role)
    if wake:
        say += "\n\nWhat you read or were told earlier in this same conversation still stands: do not read it again. When this is the first you hear, look first at the work, and at what you hold with `have`."
    elif state["forms"]:
        more = list(more) + [("what is written", w) for w in written(run)] + [("what was decided and handed in", decided_file(run, state, role))]
        if last and last["status"] != "done" and os.path.isfile(os.path.join(run.root, handoff_file(run, role))):
            more.append(("where the last one stopped", handoff_file(run, role)))
            say = ("Another %s did this job up to a point and stopped for a person. Read `%s` first: it says what was done, what it knew that no file "
                   "holds, and what it was about to do. Go on from there.\n\n" % (role.replace("-", " "), handoff_file(run, role))) + say
    out = {"ok": True, "next": "start", "agent": role, "wake": wake, "prompt": start_line(run, job, say, more)}
    save(run, state)
    return out


def start_after_answers(run, state):
    """The lead once more, with what was settled."""
    lead, settled = lead_of(run.manifest()), state["settled"]
    records = [s["q"] for s in to_record(settled)]
    path = hand_over(run, state, {"answers": [{"q": s["q"], "question": s["question"], "answer": s["chosen"] or "Refused, and nothing in its place.", "by": s["by"],
                                               **{k: s[k] for k in ("decided", "rejected", "besides", "correction") if s.get(k)}} for s in settled],
                                  "record": records}, "the person")
    say = [run.fill(lead["task"]), "", "`%s` holds what was settled. It goes before everything else you know." % path, "",
           "1. Collect what follows from the answers, and only that. Say the project again with what was settled in the place of what was open, "
           "and ask in one request for the practice of each technology, cloud and structure that was chosen. Ask for no choice that is settled.",
           ("2. Decide everything else the work needs. %s %s" % ("Give %s a decision record each, named in `record`, with the question in `settles`." % " and ".join(records) if records else
                                                                     "Nothing settled needs a decision record.", OUTLINE)) if scriber_of(run.manifest()) else
           "2. Do the whole work. %s" % ("Write a decision record for %s, each as proposed, and name it in `record` and the question in `settles`." % " and ".join(records) if records else "Nothing settled needs a decision record."),
           "3. " + LAST_PAGE + " An answer from outside now would stop the work once more: only when it cannot be done without."]
    return start(run, lead["job"], "\n".join(say), [("what was settled", path)], state)


def start_to_fix(run, state, problems, who, decide=False, outline=False):
    """The lead once more, with what is wrong. With `decide` (what a scriber or the person found) it decides and writes no file; with `outline`
    its hand-in must say which documents change."""
    path = hand_over(run, state, {"problems": problems}, who)
    if decide and scriber_of(run.manifest()):
        state["outline_owed"] = outline
        return start(run, FIX, "`%s` names what %s needs decided. Decide each point; write no file. Hand in `done` with only what this round adds: new or changed "
                     "decisions, new points for a person in `ask`, new notes, and an `outline` of each document that must change, with only the sections that change "
                     "(D1 is the first decision of this hand-in). A point you do not agree with stays as it is: say so in `notes`. What earlier rounds handed in "
                     "stands." % (path, who), [("what is wrong", path)], state)
    return start(run, FIX, "`%s` names what is wrong, as %s found it. Put each point right in the file it stands in, with a small edit, and change nothing else. A point "
                 "you do not agree with stays as it is: say so in `notes`. Hand in `done` with only what this round adds: new decisions, new points for a person in `ask`, "
                 "new notes. What earlier rounds handed in stands." % (path, who), [("what is wrong", path)], state)


# --- the scribers: a lower model writes what the lead decided ------------------------------------------------------

def outline_problems(run, state, form, job):
    """What is wrong with the lead's outline of the documents the scribers write."""
    lead = lead_of(run.manifest())
    outline, decisions, out = form.get("outline") or [], form.get("decisions") or [], []
    if not outline and (job != FIX or state.get("outline_owed")):
        return ["`outline` is missing: give each document a scriber writes, its sections, the points each must hold and which decision goes where"]
    files = [o["file"] for o in outline]
    unit = lambda f: next((w for w in lead["writes"] if fnmatch.fnmatch(f, w["path"])), None)  # noqa: E731
    out += ["`outline` names %s, which this command does not write" % f for f in files if not unit(f)]
    if job != FIX:
        out += ["`outline` leaves out %s (%s)" % (w["what"], w["path"]) for w in lead["writes"]
                if not glob.has_magic(w["path"]) and w["path"] not in files and not os.path.exists(os.path.join(run.root, w["path"]))]
    out += ["the record %s is neither there nor in `outline`" % d["record"] for d in decisions
            if d.get("record") and d["record"] not in files and not os.path.isfile(os.path.join(run.root, d["record"]))]
    for o in outline:
        for ref in [r for sec in o["sections"] for r in sec.get("decisions") or []]:
            if not re.fullmatch(r"D(\d+)", ref) or not 1 <= int(ref[1:]) <= len(decisions):
                out.append("the outline of %s names %s, and `decisions` of this hand-in has no such one: D1 is the first" % (o["file"], ref))
        out += ["the outline of %s waits for %s, which this command does not write" % (o["file"], a) for a in o.get("after") or [] if not unit(a)]
    words_ = every_word(outline)
    if words_ > OUTLINE_WORDS:
        out.append("`outline` has %d words, and at most %d: name the points, never write the document" % (words_, OUTLINE_WORDS))
    return out


def start_writers(run, state, form):
    """The scribers of the documents the lead outlined: those that wait for nothing at once, the others when what they wait for is written."""
    lead = lead_of(run.manifest())
    groups, after = {}, {}
    for o in form["outline"]:
        w = next(w for w in lead["writes"] if fnmatch.fnmatch(o["file"], w["path"]))
        groups.setdefault(w["path"], []).append(o)
        if "after" in o:
            after.setdefault(w["path"], set()).update(o["after"])
    for path in groups:
        after[path] = sorted(a for a in after.get(path, set(next(w for w in lead["writes"] if w["path"] == path).get("after") or [])) if a in groups and a != path)
    first = [p for p in groups if not after[p]]
    state["outline_owed"] = False
    state["writing"] = {"form": form["n"], "groups": groups, "after": after, "units": {}, "done": [], "whole": len(groups)}
    return launch(run, state, first)


def why_of(state, paths):
    w = state["writing"]
    waits = [p for p in w["groups"] if p not in paths and p not in w["done"]]
    if not w["done"] and not waits:
        return "All %d documents are written at once: the outline gives each everything it needs, so none waits for another." % len(paths) if len(paths) > 1 else ""
    if not w["done"]:
        return "%s is written first, because the outline of %s needs it; then %s, side by side." % (" and ".join(paths), " and ".join(waits), "they are written" if len(waits) > 1 else "it is written")
    return "%s now, side by side, from the outline and %s, which is written." % (" and ".join(paths), " and ".join(w["done"]))


def launch(run, state, paths):
    lead, scriber, w = lead_of(run.manifest()), scriber_of(run.manifest()), state["writing"]
    source = next(f for f in state["forms"] if f["role"] == lead["role"] and f.get("n") == w["form"])
    decided = {"D%d" % i: d for i, d in enumerate(source.get("decisions") or [], 1)}
    settled = [{"q": s["q"], "question": s["question"], "answer": s["chosen"] or "Refused, and nothing in its place.", **{k: s[k] for k in ("decided",) if s.get(k)}}
               for s in state["settled"]]
    agents = []
    for path in paths:
        what = next(x for x in lead["writes"] if x["path"] == path)
        given_ = hand_over(run, state, {"write": path, "what": what["what"], "outline": w["groups"][path],
                                        "decisions": {k: v for k, v in decided.items() if any(k in (sec.get("decisions") or []) for o in w["groups"][path] for sec in o["sections"])},
                                        "settled": settled}, "the tech lead", scriber)
        say = ("Write %s (`%s`) from `%s`, with the skill `%s`: the outline says its sections, the points each must hold and which decision goes where, and "
               "`decisions` says each decision and what it rests on. You decide nothing: write what the outline and the decisions say, in the words a reader "
               "needs. When they leave out something the document cannot do without, write the rest, and put the question for the tech lead in `gaps`. "
               "Write each file once, whole. A decision record is written as proposed. Hand in `done` with `--unit %s` added to the hand-in command, and stop.\n\n"
               "What you need to know covers at least:\n\n%s"
               % (what["what"], path, given_, what.get("skill") or "the skill your role has for it", path,
                  "\n".join("- " + c for c in (lead.get("writer") or {}).get("cover") or ["the template of the document you write"])))
        written_ = [("what is written", f) for f in written(run) if f in w["done"]]
        brief = start_brief(run, WRITE, say, [("what to write from", given_)] + written_, scriber)
        w["units"][path] = {"brief": os.path.basename(brief["brief"])[:-3], "at": os.path.getmtime(brief["brief"]), "prompt": brief["prompt"]}
        agents.append({"agent": scriber, "prompt": brief["prompt"], "writes": path, **({"effort": brief["effort"]} if brief.get("effort") else {})})
    save(run, state)
    why = why_of(state, paths)
    return {"ok": True, "next": "start", "agent": scriber, "wake": False, "prompt": agents[0]["prompt"], "agents": agents, **({"why": why} if why else {})}


def start_to_correct(run, state, problems, who):
    """A new scriber puts right what a check or a reviewer found; what needs a decision goes back to the lead as a gap."""
    scriber = scriber_of(run.manifest())
    path = hand_over(run, state, {"problems": problems}, who, scriber)
    say = ("`%s` names what is wrong, as %s found it. Put each point right in the file it stands in, with a small edit, and change nothing else. You decide "
           "nothing: a point that needs a decision made or changed stays as it is, and its question for the tech lead goes in `gaps`. A point you do not agree with "
           "stays as it is: say so in `notes`. Hand in `done` with `--unit all` added to the hand-in command." % (path, who))
    brief = start_brief(run, CORRECT, say, [("what is wrong", path)] + [("what is written", f) for f in written(run)], scriber)
    state["writing"] = {"form": None, "groups": {"all": []}, "after": {"all": []}, "units": {"all": {"brief": os.path.basename(brief["brief"])[:-3],
                        "at": os.path.getmtime(brief["brief"]), "prompt": brief["prompt"]}}, "done": [], "whole": 1}
    save(run, state)
    return {"ok": True, "next": "start", "agent": scriber, "wake": False, "prompt": brief["prompt"], **({"effort": brief["effort"]} if brief.get("effort") else {})}


def after_writing(run, state):
    """When every scriber of the wave handed in: the lead decides what they found missing, the next wave starts, or the work is checked."""
    w, scriber = state.get("writing") or {}, scriber_of(run.manifest())
    started = [p for p in w.get("units") or {} if p not in w["done"]]
    mine = {p: next((f for f in reversed(state["forms"]) if f["role"] == scriber and f.get("unit") == p and f.get("brief_name") == w["units"][p]["brief"]), None) for p in started}
    missing = [p for p, f in mine.items() if f is None]
    if missing:
        raise Wrong("the scriber of %s handed nothing in; start it again with: %s" % (", ".join(missing), w["units"][missing[0]]["prompt"]))
    stopped = [f for f in mine.values() if f["status"] == "stopped"]
    if stopped:
        return {"ok": True, "next": "stop", "plain": "The scriber could not work: %s" % stopped[0]["says"]}
    w["done"] += started
    gaps = [g for f in mine.values() for g in f.get("gaps") or []]
    if gaps:
        return start_to_fix(run, state, gaps, "a scriber, who found the outline and the decisions silent on it", decide=True, outline=True)
    ready = [p for p in w["groups"] if p not in w["done"] and p not in w["units"] and all(a in w["done"] for a in w["after"].get(p) or [])]
    if ready:
        return launch(run, state, ready)
    changed = sorted({c for f in mine.values() for c in f.get("changed") or []})
    return checked(run, state) or {"ok": True, "next": "go-on", "says": "; ".join(f["says"] for f in mine.values()), "changed": changed}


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
    prompt = first_start(run)
    return {"next": "start", "agent": lead["role"], "prompt": prompt} if prompt else {"next": "stop"}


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
    wrong, count = schema_problems(form, shape), every_word({k: v for k, v in form.items() if k != "outline"} if isinstance(form, dict) else form)
    if count > shape["words"]:
        wrong.append("it has %d words, and at most %d: name ids and files, and repeat nothing that stands in them" % (count, shape["words"]))
    if schema_problems(form, shape):
        return wrong
    if form["status"] == "stopped":
        return wrong
    if role == scriber_of(run.manifest()):
        wrong += ["a scriber decides nothing, so it hands in no `%s`: what the outline and the decisions leave open goes in `gaps`, as a question for the tech lead" % k
                  for k in ("decisions", "ask", "leave", "outline", "approve", "product", "assumptions") if k in form]
        return wrong + (["a scriber asks a person nothing: hand in `done`, with what is missing in `gaps`"] if form["status"] == "needs-person" else [])
    if "gaps" in form:
        wrong.append("only a scriber hands in `gaps`")
    if "outline" in form and not scriber_of(run.manifest()):
        wrong.append("this command has no scriber, so it takes no `outline`")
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
        if form["status"] == "done" and (ids_of(e) or e.get("answers")):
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
    for e in form.get("ask") or []:
        if is_area(e) and place_from_a_hint(e["because"], ""):
            wrong.append("`ask` about %s gives a place as a reason, and %s: ask the place as a question of `product`, with your proposed answer" % (e["decides"], NO_COUNTRY))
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
    if form["status"] == "needs-person" and role not in RESEARCH:
        wrong.append("your role asks a person nothing: hand in `done`; a point a person must settle goes in `ask`, with the answer you propose")
    for d in form.get("decisions") or []:
        if d.get("record") and not os.path.isfile(os.path.join(run.root, d["record"])) and not scriber_of(run.manifest()):
            wrong.append("the record %s is not there" % d["record"])
    return wrong


def changed_since(run, at):
    """The project's files an agent made or changed, as git and the clock see it: its code, and the product model, the screens and the
    design under .garura/. The run's own folders and Garura's install are left out."""
    done = subprocess.run(["git", "-C", run.root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames"], capture_output=True, text=True)
    names = [entry[3:] for entry in done.stdout.split("\0") if len(entry) > 3]
    full = lambda n: os.path.join(run.root, n)  # noqa: E731
    work = tuple(places.path(w, run.root) + "/" for w in ("product", "ux", "arch"))
    mine = lambda n: n.startswith(work) or not n.startswith((".garura/", ".claude/"))  # noqa: E731
    return sorted(n for n in names if mine(n) and os.path.isfile(full(n)) and os.path.getmtime(full(n)) + 1 >= at)


def last_brief(run, role, name=None):
    """(the label of the newest brief of a role, or of the one named, when it was written)."""
    import agent_brief
    paths = glob.glob(os.path.join(run.root, agent_brief.folder_of(run.work), (name or role + "-*") + ".json"))
    path = max(paths, key=lambda p: int(re.search(r"-(\d+)\.json$", p)[1])) if paths else None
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


def hand_in(run, role, text, unit=None):
    state = read(run)
    try:
        form = json.loads(text)
    except ValueError as exc:
        raise Wrong("the form is not one JSON object: %s" % exc) from exc
    form = places.fill_all(form, run.root, run.dir)  # a place written as its word (<arch>/DESIGN.md) is its path
    unit = places.fill(unit, run.root, run.dir) if unit else unit
    scriber, units = scriber_of(run.manifest()), (state.get("writing") or {}).get("units") or {}
    if role == scriber and unit not in units:
        raise Wrong("say which document you wrote with --unit: %s" % ", ".join(units) if units else "no scriber was started")
    label, at = last_brief(run, role, units[unit]["brief"] if role == scriber else None)
    wrong = check_form(run, role, form, state)
    kept = {**(form if not wrong else {}), "role": role, "job": label["job"], "at": time.time(), "brief": at, "words": 0 if wrong else every_word(form),
            **({"unit": unit, "brief_name": units[unit]["brief"]} if role == scriber else {})}
    is_lead = role == (lead_of(run.manifest()) or {}).get("role")
    if not wrong and is_lead and scriber and form["status"] == "done":
        wrong = outline_problems(run, state, form, label["job"])
        if "lead_saw" in state:  # what the files held when this lead was started
            touched = [f for f, h in fingerprints(run).items() if state["lead_saw"].get(f) != h]
        else:  # the first lead: what changed since its brief
            touched = [c for c in changed_since(run, at) if any(fnmatch.fnmatch(c, w["path"]) for w in lead_of(run.manifest())["writes"])]
        wrong += ["the tech lead writes no file of the work, a scriber writes it from your `outline`: put %s back as it was" % ", ".join(touched)] if touched else []
    if not wrong and form["status"] == "needs-person":
        wrong = handoff_problems(run, role, at)
    if not wrong and is_lead and form["status"] == "needs-person":
        page, waiting = page_of(run, number(run, kept), state)
        judged = stop_page.check(page, waiting, run.root)
        wrong = judged["errors"]
        if judged["words"] > 600:
            wrong.append("ask at most four areas, those that are hardest to undo, and drop no sub-question and no real alternative of them. Words in each entry of `ask`: " + ", ".join("%s %d" % (e["decides"], every_word({k: v for k, v in e.items() if k not in ("ids", "answers")})) for e in form["ask"]))
    if not wrong and is_lead and form["status"] == "done" and label["job"] != FIX:
        wrong = ["`%s` is missing, for the last page" % k for k in ("product", "approve") if not form.get(k)] or ["the last page: " + e for e in stop_page.check(
            *last_page(run, dict(state, forms=state["forms"] + [number(run, kept)])), run.root)["errors"]]
    if wrong:
        kept_at = os.path.join(run.work, "to-%s-form.json" % role)  # so a correction is one small edit, and not the whole form once more
        write_json(os.path.join(run.root, kept_at), form)
        return {"ok": False, "errors": wrong, "plain": "It was not taken: %s. What you handed in is kept in %s: change only what is wrong there, and run the same command with --form %s "
                "and no standard input." % ("; ".join(wrong), kept_at, kept_at)}
    if state["forms"] and state["forms"][-1]["role"] == role and state["forms"][-1].get("unit") == kept.get("unit") and not state["forms"][-1].get("used"):
        state["forms"].pop()  # handed in again before anything came of it
    kept["changed"] = changed_since(run, at)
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


def questions_part(run, form, full, also_open):
    """The part of a page with its questions: those in `full`, and the others named with the file that holds them."""
    parts, answers = parts_of(given(run, form["role"])), outside(run, form["role"])
    blocks = []
    for e in full:
        if is_area(e):
            rows = (("To decide", "; ".join("**%s**: %s" % (d["what"], d["take"].rstrip(".")) for d in e["decide"])), ("Recommendation", e["recommend"]), ("Because", e["because"]),
                    ("Rejected", "; ".join("**%s**: %s" % (r["name"], r["why"].rstrip(".")) for r in e["rejected"])), ("Revisit when", e["revisit"]), ("Source", source_of(e, parts, answers, form["role"])))
            blocks.append("\n".join(["### %s: %s" % (e["q"], e["decides"].capitalize())] + ["- %s: %s." % (k, v.rstrip(".")) for k, v in rows]))
            continue
        lines = ["### %s: %s" % (e["q"], e["question"]), "- Answer (proposed): %s%s" % (e["propose"].rstrip(".") + ".", " " + e["why"] if e.get("why") else "")]
        if len(e.get("options") or []) > 1:
            lines.append("- Options, and when each fits: " + "; ".join("**%s**: %s" % (o["name"], o["fits"].rstrip(".")) for o in e["options"]) + ".")
        blocks.append("\n".join(lines + ["- Rests on: " + came_from(e, parts, answers), "- Why it matters: " + e["matters"], "- Example: " + e["example"]]))
    if also_open:
        said = {e["q"]: asked(e).rstrip("?") for e in form.get("ask") or []}
        blocks.append("Also open, each with its proposed answer in the file: " + "; ".join("%s (%s)" % (q, said[q]) if q in said else q for q in also_open))
    return "\n\n".join(blocks) or "None."


def fitted(run, form, head, must, rest, tail):
    """A page of at most 600 words: what `must` be in full, and as many of the `rest` as fit."""
    waiting = {**stop_page.open_questions(questions_file(run)), **{e["q"]: True for e in must + rest}}
    shown = list(rest)
    while True:
        full = must + shown
        text = "\n".join(head + ["", "## Open questions", questions_part(run, form, full, [q for q in waiting if q not in {e["q"] for e in full}])] + tail) + "\n"
        if not shown or len(stop_page.LINK.sub(r"\1", text).split()) <= 600:
            return text, waiting
        shown.pop()


def listed(form):
    """The assumptions, named as what they are: they come from the one who did the work, and not from the product."""
    held = (form.get("assumptions") or [])[:3]
    return (["The %s's own reading, so say which one is wrong:" % form["role"].replace("-", " ")] if held else []) + ["- %s (%s)" % (a["says"].rstrip("."), a["rests_on"]) for a in held] or ["None."]


def page_of(run, form, state, items=None):
    """The page on which a person settles what the work rests on."""
    rest = [e for e in form["ask"] if e["decides"] == "product"]
    items = [e for e in form["ask"] if e not in rest] if items is None else items
    many, questions = len(items) + len(rest), ready_file(run)
    example = (items or rest)[0]["q"]
    count = lambda n, what: "%s %s%s" % ("One" if n == 1 else n, what, "" if n == 1 else "s")  # noqa: E731
    things = " and ".join(([count(len(items), "architecture decision")] if items else []) + ([count(len(rest), "question").replace("One", "one" if items else "One") + " about the product"] if rest else []))
    head = ["# Approve: %s%s" % (form.get("product", "the product").rstrip("."), ", its architecture" if items else ", what must be settled first"), "", "## What you approve",
            "%s must be settled before the work goes on: nothing in this project decides %s. The %s recommends, you decide%s. To change one, type for example "
            "\"%s: ..., the rest yes\". When a question itself is wrong, say what it should be." % (
                things, "it" if many == 1 else "them", form["role"].replace("-", " "),
                ", and what is hard to undo becomes a decision record" if any(e["decides"] in RECORDS for e in items) else "", example),
            "", "## What changed since last time", "You settled the earlier questions. These came up after that." if state["settled"] else "First time.",
            "", "## Assumptions that matter most"] + listed(form)
    readme = places.path("product", run.root) + "/README.md"
    tail = ["", "## Full files"] + (["- [what the product must do](%s)" % readme] if os.path.exists(os.path.join(run.root, readme)) else []) + ["- [every question in full](%s)" % questions]
    return fitted(run, form, head, items + rest, [], tail)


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
        if form["status"] != "done":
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


def last_page(run, state):
    """The page a person approves at the end, from what the lead handed in and the files that are there."""
    form, lead, questions = whole(run, state), lead_of(run.manifest()), ready_file(run)
    settled = {s["q"]: s for s in state["settled"]}
    head = ["# Approve: %s, and how it is built" % form.get("product", "the product").rstrip("."), "", "## What you approve", form.get("approve", ""), ""]
    for d in form.get("decisions") or []:
        yes = d.get("settles") in settled and settled[d["settles"]]["by"] == "person"
        if yes:
            first = " as %s on the %s page" % (d["settles"], "first" if settled[d["settles"]].get("page") == page_folder(1) else "earlier") if settled[d["settles"]].get("page") else ""
            record = ", so its record is %s (%s)." % ({"accepted": "accepted", "proposed": "still proposed"}.get(status_of(run, d["record"]), "not there"), adr_name(d["record"])) if d.get("record") else "."
            head.append("- %s You approved this already%s%s" % (d["decision"].rstrip(".") + ".", "," + first if first else "", record))
        elif d.get("record"):
            head.append("- %s Its record waits for this yes (%s)." % (d["decision"].rstrip(".") + ".", adr_name(d["record"])))
    if not any(h.startswith("- ") for h in head):
        head.pop()
    head += ["", "## What changed since last time", "You settled what it rests on: %s." % ", ".join(settled) if any(s["by"] == "person" for s in state["settled"]) else "First time.",
             "", "## Assumptions that matter most"] + listed(form)
    files = [(w["what"], f) for w in lead["writes"] for f in sorted(glob.glob(os.path.join(run.root, w["path"]))) if os.path.getmtime(f) + 1 >= (run.data.get("started") or 0)]
    tail = ["", "## Full files"] + ["- [%s](%s)" % (what, os.path.relpath(f, run.root)) for what, f in files] + ["- [every question in full](%s)" % questions]
    return fitted(run, form, head, [], [e for e in open_asks(state) if e.get("q")], tail)


def entry_of(e, command, role, rests_on):
    quoted = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    said = "; ".join("%s: %s" % (o["name"], o["fits"]) for o in e.get("options") or []) or "; ".join("rejected %s: %s" % (r["name"], r["why"]) for r in e.get("rejected") or [])
    given_back = "%s%s" % (proposed(e).rstrip(".") + ".", " " + reason(e) if reason(e) else "")
    given_back += " Decided with it: %s." % "; ".join("%s: %s" % (d["what"], d["take"].rstrip(".")) for d in e["decide"]) if is_area(e) else ""
    rows = [("id", e["q"]), ("asked_at", now()), ("topic", e["decides"]), ("question", asked(e)), ("source", "/%s, the %s" % (command, role.replace("-", " "))), ("options", said or None),
            ("proposed_answer", given_back), ("basis", rests_on), ("impact_if_unknown", "Revisit when: " + e["revisit"] if is_area(e) else e["matters"]),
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


def next_step(run, role=None):
    state, lead = read(run), lead_of(run.manifest())
    role = role or (lead or {}).get("role")
    form = last_form(state)
    if not form or form["role"] != role:
        raise Wrong("the %s handed nothing in; start the agent again with the same line" % (role or "agent"))
    if form.get("next"):
        return form["next"]  # asked twice, answered the same
    if form["status"] == "stopped":
        return {"ok": True, "next": "stop", "plain": "The %s could not work: %s" % (role.replace("-", " "), form["says"])}
    if form["status"] == "needs-person":
        return form_to_settle(run, state, form)
    if form.get("ask") and "q" not in form["ask"][0]:
        state["forms"][-1] = form = number(run, form)
        keep_questions(run, form)
    scriber = scriber_of(run.manifest())
    if scriber and role == scriber:
        out = after_writing(run, state)
    elif form.get("findings") and lead and role != lead["role"]:
        out = (start_to_correct if scriber else start_to_fix)(run, state, form["findings"], "a reviewer who saw only the work and what it must meet")
    elif scriber and form.get("outline"):
        out = start_writers(run, state, form)
    else:
        out = checked(run, state) or {"ok": True, "next": "go-on", "says": form["says"], "changed": form["changed"], **({"notes": form["notes"]} if form.get("notes") else {})}
    form["used"], form["next"] = time.time(), out
    save(run, state)
    return out


def script_of(run, name):
    """Run one of the command's own scripts that the lead block names; None when it names none."""
    script, _, rest = run.fill(lead_of(run.manifest()).get(name) or "").partition(" ")
    if not script:
        return None
    return subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(run.manifest_file)), "..", script)] + rest.split(), capture_output=True, text=True, cwd=run.root)


TRIES = 3


def checked(run, state):
    """None when the command's own check passes; else what comes next: the lead puts it right, or after three tries the command stops."""
    done = script_of(run, "check") if lead_of(run.manifest()) else None
    if done is None or done.returncode == 0:
        state["tries"] = 0
        return None
    try:
        said = json.loads(done.stdout)
        problems = said.get("errors") or [said["error"]]
    except (ValueError, KeyError, AttributeError) as exc:
        raise gather.BadGather("the check of the work could not run: %s" % (done.stderr.strip() or done.stdout.strip())[-300:]) from exc
    state["tries"] = state.get("tries", 0) + 1
    if state["tries"] > TRIES:
        return {"ok": True, "next": "stop", "plain": "The work still fails its check after %d corrections: %s" % (TRIES, "; ".join(e if isinstance(e, str) else e.get("problem", str(e)) for e in problems))}
    return (start_to_correct if scriber_of(run.manifest()) else start_to_fix)(run, state, problems, "a script")


def form_to_settle(run, state, form):
    if form.get("page"):
        return asked_for(run, form)
    form = state["forms"][-1] = number(run, form)
    stops = stops_for_a_person(run)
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
        fh.write(page_of(run, form if stops else dict(form, ask=items), state, items)[0])
    kept = stop_page.keep(run.command, run.dir, draft, root=run.root, beside=form["page"])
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
    state, who, at = read(run), approvals.who(run.root), time.time()
    form, page = last_form(state), open_page(run)
    uid = correction(run, form, about_the_questions(form), HOW_TO_ASK + say, as_asked(form), who)
    for q in form["shown"]:
        close_question(run, q, "asked_again", say)
    write_json(os.path.join(run.root, page, "answer.json"), {"words": say, "at": at, "by": who, "page": stop_page.digest(read_text(os.path.join(run.root, page, "stop.md")))})
    path = hand_over(run, state, {"said": say, "correction": uid, "asked": form["ask"]}, "the person")
    text = ["`%s` holds your questions and what the person said about them. Nothing on that page is settled yet, and what they said goes before everything else you know." % path, "",
            "1. Look at every question again in the light of their words, not only the one they named. What their words answer is what you recommend now.",
            "2. Ask the context for what you lack to ask it well. Write nothing of the work.",
            "3. Hand in `needs-person` again, whole."]
    form["used"], form["said"] = at, say
    form["next"] = out = start(run, lead_of(run.manifest())["job"], "\n".join(text), [("what the person said", path)], state)
    save(run, state)
    return out


def fix(run, check=None, say=None):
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
    if scriber_of(run.manifest()):
        return start_to_correct(run, state, problems, who) if check else start_to_fix(run, state, problems, who, decide=True)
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
    if not os.path.isfile(os.path.join(run.root, path)):
        return ""  # a record the scriber has not written yet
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
    if not stops_for_a_person(run):
        return {"ok": True, "next": "go-on", "accepted": accepted, "plain": "human.%s is off, so nobody is asked. What no person approved stays proposed." % run.command}
    draft = os.path.join(run.work, "stop-draft.md")
    with open(os.path.join(run.root, draft), "w", encoding="utf-8") as fh:
        fh.write(last_page(run, state)[0])
    kept = stop_page.keep(run.command, run.dir, draft, root=run.root)
    if not kept["ok"]:
        return dict(start_to_fix(run, state, ["The last page is not right: %s" % e for e in kept["errors"]], "a script"), accepted=accepted)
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
            if verb not in MAY_CALL or verb == "answer" and mine["agent"] not in RESEARCH:
                leak(mine["agent"], "it used `%s` of the context tool, which is not for a role" % verb, command)
            elif verb == "answer" and A_PERSONS.search(command):
                leak(mine["agent"], "it handed its own words to the context as those of a person", command)
            elif roles:
                leak(mine["agent"], "it asked in the role %s" % ", ".join(sorted(roles)), command)
        if not main and mine["job"] not in (FIX, CORRECT) and not {"ask", "have"} & {verb for _, verb in calls}:
            lack("the %s never asked what it must know" % mine["agent"])
    handed = {(f["role"], f["job"]) for f in state["forms"]}
    for b in check.briefs:
        if b["agent"] and (b["agent"], b["job"]) not in handed:
            lack("what the %s hands in (%s)" % (b["agent"], b["job"]))
    lead, last = lead_of(run.manifest()), last_form(state, (lead_of(run.manifest()) or {}).get("role"))
    if lead and (not last or last["status"] != "done"):
        work = next((s for s in run.manifest()["steps"] if s.get("agent") == lead["role"] and s.get("job") == lead["job"]), step)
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
    p.add_argument("do", choices=("hand-in", "next", "fix", "page"))
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--role")
    p.add_argument("--form", help="a form that was refused and corrected in its file")
    p.add_argument("--unit", help="the scriber's document, as its brief names it")
    p.add_argument("--check")
    p.add_argument("--say")
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    run = run_check.Run(a.command, a.issue_dir, manifest=a.manifest)
    try:
        if not asks(run.manifest()):
            raise Wrong("/%s still has its list of pages and works the older way" % a.command)
        if a.do == "hand-in" and not a.role:
            raise Wrong("say which role hands it in, with --role")
        out = hand_in(run, a.role, read_text(a.form) if a.form else sys.stdin.read(), a.unit) if a.do == "hand-in" else next_step(run, a.role) if a.do == "next" else fix(run, a.check, a.say) if a.do == "fix" else page(run)
    except Wrong as exc:
        out = {"ok": False, "plain": str(exc)}
    except (gather.BadGather, run_check.BadManifest, agent_brief.BadLimits, depth.BadDepth, OSError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
