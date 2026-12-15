#!/usr/bin/env python3
"""
learning.py — how context grows from what a project had to find out (#1108).

When `ask` says that a question is unanswered, the worker researches it and hands the answer over. From there it goes up, one step at a time:

  answer        keeps an answer from the model or the web as waiting. Nothing gives it to anybody. With the source `person` it is a correction: what a person said is right, and
                what was asked or proposed before. Their own words need no further yes in their project, so it counts at once. Only the command that heard the person may hand it over.
  approve       a person said yes: the answer counts in this issue. `refuse` is the other word. Both keep who and when. This file cannot know that
                a person really said it: the command that asked the person is the only one that may call them. No setting skips this.
  keep          puts an approved answer in the project's long-term context, so a later issue has it with no research and no new yes.
  rule_draft    writes a rule for choosing that other projects can use (rules.py): from an approved answer, or in the words of a worker that learned something while it
                worked. That one says what it rests on: a finding of the work, a page it opened, or what the model knows. It is a draft of the project and nobody is given it.
  rule_submit   hands the rule to the reviewer of Phoenix context (submissions.py). The project never decides there. A rule that rests on the web or the model needs a
                person's yes first, so it is submitted with who said it (by).
  rule_status   every rule this project wants to pass on, and what became of it

An answer from outside is a context update (updates.py) with a question, so there is one way in which something waits for a person. The rules a project
passes on are kept in its long-term context, in the folder `learning`, which no lookup reads: a draft or a submission is never used.

Standard library only.
"""

import json
import os

import library
import rules
from gathered import folder_of, write_whole
from library import ANSWERS, LEARNING
from pull import Refusal
from submissions import make
from updates import now

STATES = {"waiting": "waiting", "approved": "waiting", "applied": "approved", "rejected": "refused"}  # approved and not yet written: the yes was cut off


# --- an answer from outside ----------------------------------------------------------------------

def page(about):
    """The answer as it is written once a person approves it. Where it came from stands with it, so whoever gets it can see it."""
    where = "\n".join(f"Source, opened and read: {link}" for link in about["links"]) or "No source was opened for this answer: it is what the model knew."
    if about["source"] == "person":
        where = "A person of this project said this." + (f"\nIt takes the place of: {library.words(about['instead_of'])}" if about.get("instead_of") else "")
    return f"# {library.words(about['question'])}\n\n{library.ANSWER}\n{about['answer'].strip()}\n\n{where}\n"


def shown(update, about):
    return {"id": update["id"], "issue": update["issue"], "role": about["role"], "question": about["question"], "answer": about["answer"], "source": about["source"],
            "links": about["links"], "state": STATES[update["status"]], "by": update["decided_by"], "decided_at": update["decided_at"], "reason": about.get("reason"),
            **({"instead_of": about["instead_of"]} if about.get("instead_of") else {})}


def profile(engine, issue, role, question):
    """What the project is, as the role said when it asked: the facts a rule drawn from the answer hangs on."""
    from asking import Kept, same
    records = Kept(engine).records(issue, role)
    asked = [r for r in records if same(question) in {same(q) for q in r["questions"] + r["unanswered"]}] or records
    return library.with_facts(asked[-1]) if asked else None


def answer(engine, request):
    if request["source"] == "web" and not request.get("links"):
        raise Refusal("bad_request", "An answer from the web comes with the address of each page that was opened and read.")
    if (request["source"] == "person") != bool(request.get("by")) or request.get("instead_of") and request["source"] != "person":
        raise Refusal("bad_request", "The words of a person come with who said them (by) and, when they correct something, with what was asked or proposed before (instead_of). No other answer has either.")
    store, issue = engine.updates(), request.get("issue")
    about = {"links": [], **{k: request[k] for k in ("role", "question", "answer", "source", "links", "instead_of") if k in request},
             "project": profile(engine, issue, request["role"], request["question"])}
    uid = store.next_id()
    update = store.propose({"issue": issue, "missing": request["question"], "target_path": f"{folder_of(issue)}/context/answers/{uid}.md", "draft_source": request["source"],
                            "draft": page(about), "sources": [], "requested_by": request["role"]}, about)
    if request["source"] == "person":
        return decided(engine, {"id": uid, "by": request["by"]}, "approve")
    return {"answer": shown(update, about)}


def found(engine, uid):
    path, record = engine.updates().find(uid)
    if not record.get("about"):
        raise Refusal("not_found", f"{uid} is no answer from outside.", "short-term")
    return path, record


def decided(engine, request, verdict):
    store = engine.updates()
    _, record = found(engine, request["id"])
    if not (verdict == "approve" and record["update"]["status"] == "approved"):  # a yes that was cut off before it was written is only written
        store.decide({"id": request["id"], "verdict": verdict, "by": request["by"], "reply": request.get("reason") or verdict, "decided_in": "session"})
    if verdict == "approve":
        store.apply({"id": request["id"]})
    path, record = found(engine, request["id"])
    record["about"]["reason"] = request.get("reason")
    store.save(path, record)
    return {"answer": shown(record["update"], record["about"])}


def approve(engine, request):
    return decided(engine, request, "approve")


def refuse(engine, request):
    return decided(engine, request, "reject")


def approved(engine, uid):
    """An answer from outside that a person approved, or a refusal."""
    _, record = found(engine, uid)
    if STATES[record["update"]["status"]] != "approved":
        raise Refusal("not_approved", f"{uid} is {STATES[record['update']['status']]}: only an answer a person approved goes further.", "short-term")
    return record["update"], record["about"]


def home(engine, *parts):
    """A place in the project's long-term context, relative to the project's root."""
    return "/".join([engine.s["project_folders"][0], *parts])


def used_file(engine):
    """Where this project counts what each role used (search.Used)."""
    return os.path.join(engine.root("project"), home(engine, LEARNING, "used.json"))


def keep(engine, request):
    update, about = approved(engine, request["id"])
    path = home(engine, ANSWERS, f"{update['id']}-{'no-issue' if update['issue'] is None else 'issue-%s' % update['issue']}.md")
    front = f'---\napproved_by: "{rules.one_line(update["decided_by"])}"\napproved_at: "{update["decided_at"]}"\nsource: {about["source"]}\n---\n\n'
    write_whole(os.path.join(engine.root("project"), path), front + update["draft"])
    return {"answer": shown(update, about), "written": {"tier": "project", "path": path}}


# --- the rules a project passes on ------------------------------------------------------------------

class Ledger:
    """One small file for each rule this project wants to pass on."""

    def __init__(self, engine):
        self.engine, self.folder = engine, os.path.join(engine.root("project"), home(engine, LEARNING, "rules"))

    def all(self):
        names = sorted(os.listdir(self.folder)) if os.path.isdir(self.folder) else []
        return [self.get(n[:-5]) for n in names if n.endswith(".json")]

    def get(self, rule_id):
        path = os.path.join(self.folder, rule_id + ".json")
        if not os.path.isfile(path):
            return None
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError) as exc:
            raise Refusal("unreadable", f"The record of the rule {rule_id} is not whole: {exc}.", "project") from exc

    def save(self, rule):
        write_whole(os.path.join(self.folder, rule["id"] + ".json"), json.dumps(rule, indent=1, ensure_ascii=False) + "\n")

    def shown(self, rule):
        return {**{k: rule[k] for k in ("id", "answer", "state", "when", "do", "because", "how", "link", "reason", "decides")}, "rule": rule["title"], "points_to": rule["subject"]}


def answer_behind(engine):
    """For each rule this project passed on, by the name the finder gives it: the id of the answer it was made of."""
    return {rules.name_of(r["id"]): r["answer"] for r in Ledger(engine).all() if r["answer"]}


def people(engine):
    return {u["decided_by"] for u in engine.updates().list() if u.get("decided_by")}


def noticed(request):
    """What a worker learned while it worked, as an approved answer is told: what it rests on stands with it."""
    if len({"title", "when", "do", "because", "role"} & set(request)) < 5 or not request.get("rests_on") or (request["source"] == "web") != bool(request.get("links")):
        raise Refusal("bad_request", "A rule with no approved answer behind it needs role, title, when, do, because, source and rests_on, and a link when it rests on the web.")
    return {"id": None, "decided_at": now()}, {"source": request["source"], "links": request.get("links") or []}


def rule_draft(engine, request):
    if ("id" in request) == ("source" in request):
        raise Refusal("bad_request", "A rule rests on an approved answer (id), or on a finding, the web or what the model knows (source).")
    update, about = approved(engine, request["id"]) if "id" in request else noticed(request)
    given = {k: request[k] for k in ("title", "when", "do", "because", "decides") if k in request}
    parts, seen, cost = ({}, [], None) if len(set(given) - {"decides"}) == 4 else rules.word(engine, about)
    day = update["decided_at"][:10]
    where = "The answer was found on the web" if about["source"] == "web" else "The answer is what a model knew, with no source opened" if not about["links"] else "The answer came from a model"
    came = f"A project that met these conditions asked this. {where}, and a person approved it on {day}." if about["source"] != "person" else f"A person corrected this in a project that met these conditions, on {day}."
    if not update["id"]:
        what = {"finding": "was a finding of the work", "web": "was read on the web", "model": "is what a model knew, with no source opened"}[about["source"]]
        came = f"Learned in a project that met these conditions, on {day}. It {what}: {request['rests_on'].strip()}"
    rule = {**rules.whole({**parts, **given}), "subject": request.get("points_to") or [], "points_to": [], "answer": update["id"], "how": "\n".join([came] + [f"Source: {link}" for link in about["links"]])}
    if rule["subject"]:
        held = {p["title"]: p["path"] for p in library.Catalogue(engine, engine.s["finder_cache"]).get(False)["pages"]}
        gone = [s for s in rule["subject"] if s not in held]
        if gone:
            raise Refusal("not_found", f"Phoenix context holds no subject called {gone[0]!r}.", "phoenix")
        rule["points_to"] = [held[s] for s in rule["subject"]]
    rules.check(engine, rule, people(engine), seen)
    ledger, rule_id, role = Ledger(engine), rules.slug(rule["title"]), request.get("role") or about.get("role")
    before = ledger.get(rule_id)
    if before and before.get("role") not in (None, role):  # another role called its rule the same: both are kept, and neither sees the other
        rule_id = f"{rule_id}-{role}"
        before = ledger.get(rule_id)
    if before and before["state"] in ("submitted", "approved"):
        raise Refusal("wrong_state", f"The rule {rule_id} is {before['state']} already.", "project")
    rule.update(id=rule_id, role=role, needs_yes=not update["id"] and about["source"] != "finding", state="drafted", link=None, branch=None, reason=None, attempt=before["attempt"] if before else 0)
    ledger.save(rule)
    spent = {"model": engine.s["finder_model"], "model_calls": int(cost is not None), **(cost or {"usd": 0, "seconds": 0, "tokens_in": 0, "tokens_out": 0})}
    return {"rule": ledger.shown(rule), "cost": spent}


def rule_submit(engine, request):
    ledger = Ledger(engine)
    rule = ledger.get(request["id"])
    if not rule:
        raise Refusal("not_found", f"No rule {request['id']} was drafted in this project.", "project")
    if rule["state"] != "drafted":
        raise Refusal("wrong_state", f"The rule {rule['id']} is {rule['state']}: only a draft is submitted.", "project")
    if rule.get("needs_yes"):
        if not request.get("by"):
            raise Refusal("not_approved", f"The rule {rule['id']} rests on the web or on what a model knew: it goes further only with a person's yes (by).", "project")
        rule["how"] += f"\nA person approved it on {now()[:10]}."
        rule["needs_yes"] = False
    rules.check(engine, rule, people(engine) | {request["by"]} if request.get("by") else people(engine))  # once more: the project may have names now that it had not when the rule was drafted
    rule["attempt"] += 1
    body = "\n\n".join(["A project found this out and a person there approved the answer. It asks that the next project of this kind gets it as a rule.",
                        "Holds for: " + "; ".join(f"{k}: {v}" for k, v in rule["when"].items()) + ".", *([f"Says what to decide about: {', '.join(rule['decides'])}."] if rule["decides"] else []), f"What to do: {rule['do']}", f"Because: {rule['because']}", rule["how"],
                        "Merge it to approve it. Close it to refuse it, and say why in a comment: the project reads your last one."])
    rule.update(make(engine).submit(rule["id"], rules.written(rule), rule["title"], body, rule["attempt"]), state="submitted")
    ledger.save(rule)
    return {"rule": ledger.shown(rule)}


def rule_status(engine, request):
    """Every rule of this project, with its state read back from where it was submitted."""
    ledger, out, notes = Ledger(engine), [], []
    for rule in ledger.all():
        if rule["state"] == "submitted":
            try:
                rule["state"], rule["reason"] = make(engine).state(rule)
            except (Refusal, ValueError, KeyError) as exc:
                notes.append(f"What became of {rule['id']} could not be read, so its last known state is shown. {exc}")
            if rule["state"] != "submitted":
                ledger.save(rule)
            if rule["state"] == "approved":  # the list on this machine is a day old at most; this makes it new at the next piece of work
                library.Catalogue(engine, engine.s["finder_cache"]).forget()
        out.append(ledger.shown(rule))
    return {"rules": out, "notes": notes}
