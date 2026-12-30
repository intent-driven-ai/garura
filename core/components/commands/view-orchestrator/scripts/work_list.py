#!/usr/bin/env python3
"""The list of a project's work to come, and what its panel shows once a minute.

    python3 work_list.py show                       where the list and the notes are, and what the list holds
    python3 work_list.py start [--take-over]        make the list when there is none, and name this session its orchestrator. When another
                                                    session is named, it stays, and `before` says so; --take-over is for after the person's yes
    python3 work_list.py put --issue N [--in next|later] [--title T] [--name "few words"]
            [--hurts stops|promise|wastes|annoys --said-by reporter|session|person] [--blast small|medium|large]
            [--after 12 13] [--home bi-1 cap-booking] [--serves fn-a fn-b] [--pin | --no-pin]
    python3 work_list.py group --issues N M ... --title "their words"     the person makes these one group; it stays whole
    python3 work_list.py group --title "their words" --none               it is no group of its own any more
    python3 work_list.py out --issue N              take an issue out of Next and Later
    python3 work_list.py waits --issue N --on M [--why "it is built on its code"]     N lands after M, because it is built on code of M
                                                    that has not landed (--on none: it no longer waits)
    python3 work_list.py landed --issue N [--says "the reminder is sent once" --page <a page of the model it made untrue> ...]
    python3 work_list.py settled --issue N          the model says now what the drift of N names: its lines go (another orchestrator kept them as
                                                    words, so only the person can say so)
    python3 work_list.py order                      put Next in order again and print it
    python3 work_list.py minute                     what the panel shows from the tracker and the model, as one line of JSON

The list is <profile>/work-tracker/<project>.json, one for each project, outside the repository, with the notes beside it in
<project>.md. <profile> is $CLAUDE_CONFIG_DIR, else ~/.claude. A list the person's own orchestrator kept there is read as it is, and
before it is written the first time it is copied to <project>.before-garura.json. Two folders can give one <project>, such as my-app and
my_app: `project` in the list holds the folder it is for, and another folder is refused.
It holds: next and later (short lines that end in the issue's number), names (issue: a few words), rank (issue: hurts, said_by,
blast, after, pinned), home (issue: its intent and capability), serves (issue: the parts of the product model it is about), groups
(what `order` makes), under (issue: the one it waits for), why (issue: the reason it waits), sessions
(a session's name: its issue, when the name does not start with the number), drift (what landed and made a page untrue), products and
capabilities (the models, the main one first; a short name for a capability).

The order. Issues with one home are one group: at most 3, and a large one alone. The first question that tells two groups apart
decides: can it start now (nothing in `after`), how badly it hurts (its worst issue), how much code it changes (added up, the
smaller first), and then the older. A pinned group stands first. An issue with no answers yet stands last.

A group the person names themselves stays whole, whatever its size and however many issues it has, also under a project's own order.
Their words stand where the business intent would: as the home of each of its issues, ["their words", ""], and once in `whole`; the
home an issue had before stays in `former`, and comes back when it leaves the group. An issue
that serves an intent the model does not hold says so the same way, `intent: their words`. The person's own orchestrator writes both so
too.

A project may have an order of its own: the page work-intelligence/next-work.md of its context, read through the context tool. Under
"## Recommendation" it holds a list, of which each line may be left out:
    - Group by: capability                (or intent, or nothing: each issue alone)
    - Most in a group: 3
    - Alone: large                        (or medium, or nothing: the size from which an issue is a group of its own)
    - Hurts, worst first: safety, stops, promise, wastes, annoys       (the words `put --hurts` then takes)
    - Order by: what can start, how badly it hurts, smaller first, older first       (also larger first and newer first)
It takes the place of Garura's order whole. A page with a line that cannot be understood is not followed at all: Garura's order is
used, and the panel says so and names the line.

Who said how badly it hurts counts: the person before the reporter, the reporter before the session. A weaker word never replaces a
stronger one. The reporter's own line in the issue, `Hurts: ...`, counts only when they may write to the project: on a public tracker
anybody can file an issue.

`minute` asks the one tracker client (_shared/tracker.py) what is open and what closed or merged in the last 7 days, takes what
landed out of the list, and works out the drift: landed work whose parts the model does not hold, and pages the work made untrue
that nobody changed since. What it must remember for that stands in <project>.panel.json beside the list.

Every verb prints JSON or plain lines and exits 0, or says in one line why not and exits 1. Python 3 with PyYAML.
"""
import argparse
import contextlib
import datetime
import fcntl
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import approvals  # noqa: E402
import copies  # noqa: E402
import issue_id  # noqa: E402
import gather  # noqa: E402  (the context tool, which a command's script may ask)
import places  # noqa: E402
import tasks  # noqa: E402
import tracker  # noqa: E402

HURTS = ("stops", "promise", "wastes", "annoys")
BLAST = ("small", "medium", "large")
SAID_BY = ("session", "reporter", "person")  # the weakest first
SIZE = {"small": 1, "medium": 3, "large": 9}
IN_A_GROUP = 3
RULE_PAGE = "core/context/work-intelligence/next-work.md"
OWN_RULE = {"from": "garura", "group": "capability", "most": IN_A_GROUP, "alone": "large", "hurts": HURTS, "order": ("start", "hurts", "smaller", "older")}
ORDER_WORDS = {"what can start": "start", "how badly it hurts": "hurts", "smaller first": "smaller", "larger first": "larger", "older first": "older", "newer first": "newer"}
DAYS = 7
OPEN_MOST = 100
EMPTY = {"orchestrator": "", "next": [], "later": [], "names": {}, "rank": {}, "home": {}, "serves": {}, "groups": [], "under": {},
         "why": {}, "sessions": {}, "drift": [], "products": [], "capabilities": {}, "whole": [], "former": {}}
PER_ISSUE = ("rank", "home", "former", "under", "why")  # what an issue leaves behind when it has landed; its name and its parts stay
SERVES = re.compile(r"(?im)^\W*serves\W*:\W*(?:([a-z0-9][a-z0-9-]*)\s+)?((?:(?:bi-\d+|cap-[a-z0-9-]+|fn-[a-z0-9-]+)[\s,]*)+)")
PART = re.compile(r"\b(?:bi-\d+|cap-[a-z0-9-]+|fn-[a-z0-9-]+)\b")
HARM = re.compile(r"(?im)^\W*(?:how badly it )?hurts\W*:\W*(.+)$")
HARM_WORDS = (("stop", "stops"), ("promise", "promise"), ("waste", "wastes"), ("annoy", "annoys"))
GONE = ("superseded", "dropped")


class Wrong(Exception):
    """Something the one who called can put right."""


# --- where it is ---------------------------------------------------------------------------------

def project_of(folder="."):
    """The project's main folder, also from a worktree."""
    ran = subprocess.run(["git", "-C", folder, "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True)
    common = ran.stdout.strip()
    return common[:-len("/.git")] if ran.returncode == 0 and common.endswith("/.git") else os.path.realpath(folder)


def base_of(root):
    folder = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "work-tracker")
    return os.path.join(folder, re.sub(r"[^A-Za-z0-9]+", "-", root))


def read_json(path, empty):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return empty
    except ValueError as exc:
        raise Wrong("The list is not valid JSON, so nothing was changed: %s (%s)" % (path, exc)) from exc


def write_text(path, text):
    """The whole file or nothing of it, through a file of its own: a name somebody could have laid a link at is never written to."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    handle, own = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".garura-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(own, path)
    except BaseException:
        os.unlink(own)
        raise


def write_json(path, data):
    write_text(path, json.dumps(data, indent=2, ensure_ascii=False))


def of_this_project(data, base, root):
    """The list, when it is this project's. One that says no project yet is taken as it is, and says it once it is written."""
    whose = (data or {}).get("project")
    if whose and os.path.realpath(whose) != os.path.realpath(root):
        raise Wrong("The list %s.json is of another project, %s: the two folders have almost the same name. Nothing was read or changed. "
                    "Rename one of the folders, or move its list." % (base, whose))
    return data


def list_of(base, root):
    """What stands in the project's list, with every key, and {} for one that is not there."""
    data = of_this_project(read_json(base + ".json", None), base, root)
    return dict({k: type(v)() for k, v in EMPTY.items()}, **data) if data is not None else {}


def notes_of(base, root):
    """The project's notes. They stand beside its list, so with no list, or another project's, they say nothing about this one."""
    return read_text(base + ".md") if list_of(base, root) else ""


@contextlib.contextmanager
def locked(base):
    os.makedirs(os.path.dirname(base), exist_ok=True)
    with open(base + ".lock", "w", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def first_copy(base, data):
    """The list as another orchestrator kept it stays beside it, once, before this one changes it."""
    if data is not None and "project" not in data and not os.path.lexists(base + ".before-garura.json"):
        write_json(base + ".before-garura.json", data)


@contextlib.contextmanager
def changing(base, root):
    """The list, for one writer at a time. It is written only when something in it changed."""
    with locked(base):
        kept = data = of_this_project(read_json(base + ".json", None), base, root)
        if data is None:
            raise Wrong("There is no list for this project yet: run `start` first.")
        before, kept = json.dumps(data, sort_keys=True), json.loads(json.dumps(kept))
        for key, empty in EMPTY.items():
            data.setdefault(key, type(empty)())
        yield data
        if json.dumps(data, sort_keys=True) != before:
            first_copy(base, kept)
            data["project"] = root
            write_json(base + ".json", data)


# --- the order -----------------------------------------------------------------------------------

def number(line):
    """The issue a line of the list is about: "Book a visit (#12)", or "... (PAY-123)"."""
    m = re.search(r"\((%s)\)$" % issue_id.ANY, line) or re.match(r"(%s)\b" % issue_id.ANY, line)
    return m.group(1).lstrip("#") if m else None


def in_name(name, ids):
    """The issues a session's name says it has: all it starts with, else the one it names. Only what is an id in this project counts, so
    a session named after ADR-081 has no issue."""
    start = re.match(r"(?:%s[\s,:]*)+" % ids.reference, name or "")
    return [str(n) for n in (ids.named(start.group(0)) if start else ids.named(name)[:1])]


def an_issue(text):
    if not re.fullmatch(r"\d+|%s" % issue_id.ANY, text):
        raise argparse.ArgumentTypeError("%s is no issue; give its number, or its key" % text)
    return text.lstrip("#")


shown, age = issue_id.shown, issue_id.order  # as a person reads it; what tells the older of two


def rule_in(text):
    """The order a project's page asks for, or the line of it that cannot be understood, as text."""
    part = re.search(r"(?ms)^## Recommendation\s*\n(.*?)(?=^## |\Z)", text)
    lines = re.findall(r"(?m)^\s*[-*]\s+(.+?)\s*$", part.group(1) if part else "")
    if not lines:
        return "it has no list under \"## Recommendation\""
    rule = dict(OWN_RULE, **{"from": "project"})
    for line in lines:
        key, _, value = line.replace("`", "").partition(":")
        key, value = key.strip("* ").lower(), value.strip(" .").lower()
        words = [w.strip() for w in value.split(",") if w.strip()]
        if key == "group by" and value in ("capability", "intent", "nothing"):
            rule["group"] = value
        elif key == "most in a group" and re.fullmatch(r"[1-9]", value):
            rule["most"] = int(value)
        elif key == "alone" and value in ("large", "medium", "nothing"):
            rule["alone"] = value
        elif key == "hurts, worst first" and words and len(set(words)) == len(words) and all(re.fullmatch(r"[a-z][a-z-]*", w) for w in words):
            rule["hurts"] = tuple(words)
        elif key == "order by" and words and len(set(words)) == len(words) and all(w in ORDER_WORDS for w in words):
            rule["order"] = tuple(ORDER_WORDS[w] for w in words)
        else:
            return "\"%s\"" % line
    return rule


def rule_of(root):
    """(the order of this project, what to say about it). A page is followed whole or not at all."""
    if not os.path.exists(os.path.join(root, ".garura", RULE_PAGE)):
        return OWN_RULE, []
    try:
        page = gather.ask(root, "read", {"tier": "project", "path": RULE_PAGE})["text"]
    except gather.BadGather as exc:
        return OWN_RULE, ["This project's own order for Next could not be read, so Garura's is used: %s" % exc]
    rule = rule_in(page)
    if isinstance(rule, str):
        return OWN_RULE, ["This project's own order for Next cannot be understood, so Garura's is used: %s." % rule]
    return rule, []


def is_ranked(rank, rule=OWN_RULE):
    return bool(rank) and rank.get("hurts") in rule["hurts"] and rank.get("blast") in BLAST


def place(rule, pinned, after, hurts, blast, first):
    """Where work stands: a pinned one first, and then the questions of the rule, one after the other."""
    (prefix, count), size = age(first), BLAST.index(blast)
    answers = {"start": bool(after), "hurts": rule["hurts"].index(hurts), "smaller": size, "larger": -size, "older": (prefix, count), "newer": (prefix, -count)}
    return (not pinned, *[answers[q] for q in rule["order"]], (prefix, count))


def group(issues, intent, capability, rank, rule):
    size = sum(SIZE[rank[n]["blast"]] for n in issues)
    after = {a for n in issues for a in rank[n].get("after") or []} - set(issues)
    return {"intent": intent, "capability": capability, "issues": issues, **({"by": "intent"} if rule["group"] == "intent" and intent else {}),
            "hurts": min((rank[n]["hurts"] for n in issues), key=rule["hurts"].index),
            "blast": "small" if size < SIZE["medium"] else "medium" if size < SIZE["large"] else "large",
            "after": sorted(after, key=age), "pinned": any(rank[n].get("pinned") for n in issues)}


def groups_of(issues, rank, home, rule=OWN_RULE):
    """The issues as groups, in the order the questions give. An issue with no home stands alone."""
    homes = {}
    for n in sorted(issues, key=lambda n: place(rule, rank[n].get("pinned"), rank[n].get("after"), rank[n]["hurts"], rank[n]["blast"], n)):
        intent, capability = home.get(n) or ("", "")
        key = {"capability": (intent, capability), "intent": (intent, ""), "nothing": (intent, capability, n)}[rule["group"]]
        homes.setdefault(key if intent else ("", "", n), []).append(n)
    out, from_size = [], BLAST.index(rule["alone"]) if rule["alone"] in BLAST else len(BLAST)
    for (intent, capability, *_), mine in homes.items():
        alone = [n for n in mine if BLAST.index(rank[n]["blast"]) >= from_size]
        rest = [n for n in mine if n not in alone]
        parts = [[n] for n in alone] + [rest[i:i + rule["most"]] for i in range(0, len(rest), rule["most"])]
        out += [group(part, intent, capability, rank, rule) for part in parts]
    return sorted(out, key=lambda g: place(rule, g["pinned"], g["after"], g["hurts"], g["blast"], min(g["issues"], key=age)))


def is_part(text):
    """Is it the id of a part of a model, bi-1 or garura:bi-1, and no words of a person?"""
    return bool(PART.fullmatch(text.split(":")[-1].strip()))


def words_of(data, n):
    """What the person called the work an issue belongs to, when its home is their words and no intent of the model; else ""."""
    intent = (data["home"].get(str(n)) or [""])[0]
    return "" if is_part(intent) else intent


def named_group(data, issues):
    """The words of the group the person named that holds all of these issues, or None."""
    words = {words_of(data, n) for n in issues}
    return next(iter(words)) if len(words) == 1 and words <= set(data.get("whole") or []) else None


def whole(words, members, rank, rule):
    """A group the person named, of its issues that stand in Next. The ones nobody judged yet stand in it too, at its end."""
    judged = sorted((n for n in members if is_ranked(rank.get(n), rule)),
                    key=lambda n: place(rule, rank[n].get("pinned"), rank[n].get("after"), rank[n]["hurts"], rank[n]["blast"], n))
    rest = [n for n in members if n not in judged]
    made = group(judged, words, "", rank, rule) if judged else {"intent": words, "capability": "", "hurts": "", "blast": "", "after": [], "pinned": False}
    return dict(made, issues=judged + rest, after=[a for a in made["after"] if a not in members])


def order(data, rule=OWN_RULE):
    rank, there = data["rank"], [number(line) for line in data["next"] if number(line)]
    by_person = [whole(words, members, rank, rule) for words in data.get("whole") or [] for members in [[n for n in there if words_of(data, n) == words]] if members]
    theirs = {n for g in by_person for n in g["issues"]}
    lines = {number(line): line for line in data["next"] if number(line) in theirs or is_ranked(rank.get(number(line)), rule)}
    groups = groups_of([n for n in lines if n not in theirs], rank, data["home"], rule) + [g for g in by_person if g["hurts"]]
    groups.sort(key=lambda g: place(rule, g["pinned"], g["after"], g["hurts"], g["blast"], min(g["issues"], key=age)))
    data["groups"] = groups + [g for g in by_person if not g["hurts"]]
    data["next"] = [lines[n] for g in data["groups"] for n in g["issues"]] + [l for l in data["next"] if number(l) not in lines]
    data.pop("order", None)
    if rule["from"] == "project":
        data["order"] = "project"


def is_words(g):
    return bool(g["intent"]) and not is_part(g["intent"])


def in_words(data, rule=OWN_RULE):
    out = ["In this project's own order."] if rule["from"] == "project" and data["groups"] else []
    for at, g in enumerate(data["groups"], 1):
        why = [g["hurts"], g["blast"], "after " + ", ".join(map(shown, g["after"])) if g["after"] else "can start now"] if g["hurts"] else ["not judged yet"]
        out.append("%d. %s: %s" % (at, '"%s"' % g["intent"] if is_words(g) else data["capabilities"].get(g["capability"], g["capability"] or (g["intent"] if g.get("by") else "no capability named")), ", ".join(why)))
        out += ["     " + next(l for l in data["next"] if number(l) == n) for n in g["issues"]]
    theirs = {n for g in data["groups"] if is_words(g) for n in g["issues"]}
    left = [l for l in data["next"] if number(l) not in theirs and not is_ranked(data["rank"].get(number(l)), rule)]
    return "\n".join(out + (["Not judged yet, so last:"] + ["     " + l for l in left] if left else [])) or "Next is empty."


# --- changing it ---------------------------------------------------------------------------------

def put(data, a, rule):
    n = str(a.issue)
    if a.home:
        if len(a.home) != 2 or not a.home[0].split(":")[-1].startswith("bi-") or not a.home[1].split(":")[-1].startswith("cap-"):
            raise Wrong("A home is one intent and one capability, such as --home bi-1 cap-booking.")
        data["former" if words_of(data, n) else "home"][n] = a.home  # a group of the person stays whole
    if a.name:
        data["names"][n] = a.name
    if a.serves:
        data["serves"][n] = a.serves
    rank = data["rank"].setdefault(n, {})
    if a.hurts:
        if a.hurts not in rule["hurts"]:
            raise Wrong("%s is no word for how badly it hurts. This project uses: %s." % (a.hurts, ", ".join(rule["hurts"])))
        if SAID_BY.index(a.said_by) >= SAID_BY.index(rank.get("said_by", SAID_BY[0])):
            rank.update(hurts=a.hurts, said_by=a.said_by)
    if a.blast:
        rank["blast"] = a.blast
    if a.after is not None:
        rank["after"] = [str(x) for x in a.after if str(x) != n]
    if a.pin is not None:
        rank["pinned"] = a.pin
    if not rank:
        del data["rank"][n]
    if a.where:
        old = next((l for l in data["next"] + data["later"] if number(l) == n), None)
        words = a.title or a.name or data["names"].get(n)
        if not old and not words:
            raise Wrong("Say with --title what %s is, so that its line can be read." % shown(n))
        take_out(data, n)
        data[a.where].append("%s (%s)" % (words, shown(n)) if words else old)
    order(data, rule)


def name_group(data, a, rule):
    """The person's own group. An issue stands in one of them; words said again get the issues said now. The home an issue had stays
    in `former`, and comes back when it leaves the group."""
    words = " ".join(a.title.split())
    if not words or is_part(words):
        raise Wrong("A group carries the person's own words, and %s." % ("there are none" if not words else "%s is a part of the model" % words))
    if a.none and words not in data["whole"]:
        raise Wrong("There is no group \"%s\"." % words)
    if not a.none and not a.issues:
        raise Wrong("Say with --issues which issues the group holds.")
    mine = [] if a.none else [str(n) for n in a.issues]
    for n in [n for n in data["home"] if words_of(data, n) == words and n not in mine]:
        del data["home"][n]
        if n in data["former"]:
            data["home"][n] = data["former"].pop(n)
    for n in mine:
        if n in data["home"] and not words_of(data, n):
            data["former"][n] = data["home"][n]
        data["home"][n] = [words, ""]
    data["whole"] = [w for w in data["whole"] if w != words] + ([words] if mine else [])
    tidy(data)
    order(data, rule)


def tidy(data):
    """A group goes with its last issue."""
    data["whole"] = [w for w in data.get("whole") or [] if any(words_of(data, n) == w for n in data["home"])]


def take_out(data, n):
    for key in ("next", "later"):
        data[key] = [l for l in data[key] if number(l) != n]


def forget(data, landed):
    """What landed leaves Next, Later and every place where something waited for it."""
    for n in landed:
        take_out(data, n)
        for key in PER_ISSUE:
            data[key].pop(n, None)
    for r in data["rank"].values():
        if isinstance(r, dict) and r.get("after"):
            r["after"] = [x for x in r["after"] if x not in landed]
    data["under"] = {k: v for k, v in data["under"].items() if str(v) not in landed}
    data["why"] = {k: v for k, v in data["why"].items() if k in data["under"]}
    if landed and data.get("whole"):
        tidy(data)


def landed(data, a, now, rule):
    n = str(a.issue)
    forget(data, {n})
    if a.page:
        if not a.says:
            raise Wrong("Say with --says what the pages of the model do not say yet.")
        data["drift"].append({"issue": n, "says": a.says, "pages": a.page, "at": now})
    order(data, rule)


# --- the product model ---------------------------------------------------------------------------

def models(root, first=()):
    """{part id: True when it is there}, plain for the main product and as product:id for each."""
    parts, names = {}, list(first) + [p for p in places.products(root) if p not in first]
    for at, name in enumerate(names):
        path = os.path.join(root, places.top("product", root), name, "_index.yaml")
        try:
            with open(path, encoding="utf-8") as fh:
                index = yaml.load(fh, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {}
        except (OSError, yaml.YAMLError):
            continue
        for kind in ("intents", "capabilities", "features"):
            for entry in index.get(kind) or []:
                there = str(entry.get("stage") or "").split(" ")[0] not in GONE
                parts["%s:%s" % (name, entry["id"])] = there
                if kind == "intents" and there:
                    parts[as_words("intent: %s" % entry.get("title"))] = True
                if at == 0:
                    parts[entry["id"]] = there
    return parts, names


def of_product(parts, product, names):
    """The parts as the list writes them: plain for the main product, product:id for another."""
    known = product if product in names else None
    return ["%s:%s" % (known, p) if known and known != names[0] else p for p in dict.fromkeys(parts)]


def recorded(trees, issue, names):
    """The parts the commands recorded for an issue, the latest record first: its plan, the cause of its fix, its approvals."""
    for tree in trees:
        folder = os.path.join(tree, places.issue_dir(issue, tree))
        if not os.path.isdir(folder):
            continue
        product = places.remembered(tree, places.issue_dir(issue, tree))
        plan = read_text(os.path.join(tree, places.path("plan", tree, issue=issue)))
        parts = [c.split("/")[0] for b in tasks.parse_plan(plan)["blocks"] for c in b["covers"]] if plan else []
        if not parts:
            cause = "\n".join(map(read_text, sorted(glob.glob(os.path.join(glob.escape(folder), places.in_issue("context"), "fix-work*", "analysis.json")))))  # one for each repository
            parts = re.findall(r'"feature"\s*:\s*\{\s*"id"\s*:\s*"(fn-[a-z0-9-]+)"', cause)
        if not parts:
            yes = [e["by"] for e in approvals.read(text=read_text(os.path.join(tree, approvals_of(tree, issue)))) if e["command"] == "specify-product"]
            parts = re.findall(r"(?<![\w-])fn-[a-z0-9-]+", "\n".join(yes)) or re.findall(r"\bfeatures-(cap-[a-z0-9-]+?)-\d+\b", "\n".join(yes)) or re.findall(
                r"(?<![\w-])cap-[a-z0-9-]+", "\n".join(yes))
        if parts:
            return of_product(parts, product, names)
    return []


def approvals_of(tree, issue):
    return os.path.join(places.path("evidence", tree, issue=issue), "approvals.md")


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def said(data, issue, body, names):
    """The parts an issue names itself, in its line `Serves: <product> fn-a, fn-b`, else what the list holds for it."""
    m = SERVES.search(body or "")
    if m:
        return of_product(PART.findall(m.group(2)), m.group(1), names)
    kept = data["serves"].get(str(issue)) or []
    return [kept] if isinstance(kept, str) else list(kept)


def by_group(data, issue):
    """The person's words for the group an issue stands in. They say what it serves only when nothing else does."""
    return ["intent: " + words_of(data, issue)] if words_of(data, issue) else []


def as_words(part):
    """An intent named by its words, `intent: their words`, however they are spaced or written; any other part as it is."""
    return "intent: " + " ".join(part[7:].lower().split()) if part.startswith("intent:") else part


def lacks(parts, model):
    """What the model does not hold of the parts named, in words, or None when nothing is missing."""
    gone = [p for p in parts if not model.get(as_words(p))]
    if gone:
        return "not in the model: " + ", ".join('"%s"' % p[7:].strip() if p.startswith("intent:") else p.split(":")[-1] for p in gone)
    return None if any(p.split(":")[-1].startswith("fn-") for p in parts) else "no feature"


# --- the panel's minute --------------------------------------------------------------------------

def harm_said(body, rule=OWN_RULE):
    """What the issue's own line says, `Hurts: stops ...`, or None."""
    m = HARM.search(body or "")
    own = [w for w in rule["hurts"] if w not in HURTS and m and w in m.group(1).lower()]
    return own[0] if own else next((word for start, word in HARM_WORDS if m and start in m.group(1).lower()), None)


def harm_of(data, issue, reported, rule=OWN_RULE):
    """How badly an issue hurts: the person's word, else the reporter's, else the session's. What the list holds with nobody named for
    it came from the person's own orchestrator, and counts as theirs."""
    rank = data["rank"].get(str(issue)) or {}
    known = rank.get("hurts") if rank.get("hurts") in rule["hurts"] else None
    return reported if reported and (known is None or rank.get("said_by") == "session") else known


def reported_harm(client, issue, body, rule, memory):
    """The reporter's word, when they may write to the project. Who wrote an issue never changes, so the tracker is asked once."""
    said = harm_said(body, rule)
    if said is None:
        return None
    writers = memory.setdefault("writers", {})
    if writers.get(str(issue)) is None:
        try:
            writers[str(issue)] = client.author_of(issue)["member"]
        except (tracker.HostError, tracker.Unsupported):
            return None
    return said if writers[str(issue)] is True else None


def changed_since(root, page, at):
    ran = subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", page], capture_output=True, text=True)
    return ran.returncode == 0 and ran.stdout.strip().isdigit() and int(ran.stdout) > at


def done_in(recent, closed, still_open):
    """What was finished, once, as a person says it. A pull request goes under the issue it is about, as a part of it while that issue
    is open; its title loses the words a commit starts with and the numbers at its end."""
    out, seen = [], set()
    for d in recent:
        about = next(iter(d["names"]), None) if d["kind"] != "issue" else None
        n = about or d["number"]
        if n in seen or d["kind"] != "issue" and closed & set(d["names"]):
            continue
        seen.add(n)
        title = re.sub(r"^(?:\[\w+\]|[a-z]+(?:\([^)]*\))?!?:)\s+", "", d["title"])
        title = re.sub(r"(?:\s*\(%s\))+$" % issue_id.ANY, "", title) if d["kind"] != "issue" else title
        out.append({"number": n, "title": title[:1].upper() + title[1:], "is_part": about in still_open if about else False})
    return out


def minute(root, base, client, now):
    """What the panel shows from the tracker and the model."""
    kept = of_this_project(read_json(base + ".json", None), base, root)
    data = dict({k: type(v)() for k, v in EMPTY.items()}, **(kept or {}))
    memory = read_json(base + ".panel.json", {})
    memory = memory if memory.get("project", root) == root else {}  # what another folder of almost the same name left
    memory = {"landed": {}, **memory, "project": root}
    rule, notes = rule_of(root)
    out = {"ok": True, "open": [], "done": [], "drift": [], "notes": notes, "key": issue_id.of(root).project,
           "code": []}
    try:
        out["code"] = sorted(copies.where.setting(root) or {})
    except (copies.where.Stop, copies.where.settings.BadSetting) as exc:
        notes.append(str(exc))
    try:
        found = client.latest(OPEN_MOST)
    except (tracker.HostError, tracker.Unsupported) as exc:
        return dict(out, ok=False, notes=notes + ["The tracker could not be read: %s" % exc])
    since = datetime.datetime.fromtimestamp(now - DAYS * 86400, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent = [d for d in found["done"] if (d["at"] or "") >= since]
    closed = {d["number"] for d in recent if d["kind"] == "issue"}
    out["done"] = done_in(recent, closed, {i["number"] for i in found["open"]})
    model, names = models(root, data["products"])
    trees = copies.all_of(root)

    def about(n, body):
        """What an issue serves, and what it says itself when the commands recorded something else."""
        by_command, itself = recorded(trees, n, names), said(data, n, body, names)
        return by_command or itself or by_group(data, n), itself if by_command and set(itself) - set(by_command) else []

    reported = {str(i["number"]): reported_harm(client, i["number"], i["body"], rule, memory) for i in found["open"]}
    better = {n: word for n, word in reported.items() if word and (data["rank"].get(n) or {}).get("said_by") == "session" and data["rank"][n].get("hurts") != word}
    for i in found["open"]:
        serves, says_too = about(i["number"], i["body"])
        out["open"].append({"number": i["number"], "title": i["title"], "hurts": harm_of(data, i["number"], reported.get(str(i["number"])), rule), "serves": serves, "says": says_too})

    # what stands in the list and is no longer open has landed, or is not where the project's setting says
    known, gone = {str(i["number"]) for i in found["open"]}, {str(d["number"]) for d in found["done"] if d["kind"] == "issue"}
    lost = []
    for n in [number(l) for l in data["next"] + data["later"]]:
        if n and n not in known and n not in gone:
            issue = client.view_issue(n)
            if issue is None:
                lost.append(n)
            elif issue["state"] == "closed":
                gone.add(n)
    if lost:
        out["notes"].append("%s%s not found in %s. To look elsewhere, change tracker.platform in Garura's settings." % (
            ", ".join(map(shown, lost[:3])), " was" if len(lost) == 1 else " were" if len(lost) < 4 else " and %d more were" % (len(lost) - 3),
            where(client)))
    if kept is not None and (gone or better or "project" in (rule["from"], kept.get("order"))):  # the project may have changed its order
        with changing(base, root) as mine:
            forget(mine, gone)
            for n, word in better.items():  # the reporter's word comes before what a session judged
                if (mine["rank"].get(n) or {}).get("said_by") == "session":
                    mine["rank"][n].update(hurts=word, said_by="reporter")
            order(mine, rule)

    # the drift
    if model:
        unnamed = 0
        for d in (d for d in recent if d["kind"] == "issue"):
            parts = about(d["number"], d["body"])[0]
            unnamed += not parts
            if parts:
                memory["landed"][str(d["number"])] = {"title": data["names"].get(str(d["number"])) or d["title"], "parts": parts}
        for n, work in sorted(memory["landed"].items(), key=lambda kv: age(kv[0]), reverse=True):
            missing = lacks(work["parts"], model)
            if missing:
                out["drift"].append("%s: %s (%s)" % (work["title"], missing, shown(n)))
            else:
                del memory["landed"][n]
        if unnamed:
            out["drift"].append("%d landed %s no feature of the model" % (unnamed, "issue names" if unnamed == 1 else "issues name"))
    for line in data["drift"]:
        if isinstance(line, str):
            out["drift"].append(line)
        elif not all(changed_since(root, p, line["at"]) for p in line["pages"]):
            out["drift"].append("%s: %d %s out of date (%s)" % (line["says"], len(line["pages"]), "page" if len(line["pages"]) == 1 else "pages", shown(line["issue"])))
    if os.path.isdir(os.path.dirname(base)) or memory["landed"]:
        write_json(base + ".panel.json", memory)
    return out


def where(client):
    return {"local": "this project's files", "github": "GitHub", "gitlab": "GitLab"}.get(client.issues_on, client.issues_on)


# --- the command line ----------------------------------------------------------------------------

def show(root, base):
    data = of_this_project(read_json(base + ".json", None), base, root)
    print("project: %s\nlist:    %s%s\nnotes:   %s%s" % (root, base + ".json", "" if data else " (none yet)", base + ".md",
                                                         "" if os.path.exists(base + ".md") else " (none yet)"))
    if data:
        full = dict({k: type(v)() for k, v in EMPTY.items()}, **data)
        rule, notes = rule_of(root)
        order(full, rule)  # as it would stand; showing it changes nothing
        print("orchestrator: %s\n\nNext\n%s\n\nLater\n%s" % (full["orchestrator"] or "none", "\n".join(notes + [in_words(full, rule)]), "\n".join(full["later"]) or "Nothing."))


def start(root, base, take_over=False):
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    with locked(base):
        kept = of_this_project(read_json(base + ".json", None), base, root)
        data = dict({k: type(v)() for k, v in EMPTY.items()}, **json.loads(json.dumps(kept or {})))
        other = data["orchestrator"] if data["orchestrator"] not in ("", session) else None
        if not other or take_over:
            data["orchestrator"] = session or data["orchestrator"]
            data["products"] = data["products"] or places.products(root)
            data["project"] = root
            if data != kept:
                first_copy(base, kept)
                write_json(base + ".json", data)
    print(json.dumps({"ok": True, "new": kept is None, "list": base + ".json", "notes": base + ".md", "has_notes": os.path.exists(base + ".md"),
                      "before": other, "taken_over": bool(other and take_over)}))


def main(argv=None, now=None, client=None):
    p = argparse.ArgumentParser(description="The work of this project.")
    p.add_argument("--project", default=".")
    sub = p.add_subparsers(dest="do", required=True)
    for verb in ("show", "order", "minute"):
        sub.add_parser(verb)
    s = sub.add_parser("start")
    s.add_argument("--take-over", action="store_true")
    s = sub.add_parser("put")
    s.add_argument("--issue", type=an_issue, required=True)
    s.add_argument("--in", dest="where", choices=("next", "later"))
    s.add_argument("--title")
    s.add_argument("--name")
    s.add_argument("--hurts", metavar="|".join(HURTS))
    s.add_argument("--said-by", dest="said_by", choices=SAID_BY, default="session")
    s.add_argument("--blast", choices=BLAST)
    s.add_argument("--after", nargs="*", type=an_issue)
    s.add_argument("--home", nargs="+")
    s.add_argument("--serves", nargs="+")
    s.add_argument("--pin", dest="pin", action="store_true", default=None)
    s.add_argument("--no-pin", dest="pin", action="store_false")
    s = sub.add_parser("group")
    s.add_argument("--issues", nargs="+", type=an_issue, default=[])
    s.add_argument("--title", required=True)
    s.add_argument("--none", action="store_true")
    s = sub.add_parser("out")
    s.add_argument("--issue", type=an_issue, required=True)
    s = sub.add_parser("settled")
    s.add_argument("--issue", type=an_issue, required=True)
    s = sub.add_parser("waits")
    s.add_argument("--issue", type=an_issue, required=True)
    s.add_argument("--on", required=True)
    s.add_argument("--why", default="it is built on its code")
    s = sub.add_parser("landed")
    s.add_argument("--issue", type=an_issue, required=True)
    s.add_argument("--says")
    s.add_argument("--page", nargs="+", default=[])
    a = p.parse_args(argv)
    root, now = project_of(a.project), now or datetime.datetime.now().timestamp()
    base = base_of(root)
    try:
        if a.do == "show":
            show(root, base)
        elif a.do == "start":
            start(root, base, a.take_over)
        elif a.do == "minute":
            client = client or tracker.Tracker(tracker.read_config(os.path.join(root, ".garura", "core", "config.yaml"), root))
            print(json.dumps(minute(root, base, client, now), ensure_ascii=False))
        else:
            rule, notes = rule_of(root) if a.do != "waits" else (OWN_RULE, [])
            with changing(base, root) as data:
                if a.do == "put":
                    put(data, a, rule)
                elif a.do == "group":
                    name_group(data, a, rule)
                elif a.do == "out":
                    take_out(data, str(a.issue))
                    order(data, rule)
                elif a.do == "waits":
                    for key in ("under", "why"):
                        data[key].pop(str(a.issue), None)
                    if a.on != "none":
                        data["under"][str(a.issue)], data["why"][str(a.issue)] = a.on.lstrip("#"), a.why
                elif a.do == "landed":
                    landed(data, a, now, rule)
                elif a.do == "settled":
                    left = [d for d in data["drift"] if (d.get("issue") if isinstance(d, dict) else number(d)) != str(a.issue)]
                    if len(left) == len(data["drift"]):
                        raise Wrong("No kept line of the drift names %s. A gap the panel finds itself goes when the model has the part." % shown(a.issue))
                    data["drift"] = left
                elif a.do == "order":
                    order(data, rule)
                print("\n".join(notes + [in_words(data, rule)]) if a.do != "waits" else "Kept.")
    except (Wrong, ValueError) as exc:
        print(str(exc) if a.do != "minute" else json.dumps({"ok": False, "open": [], "done": [], "drift": [], "notes": [str(exc)]}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
