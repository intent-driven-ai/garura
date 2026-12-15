#!/usr/bin/env python3
"""Check the drafted lessons, gate them on the person's word, propose them as context updates, and
record the run (S2, S3, S4, S8, S9).

Usage:
    python3 lessons.py check   --input lessons-input.json --lessons lessons.json
    python3 lessons.py gate    --stop on|off [--reply "<the person's words>"]
    python3 lessons.py propose --input lessons-input.json --lessons lessons.json
                               --run <W>/run.json --out proposed.json
    python3 lessons.py status  --issue-dir <I> --step <step>
    python3 lessons.py record  --issue-dir <I> --time 20261212-1030 --input ... --lessons ...
                               [--proposed proposed.json] [--changelog changelog.json]
                               [--adr <arch>/adr/012-x.md ...] [--uat uat.json] --stop on|off [--reply "..."]

lessons.json: {"lessons": [{"id": "L1", "issue": 42, "goes_to": "context"|"adr"|"changelog",
  "rule": "When <situation>, <do this>, because <reason>.", "evidence": ["E3", "E7"],
  "context": {"shelf": "knowledge/technology", "slug": "kebab-name", "title": "...", "draft": "<entry>"},
  "adr": {"decision": "...", "reasons": [...], "alternatives": [...], "affects": [...]},
  "changelog": {"section": "Fixed", "text": "...", "ref": "#42"}}], "questions": [...]}

check    every lesson cites evidence the collector found; a context or ADR lesson is a rule of the
         form "When X, Y, because Z"; a context draft is a shelf entry (front matter with
         provenance learned:<issue>, and Topic, Conditions, Recommendation, Rationale, Evolve when,
         Provenance); nothing names Garura's own context (its components folder) or the global
         context (~/.phoenix) as a place to write (S2, S4).
gate     the stop: with --stop on, only a plain yes passes; "sounds good" or "whatever you think"
         does not (S8). With --stop off, it passes and records the stop as skipped.
propose  with --run, the run's file: nothing is proposed unless the answer run_check.py recorded there at
         the stop is a plain yes, or the stop is off (S8). Each context lesson becomes one context update through the context tool's `propose`: tier
         short-term, path <issue>/context/lessons/<slug>.md, draft source "model", and as sources
         the run-record lines it rests on, each read through the tool for its fingerprint. The
         update waits for a person; this script never decides or applies one, and never writes a
         context file itself (S3, S4). A lesson already proposed (in --out) is not proposed again.
status   writes <checkpoint>/learn-work.json {"step", "updated"}, keeping what else it holds (S9).
record   writes <evidence>/learn-work-<time>.md and sets the status to recorded (S9).

Prints one line of JSON. Exit 0 ok, 1 refused or problems found, 2 bad input.
Python 3, standard library only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import places  # noqa: E402
import tracker  # noqa: E402

DESTINATIONS = ("context", "adr", "changelog")
SECTIONS = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
RULE = re.compile(r"^\s*When\b.+?,.+\bbecause\b.+\S", re.I | re.S)
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHELF = re.compile(r"^(knowledge|standards)(/[a-z0-9-]+)+$")
ENTRY_HEADINGS = ("Topic", "Conditions", "Recommendation", "Rationale", "Evolve when", "Provenance")
# phoenix-memory is the older name of the repository phoenix-context (#1103); it leads to the same place
FORBIDDEN_PLACES = re.compile(r"components/context|\.phoenix|phoenix-context|phoenix-memory|~/\.garura")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PROJECT_CONTEXT = ".garura/core/context"
YES = {"yes", "y", "approved", "yes approved", "approve", "go", "yes go", "go ahead", "yes go ahead", "do it",
       "yes do it", "propose them", "yes propose them", "ok propose them", "record them", "yes record them"}


def read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def promote_to(lesson):
    c = lesson.get("context") or {}
    return "%s/%s/%s.md" % (PROJECT_CONTEXT, c.get("shelf", "?"), c.get("slug", "?"))


def target_path(lesson):
    return "%s/context/lessons/%s.md" % (lesson.get("issue"), (lesson.get("context") or {}).get("slug", "?"))


# --- check (S2, S4) ---------------------------------------------------------------------------

def check(inp, data):
    known = {e["id"]: e for e in inp.get("evidence") or []}
    issues = set(inp.get("issues") or [])
    errors, seen_ids, seen_rules = [], set(), set()
    lessons = data.get("lessons")
    if not isinstance(lessons, list):
        return ["[shape] lessons.json holds no \"lessons\" list"]
    for l in lessons:
        lid = l.get("id") or "?"
        say = lambda msg: errors.append("[%s] %s" % (lid, msg))  # noqa: E731
        if lid in seen_ids:
            say("the id is used twice")
        seen_ids.add(lid)
        if l.get("goes_to") not in DESTINATIONS:
            say("goes_to must be one of %s" % ", ".join(DESTINATIONS))
        ev = l.get("evidence") or []
        if not ev:
            say("cites no evidence: a lesson rests on what happened, or it is dropped")
        for e in ev:
            if e not in known:
                say("cites %s, which the collector did not find" % e)
        if l.get("issue") not in issues:
            say("names issue %s, which is not among the collected issues %s" % (l.get("issue"), sorted(issues)))
        if FORBIDDEN_PLACES.search(json.dumps(l)):
            say("names Garura's own or the global context; lessons go only to this project's context, "
                "as proposals, and promotion is a person's act")
        if EMAIL.search(json.dumps(l)):
            say("holds an email address; write roles, never people")
        if l.get("goes_to") in ("context", "adr"):
            rule = " ".join(str(l.get("rule", "")).split())
            if not RULE.match(rule):
                say("the rule is not \"When <situation>, <do this>, because <reason>\"")
            if rule.lower() in seen_rules:
                say("the same rule is written twice")
            seen_rules.add(rule.lower())
        if l.get("goes_to") == "context":
            c = l.get("context") or {}
            if not SLUG.match(str(c.get("slug", ""))):
                say("context.slug must be lower-case words joined by -")
            if not SHELF.match(str(c.get("shelf", ""))):
                say("context.shelf must be a shelf such as knowledge/technology or standards/rules")
            draft = str(c.get("draft", ""))
            if not re.search(r"(?m)^provenance:\s*learned:\S+", draft):
                say("the draft's front matter needs provenance: learned:<issue>")
            for h in ENTRY_HEADINGS:
                if not re.search(r"(?m)^##\s+%s\b" % re.escape(h), draft):
                    say("the draft lacks the section ## %s" % h)
        if l.get("goes_to") == "adr":
            a = l.get("adr") or {}
            if not str(a.get("decision", "")).strip():
                say("adr.decision is empty")
            for k in ("reasons", "alternatives", "affects"):
                if not isinstance(a.get(k), list) or not a.get(k):
                    say("adr.%s must be a list with at least one item" % k)
        if l.get("goes_to") == "changelog":
            c = l.get("changelog") or {}
            if c.get("section") not in SECTIONS:
                say("changelog.section must be one of %s" % ", ".join(SECTIONS))
            text = str(c.get("text", ""))
            if not text.strip() or "\n" in text:
                say("changelog.text must be one line")
    return errors


# --- the stop (S8) ----------------------------------------------------------------------------

def plain_yes(reply):
    return " ".join(re.sub(r"[^a-z ]+", " ", (reply or "").lower()).split()) in YES


def gate(stop, reply):
    if stop == "off":
        return {"ok": True, "stop": "skipped"}
    if plain_yes(reply):
        return {"ok": True, "stop": "asked", "reply": reply}
    return {"ok": False, "stop": "asked", "reply": reply,
            "plain": "the reply is not a plain yes; ask again with what each choice changes, and write nothing"}


def held_back(run_file):
    """What stops the writing: no plain yes at a stop that is on. None when it may go on."""
    data = read_json(run_file, {}) or {}
    stops = data.get("stops") or []
    if stops and stops[-1].get("skipped"):
        return None
    if not stops:
        config = tracker.read_config()
        return None if tracker.human_stop(config, "learn-work") == "off" else {
            "ok": False, "plain": "no answer of the person is recorded at the stop, so nothing was proposed"}
    answer = gate("on", stops[-1].get("answer"))
    return None if answer["ok"] else answer


# --- propose (S3, S4) -------------------------------------------------------------------------

def default_run(argv):
    done = subprocess.run(argv, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def tool_call(run, tool, command, request):
    code, out, err = run([sys.executable, tool, command, "--request", json.dumps(request)])
    try:
        return json.loads((out or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"ok": False, "error": (err or out or "exit %s" % code).strip()[:300]}


def sources_for(lesson, known, run, tool):
    """The lesson's evidence lines that sit in its issue's short-term folder, each read through the
    context tool for its fingerprint. Evidence from elsewhere (a commit, a comment) is cited in the
    draft's words instead."""
    issue, out = lesson["issue"], []
    prefix = ".garura/project/issues/%s/" % issue
    for eid in lesson.get("evidence") or []:
        e = known.get(eid) or {}
        if not str(e.get("path", "")).startswith(prefix) or not e.get("line"):
            continue
        path = "%s/%s" % (issue, e["path"][len(prefix):])
        answer = tool_call(run, tool, "read", {"issue": issue, "tier": "short-term", "path": path,
                                               "start": e["line"], "end": e["line"]})
        if answer.get("ok"):
            out.append({"tier": "short-term", "path": path, "start": e["line"], "end": e["line"],
                        "fingerprint": answer["fingerprint"]})
    return out


def propose(inp, data, tool, out_path, run=default_run):
    errors = check(inp, data)
    if errors:
        return {"ok": False, "errors": errors}
    known = {e["id"]: e for e in inp.get("evidence") or []}
    done = read_json(out_path, {"proposed": []})
    already = {p["lesson"] for p in done.get("proposed") or []}
    made, failed = [], []
    for l in data["lessons"]:
        if l["goes_to"] != "context" or l["id"] in already:
            continue
        c = l["context"]
        request = {"issue": int(l["issue"]),
                   "missing": "A lesson for this project's context: %s. A person approves it here; moving it "
                              "to %s is a promotion the person makes." % (c.get("title") or l["rule"], promote_to(l)),
                   "target_tier": "short-term", "target_path": target_path(l), "draft": c["draft"],
                   "draft_source": "model", "sources": sources_for(l, known, run, tool),
                   "requested_by": "learn-work"}
        answer = tool_call(run, tool, "propose", request)
        if answer.get("ok"):
            made.append({"lesson": l["id"], "update": answer["update"]["id"], "target_path": request["target_path"],
                         "promote_to": promote_to(l), "status": answer["update"]["status"]})
        else:
            failed.append({"lesson": l["id"], "error": answer.get("error") or answer.get("message") or answer})
    done["proposed"] = (done.get("proposed") or []) + made
    write(out_path, json.dumps(done, indent=1) + "\n")
    return {"ok": not failed, "proposed": made, "failed": failed, "already": sorted(already)}


# --- status and run record (S9) -----------------------------------------------------------------

def status(issue_dir, step, extra=None):
    path = os.path.join(places.path("checkpoint", issue_dir=issue_dir), "learn-work.json")
    data = read_json(path, {}) or {}
    data.update(step=step, updated=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    data.update(extra or {})
    write(path, json.dumps(data, indent=1) + "\n")
    return {"ok": True, "status": path, "step": step}


def record(a):
    inp, data = read_json(a.input, {}), read_json(a.lessons, {"lessons": []})
    proposed = (read_json(a.proposed, {}) or {}).get("proposed", []) if a.proposed else []
    clog = read_json(a.changelog, {}) if a.changelog else {}
    uat = read_json(a.uat, None) if a.uat else None
    known = {e["id"]: e for e in inp.get("evidence") or []}
    by_lesson = {p["lesson"]: p for p in proposed}
    lines = ["# learn-work run, %s" % a.time, "",
             "Issues: %s. Pull requests: %s." % (", ".join("#%s" % i for i in inp.get("issues") or []) or "none",
                                                 ", ".join("#%s" % p["number"] for p in inp.get("pull_requests") or [])
                                                 or "none"),
             "Stop: human.learn-work %s (%s)." % (a.stop, "skipped" if a.stop == "off" else
                                                  "the person replied: \"%s\"" % (a.reply or "")), "",
             "## What it read", "",
             "%d evidence items from the merged commits, the tasks, the verdict comments, the run records, "
             "the quality bar and the docs." % len(known)]
    lines += ["- %s" % p for p in inp.get("problems") or []]
    lines += ["", "## Lessons", ""]
    for l in data.get("lessons") or []:
        where = {"context": "a context update, waiting for a person: %s" % (
                     by_lesson[l["id"]]["update"] if l["id"] in by_lesson else "not proposed"),
                 "adr": "an ADR, proposed", "changelog": "the changelog"}[l["goes_to"]]
        lines.append("- %s (%s): %s" % (l["id"], where, l.get("rule") or (l.get("changelog") or {}).get("text", "")))
        for eid in l.get("evidence") or []:
            e = known.get(eid, {})
            lines.append("  - %s, %s: %s" % (eid, e.get("source", "?"), e.get("text", "")))
    if not data.get("lessons"):
        lines.append("None drafted.")
    lines += ["", "## Changelog", ""]
    lines += ["- added: %s" % t for t in clog.get("added") or []] or ["Nothing added."]
    lines += ["- already there: %s" % t for t in clog.get("skipped_as_present") or []]
    lines += ["", "## ADRs drafted (proposed, for a person to accept)", ""]
    lines += ["- %s" % p for p in a.adr or []] or ["None."]
    lines += ["", "## UAT", ""]
    if uat is None:
        lines.append("No sign-off was given in this run.")
    elif uat.get("posted"):
        lines.append("Signed off and recorded on #%s; it rests on the QA verdict %s." % (uat.get("number"), uat.get("verdict")))
    else:
        lines.append("Not recorded: %s" % (uat.get("plain") or "already on the issue"))
    lines += ["", "## Left open", ""]
    left = ["Context update %s waits for a person to approve it; promoting it to %s is the person's act."
            % (p["update"], p["promote_to"]) for p in proposed]
    left += ["Question: %s" % (q.get("question") if isinstance(q, dict) else q) for q in data.get("questions") or []]
    lines += ["- %s" % x for x in left] or ["Nothing."]
    path = os.path.join(places.path("evidence", issue_dir=a.issue_dir), "learn-work-%s.md" % a.time)
    write(path, "\n".join(lines).rstrip() + "\n")
    status(a.issue_dir, "recorded", {"run_record": path})
    return {"ok": True, "run_record": path}


def main(argv, run=default_run):
    p = argparse.ArgumentParser(description="The lessons of learn-work.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--input", required=True)
    c.add_argument("--lessons", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--stop", choices=("on", "off"), required=True)
    g.add_argument("--reply")
    pr = sub.add_parser("propose")
    pr.add_argument("--input", required=True)
    pr.add_argument("--lessons", required=True)
    pr.add_argument("--tool", default=".garura/core/tools/context/context.py")
    pr.add_argument("--out", required=True)
    pr.add_argument("--run")
    s = sub.add_parser("status")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--step", required=True)
    r = sub.add_parser("record")
    for k in ("--issue-dir", "--time", "--input", "--lessons"):
        r.add_argument(k, required=True)
    r.add_argument("--proposed")
    r.add_argument("--changelog")
    r.add_argument("--adr", action="append")
    r.add_argument("--uat")
    r.add_argument("--stop", choices=("on", "off"), required=True)
    r.add_argument("--reply")
    a = p.parse_args(argv)
    if a.cmd == "check":
        inp, data = read_json(a.input), read_json(a.lessons)
        if inp is None or data is None:
            print(json.dumps({"ok": False, "error": "the input or the lessons cannot be read"}))
            return 2
        errors = check(inp, data)
        result = {"ok": not errors, "errors": errors, "lessons": len(data.get("lessons") or [])}
    elif a.cmd == "gate":
        result = gate(a.stop, a.reply)
    elif a.cmd == "propose":
        inp, data = read_json(a.input), read_json(a.lessons)
        if inp is None or data is None:
            print(json.dumps({"ok": False, "error": "the input or the lessons cannot be read"}))
            return 2
        held = held_back(a.run) if a.run else None
        result = held or propose(inp, data, a.tool, a.out, run)
    elif a.cmd == "status":
        result = status(a.issue_dir, a.step)
    else:
        result = record(a)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
