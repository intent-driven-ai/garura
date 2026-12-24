#!/usr/bin/env python3
"""The list of a project's work to come, and what its panel shows once a minute.

    python3 work_list.py show                       where the list and the notes are, and what the list holds
    python3 work_list.py start                      make the list when there is none, and name this session its orchestrator
    python3 work_list.py put --issue N [--in next|later] [--title T] [--name "few words"]
            [--hurts stops|promise|wastes|annoys --said-by reporter|session|person] [--blast small|medium|large]
            [--after 12 13] [--home bi-1 cap-booking] [--serves fn-a fn-b] [--pin | --no-pin]
    python3 work_list.py out --issue N              take an issue out of Next and Later
    python3 work_list.py doing --issue N --says "tests 3 of 9, then merge"      the orchestrator is finishing it
    python3 work_list.py waits --issue N --on M     N cannot go on until M has landed (--on none: it no longer waits)
    python3 work_list.py landed --issue N [--says "the reminder is sent once" --page <a page of the model it made untrue> ...]
    python3 work_list.py order                      put Next in order again and print it
    python3 work_list.py minute                     what the panel shows from the tracker and the model, as one line of JSON

The list is <profile>/work-tracker/<project>.json, one for each project, outside the repository, with the notes beside it in
<project>.md. <profile> is $CLAUDE_CONFIG_DIR, else ~/.claude. A list the person's own orchestrator kept there is read as it is.
It holds: next and later (short lines that end in the issue's number), names (issue: a few words), rank (issue: hurts, said_by,
blast, after, pinned), home (issue: its intent and capability), serves (issue: the parts of the product model it is about), groups
(what `order` makes), under (issue: the one it waits for), finalizing (issue: what the orchestrator does with it), sessions
(a session's name: its issue, when the name does not start with the number), drift (what landed and made a page untrue), products and
capabilities (the models, the main one first; a short name for a capability).

The order. Issues with one home are one group: at most 3, and a large one alone. The first question that tells two groups apart
decides: can it start now (nothing in `after`), how badly it hurts (its worst issue), how much code it changes (added up, the
smaller first), and then the older. A pinned group stands first. An issue with no answers yet stands last.

Who said how badly it hurts counts: the person before the reporter, the reporter before the session. A weaker word never replaces a
stronger one.

`minute` asks the one tracker client (_shared/tracker.py) what is open and what closed or merged in the last 7 days, takes what
landed out of the list, and works out the drift: landed work whose parts the model does not hold, and pages the work made untrue
that nobody changed since. What it must remember for that stands in <project>.panel.json beside the list.

Every verb prints JSON or plain lines and exits 0, or says in one line why not and exits 1. Python 3 with PyYAML.
"""
import argparse
import contextlib
import datetime
import fcntl
import json
import os
import re
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import places  # noqa: E402
import tasks  # noqa: E402
import tracker  # noqa: E402

HURTS = ("stops", "promise", "wastes", "annoys")
BLAST = ("small", "medium", "large")
SAID_BY = ("session", "reporter", "person")  # the weakest first
SIZE = {"small": 1, "medium": 3, "large": 9}
IN_A_GROUP = 3
DAYS = 7
OPEN_MOST = 100
EMPTY = {"orchestrator": "", "next": [], "later": [], "names": {}, "rank": {}, "home": {}, "serves": {}, "groups": [], "under": {},
         "finalizing": {}, "sessions": {}, "drift": [], "products": [], "capabilities": {}}
PER_ISSUE = ("rank", "home", "under", "finalizing")  # what an issue leaves behind when it has landed; its name and its parts stay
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


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
    os.replace(path + ".tmp", path)


@contextlib.contextmanager
def changing(base):
    """The list, for one writer at a time. It is written only when something in it changed."""
    os.makedirs(os.path.dirname(base), exist_ok=True)
    with open(base + ".lock", "w", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read_json(base + ".json", None)
        if data is None:
            raise Wrong("There is no list for this project yet: run `start` first.")
        before = json.dumps(data, sort_keys=True)
        for key, empty in EMPTY.items():
            data.setdefault(key, type(empty)())
        yield data
        if json.dumps(data, sort_keys=True) != before:
            write_json(base + ".json", data)


# --- the order -----------------------------------------------------------------------------------

def number(line):
    m = re.search(r"\(#(\d+)\)$", line) or re.match(r"#(\d+)", line)
    return m.group(1) if m else None


def is_ranked(rank):
    return bool(rank) and rank.get("hurts") in HURTS and rank.get("blast") in BLAST


def place(issue, rank):
    r = rank[issue]
    return (not r.get("pinned"), bool(r.get("after")), HURTS.index(r["hurts"]), BLAST.index(r["blast"]), int(issue))


def group(issues, intent, capability, rank):
    size = sum(SIZE[rank[n]["blast"]] for n in issues)
    after = {a for n in issues for a in rank[n].get("after") or []} - set(issues)
    return {"intent": intent, "capability": capability, "issues": issues,
            "hurts": min((rank[n]["hurts"] for n in issues), key=HURTS.index),
            "blast": "small" if size < SIZE["medium"] else "medium" if size < SIZE["large"] else "large",
            "after": sorted(after, key=int), "pinned": any(rank[n].get("pinned") for n in issues)}


def groups_of(issues, rank, home):
    """The issues as groups, in the order the questions give. An issue with no home stands alone."""
    homes = {}
    for n in sorted(issues, key=lambda n: place(n, rank)):
        homes.setdefault(tuple(home.get(n) or ("", "#" + n)), []).append(n)
    out = []
    for (intent, capability), mine in homes.items():
        small = [n for n in mine if rank[n]["blast"] != "large"]
        parts = [[n] for n in mine if rank[n]["blast"] == "large"] + [small[i:i + IN_A_GROUP] for i in range(0, len(small), IN_A_GROUP)]
        out += [group(part, intent, "" if capability.startswith("#") else capability, rank) for part in parts]
    return sorted(out, key=lambda g: (not g["pinned"], bool(g["after"]), HURTS.index(g["hurts"]), BLAST.index(g["blast"]),
                                      min(map(int, g["issues"]))))


def order(data):
    rank = data["rank"]
    lines = {number(line): line for line in data["next"] if is_ranked(rank.get(number(line)))}
    data["groups"] = groups_of(list(lines), rank, data["home"])
    data["next"] = [lines[n] for g in data["groups"] for n in g["issues"]] + [l for l in data["next"] if number(l) not in lines]


def in_words(data):
    out = []
    for at, g in enumerate(data["groups"], 1):
        why = [g["hurts"], g["blast"], "after " + ", ".join("#" + a for a in g["after"]) if g["after"] else "can start now"]
        out.append("%d. %s: %s" % (at, data["capabilities"].get(g["capability"], g["capability"] or "no capability named"), ", ".join(why)))
        out += ["     " + next(l for l in data["next"] if number(l) == n) for n in g["issues"]]
    left = [l for l in data["next"] if not is_ranked(data["rank"].get(number(l)))]
    return "\n".join(out + (["Not judged yet, so last:"] + ["     " + l for l in left] if left else [])) or "Next is empty."


# --- changing it ---------------------------------------------------------------------------------

def put(data, a):
    n = str(a.issue)
    if a.home:
        if len(a.home) != 2 or not a.home[0].split(":")[-1].startswith("bi-") or not a.home[1].split(":")[-1].startswith("cap-"):
            raise Wrong("A home is one intent and one capability, such as --home bi-1 cap-booking.")
        data["home"][n] = a.home
    if a.name:
        data["names"][n] = a.name
    if a.serves:
        data["serves"][n] = a.serves
    rank = data["rank"].setdefault(n, {})
    if a.hurts:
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
            raise Wrong("Say with --title what #%s is, so that its line can be read." % n)
        take_out(data, n)
        data[a.where].append("%s (#%s)" % (words, n) if words else old)
    order(data)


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


def landed(data, a, now):
    n = str(a.issue)
    forget(data, {n})
    if a.page:
        if not a.says:
            raise Wrong("Say with --says what the pages of the model do not say yet.")
        data["drift"].append({"issue": n, "says": a.says, "pages": a.page, "at": now})
    order(data)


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
                if at == 0:
                    parts[entry["id"]] = there
    return parts, names


def worktrees(root):
    ran = subprocess.run(["git", "-C", root, "worktree", "list", "--porcelain"], capture_output=True, text=True)
    return [l[len("worktree "):] for l in ran.stdout.splitlines() if l.startswith("worktree ")] or [root]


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
            cause = read_text(os.path.join(folder, places.in_issue("context"), "fix-work", "analysis.json"))
            parts = re.findall(r'"feature"\s*:\s*\{\s*"id"\s*:\s*"(fn-[a-z0-9-]+)"', cause)
        if not parts:
            parts = re.findall(r"\bfeatures-(cap-[a-z0-9-]+?)-\d+\b", read_text(os.path.join(tree, approvals_of(tree, issue))))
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


def lacks(parts, model):
    """What the model does not hold of the parts named, in words, or None when nothing is missing."""
    gone = [p for p in parts if not model.get(p)]
    if gone:
        return "not in the model: " + ", ".join(p.split(":")[-1] for p in gone)
    return None if any(p.split(":")[-1].startswith("fn-") for p in parts) else "no feature"


# --- the panel's minute --------------------------------------------------------------------------

def harm_of(data, issue, body):
    """How badly an issue hurts: what the list holds, else the reporter's own line `Hurts: stops ...`, else None."""
    known = (data["rank"].get(str(issue)) or {}).get("hurts")
    if known in HURTS:
        return known
    m = HARM.search(body or "")
    return next((word for start, word in HARM_WORDS if m and start in m.group(1).lower()), None)


def changed_since(root, page, at):
    ran = subprocess.run(["git", "-C", root, "log", "-1", "--format=%ct", "--", page], capture_output=True, text=True)
    return ran.returncode == 0 and ran.stdout.strip().isdigit() and int(ran.stdout) > at


def minute(root, base, client, now):
    """What the panel shows from the tracker and the model."""
    kept = read_json(base + ".json", None)
    data = dict({k: type(v)() for k, v in EMPTY.items()}, **(kept or {}))
    memory = read_json(base + ".panel.json", {"landed": {}})
    out = {"ok": True, "open": [], "done": [], "drift": [], "notes": []}
    try:
        found = client.latest(OPEN_MOST)
    except (tracker.HostError, tracker.Unsupported) as exc:
        return dict(out, ok=False, notes=["The tracker could not be read: %s" % exc])
    since = datetime.datetime.fromtimestamp(now - DAYS * 86400, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent = [d for d in found["done"] if (d["at"] or "") >= since]
    closed = {d["number"] for d in recent if d["kind"] == "issue"}
    out["done"] = [{"number": d["number"], "title": d["title"]} for d in recent if d["kind"] == "issue" or not closed & set(d["names"])]
    model, names = models(root, data["products"])
    trees = worktrees(root)

    def about(n, body):
        """What an issue serves, and what it says itself when the commands recorded something else."""
        by_command, itself = recorded(trees, n, names), said(data, n, body, names)
        return by_command or itself, itself if by_command and set(itself) - set(by_command) else []

    for i in found["open"]:
        serves, says_too = about(i["number"], i["body"])
        out["open"].append({"number": i["number"], "title": i["title"], "hurts": harm_of(data, i["number"], i["body"]), "serves": serves, "says": says_too})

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
            ", ".join("#" + n for n in lost[:3]), " was" if len(lost) == 1 else " were" if len(lost) < 4 else " and %d more were" % (len(lost) - 3),
            where(client)))
    if kept is not None and gone:
        with changing(base) as mine:
            forget(mine, gone)
            order(mine)

    # the drift
    if model:
        unnamed = 0
        for d in (d for d in recent if d["kind"] == "issue"):
            parts = about(d["number"], d["body"])[0]
            unnamed += not parts
            if parts:
                memory["landed"][str(d["number"])] = {"title": data["names"].get(str(d["number"])) or d["title"], "parts": parts}
        for n, work in sorted(memory["landed"].items(), key=lambda kv: -int(kv[0])):
            missing = lacks(work["parts"], model)
            if missing:
                out["drift"].append("%s: %s (#%s)" % (work["title"], missing, n))
            else:
                del memory["landed"][n]
        if unnamed:
            out["drift"].append("%d landed %s no feature of the model" % (unnamed, "issue names" if unnamed == 1 else "issues name"))
    for line in data["drift"]:
        if isinstance(line, str):
            out["drift"].append(line)
        elif not all(changed_since(root, p, line["at"]) for p in line["pages"]):
            out["drift"].append("%s: %d %s out of date (#%s)" % (line["says"], len(line["pages"]), "page" if len(line["pages"]) == 1 else "pages", line["issue"]))
    if os.path.isdir(os.path.dirname(base)) or memory["landed"]:
        write_json(base + ".panel.json", memory)
    return out


def where(client):
    return {"local": "this project's files", "github": "GitHub", "gitlab": "GitLab"}.get(client.issues_on, client.issues_on)


# --- the command line ----------------------------------------------------------------------------

def show(root, base):
    data = read_json(base + ".json", None)
    print("project: %s\nlist:    %s%s\nnotes:   %s%s" % (root, base + ".json", "" if data else " (none yet)", base + ".md",
                                                         "" if os.path.exists(base + ".md") else " (none yet)"))
    if data:
        full = dict({k: type(v)() for k, v in EMPTY.items()}, **data)
        order(full)  # as it would stand; showing it changes nothing
        print("orchestrator: %s\n\nNext\n%s\n\nLater\n%s" % (full["orchestrator"] or "none", in_words(full), "\n".join(full["later"]) or "Nothing."))


def start(root, base):
    session, data = os.environ.get("CLAUDE_CODE_SESSION_ID", ""), read_json(base + ".json", None)
    is_new = data is None
    data = dict({k: type(v)() for k, v in EMPTY.items()}, **(data or {}))
    before, data["orchestrator"] = data["orchestrator"], session or data["orchestrator"]
    data["products"] = data["products"] or places.products(root)
    write_json(base + ".json", data)
    print(json.dumps({"ok": True, "new": is_new, "list": base + ".json", "notes": base + ".md", "has_notes": os.path.exists(base + ".md"),
                      "before": before if before and before != data["orchestrator"] else None}))


def main(argv=None, now=None, client=None):
    p = argparse.ArgumentParser(description="The work of this project.")
    p.add_argument("--project", default=".")
    sub = p.add_subparsers(dest="do", required=True)
    for verb in ("show", "start", "order", "minute"):
        sub.add_parser(verb)
    s = sub.add_parser("put")
    s.add_argument("--issue", type=int, required=True)
    s.add_argument("--in", dest="where", choices=("next", "later"))
    s.add_argument("--title")
    s.add_argument("--name")
    s.add_argument("--hurts", choices=HURTS)
    s.add_argument("--said-by", dest="said_by", choices=SAID_BY, default="session")
    s.add_argument("--blast", choices=BLAST)
    s.add_argument("--after", nargs="*", type=int)
    s.add_argument("--home", nargs="+")
    s.add_argument("--serves", nargs="+")
    s.add_argument("--pin", dest="pin", action="store_true", default=None)
    s.add_argument("--no-pin", dest="pin", action="store_false")
    s = sub.add_parser("out")
    s.add_argument("--issue", type=int, required=True)
    s = sub.add_parser("doing")
    s.add_argument("--issue", type=int, required=True)
    s.add_argument("--says", required=True)
    s = sub.add_parser("waits")
    s.add_argument("--issue", type=int, required=True)
    s.add_argument("--on", required=True)
    s = sub.add_parser("landed")
    s.add_argument("--issue", type=int, required=True)
    s.add_argument("--says")
    s.add_argument("--page", nargs="+", default=[])
    a = p.parse_args(argv)
    root, now = project_of(a.project), now or datetime.datetime.now().timestamp()
    base = base_of(root)
    try:
        if a.do == "show":
            show(root, base)
        elif a.do == "start":
            start(root, base)
        elif a.do == "minute":
            client = client or tracker.Tracker(tracker.read_config(os.path.join(root, ".garura", "core", "config.yaml"), root))
            print(json.dumps(minute(root, base, client, now), ensure_ascii=False))
        else:
            with changing(base) as data:
                if a.do == "put":
                    put(data, a)
                elif a.do == "out":
                    take_out(data, str(a.issue))
                    order(data)
                elif a.do == "doing":
                    data["finalizing"][str(a.issue)] = a.says
                elif a.do == "waits":
                    data["under"].pop(str(a.issue), None)
                    if a.on != "none":
                        data["under"][str(a.issue)] = a.on.lstrip("#")
                elif a.do == "landed":
                    landed(data, a, now)
                else:
                    order(data)
                print(in_words(data))
    except (Wrong, ValueError) as exc:
        print(str(exc) if a.do != "minute" else json.dumps({"ok": False, "open": [], "done": [], "drift": [], "notes": [str(exc)]}))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
