#!/usr/bin/env python3
"""
check_contract.py — keep the context tool's contract, its samples and its folder in step.

    python3 contract/check_contract.py [--contract contract/v6.json]

Four checks, all from this folder alone (standard library only, Python 3.10 or newer):
  1. every sample in samples/ matches the contract: its request against the
     command's request shape, its response against the command's response shape;
  2. every sample also keeps the contract's answer rules (answer_rules): no tier
     is skipped silently, the first answer stops the lookup, results come from
     tiers looked in, short-term context is the request's issue only, a context
     update moves waiting -> approved or rejected -> applied with a person's word,
     and a fingerprint is the sha256 of the text it travels with;
  3. every sample in samples/broken/ fails at least one of those;
  4. the boundary: no file in the tool's folder names a path inside a project, the
     framework's source tree or a home folder, and no Python file imports from
     outside the standard library or the folder.

Prints a JSON report. Exit 0 when all hold, 1 when any fails, 2 on a usage error.

The contract is written in a subset of JSON Schema (2020-12): type (with number), const, enum,
properties, required, additionalProperties, items, minItems, minLength, minimum,
pattern, oneOf and local $ref. This file validates exactly that subset. Its own
tests are in test_check_contract.py.
"""

import argparse
import ast
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)

# Strings that would tie the folder to one project's layout, the framework's source
# tree, or one machine. Built from parts so this file does not trip its own scan.
FORBIDDEN = tuple("".join(parts) for parts in (
    (".", "garura/"), (".", "claude/"), ("core/", "components"), ("core/", "grounding"),
    ("docs/", "adr"), ("/", "Users/"), ("/", "home/"),
))

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def same(a, b):
    """JSON equality: true is not 1, and 1 is not true."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    return type(a) is type(b) and a == b if isinstance(a, (int, float, str)) else a == b


def resolve(ref, root):
    if not ref.startswith("#/"):
        raise ValueError(f"only local $ref is supported: {ref}")
    node = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def validate(value, schema, root, where="$"):
    """Return a list of problems; empty means the value matches."""
    if "$ref" in schema:
        return validate(value, resolve(schema["$ref"], root), root, where)
    problems = []
    if "oneOf" in schema:
        passing = [s for s in schema["oneOf"] if not validate(value, s, root, where)]
        if len(passing) != 1:
            problems.append(f"{where}: matches {len(passing)} of the oneOf shapes, needs exactly 1")
        return problems
    if "const" in schema and not same(value, schema["const"]):
        problems.append(f"{where}: must be {schema['const']!r}")
    if "enum" in schema and not any(same(value, e) for e in schema["enum"]):
        problems.append(f"{where}: {value!r} is not one of {schema['enum']}")
    if "type" in schema:
        kinds = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(TYPES[k](value) for k in kinds):
            problems.append(f"{where}: must be {' or '.join(kinds)}")
            return problems
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                problems.append(f"{where}: missing {key!r}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    problems.append(f"{where}: unexpected {key!r}")
        for key, sub in props.items():
            if key in value:
                problems += validate(value[key], sub, root, f"{where}.{key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            problems.append(f"{where}: needs at least {schema['minItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                problems += validate(item, schema["items"], root, f"{where}[{i}]")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            problems.append(f"{where}: too short")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            problems.append(f"{where}: {value!r} does not match {schema['pattern']}")
    if TYPES["integer"](value) and "minimum" in schema and value < schema["minimum"]:
        problems.append(f"{where}: below {schema['minimum']}")
    return problems


AROUND = 3  # lines before and after a cited source that a decision record keeps


def fingerprint(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def in_issue(path, issue):
    """A short-term path belongs to the issue when it starts with '<issue>/'."""
    return isinstance(path, str) and issue is not None and path.startswith(f"{issue}/")


def check_scope(request, response):
    """Short-term context is only the request's issue (answer rule short_term_is_this_issue)."""
    problems = []
    issue, command = request.get("issue"), response.get("command")
    found = response.get("hits", response.get("matches", [])) if command in ("find", "search") else []
    if command == "read":
        found = [response]
    if command == "cite":
        found = [st.get("source", {}) for st in request.get("trace", [])] + [response.get("stored", {})]
    if command == "citations":
        found = [st.get("source", {}) for r in response.get("records", []) for st in r.get("trace", [])]
        for r in response.get("records", []):
            if r.get("issue") != issue:
                problems.append(f"citations answered a record of issue {r.get('issue')}, not {issue}")
    for r in found:
        if r.get("tier") == "short-term" and not in_issue(r.get("path"), issue):
            problems.append(f"short-term path {r.get('path')!r} is outside issue {issue}: short-term context is that issue only")
    return problems


def check_update(u):
    """One update record agrees with its status (answer rules update_matches_its_status, short_term_update_names_its_issue)."""
    problems = []
    status, uid = u.get("status"), u.get("id")
    decision = [u.get(k) for k in ("decided_by", "reply", "decided_at", "decided_in")]
    if status == "waiting" and (any(v is not None for v in decision) or u.get("applied_version") is not None):
        problems.append(f"update {uid} is waiting but carries a decision")
    if status in ("approved", "rejected", "applied") and any(v is None for v in decision):
        problems.append(f"update {uid} is {status} but no person's decision is recorded")
    if status in ("approved", "rejected") and u.get("applied_version") is not None:
        problems.append(f"update {uid} is {status} but has an applied_version")
    if status == "applied" and u.get("target_tier") == "phoenix" and u.get("applied_version") is None:
        problems.append(f"update {uid} was applied to Phoenix context with no commit")
    if u.get("target_tier") == "short-term" and not in_issue(u.get("target_path"), "_unfiled" if u.get("issue") is None else u["issue"]):
        problems.append(f"update {uid} goes to short-term context but its path is not in its issue {u.get('issue')}")
    if u.get("draft_source") in ("web", "model") and u.get("target_tier") != "short-term":
        problems.append(f"update {uid} was drafted by research but targets {u.get('target_tier')!r}: it goes to short-term context first")
    return problems


def check_lifecycle(request, response):
    """The steps of a context update: propose waits, decide records the person, apply writes only approved."""
    command = response.get("command")
    updates = response.get("updates", []) if command == "updates" else [response.get("update", {})]
    if command not in ("propose", "decide", "apply", "updates"):
        return []
    problems = []
    for u in updates:
        problems += check_update(u)
    u = updates[0] if updates else {}
    if command == "propose":
        if u.get("status") != "waiting":
            problems.append(f"propose answered {u.get('status')!r}: a new update waits for a person")
        for key in ("missing", "target_tier", "target_path", "draft", "draft_source", "sources", "requested_by"):
            if u.get(key) != request.get(key):
                problems.append(f"propose changed {key}: the update must carry it as given")
        if u.get("issue") != request.get("issue"):
            problems.append("propose changed issue: the update must carry it as given")
        if u.get("blocking") != request.get("blocking", False):
            problems.append("propose changed blocking: the update must carry it as given")
    if command in ("decide", "apply") and u.get("id") != request.get("id"):
        problems.append(f"{command} answered update {u.get('id')!r}, not {request.get('id')!r}")
    if command == "decide":
        expected = {"approve": "approved", "reject": "rejected"}.get(request.get("verdict"))
        if u.get("status") != expected:
            problems.append(f"decide {request.get('verdict')!r} answered {u.get('status')!r}, not {expected!r}")
        if u.get("decided_by") != request.get("by") or u.get("reply") != request.get("reply"):
            problems.append("decide must record the person and their reply exactly as given")
        if u.get("decided_in") != request.get("decided_in"):
            problems.append("decide must record where the person decided (decided_in) exactly as given")
    if command == "apply":
        written = response.get("written", {})
        if u.get("status") != "applied":
            problems.append(f"apply answered ok for an update that is {u.get('status')!r}: only an approved update is applied")
        if written.get("tier") != u.get("target_tier") or written.get("path") != u.get("target_path"):
            problems.append("apply wrote somewhere other than the update's target_tier and target_path")
        if u.get("applied_version") != written.get("version"):
            problems.append("apply's applied_version is not the version it wrote")
    if command == "updates" and request.get("status"):
        for x in updates:
            if x.get("status") != request["status"]:
                problems.append(f"updates asked for {request['status']!r} but lists {x.get('id')} as {x.get('status')!r}")
    return problems


def refusal(command, request):
    """Why the contract refuses this request with bad_request, or None (answer rule refusals)."""
    if request.get("tier") and request.get("every_tier"):
        return "tier with every_tier"
    if command in ("find", "search") and request.get("tier") == "short-term" and request.get("issue") is None:
        return "tier short-term without an issue"
    if command == "read":
        start, end = request.get("start"), request.get("end")
        if start is not None and end is not None and end < start:
            return "a read with end before start"
        if request.get("tier") == "short-term" and not in_issue(request.get("path"), request.get("issue")):
            return f"a read of short-term path {request.get('path')!r} outside issue {request.get('issue')}"
    return None


def check_read(request, response):
    """read answers what was asked (answer rule read_answers_what_was_asked)."""
    problems = []
    if response.get("tier") != request.get("tier") or response.get("path") != request.get("path"):
        problems.append("read answered another tier or file than the one asked")
    if response.get("start") != request.get("start", 1):
        problems.append("read answered another start line than the one asked")
    if "end" in request and response.get("end") != request["end"]:
        problems.append("read answered another end line than the one asked")
    if isinstance(response.get("start"), int) and isinstance(response.get("end"), int) and response["end"] < response["start"]:
        problems.append("read answered an end before its start")
    if "text" in response and "fingerprint" in response and response["fingerprint"] != fingerprint(response["text"]):
        problems.append("read fingerprint is not the sha256 of its text")
    return problems


def check_gather(request, response):
    """gather accounts for every page asked for, and copies only into its own run's folder
    (answer rule gather_names_every_page)."""
    problems = []
    issue = request.get("issue")
    folder = f"{'_unfiled' if issue is None else issue}/context/{request.get('for_command')}"
    asked = {p["page"]: p for p in request.get("pages", [])}
    got = {p["page"]: p for p in response.get("pages", [])}
    gone = {p["page"]: p for p in response.get("missing", [])}
    if set(got) | set(gone) != set(asked) or set(got) & set(gone):
        problems.append("gather must name each page asked for once: copied, or missing")
    for page, entry in got.items():
        if entry.get("copy") != f"{folder}/pages/{page}":
            problems.append(f"the copy of {page} is at {entry.get('copy')!r}, not in {folder}/pages/")
        if entry.get("tier") == "short-term" and not in_issue(entry.get("path"), issue):
            problems.append(f"{page} came from short-term path {entry.get('path')!r}, outside issue {issue}")
    if response.get("list") != f"{folder}/gather.json":
        problems.append(f"gather's list is at {response.get('list')!r}, not {folder}/gather.json")
    if response.get("complete") != (not any(m.get("must") for m in gone.values())):
        problems.append("complete must be false exactly when a page asked for with must is missing")
    for page, ask in asked.items():
        if ask.get("must") and not (got.get(page) or gone.get(page) or {}).get("must"):
            problems.append(f"{page} was asked for with must, and the answer does not say so")
    return problems


PLACE = re.compile(r"\b(?:knowledge|standards)/[\w-]+(?:[/.][\w-]+)+")


def every_text(value):
    """Each piece of text in an answer, however deep."""
    if isinstance(value, str):
        yield value
    for part in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        yield from every_text(part)


def check_asked(request, response):
    """What a worker is given holds no place, and each choice is marked as the rules say (answer rules
    an_answer_names_no_place, given_ids_name_their_issue, follows_is_not_new, answered_from_what_is_kept, judged_by_a_model)."""
    problems = []
    if response["command"] not in ("trace", "prepare"):
        problems += [f"the answer names a place in the context: {found[0]}" for t in every_text(response) if (found := PLACE.search(re.sub(r"https?://\S+", "", t)))]
    answers = response.get("held", [response]) if response["command"] in ("ask", "have") else []
    for given in answers:
        sides = [c["sides"] for c in given["conflicts"]]
        for part in given["rules"] + given["sections"] + [s for pair in sides for s in pair] + [o for c in given["choices"] for o in c["options"]]:
            if not part["id"].startswith(f"c{request.get('issue') or 0}-"):
                problems.append(f"{part['id']} is not an id of issue {request.get('issue')}")
        problems += [f"{i.get('id') or i['about']} follows from a decision, so it is not a new one" for i in given["sections"] + given["choices"]
                     if i["follows"] and i["new_decision"]]
        problems += ["both sides of a conflict are the same statement" for pair in sides if len({s["id"] for s in pair}) < len(pair)]
    for given in answers:
        if given["judged"] == (given["search"] == "quick" or bool(given.get("degraded"))):
            problems.append(f"an answer of the search {given['search']} says judged {given['judged']}")
        if given.get("degraded") and given["degraded"]["from"] != given["search"]:
            problems.append("a degraded answer names another search than the one asked for")
        known = {r["id"] for r in given["rules"]}
        problems += [f"{i.get('subject') or i['option']} was led by a rule that is not in the answer" for i in given["sections"] + [o for c in given["choices"] for o in c["options"]]
                     if set(i["led_by"]) - known]
    if response["command"] == "ask" and response["cost"]["model_calls"] == 0 and response["cost"]["usd"]:
        problems.append("no model ran, and the answer says it cost something")
    if response["command"] == "ask" and (request.get("search", response["search"]) != response["search"] or response["search"] == "quick" and response["cost"]["model_calls"]):
        problems.append("the answer is of another search than the one asked for, or a quick search ran a model")
    if response["command"] == "offers" and sum(s["default"] for s in response["searches"]) != 1:
        problems.append("exactly one search is the one used when the caller names none")
    if response["command"] in ("ask", "have", "gaps", "used") and (response["issue"], response["role"]) != (request.get("issue"), request.get("role")):
        problems.append("the answer is for another issue or another role than the one asked")
    if response["command"] == "trace" and (response["id"] != request.get("id") or response["source"]["end"] < response["source"]["start"]
                                           or (response["still_there"] and response["source"]["text"] is None)):
        problems.append("trace must answer the id asked for, with lines in order, and a source that is gone is not still there")
    return problems


def check_learned(request, response):
    """The steps from an answer from outside to a rule of Phoenix context (answer rules outside_waits_for_a_person, passed_on_rules)."""
    problems, command = [], response["command"]
    said = response.get("answer")
    if said:
        by_person = said["source"] == "person"  # their own words need no further yes
        want = {"answer": "approved" if by_person else "waiting", "refuse": "refused"}.get(command, "approved")
        if said["state"] != want:
            problems.append(f"{command} answered {said['state']!r}, not {want!r}")
        if (said["by"] is None) != (want == "waiting") or (said["decided_at"] is None) != (want == "waiting"):
            problems.append("an answer has a person and a time exactly when it was decided")
        if (command in ("approve", "refuse") or command == "answer" and by_person) and said["by"] != request.get("by"):
            problems.append(f"{command} must record the person exactly as given")
        if command != "answer" and said["id"] != request.get("id"):
            problems.append(f"{command} answered {said['id']}, not {request.get('id')}")
        if said["source"] == "web" and not said["links"]:
            problems.append("an answer from the web has no address")
    for r in [response["rule"]] if "rule" in response else response.get("rules", []) if command == "rule-status" else []:
        if not r["when"] or not all(isinstance(v, str) and v.strip() for v in r["when"].values()):
            problems.append(f"{r['id']} does not say when it holds")
        if r["reason"] is not None and r["state"] != "refused":
            problems.append(f"{r['id']} has a reason, and it was not refused")
    if command == "rule-draft" and (response["rule"]["state"] != "drafted" or response["rule"]["link"] is not None):
        problems.append("a new draft is drafted and was sent nowhere")
    if command == "rule-submit" and (response["rule"]["state"], response["rule"]["id"]) != ("submitted", request.get("id")):
        problems.append("rule-submit answers the rule asked for, as submitted")
    return problems


def check_meaning(sample, contract):
    """The contract's answer_rules, which a shape alone cannot express."""
    request, response = sample.get("request", {}), sample.get("response", {})
    if not isinstance(response, dict):
        return []
    reason = refusal(sample.get("command"), request)
    if reason:
        code = (response.get("error") or {}).get("code") if response.get("ok") is False else None
        return [] if code == "bad_request" else [f"{reason} must be answered bad_request, not {code or 'ok'}"]
    if response.get("ok") is not True:
        return []
    problems = check_scope(request, response) + check_lifecycle(request, response)
    order = contract["lookup_order"]
    if request.get("issue") is None:
        # no issue, no short-term context: the lookup order starts at project context
        order = [t for t in order if t != "short-term"]
    if response.get("command") in ("find", "search"):
        looked, answered = response.get("looked_in", []), response.get("answered_by")
        asked, every = request.get("tier"), request.get("every_tier") is True
        expected_all = [asked] if asked else order
        if [t for t in order if t in looked] != looked:
            problems.append("looked_in is not in lookup order" if all(t in order for t in looked)
                            else "looked_in has short-term context, but the request names no issue")
        if answered is None and looked != expected_all:
            problems.append(f"nothing found after looking in {looked}, not {expected_all}: a tier was skipped")
        if every and looked != order:
            problems.append(f"every_tier looked in {looked}, not every tier")
        if answered is not None and not every and looked and looked[-1] != answered:
            problems.append(f"the lookup went on past {answered!r}, the first tier that answered")
        results = response.get("hits", response.get("matches", []))
        for r in results:
            if r.get("tier") not in looked:
                problems.append(f"a result comes from {r.get('tier')!r}, which is not in looked_in")
        first = next((t for t in order if any(r.get("tier") == t for r in results)), None)
        if answered != first:
            problems.append(f"answered_by is {answered!r}, but the first tier with a result is {first!r}")
        for h in response.get("hits", []):
            if "text" in h and "fingerprint" in h and h["fingerprint"] != fingerprint(h["text"]):
                problems.append(f"hit {h.get('path')}:{h.get('line')} fingerprint is not the sha256 of its text")
    if response.get("command") == "read":
        problems += check_read(request, response)
    if response.get("command") == "citations":
        problems += check_citations(request, response)
    if response.get("command") == "gather":
        problems += check_gather(request, response)
    if response.get("command") in ("offers", "ask", "have", "gaps", "prepare", "trace", "used"):
        problems += check_asked(request, response)
    if response.get("command") in ("answer", "approve", "refuse", "keep", "rule-draft", "rule-submit", "rule-status"):
        problems += check_learned(request, response)
    if response.get("command") == "judge":
        problems += check_judged(request, response)
    return problems


def check_judged(request, response):
    """What the context tool says of each lesson (answer rule judged_lessons)."""
    problems, answers = [], response.get("answers", [])
    if [a["id"] for a in answers] != [x["id"] for x in request.get("lessons", [])]:
        problems.append("not every lesson was answered, once and in order")
    if answers and all(a["verdict"] == "not-judged" for a in answers):
        problems.append("nobody judged any of the lessons, so the request is refused")
    for a in answers:
        if (a["says"] is not None) != (a["verdict"] in ("already-said", "out-of-date")):
            problems.append(f"{a['id']} is {a['verdict']}, and says is {'there' if a['says'] else 'missing'}")
        if a["verdict"] == "out-of-date" and a["says"] and a["says"]["tier"] != "project":
            problems.append(f"{a['id']}: only this project's own context can be out of date")
        if a["shelf"] == "work-intelligence" and a["verdict"] in ("new", "seen-once") and (len(set(a["seen_on"])) > 1) != (a["verdict"] == "new"):
            problems.append(f"{a['id']} is work intelligence seen on {len(set(a['seen_on']))} issues, and {a['verdict']}")
    return problems


def check_around(src):
    """The lines around a source start at most AROUND before it, end at most AROUND after it,
    and hold its text in its place (answer rule around_holds_the_text)."""
    around = src.get("around") or {}
    start, end = src.get("start", 0), src.get("end", 0)
    lines = around.get("text", "").split("\n")
    if not (start - AROUND <= around.get("start", 0) <= start and end <= around.get("end", 0) <= end + AROUND):
        return f"its lines around run {around.get('start')}–{around.get('end')}, not within {AROUND} of {start}–{end}"
    if len(lines) != around["end"] - around["start"] + 1:
        return f"its lines around hold {len(lines)} lines, not {around['end'] - around['start'] + 1}"
    if "\n".join(lines[start - around["start"]:end - around["start"] + 1]) != src.get("text"):
        return "its lines around do not hold its text in its place"
    return None


def check_citations(request, response):
    """A decision record's trace and the problems a check found (answer rules citations_problems,
    cited_text_is_its_fingerprint, around_holds_the_text)."""
    problems = []
    records = {r.get("citation_id"): r for r in response.get("records", [])}
    for r in records.values():
        for n, st in enumerate(r.get("trace", []), 1):
            src = st.get("source", {})
            if "text" in src and src.get("fingerprint") != fingerprint(src["text"]):
                problems.append(f"record {r.get('citation_id')} step {n}: the fingerprint is not the sha256 of its text")
            elif (wrong := check_around(src)):
                problems.append(f"record {r.get('citation_id')} step {n}: {wrong}")
    if not request.get("check") and response.get("problems"):
        problems.append("citations listed problems without check (answer rule citations_problems)")
    for pr in response.get("problems", []):
        r = records.get(pr.get("citation_id"))
        if r is None:
            problems.append(f"a problem names {pr.get('citation_id')!r}, which is not among the records")
            continue
        trace, step = r.get("trace", []), pr.get("step")
        if pr.get("problem") == "no_source":
            if trace or step is not None or pr.get("source") is not None:
                problems.append(f"record {pr['citation_id']}: no_source is only for a record with no trace, with step and source null")
        elif step is None or not 1 <= step <= len(trace) or pr.get("source") != trace[step - 1].get("source"):
            problems.append(f"record {pr['citation_id']}: a problem's step must name the trace step whose source it is")
        elif (pr.get("now") is None) != (pr.get("now_around") is None) or (pr.get("problem") == "source_missing") != (pr.get("now") is None):
            problems.append(f"record {pr['citation_id']}: now and now_around are set for a changed source and null for a missing one")
    return problems


def check_sample(sample, contract):
    """Problems with one sample file's content."""
    command = sample.get("command")
    spec = contract["commands"].get(command)
    if spec is None:
        return [f"unknown command {command!r}"]
    if "request" not in sample or "response" not in sample:
        return ["a sample needs both request and response"]
    problems = []
    problems += validate(sample["request"], spec["request"], contract, "request")
    problems += validate(sample["response"], spec["response"], contract, "response")
    response = sample["response"]
    if isinstance(response, dict) and response.get("command") != command:
        problems.append(f"response.command is {response.get('command')!r}, sample is for {command!r}")
    if not problems:
        problems += check_meaning(sample, contract)
    return problems


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def samples_in(folder):
    if not os.path.isdir(folder):
        return []
    return sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".json"))


def check_imports(text, rel, stdlib, local):
    """Problems with one Python file's imports, read from its syntax tree."""
    problems = []
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        return [f"{rel}: cannot be parsed ({exc.msg})"]
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        for name in names:
            top = name.split(".")[0]
            if top not in stdlib and top not in local:
                problems.append(f"{rel}: imports {top!r}, not standard library or this folder")
        if isinstance(node, ast.Call):
            fn = node.func
            called = fn.id if isinstance(fn, ast.Name) else fn.attr if isinstance(fn, ast.Attribute) else ""
            if called in ("__import__", "import_module"):
                problems.append(f"{rel}: imports by name at run time ({called}), which this check cannot follow")
    return problems


def check_boundary(root=TOOL):
    """Problems that tie the folder to a project, a machine, or code outside it."""
    stdlib = getattr(sys, "stdlib_module_names", None)
    if stdlib is None:
        return ["the boundary check needs Python 3.10 or newer to know the standard library"]
    problems = []
    local = {os.path.splitext(f)[0] for _, _, files in os.walk(root) for f in files if f.endswith(".py")}
    for dirpath, dirnames, files in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in files:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            try:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, OSError):
                continue
            for needle in FORBIDDEN:
                if needle in text:
                    problems.append(f"{rel}: names {needle!r}")
            if name.endswith(".py"):
                problems += check_imports(text, rel, set(stdlib), local)
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--contract", default=os.path.join(HERE, "v6.json"))
    ns = ap.parse_args(argv)
    try:
        contract = load(ns.contract)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": f"cannot read the contract: {exc}"}))
        return 2

    good, broken = {}, {}
    for path in samples_in(os.path.join(HERE, "samples")):
        good[os.path.basename(path)] = check_sample(load(path), contract)
    for path in samples_in(os.path.join(HERE, "samples", "broken")):
        broken[os.path.basename(path)] = check_sample(load(path), contract)

    covered = {load(p).get("command") for p in samples_in(os.path.join(HERE, "samples"))}
    uncovered = sorted(set(contract["commands"]) - covered)
    good_failed = {k: v for k, v in good.items() if v}
    broken_passed = sorted(k for k, v in broken.items() if not v)
    boundary = check_boundary()

    ok = not good_failed and not broken_passed and not uncovered and bool(broken) and not boundary
    report = {
        "ok": ok,
        "contract": os.path.relpath(ns.contract, TOOL),
        "contract_version": contract.get("contract_version"),
        "samples_checked": len(good),
        "samples_failed": good_failed,
        "commands_without_a_sample": uncovered,
        "broken_checked": len(broken),
        "broken_that_passed": broken_passed,
        "broken_reasons": {k: v[:2] for k, v in broken.items() if v},
        "boundary_problems": boundary,
    }
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
