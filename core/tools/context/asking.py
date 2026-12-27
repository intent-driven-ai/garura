#!/usr/bin/env python3
"""
asking.py — what a worker asks the context tool for, and what it is given (#1108).

  offers   which kinds of context are held, and the subjects of each. No model runs.
  ask      what this role needs to know for this work in this project, as sections in the words they were written in. A request that was already
           answered in this issue is answered from what was kept, and no model runs. The caller may say which search it wants (finder.SEARCHES), and name its topics and
           the facts of its project.
  have     what this role was already given in this issue. No model runs.
  gaps     the subjects that are offered and that this issue does not hold for this role. No model runs. Whether what it
           has is enough is for the worker to judge, never for this tool.
  prepare  once for each version of the context: what a request needs and the pages do not say. The only command here that may take
           a minute, so it is run when nobody waits. An ask works without it, and says so.
  used     when a piece of work is finished, a command's script says which of the sections a role was given it really used, by their ids. They are only counted, in
           one file of the project, so that a search can bring what this role needed before. No model runs.
  trace    for a person or a check: where a section, a side of a conflict or an option came from. The only command here that names a place.

Every answer is kept in the issue's short-term context, in <issue>/context/asked/<role>.json, with the version of each
source. An answer the quick search gave because the finder could not run is kept with `degraded` (what was asked for and why), as a quick one
that nobody judged, so a later full ask tries the finder again. When that search failed too, the ask is kept with no sections and
`unanswered_because`, and the refusal goes on to the caller; a command's stop page names both kinds. A lookup never reads that file, and the finder never does either: what one role was told is not a source for
another.

A new decision or not: something that would make the project take on something it has not chosen is a new decision,
and a person decides it (the command that asked sees to that, not this tool). One that follows from a decision the project
has accepted is not. The same goes for an open choice with its options. The finder says which decision it follows from; this file looks whether that decision exists
and is accepted, and marks the section as a new decision when it is not so.

Standard library only.
"""

import datetime
import hashlib
import json
import os
import re

import learning
import library
import search
from finder import SEARCHES, make
from gathered import folder_of, issue_of, write_whole
from library import FROM, KINDS
from pull import Refusal

ASKED = "context/asked"  # inside an issue's short-term folder
ABOUT = {
    "engineering-practices": "How good work is done and checked: coding, testing, reviewing, security, performance and the rules work is held to.",
    "technical-standards": "How products are built: their structure, their technology, where they run and how people use them.",
    "domain-knowledge": "What is known about the business subject, and what this product must do.",
    "templates": "The shape a document or a file is written in.",
    "project-decisions": "What this project has decided and a person accepted.",
}
USUAL = (  # the kinds a role of this name usually needs, for a first look; a worker asks for what it wants
    (("review", "audit"), ("engineering-practices", "technical-standards", "project-decisions", "domain-knowledge")),
    (("lead", "architect"), ("technical-standards", "engineering-practices", "project-decisions", "domain-knowledge", "templates")),
    (("build", "develop", "engineer", "test"), ("technical-standards", "engineering-practices", "project-decisions", "domain-knowledge")),
    (("product", "owner", "analyst", "spec"), ("domain-knowledge", "templates", "project-decisions")),
    (("design", "ux"), ("technical-standards", "domain-knowledge", "project-decisions")),
)
TIES = ("stack", "cloud", "platform")  # the conditions that tie a subject to one technology


def usual(role):
    return list(next((kinds for words, kinds in USUAL if any(w in role for w in words)), KINDS))


def same(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Kept:
    """What each role of an issue was given, in the issue's short-term context."""

    def __init__(self, engine):
        self.root = engine.root("short-term")

    def path(self, issue, role):
        return os.path.join(self.root, folder_of(issue), *ASKED.split("/"), f"{role}.json")

    def records(self, issue, role):
        path = self.path(issue, role)
        if not os.path.isfile(path):
            return []
        try:
            with open(path, encoding="utf-8") as fh:
                return list(json.load(fh)["asked"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise Refusal("unreadable", f"What the role {role} was given in issue {issue} is kept in a file that is not whole: {exc}.",
                          "short-term") from exc

    def save(self, issue, role, records):
        write_whole(self.path(issue, role), json.dumps({"issue": issue, "role": role, "asked": records}, indent=1, ensure_ascii=False) + "\n")

    def roles(self, issue):
        folder = os.path.dirname(self.path(issue, "x"))
        return sorted(n[:-5] for n in os.listdir(folder) if n.endswith(".json")) if os.path.isdir(folder) else []


def decisions_here(engine, issue, role=None):
    """What stands as a decision for this role: approved in this issue, kept for the project, or an accepted decision record."""
    kept = [e for e in library.project_pages(engine, issue) if e.get("name")]
    return library.issue_notes(engine, issue, role) + kept + library.decisions(engine.s.get("decisions"))


def near_state(engine, issue, role):
    """What the project has accepted and what this issue holds, as one mark. When it changed since a request was
    answered, for example because a person accepted a decision, the request is looked up again."""
    held = [f"{e['path']} {library.short_hash(e['text'])}" for e in decisions_here(engine, issue, role)] + [f"{r['path']} {r['version']}" for r in library.project_rules(engine)]
    return hashlib.sha256("\n".join(held).encode()).hexdigest()[:16]


def accepted(engine, issue, role):
    """The names of the decisions of this project a person accepted."""
    return {e["name"] for e in decisions_here(engine, issue, role) if e.get("name")}


def given_id(issue, text, source):
    raw = json.dumps([issue, text, source["tier"], source["path"], source["version"], source["start"]])
    return f"c{issue or 0}-{hashlib.sha256(raw.encode()).hexdigest()[:12]}"


def with_ids(request, answer, decisions):
    """The finder's answer as it is kept: each statement with its id, and each choice marked (see the top of this file)."""
    issue, sections, choices = request["issue"], [], []
    given = [{"id": given_id(issue, r["rule"], r["source"]), **r, "from": FROM[r["source"]["tier"]], "version": r["source"]["version"]} for r in answer["rules"]]
    led_by = lambda part: [given[k]["id"] for k in part["led_by"]]  # noqa: E731
    for i in answer["sections"]:
        follows = i["follows"] if i["follows"] in decisions else None
        sections.append({"id": given_id(issue, i["heading"], i["source"]), **{k: i[k] for k in ("subject", "heading", "text", "kind")},
                         "from": FROM[i["source"]["tier"]], "version": i["source"]["version"], "new_decision": bool(i["follows"]) and not follows,
                         "follows": follows, "only_if": i["only_if"], "disputed": i["disputed"], "led_by": led_by(i), "source": i["source"]})
    conflicts = [{"about": c["about"], "separates": c["separates"], "sides": [
        {"id": given_id(issue, s["says"], s["source"]), **{k: s[k] for k in ("says", "subject", "kind")}, "from": FROM[s["source"]["tier"]],
         "version": s["source"]["version"], "source": s["source"]} for s in c["sides"]]} for c in answer["conflicts"]]
    for c in answer["choices"]:
        follows = [o["follows"] if o["follows"] in decisions else None for o in c["options"]]
        choices.append({"about": request["questions"][c["question"] - 1] if 0 < c["question"] <= len(request["questions"]) else request["work"],
                        "decides": c["decides"], "new_decision": None in follows, "follows": None if None in follows else follows[0], "options": [
                            {"id": given_id(issue, o["option"], o["source"]), **{k: o[k] for k in ("option", "fits", "does_not_fit", "kind")},
                             "from": FROM[o["source"]["tier"]], "version": o["source"]["version"], "led_by": led_by(o), "source": o["source"]} for o in c["options"]]})
    return {"rules": given, "sections": sections, "conflicts": conflicts, "choices": choices, **{k: answer[k] for k in ("unanswered", "missing_facts", "notes", "cost")}}


def shown(record):
    """A kept answer as the worker sees it: no place anywhere in it."""
    bare = lambda part: {k: v for k, v in part.items() if k != "source"}  # noqa: E731
    return {"rules": [bare(r) for r in record["rules"]], "sections": [bare(i) for i in record["sections"]],
            "conflicts": [dict(c, sides=[bare(s) for s in c["sides"]]) for c in record["conflicts"]],
            "choices": [dict(c, options=[bare(o) for o in c["options"]]) for c in record["choices"]],
            **{k: record[k] for k in ("unanswered", "missing_facts", "notes")}}


def asked_how(record):
    """The search of a kept answer, and what it was told. One that was kept before there were several was a full one."""
    return {"search": record.get("search", "full"), "judged": record.get("judged", True), "topics": record.get("topics", []), "facts": record.get("facts", {})}


def joined(parts):
    """Several answers to one piece of work, as one. What two of them hold comes once."""
    mark = lambda v: v.get("id") or json.dumps(v) if isinstance(v, dict) else v  # noqa: E731
    out = {"rules": [], "sections": [], "conflicts": [], "choices": [], "unanswered": [], "missing_facts": [], "notes": []}
    for part in parts:
        for key, values in out.items():
            held = {mark(v) for v in values}
            values += [v for v in part[key] if mark(v) not in held]
    return out


def ask(engine, request):
    issue, role = request.get("issue"), request["role"]
    want = [k for k in KINDS if k in request["want"]]
    questions = [q.strip() for q in request.get("questions") or []]
    how, facts = request.get("search") or engine.s["finder_search"], {k: v.strip() for k, v in (request.get("facts") or {}).items()}
    topics = list({same(t): t.strip() for t in request.get("topics") or []}.values())
    kept = Kept(engine)
    records = kept.records(issue, role)
    state = near_state(engine, issue, role)
    about = [r for r in records if same(r["work"]) == same(request["work"]) and same(r["project"]) == same(request["project"]) and r["near"] == state
             and (asked_how(r)["search"], asked_how(r)["facts"]) == (how, facts) and not r.get("unanswered_because")]  # an ask nothing answered is asked again
    # only what was not asked before is asked now: a kind for this work, or a question or a topic over kinds already asked for. A full search looks over everything, so a topic is nothing new to it
    known = {k for r in about for k in r["want"]}
    put = {same(q) for r in about for q in r["questions"]}
    new_kinds, new_questions = [k for k in want if k not in known], [q for q in questions if same(q) not in put]
    told = {same(t) for r in about for t in asked_how(r)["topics"]}
    new_topics = [t for t in topics if same(t) not in told] if how != "full" else []
    cost = {"model": engine.s["finder_model"], "model_calls": 0, "usd": 0, "seconds": 0, "tokens_in": 0, "tokens_out": 0}
    if new_kinds or new_questions or new_topics:
        asked = {"issue": issue, "role": role, "work": request["work"], "project": request["project"],
                 "want": want if new_questions or new_topics else new_kinds, "questions": new_questions,
                 "search": how, "topics": topics if new_kinds else new_topics, "facts": facts}
        asks = {k: asked[k] for k in ("work", "project", "want", "questions", "search", "topics", "facts")}
        try:
            answer = make(engine).find(asked, may_renew=not kept.roles(issue))
        except Refusal as failed:
            if failed.code == "finder_unavailable" and getattr(failed, "unanswered_because", None):
                empty = {"rules": [], "sections": [], "conflicts": [], "choices": [], "unanswered": [], "missing_facts": [], "notes": [], "cost": cost}
                kept.save(issue, role, kept.records(issue, role) + [{**asks, "search": "quick", "judged": False, "at": now(), "near": state, **empty,
                                                                       "unanswered_because": failed.unanswered_because}])
            raise
        degraded = answer.pop("degraded", None)
        record = {**asks, "judged": how != "quick" and not degraded, "at": now(), "near": state,
                  **({"search": "quick", "degraded": degraded} if degraded else {}), **with_ids(asked, answer, accepted(engine, issue, role))}
        cost = record["cost"]
        kept.save(issue, role, kept.records(issue, role) + [record])
        about.append(record)
    else:
        degraded = None
    return {"issue": issue, "role": role, "search": how, "judged": how != "quick" and not degraded, **({"degraded": degraded} if degraded else {}),
            **joined([shown(r) for r in about]), "cost": cost}


def have(engine, request):
    records = Kept(engine).records(request.get("issue"), request["role"])
    return {"issue": request.get("issue"), "role": request["role"],
            "held": [{**{k: r[k] for k in ("work", "project", "want", "questions", "at")}, **asked_how(r), **shown(r)} for r in records]}


def statements(record):
    """Every statement of a kept answer that has a source."""
    return record["rules"] + record["sections"] + [s for c in record["conflicts"] for s in c["sides"]] + [o for c in record["choices"] for o in c["options"]]


def offers(engine, request):
    held = make(engine).offers()
    role = request.get("role")
    order = usual(role) + [k for k in KINDS if k not in usual(role)] if role else KINDS
    out = {"kinds": [{"kind": k, "about": ABOUT[k], "subjects": [{x: s[x] for x in ("subject", "from")} for s in held["kinds"][k]],
                      **({"usual_for_this_role": k in usual(role)} if role else {})} for k in order],
           "searches": [{"search": name, "about": about, "default": name == engine.s["finder_search"]} for name, about in SEARCHES.items()],
           "version": held["version"], "listed_at": datetime.datetime.fromtimestamp(held["made"], datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "notes": [] if held["decisions_known"] else ["The place of the project's decision records is not set, so none is listed."]}
    return out


def prepare(engine, request):
    """With `if_new`, for a caller that starts it in the background: nothing is done twice, and a person can turn it off."""
    return make(engine).prepare(if_new=request.get("if_new", False))


def fits(ties, project):
    """False for a subject that is tied to a technology, a cloud or a platform the project does not name."""
    for key in TIES:
        words = [w for w in re.split(r"[-\s/,]+", str(ties.get(key, "")).lower()) if len(w) > 2 and w not in ("any", "app", "router")]
        names = re.sub(r"next\.?js", "nextjs", project.lower()).replace("google cloud", "gcp google cloud").replace("node.js", "node")
        if words and not any(re.search(rf"(?<![\w]){re.escape(w)}(?![\w])", names) for w in words):
            return False
    return str(ties.get("is_agent", "")).lower() != "true" or bool(re.search(r"\b(agent|agentic|model|llm|ai)\b", project.lower()))


def gaps(engine, request):
    issue, role = request.get("issue"), request["role"]
    finder = make(engine)
    records, held = Kept(engine).records(issue, role), finder.offers(may_renew=False)
    sources = {(p["tier"], p["path"]): p for r in records for p in (s["source"] for s in statements(r))}
    titles = {finder.title_of(s) for s in sources.values()}
    asked = {k for r in records if same(r["work"]) == same(request["work"]) for k in r["want"]}
    kinds = []
    for kind in usual(role):
        subjects = [s["subject"] for s in held["kinds"][kind] if fits(s["ties"], request["project"])]
        kinds.append({"kind": kind, "asked_for_this_work": kind in asked, "held": [s for s in subjects if s in titles],
                      "not_held": [s for s in subjects if s not in titles]})
    return {"issue": issue, "role": role, "kinds": kinds, "unanswered": list(dict.fromkeys(u for r in records for u in r["unanswered"]))}


def used(engine, request):
    """Count which pages of Phoenix context a role really used in one finished piece of work: the ones behind the ids it names, as far as this role was given them."""
    issue, role = request.get("issue"), request["role"]
    records, ids = Kept(engine).records(issue, role), set(request["ids"])
    paths = {p["source"]["path"] for r in records for p in statements(r) if p["id"] in ids and p["source"]["tier"] == "phoenix"}
    work = f"{issue if issue is not None else records[0]['at'] if records else None} {request['for_command']}"  # work with no issue is told by when it began to ask
    new = bool(paths) and search.Used(learning.used_file(engine)).add(work, role, paths)
    return {"issue": issue, "role": role, "counted": len(paths) if new else 0}


def trace(engine, request):
    """Where one statement came from, and whether its source still says it."""
    wanted = request["id"]
    issue, kept = issue_of(wanted[1:].rpartition("-")[0]) or None, Kept(engine)
    for role in kept.roles(issue):
        for r in kept.records(issue, role):
            for part in statements(r):
                if part["id"] == wanted:
                    source = part["source"]
                    finder = make(engine)
                    return {"id": wanted, "role": role, "says": part.get("says") or part.get("rule") or part.get("heading") or part.get("option") or part["subject"], "at": r["at"],
                            "source": {"tier": source["tier"], "path": source["path"], "version": source["version"],
                                       "start": source["start"], "end": source["end"], "quote": source["quote"], "text": finder.source_text(source)},
                            "still_there": finder.still_says(source)}
    raise Refusal("not_found", f"Nothing with the id {wanted} was given in {folder_of(issue)}.", "short-term")
