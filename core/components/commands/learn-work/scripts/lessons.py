#!/usr/bin/env python3
"""Check the drafted lessons, gate them on the person's word, write the approved ones to the project's context, submit
lessons of the project's context to Phoenix context, and record the run (S2, S3, S4, S8, S9, S17, S18).

Usage:
    python3 lessons.py check   --issue-dir <I>          the check below on the run's own files; kept as <W>/lessons-check.json
    python3 lessons.py page    --issue-dir <I>          the one page a person approves, <W>/stop-draft.md (handoff.py page runs it)
    python3 lessons.py decisions --issue-dir <I>          after the yes: who drafts the decision records, then the list of them
    python3 lessons.py check   --input lessons-input.json --lessons lessons.json
    python3 lessons.py gate    --stop on|off [--reply "<the person's words>"]
    python3 lessons.py propose --input lessons-input.json --lessons lessons.json
                               --run <W>/run.json --out proposed.json
    python3 lessons.py to-phoenix [--page core/context/<shelf>/<slug>.md ...] [--by "<who>" --reply "<their words>"]
    python3 lessons.py status  --issue-dir <I> --step <step>
    python3 lessons.py record  --issue-dir <I> --time 20261212-1030 --input ... --lessons ...
                               [--proposed proposed.json] [--changelog changelog.json]
                               [--adr <arch>/adr/012-x.md ...] [--uat uat.json] --stop on|off [--reply "..."]

lessons.json: {"lessons": [{"id": "L1", "issue": 42, "goes_to": "context"|"adr"|"changelog",
  "rule": "When <situation>, <do this>, because <reason>.", "evidence": ["E3", "E7"],
  "context": {"shelf": "knowledge/technology", "slug": "kebab-name", "title": "...", "draft": "<entry>"},
  "supersedes": null | {"tier": "project", "path": "core/context/knowledge/technology/<page>.md"},
  "adr": {"decision": "...", "reasons": [...], "alternatives": [...], "affects": [...]},
  "changelog": {"section": "Fixed", "text": "...", "ref": "#42"}}], "questions": [...]}

check    every lesson cites evidence the collector found; a context or ADR lesson is a rule of the
         form "When X, Y, because Z"; a context draft is a shelf entry (front matter with
         provenance learned:<issue>, and Topic, Conditions, Recommendation, Rationale, Evolve when,
         Provenance); nothing names Garura's own context (its components folder) or the global
         context (~/.phoenix) as a place to write; a lesson that supersedes a page of the project's
         context names a page inside core/context (S2, S4). Each false alarm the collector found (evidence of kind
         false-alarm: a finding a person dismissed as not a problem, with the reason) is cited by a context lesson whose rule
         reads "When <situation>, <the finding> is not a problem, because <reason>", on the shelf knowledge/review, and whose
         ## Topic and ## Conditions name the reviewer that raises it: the context tool reads the first of them as when the page
         applies, so that reviewer finds it when it asks the context in its role (S19).
gate     the stop: with --stop on, only a plain yes passes; "sounds good" or "whatever you think"
         does not (S8). With --stop off, it passes and records the stop as skipped.
propose  with --run, the run's file: nothing is proposed unless the answer run_check.py recorded there at
         the stop is a plain yes, or the stop is off (S8). Each context lesson becomes one context update through the context
         tool's `propose`: tier project, path core/context/<shelf>/<slug>.md (or the page of the project's context it
         supersedes, so the page changes and no twin is added), draft source "context", and as sources the run-record lines
         it rests on, each read through the tool for its fingerprint. When the person said a plain yes at the stop, that yes
         is their approval: the tool's `decide` records it (who, their words, in this session) and `apply` writes the page
         where every later lookup of the project's context finds it (S3). With the stop off nobody said yes, so the update
         waits for a person and nothing is written. This script never writes a context file itself, and nothing goes to
         Phoenix context (S4). A lesson already written (in --out) is not proposed again.
to-phoenix  the lessons of the project's context (pages with provenance learned:<issue>), or those --page names, each as the
         rule it would be submitted as, with every name of the project, a client or a person found in it. With --by and
         --reply (a plain yes), each lesson that names nobody is drafted with the context tool's `rule draft` and handed
         to Phoenix context's reviewer with `rule submit`; one that names somebody is refused and named. Nothing is
         written into Phoenix context: its reviewer merges or closes the submission (S17, S18).
page     what the yes writes where: the lessons by place, each as its rule, the changelog lines as they will read, each decision
         record's decision, the sign-off as it would be posted, what is still owed and what QA did not check (<W>/uat-try.json, the
         sign-off tried without posting), the lessons analyst's points for the person with their proposed answers, and links to the
         lessons and the evidence. At most 600 words: what does not fit is named, and stands in the files (S7, S13, S14).
decisions with no lesson for a decision record, `go-on`. Else, until a lessons analyst handed in the records, `start` with the line to
         start a new one (job `records`), which drafts each record as proposed; once it did, <W>/adrs.json lists them and `go-on` (S6).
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

ROLE = "lessons-analyst"
PLACE_NAMES = {"context": "To the project's context, written on your yes, where every later issue finds it",
               "adr": "As a decision record, drafted after your yes and staying proposed", "changelog": "To the changelog, as one line each"}

DESTINATIONS = ("context", "adr", "changelog")
SECTIONS = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")
RULE = re.compile(r"^\s*When\b.+?,.+\bbecause\b.+\S", re.I | re.S)
NOT_A_PROBLEM = re.compile(r"^\s*When\b.+?,.+\bis not a problem\b.*?\bbecause\b.+\S", re.I | re.S)
REVIEW_SHELF = "knowledge/review"
REVIEWER = re.compile(r"review|audit|fresh eyes", re.I)
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHELF = re.compile(r"^(knowledge|standards)(/[a-z0-9-]+)+$")
ENTRY_HEADINGS = ("Topic", "Conditions", "Recommendation", "Rationale", "Evolve when", "Provenance")
# phoenix-memory is the older name of the repository phoenix-context (#1103); it leads to the same place. ~/.garura is
# where an older install laid Garura's own context
FORBIDDEN_PLACES = re.compile(r"\.phoenix|phoenix-context|phoenix-memory|~/\.garura")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PROJECT_CONTEXT = "core/context"  # the project's own context, inside its Garura folder, where the context tool reads it first
PROJECT_PAGE = re.compile(r"^core/context/(?!learning/)(?:[a-z0-9-]+/)+[a-z0-9-]+\.md$")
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


def superseded(lesson):
    """The page of the project's context this lesson changes, or None."""
    s = lesson.get("supersedes")
    return s["path"] if isinstance(s, dict) and s.get("tier") == "project" and PROJECT_PAGE.match(str(s.get("path", ""))) else None


def target_path(lesson):
    """Where the lesson is written in the project's context: the page it supersedes, else its shelf and slug."""
    c = lesson.get("context") or {}
    return superseded(lesson) or "%s/%s/%s.md" % (PROJECT_CONTEXT, c.get("shelf", "?"), c.get("slug", "?"))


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
            sup = l.get("supersedes")
            if sup and not (isinstance(sup, dict) and sup.get("tier") in ("project", "phoenix") and sup.get("path")):
                say("supersedes must be null or {\"tier\": \"project\" or \"phoenix\", \"path\": ...}")
            elif sup and sup["tier"] == "project" and not PROJECT_PAGE.match(str(sup["path"])):
                say("supersedes names %s: a lesson changes only a page of the project's context, inside core/context" % sup["path"])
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
    return errors + false_alarm_errors(inp, lessons)


def false_alarm_errors(inp, lessons):
    """S19: each false alarm becomes a lesson a reviewer finds in its role."""
    errors = []
    for e in [e for e in inp.get("evidence") or [] if e.get("kind") == "false-alarm"]:
        mine = [l for l in lessons if l.get("goes_to") == "context" and e["id"] in (l.get("evidence") or [])]
        if not mine:
            errors.append("[%s] the false alarm has no lesson for the project's context that cites it: write \"When <situation>, "
                          "<the finding> is not a problem, because <reason>\" so the next review does not raise it again" % e["id"])
        for l in mine:
            say = lambda msg: errors.append("[%s] %s" % (l.get("id") or "?", msg))  # noqa: E731
            if not NOT_A_PROBLEM.match(" ".join(str(l.get("rule", "")).split())):
                say("the rule of a false alarm reads \"When <situation>, <the finding> is not a problem, because <reason>\"")
            c = l.get("context") or {}
            if not str(c.get("shelf", "")).startswith(REVIEW_SHELF):
                say("a false alarm goes on the shelf %s, where a reviewer's lookup finds it" % REVIEW_SHELF)
            for head in ("Topic", "Conditions"):
                part = re.search(r"(?ms)^##\s+%s\b(.*?)(?=^##\s|\Z)" % head, str(c.get("draft", "")))
                if part and not REVIEWER.search(part.group(1)):
                    say("the ## %s of a false alarm names the reviewer that raises it (the code reviewer, the security "
                        "auditor, fresh eyes ...), so that role finds the lesson" % head)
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


def the_yes(run_file):
    """Who said the plain yes at the stop and their words, or None when the stop was skipped or nothing is recorded."""
    stops = (read_json(run_file, {}) or {}).get("stops") or []
    last = stops[-1] if stops else {}
    if last.get("skipped") or not plain_yes(last.get("answer")):
        return None
    return {"by": last.get("by") or "the person who ran /learn-work", "reply": last["answer"]}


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


def written_by_yes(run, tool, uid, yes):
    """The person's yes recorded on the update, then the page written. Returns (status, error)."""
    decided = tool_call(run, tool, "decide", {"id": uid, "verdict": "approve", "by": yes["by"], "reply": yes["reply"],
                                              "decided_in": "session"})
    if not decided.get("ok") and (decided.get("error") or {}).get("code") != "wrong_state":
        return "waiting", decided.get("error") or decided
    applied = tool_call(run, tool, "apply", {"id": uid})
    if applied.get("ok") or (applied.get("error") or {}).get("code") == "wrong_state":
        return "applied", None
    return "approved", applied.get("error") or applied


def propose(inp, data, tool, out_path, run=default_run, yes=None):
    """Each context lesson as a context update to the project's context; with the person's yes, written there (S3)."""
    errors = check(inp, data)
    if errors:
        return {"ok": False, "errors": errors}
    known = {e["id"]: e for e in inp.get("evidence") or []}
    done = read_json(out_path, {"proposed": []})
    kept = {p["lesson"]: p for p in done.get("proposed") or []}
    made, failed = [], []
    for l in data["lessons"]:
        if l["goes_to"] != "context" or kept.get(l["id"], {}).get("status") == "applied":
            continue
        entry = kept.get(l["id"])
        if entry is not None and not yes:
            continue
        if entry is None:
            c = l["context"]
            request = {"issue": int(l["issue"]),
                       "missing": "A lesson of merged work for this project's context: %s." % (c.get("title") or l["rule"]).rstrip("."),
                       "target_tier": "project", "target_path": target_path(l), "draft": c["draft"],
                       "draft_source": "context", "sources": sources_for(l, known, run, tool), "requested_by": "learn-work"}
            answer = tool_call(run, tool, "propose", request)
            if not answer.get("ok"):
                failed.append({"lesson": l["id"], "error": answer.get("error") or answer.get("message") or answer})
                continue
            entry = {"lesson": l["id"], "update": answer["update"]["id"], "target_path": request["target_path"],
                     "supersedes": superseded(l), "status": answer["update"]["status"]}
            kept[l["id"]] = entry
        if yes:
            entry["status"], error = written_by_yes(run, tool, entry["update"], yes)
            if error:
                failed.append({"lesson": l["id"], "error": error})
        made.append(entry)
    done["proposed"] = list(kept.values())
    write(out_path, json.dumps(done, indent=1) + "\n")
    return {"ok": not failed, "proposed": made, "failed": failed,
            "written": [p["target_path"] for p in made if p["status"] == "applied"],
            "already": sorted(k for k, p in kept.items() if p not in made)}


# --- to Phoenix context, as a submission its reviewer decides (S17, S18) ---------------------------------

ISSUE_REF = re.compile(r"\s*\b(?:in|of|from|on|by|see)?\s*\(?#\d+\)?")
HOME_PATH = re.compile(r"(?:/(?:Users|home)/|~/|[A-Za-z]:\\|\.garura/|\.claude/)")
ORDINARY = {"admin", "api", "app", "backend", "client", "code", "context", "core", "data", "demo", "dev", "docs", "frontend", "main",
            "platform", "product", "project", "repo", "server", "service", "site", "test", "tool", "user", "web", "work"}
ROLE_OF_A_LESSON = ROLE
RESTS_ON = "A lesson of merged work: a person approved it into a project's own context after reading the evidence it cites."


def git_out(*args):
    try:
        done = subprocess.run(["git", *args], capture_output=True, text=True)
    except OSError:
        return ""
    return done.stdout if done.returncode == 0 else ""


def names_here(by=None):
    """The names a submission may never hold, as far as a script can know them: the project's folder and the address of its
    repository, the names the setting CONTEXT_PROJECT_NAMES gives, who wrote in the repository, and who said yes."""
    top = git_out("rev-parse", "--show-toplevel").strip() or os.getcwd()
    address = re.sub(r"\.git/?$", "", git_out("config", "--get", "remote.origin.url").strip())
    names = [os.path.basename(top)] + [n for n in re.split(r"[/:]", address)[-2:] if n]
    names += (os.environ.get("CONTEXT_PROJECT_NAMES") or "").split(",")
    names += [git_out("config", "user.name").strip(), by or ""]
    names += git_out("log", "-n", "2000", "--format=%an").splitlines()
    return sorted({n.strip() for n in names if n and n.strip() and "[bot]" not in n})


def named_in(text, names):
    """Every name of the project, a client or a person that a text holds, and each address or path of this machine."""
    found = []
    for name in names:
        parts = [w for w in re.split(r"[\W_]+", name) if w]
        if len("".join(parts)) < 3 or len(parts) == 1 and parts[0].lower() in ORDINARY:
            continue
        if re.search(r"(?<!\w)" + r"[\W_]*".join(map(re.escape, parts)) + r"(?!\w)", text, re.I):
            found.append(name)
    found += EMAIL.findall(text) + [m.group(0) for m in HOME_PATH.finditer(text)]
    found += [m.group(0).strip() for m in re.finditer(r"#\d+", text)]
    return found


def section_of(text, heading):
    m = re.search(r"(?ms)^##\s+%s\s*\n(.*?)(?=^##\s|\Z)" % re.escape(heading), text)
    return " ".join(m.group(1).split()) if m else ""


def front_of(text):
    """The front matter's title and its conditions (one level of facets), as the shelf entry holds them."""
    m = re.match(r"(?s)^---\n(.*?)\n---\n", text)
    front, title, when, inside = (m.group(1) if m else ""), None, {}, False
    for line in front.splitlines():
        if re.match(r"^title:\s*", line):
            title = line.split(":", 1)[1].strip().strip('"\'')
        inside = line.startswith("conditions:") or (inside and line.startswith((" ", "\t")))
        if inside and line.startswith((" ", "\t")) and ":" in line:
            k, v = line.strip().split(":", 1)
            if v.strip():
                when[k.strip()] = v.strip().strip('"\'')
    if not title:
        h = re.search(r"(?m)^#\s+(.+)$", text)
        title = h.group(1).strip() if h else None
    return title, when


def rule_of(path, text):
    """A lesson of the project's context as the rule it would be submitted as; the issue it was learned from is left out."""
    title, when = front_of(text)
    plain = lambda t: " ".join(ISSUE_REF.sub("", t or "").split())  # noqa: E731
    return {"page": path, "title": plain(title), "when": {k: plain(v) for k, v in when.items()},
            "do": plain(section_of(text, "Recommendation")), "because": plain(section_of(text, "Rationale"))}


def learned_pages(tool, run):
    """(path, text) of each lesson in the project's context: a page there whose front matter says provenance learned:<issue>."""
    found = tool_call(run, tool, "find", {"glob": PROJECT_CONTEXT + "/**", "tier": "project"})
    if not found.get("ok"):
        return None, found.get("error") or found
    out = []
    for m in found.get("matches") or []:
        if not m["path"].endswith(".md"):
            continue
        page = tool_call(run, tool, "read", {"tier": "project", "path": m["path"]})
        if page.get("ok") and re.search(r"(?m)^provenance:\s*learned:\S+", page.get("text") or ""):
            out.append((m["path"], page["text"]))
    return out, None


def to_phoenix(tool, pages, by, reply, run=default_run, names=None):
    """Show the lessons as they would be submitted, or, on a plain yes, hand each one that names nobody to Phoenix's reviewer."""
    held, error = learned_pages(tool, run)
    if held is None:
        return {"ok": False, "plain": "The project's context cannot be read: %s" % error}
    by_path = dict(held)
    unknown = [p for p in pages if p not in by_path]
    if unknown:
        return {"ok": False, "plain": "%s is not a lesson in the project's context. The lessons there are: %s."
                % (", ".join(unknown), ", ".join(by_path) or "none")}
    names = names_here(by) if names is None else names
    lessons = []
    for path in pages or sorted(by_path):
        rule = rule_of(path, by_path[path])
        missing = [k for k in ("title", "when", "do", "because") if not rule[k]]
        rule["problems"] = (["the page does not say %s" % ", ".join(missing)] if missing else []) + [
            "it names %s; a rule of Phoenix context names no project, client or person" % n
            for n in named_in(json.dumps({k: rule[k] for k in ("title", "when", "do", "because")}), names)]
        lessons.append(rule)
    if reply is None:
        return {"ok": True, "next": "ask", "lessons": lessons,
                "plain": "%d lessons of the project's context could go to Phoenix context; ask which, once." % len(lessons)}
    if not (by and plain_yes(reply)):
        return {"ok": False, "plain": "Nothing was submitted: it needs a plain yes and who said it (--by)."}
    submitted, refused = [], []
    for rule in lessons:
        if rule["problems"]:
            refused.append({"page": rule["page"], "why": rule["problems"]})
            continue
        drafted = tool_call(run, tool, "rule-draft", {"role": ROLE_OF_A_LESSON, "source": "finding", "rests_on": RESTS_ON,
                                                      **{k: rule[k] for k in ("title", "when", "do", "because")}})
        if not drafted.get("ok"):
            refused.append({"page": rule["page"], "why": [(drafted.get("error") or {}).get("message") or str(drafted)]})
            continue
        handed = tool_call(run, tool, "rule-submit", {"id": drafted["rule"]["id"], "by": by})
        if handed.get("ok"):
            submitted.append({"page": rule["page"], "rule": handed["rule"]["id"], "state": handed["rule"]["state"],
                              "link": handed["rule"].get("link")})
        else:
            refused.append({"page": rule["page"], "why": [(handed.get("error") or {}).get("message") or str(handed)]})
    return {"ok": not refused, "submitted": submitted, "refused": refused}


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
        p = by_lesson.get(l["id"])
        where = {"context": "not proposed" if not p else "written to the project's context: %s" % p["target_path"]
                 if p.get("status") == "applied" else "a context update to %s, waiting for a person: %s" % (p["target_path"], p["update"]),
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
    left = ["Context update %s waits for a person to approve it; on their yes it is written to %s."
            % (p["update"], p["target_path"]) for p in proposed if p.get("status") != "applied"]
    left += ["Question: %s" % (q.get("question") if isinstance(q, dict) else q) for q in data.get("questions") or []]
    lines += ["- %s" % x for x in left] or ["Nothing."]
    path = os.path.join(places.path("evidence", issue_dir=a.issue_dir), "learn-work-%s.md" % a.time)
    write(path, "\n".join(lines).rstrip() + "\n")
    status(a.issue_dir, "recorded", {"run_record": path})
    return {"ok": True, "run_record": path}


# --- the run's own files: the check, the page, the records ------------------------------------------

def run_of(issue_dir):
    import run_check
    return run_check.Run("learn-work", issue_dir)


def work_of(issue_dir):
    return os.path.join(places.path("context", issue_dir=issue_dir), "learn-work")


def check_run(issue_dir):
    """The check on <W>/lessons-input.json and <W>/lessons.json, kept as <W>/lessons-check.json."""
    work = work_of(issue_dir)
    inp, data = read_json(os.path.join(work, "lessons-input.json")), read_json(os.path.join(work, "lessons.json"))
    if inp is None or data is None:
        result = {"ok": False, "error": "%s cannot be read: write the lessons there" % os.path.join(work, "lessons.json" if inp else "lessons-input.json")}
    else:
        errors = check(inp, data)
        result = {"ok": not errors, "errors": errors, "lessons": len(data.get("lessons") or [])}
    write(os.path.join(work, "lessons-check.json"), json.dumps(result, indent=1) + "\n")
    return result


def one_line(text, most=30):
    said = " ".join(str(text or "").split())
    cut = said.split()
    return said if len(cut) <= most else " ".join(cut[:most]) + " ..."


def said_of(lesson):
    if lesson.get("goes_to") == "changelog":
        c = lesson.get("changelog") or {}
        return "%s: %s" % (c.get("section", "?"), c.get("text", ""))
    if lesson.get("goes_to") == "adr":
        return "%s The record decides: %s." % (str(lesson.get("rule") or "").rstrip(), str((lesson.get("adr") or {}).get("decision") or "").rstrip("."))
    return lesson.get("rule")


def page_text(issue_dir, most=None):
    """The page, and the lessons it shows in full; `most` caps how many."""
    import handoff
    run, work = run_of(issue_dir), work_of(issue_dir)
    state = handoff.read(run)
    lessons = (read_json(os.path.join(work, "lessons.json"), {}) or {}).get("lessons") or []
    inp = read_json(os.path.join(work, "lessons-input.json"), {}) or {}
    tried = read_json(os.path.join(work, "uat-try.json"))
    form = handoff.whole(run, state) or {"role": ROLE}
    by = {k: [l for l in lessons if l.get("goes_to") == k] for k in ("context", "adr", "changelog")}
    count = lambda n, what: "%d %s%s" % (n, what, "" if n == 1 else "s")  # noqa: E731
    shown = lessons[:most] if most is not None else lessons
    head = ["# Approve: what the merged work taught, and where each lesson goes", "", "## What you approve",
            "Your yes writes %s to the project's context, where every later issue finds %s, adds %s to the changelog and has %s "
            "drafted, staying proposed. Nothing goes to Phoenix context: `/learn-work --promote-to-phx` submits a lesson there later, "
            "for its reviewer to accept." % (count(len(by["context"]), "lesson"), "it" if len(by["context"]) == 1 else "them",
                                              count(len(by["changelog"]), "line"), count(len(by["adr"]), "decision record")), ""]
    if tried and tried.get("ok"):
        head.append("The sign-off is posted on the issue as it stands in the full sign-off below.")
    elif tried:
        head.append("Your sign-off is not recorded yet: %s" % one_line(tried.get("plain") or "it was not a plain yes; say \"signed off\" and what you checked."))
    else:
        head.append("No sign-off was given, so none is recorded.")
    head += ["", "## The lessons, by place"]
    for kind in ("context", "adr", "changelog"):
        mine = [l for l in shown if l.get("goes_to") == kind]
        if mine:
            head += ["%s:" % PLACE_NAMES[kind]] + ["- %s (%s%s)" % (one_line(said_of(l), 45), l.get("id"),
                                                                      ", changes %s" % superseded(l) if superseded(l) else "") for l in mine]
    if len(shown) < len(lessons):
        head.append("And %d more, each with its evidence, in the lessons file below." % (len(lessons) - len(shown)))
    owed = list(inp.get("owed") or []) + [o for o in (tried or {}).get("owed") or [] if o not in (inp.get("owed") or [])]
    head += ["", "## Still owed", *(["- %s" % one_line(o, 40) for o in owed] or ["Nothing is owed."])]
    if tried and tried.get("not_checked"):
        head.append("QA did not check: %s" % one_line(tried["not_checked"], 40))
    head += ["", "## What changed since last time",
             "The lessons were drafted again after what you said." if sum(f["role"] == ROLE for f in state["forms"]) > 1 else "First time.",
             "", "## Assumptions that matter most"] + handoff.listed(dict(form, role=ROLE))
    files = [("the lessons, each with the evidence it rests on", os.path.join(work, "lessons.json")),
             ("what happened, as a script collected it", os.path.join(work, "lessons-input.json"))]
    if tried and tried.get("body"):
        sign = os.path.join(work, "uat-comment.md")
        write(sign, tried["body"].rstrip() + "\n")
        files.append(("the full sign-off, as it would be posted", sign))
    tail = ["", "## Full files"] + ["- [%s](%s)" % f for f in files if os.path.isfile(f[1])] + ["- [every question in full](%s)" % handoff.ready_file(run)]
    return handoff.fitted(run, form, head, [], [e for e in handoff.open_asks(state) if e.get("q")], tail)[0]


def page(issue_dir):
    """<W>/stop-draft.md, at most 600 words: fewer lessons in full when they do not fit."""
    import stop_page
    lessons = (read_json(os.path.join(work_of(issue_dir), "lessons.json"), {}) or {}).get("lessons") or []
    for most in range(len(lessons), -1, -1):
        text = page_text(issue_dir, most)
        if len(stop_page.LINK.sub(r"\1", text).split()) <= 600:
            break
    write(os.path.join(work_of(issue_dir), "stop-draft.md"), text)
    return {"ok": True, "page": os.path.join(work_of(issue_dir), "stop-draft.md")}


RECORDS_TASK = ("After the person's yes: for each lesson of `%s` that goes to a decision record (%s), draft one record with the decision-record "
                "skill, from the lesson's `adr` brief, as proposed, in the project's folder of decision records. Collect the template of a "
                "decision record first. Write no other file and change no lesson. Hand in `done` with one line in `decisions` for each record, "
                "naming it in `record`.")


def decisions(issue_dir, manifest=None):
    """Who drafts the decision records, after the yes; then the list of them (S6)."""
    import argparse as ap
    import agent_brief
    import handoff
    run, work = run_of(issue_dir), work_of(issue_dir)
    lessons = [l for l in (read_json(os.path.join(work, "lessons.json"), {}) or {}).get("lessons") or [] if l.get("goes_to") == "adr"]
    if not lessons:
        return {"ok": True, "next": "go-on", "plain": "No lesson goes to a decision record."}
    done = [f for f in handoff.read(run)["forms"] if f["role"] == ROLE and f.get("job") == "records" and f["status"] == "done"]
    if done:
        adr_dir = places.path("adr") + "/"
        made = [d["record"] for f in done for d in f.get("decisions") or [] if d.get("record")]
        made += [c for f in done for c in f.get("changed") or [] if c.startswith(adr_dir) and re.match(r"\d+-", os.path.basename(c))]
        made = sorted(set(made))
        write(os.path.join(work, "adrs.json"), json.dumps({"records": made}, indent=1) + "\n")
        return {"ok": True, "next": "go-on", "records": made}
    lessons_file = os.path.join(work, "lessons.json")
    args = ap.Namespace(agent=ROLE, job="records", run=work, input=["the lessons=" + lessons_file, "what happened=" + os.path.join(work, "lessons-input.json")],
                        text=None, say=[RECORDS_TASK % (lessons_file, ", ".join(l.get("id", "?") for l in lessons))], plain=None, task=None, plan=None,
                        base=None, limits=agent_brief.LIMITS, manifest=manifest or run.manifest_file)
    out = agent_brief.write_brief(args, ".")
    if not out["ok"]:
        return {"ok": False, "plain": out["plain"]}
    return {"ok": True, "next": "start", "agent": ROLE, "prompt": out["prompt"], "model": handoff.model_of(run, ROLE, "design"),
            **({"effort": out["effort"]} if out.get("effort") else {})}


def main(argv, run=default_run):
    p = argparse.ArgumentParser(description="The lessons of learn-work.")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--input")
    c.add_argument("--lessons")
    c.add_argument("--issue-dir")
    for name in ("page", "decisions"):
        x = sub.add_parser(name)
        x.add_argument("--issue-dir", required=True)
        x.add_argument("--manifest")
    g = sub.add_parser("gate")
    g.add_argument("--stop", choices=("on", "off"), required=True)
    g.add_argument("--reply")
    pr = sub.add_parser("propose")
    pr.add_argument("--input", required=True)
    pr.add_argument("--lessons", required=True)
    pr.add_argument("--tool", default=".garura/core/tools/context/context.py")
    pr.add_argument("--out", required=True)
    pr.add_argument("--run")
    tp = sub.add_parser("to-phoenix")
    tp.add_argument("--page", action="append")
    tp.add_argument("--by")
    tp.add_argument("--reply")
    tp.add_argument("--tool", default=".garura/core/tools/context/context.py")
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
    if a.cmd == "check" and a.issue_dir:
        result = check_run(a.issue_dir)
        print(json.dumps(result))
        return 0 if result["ok"] else (2 if "error" in result else 1)
    if a.cmd in ("page", "decisions"):
        result = page(a.issue_dir) if a.cmd == "page" else decisions(a.issue_dir, a.manifest)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    if a.cmd == "check" and not (a.input and a.lessons):
        p.error("check needs --issue-dir, or --input and --lessons")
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
        result = held or propose(inp, data, a.tool, a.out, run, the_yes(a.run) if a.run else None)
    elif a.cmd == "to-phoenix":
        result = to_phoenix(a.tool, a.page or [], a.by, a.reply, run)
    elif a.cmd == "status":
        result = status(a.issue_dir, a.step)
    else:
        result = record(a)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
