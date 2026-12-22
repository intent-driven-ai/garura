#!/usr/bin/env python3
"""/specify-product: each capability's features, put to the person by name, and nothing confirmed that they did not name
(#1146, S32). The command holds the workflow; this script makes the feature pages, records what the person says of each
feature, and names what the last page confirms.

Usage (from the project's root; <I> is the issue's folder, <W> its working folder <I>/context/specify-product):
    python3 features.py next   --issue-dir <I>
    python3 features.py answer --issue-dir <I> --answer "<their words>" [--feature F3="no, <why>" ...] [--rest yes]
    python3 features.py named  --issue-dir <I>

next    from a brief, once the person's yes to the last page confirmed the business intents and capabilities it named:
        one page for each capability, or several in order when its features do not fit in 600 words. A page lists the
        capability's proposed features one line each, labelled F1, F2 ...: its title, what it does and, from code,
        whether a test proves it; each question about a feature is asked under the label of that feature. It prints `ask`
        with the page, `start` for a new product manager after an answer that changes the model, and `go-on` when every
        capability's features were put to the person, with `plain` naming each part still not confirmed. From code,
        from_code.py puts the same pages to the person once the person answered every capability's own page.
answer  the person's words at the feature page that waits, each feature by its label:
          --feature F1=yes            confirms it;
          --feature F3="no, <why>"    drops it, and its page keeps the reason; a no with no reason is refused, and
                                      nothing is recorded;
          --feature F2="<words>"      answers the question asked about it: the question is settled with their words, a
                                      new product manager applies them, and F2 is put to the person again;
          --rest yes                  they said yes to every feature they did not name; a plain "yes" naming no label
                                      says the same.
        A feature neither named nor covered by a yes stays proposed. The labels of a page and the ids they stand for are
        kept in <page folder>/features.json; what was said in <page folder>/answer.json and <evidence>/approvals.md.
named   what the last page holds under "What you approve" (handoff.py runs it, the lead's `names`), as JSON {"approve":
        [lines], "files": [{what, path}]}, and <W>/last-named.json with the ids its yes confirms: from a brief, each
        proposed business intent and capability, by name; from code, each capability still proposed, by name, and the
        page names with them each business intent whose capabilities are then all confirmed (set_stage.py confirms it
        after the yes, with their approvals), and each part the yes leaves proposed. From code it first confirms each
        business intent whose live capabilities are all confirmed, with their approvals as the record (S5), so a run
        that reached its last page earlier lists only what truly waits. Its `assumptions` are the first three of
        ASSUMPTIONS.md as it stands that name no dropped part, for the page's "Assumptions that matter most", and its
        `summary` is README's summary paragraph as it stands, which the page puts under "What you approve" (S18).

A question is about a feature when its block in QUESTIONS.md names the feature's id, best on a line "- Feature: <id>".

Python 3 with PyYAML.
"""
import argparse
import datetime
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import approvals  # noqa: E402
import handoff  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import set_stage  # noqa: E402
import stop_page  # noqa: E402
import from_code  # noqa: E402

COMMAND = "specify-product"
WORDS = 600
MOST_NAMED = 30  # parts named on the last page; the others are in its file of what is not confirmed
YES = re.compile(r"^\s*(?:yes|yep|confirm(?:ed)?|approved?)\s*[.!]?\s*$", re.I)
SAYS_YES = re.compile(r"^\s*(?:yes|yep|approved?|confirm(?:ed)?)\b", re.I)
NO = re.compile(r"^\s*(?:no|drop(?:\s+it)?|reject(?:ed)?)\b[\s,.:;-]*(.*)$", re.I | re.S)
KINDS = (("intents", "business intent"), ("capabilities", "capability"), ("features", "feature"))


class Wrong(Exception):
    """Something the one who called can put right."""


# --- the model ------------------------------------------------------------------------------------------

def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def entries(product):
    idx = from_code.index_of(product)
    return {k: [e for e in idx.get(k) or [] if isinstance(e, dict)] for k, _ in KINDS}


def stage_word(entry):
    return (str(entry.get("stage") or "").split() or [""])[0].lower()


def live(entry):
    return stage_word(entry) not in ("superseded", "dropped")


def proposed(entry, kind):
    return stage_word(entry) == "proposed" or kind == "capabilities" and not stage_word(entry)


def title_of(product, entry):
    if entry.get("title"):
        return str(entry["title"]).strip()
    m = re.search(r"(?m)^#\s+(?:(?:Feature|Capability|Intent|Business intent)\s*:\s*)?(.+)$", read(os.path.join(product, str(entry.get("page")))))
    return m[1].strip() if m else str(entry.get("id"))


def unconfirmed(product):
    """(kind, id, title) of each live intent, capability and feature that is not confirmed, in the order of the index."""
    every = entries(product)
    return [(word, e.get("id"), title_of(product, e)) for kind, word in KINDS for e in every[kind] if live(e) and stage_word(e) != "confirmed"]


def does_of(text):
    """What a feature does, in the first sentence of its Intent, without its sources."""
    said = " ".join(ln.strip() for ln in from_code.part_of(text, "Intent") if ln.strip())
    said = re.sub(r"\s*\[\d+(?:\s*,\s*\d+)*\]", "", from_code.SOURCE.sub("", said))
    said = re.sub(r"\s*\((?:[\w.-]+\.[A-Za-z]{1,5}:\d+(?:-\d+)?[,;\s]*)+\)", "", said)
    m = re.match(r"(.+?[.!?])(?:\s|$)", said)
    return ((m[1] if m else said).strip() or "Its page does not say what it does.").rstrip(".") + "."


def proof_of(text):
    """Whether a test proves the feature, from the notes of its acceptance criteria (S28)."""
    crit = [c for c, is_crit in from_code.claims(text) if is_crit]
    proven = sum(bool(re.search(r"(?i)\bproven by \[\d+\]", c)) for c in crit)
    if not crit or not proven:
        return "No test proves it."
    return "A test proves it." if proven == len(crit) else "Tests prove %d of its %d acceptance criteria." % (proven, len(crit))


def question_blocks(product):
    """{Q<n>: its block in QUESTIONS.md} of each open question."""
    path = os.path.join(product, "QUESTIONS.md")
    waiting, out = stop_page.open_questions(path), {}
    for block in re.split(r"(?m)^(?=#{2,4}\s+Q\d+\b)", read(path).split("\n## Settled", 1)[0]):
        head = re.match(r"#{2,4}\s+(Q\d+)\b", block)
        if head and head[1] in waiting:
            out[head[1]] = block.rstrip() + "\n"
    return out


def about(blocks, features):
    """{feature id: [Q<n>]}: a question is about the first of `features` whose id its block names."""
    out = {}
    for q, block in blocks.items():
        for f in features:
            if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(str(f.get("id"))), block):
                out.setdefault(f["id"], []).append(q)
                break
    return out


def features_of(product, cap_ids):
    """The live, proposed features of the capabilities `cap_ids`, in the order of the index."""
    return [f for f in entries(product)["features"] if f.get("capability") in cap_ids and live(f) and proposed(f, "features")]


def questions_of_features(product, cap_ids):
    """Every open question about a proposed feature of the capabilities `cap_ids`: those are asked on the feature pages."""
    return {q for qs in about(question_blocks(product), features_of(product, cap_ids)).values() for q in qs}


def page_questions(run, folder, ids):
    """A file beside a page that holds only the open questions the page asks, so that its check asks for those and no others."""
    blocks = question_blocks(os.path.join(run.root, places.path("product", run.root)))
    path = os.path.join(run.work, folder, "questions.md")
    os.makedirs(os.path.join(run.root, os.path.dirname(path)), exist_ok=True)
    with open(os.path.join(run.root, path), "w", encoding="utf-8") as fh:
        fh.write("# The questions this page asks\n\n" + "\n".join(blocks[q] for q in ids if q in blocks))
    return path


# --- the state of the feature pages -------------------------------------------------------------------------

def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def state_file(run):
    return os.path.join(run.root, run.work, "features", "state.json")


def load(run):
    st = read_json(state_file(run))
    if not st or st.get("started") != run.data.get("started"):  # an earlier run's pages say nothing about this one
        st = {"started": run.data.get("started"), "groups": {}, "order": []}
        save(run, st)
    return st


def save(run, st):
    write_json(state_file(run), st)


def open_group(run, st, key, name, cap_ids, note):
    """The features of one capability (`key`), each with a label of its own, F1, F2 ..., kept for every page of it."""
    product = os.path.join(run.root, places.path("product", run.root))
    feats = features_of(product, cap_ids)
    labels = {"F%d" % (n + 1): f["id"] for n, f in enumerate(feats)}
    before = (st["groups"].get(key) or {}).get("pages") or []  # a parked group's pages keep their folders; the next page is a new one
    st["groups"][key] = {"name": name, "caps": list(cap_ids), "labels": labels, "todo": list(labels), "again": [], "state": "ready",
                         "note": note, "forms": None, "pages": list(before), "coded": bool(from_code.index_of(product).get("repositories"))}
    if key not in st["order"]:
        st["order"].append(key)
    save(run, st)
    return st["groups"][key]


def park(run, st, key):
    """A capability's features shown before every capability's page was answered (a run begun before #1149): set aside, never
    answered, and put to the person again, on a new page, in the round of features (S32)."""
    if key in st["groups"]:
        st["groups"][key]["state"] = "parked"
        save(run, st)


def current(st):
    """The key of the group whose page waits for an answer, or None."""
    return next((k for k in st["order"] if st["groups"][k]["state"] == "asking"), None)


def step(run, st, key):
    """What comes next for one capability's features: `ask`, or None when each was put to the person."""
    g = st["groups"][key]
    if g["state"] == "asking":
        return waiting(run, g["pages"][-1]["folder"])
    if g["state"] == "fixing":
        if len(handoff.read(run)["forms"]) <= g["forms"]:
            raise Wrong("the product manager handed nothing in yet; start it again with the same line")
        product = os.path.join(run.root, places.path("product", run.root))
        still = {f["id"] for f in features_of(product, g["caps"])}
        g["todo"] = [lb for lb in g["again"] if g["labels"][lb] in still] + g["todo"]
        g["again"], g["state"] = [], "ready"
    if not g["todo"]:
        g["state"] = "done"
        save(run, st)
        return None
    return show(run, st, key)


def show(run, st, key):
    g = st["groups"][key]
    folder = "features-%s-%d" % (re.sub(r"[^\w-]", "-", key), len(g["pages"]) + 1)
    text, shown, asked = feature_page(run, g)
    qfile = page_questions(run, folder, asked)
    draft = os.path.join(run.work, folder, "stop-draft.md")
    with open(os.path.join(run.root, draft), "w", encoding="utf-8") as fh:
        fh.write(text)
    kept = stop_page.keep(COMMAND, run.dir, draft, questions=[qfile], root=run.root, beside=folder)
    if not kept["ok"]:
        raise Wrong("the page of the features of %s is not right: %s" % (g["name"], "; ".join(kept["errors"])))
    write_json(os.path.join(run.root, run.work, folder, "features.json"), {"capability": key, "labels": {lb: g["labels"][lb] for lb in shown}, "asks": asked})
    g["pages"].append({"folder": folder, "labels": shown, "asked": asked})
    g["todo"] = [lb for lb in g["todo"] if lb not in shown]
    g["state"] = "asking"
    save(run, st)
    return waiting(run, folder)


def waiting(run, folder):
    path = os.path.join(run.work, folder, "stop.md")
    return {"ok": True, "next": "ask", "page": path, "show": read(os.path.join(run.root, path))}


# --- a feature page -----------------------------------------------------------------------------------------

def feature_page(run, g):
    """(the page, the labels it shows, the questions it asks): as many of the features still to show as fit in 600 words,
    each in one line, and each question about one of them under its label."""
    rel = places.path("product", run.root)
    product = os.path.join(run.root, rel)
    feats = {f["id"]: f for f in entries(product)["features"]}
    todo = [lb for lb in g["todo"] if g["labels"][lb] in feats]
    if not todo:
        raise Wrong("no feature of %s is left to put to the person" % g["name"])
    qs = about(question_blocks(product), [feats[g["labels"][lb]] for lb in todo])
    written = dict(handoff.written_questions(run))
    shown = list(todo)
    while True:
        text, asked = draw(g, shown, feats, qs, written, product, rel, more=len(shown) < len(todo))
        if len(stop_page.LINK.sub(r"\1", text).split()) <= WORDS or len(shown) == 1:
            break
        shown.pop()
    if len(stop_page.LINK.sub(r"\1", text).split()) > WORDS:  # one feature whose questions do not fit: they are named, and stand in full in the file
        text, asked = draw(g, shown, feats, qs, written, product, rel, more=len(shown) < len(todo), inline=False)
    return text, shown, asked


def draw(g, labels, feats, qs, written, product, rel, more=False, inline=True):
    lines, asked, blocks = [], [], []
    for lb in labels:
        f = feats[g["labels"][lb]]
        text, title = read(os.path.join(product, f["page"])), title_of(product, f)
        mine = [q for q in qs.get(f["id"], []) if q in written]
        lines.append("- **%s %s**: %s%s%s" % (lb, title, does_of(text), " " + proof_of(text) if g.get("coded") else "",
                                               " Asked about it: %s." % ", ".join(mine) if mine else ""))
        asked += mine
        blocks += [re.sub(r"^### (Q\d+): ", lambda m: "### %s: about %s %s: " % (m[1], lb, title), written[q], count=1) for q in mine]
    first = labels[0]
    head = ["# Approve: the features of %s, each by name" % g["name"], "", "## What you approve",
            "Each feature of %s that waits for your word, one line each: what it does%s. Answer each by its label: \"%s: yes\" "
            "confirms it, \"%s: no, <why>\" drops it and keeps your reason, \"%s: <your answer>\" answers the question asked about "
            "it, and a plain \"yes\" confirms every feature you do not name. Only a feature you say yes to is confirmed; one you "
            "neither name nor cover by a yes stays proposed." % (g["name"], " and whether a test proves it" if g.get("coded") else "",
                                                                  first, first, first), ""] + lines + (
        ["", "More of its features follow on the next page."] if more else [])
    leaned = sorted({a for lb in labels for a in re.findall(r"\bA\d+\b", read(os.path.join(product, feats[g["labels"][lb]]["page"])))},
                    key=lambda a: int(a[1:]))
    part = "\n\n".join(blocks) if inline and blocks else (
        "Also open, each with its proposed answer in the file: " + ", ".join(asked) if asked else "None.")
    body = head + ["", "## What changed since last time", g.get("note") or "First time.", "", "## Assumptions that matter most",
                   "These features lean on %s; each is one line in the assumptions file." % ", ".join(leaned) if leaned else "None new.",
                   "", "## Open questions", part, "", "## Full files"]
    body += ["- [%s %s](%s/%s)" % (lb, title_of(product, feats[g["labels"][lb]]), rel, feats[g["labels"][lb]]["page"]) for lb in labels]
    body += ["- [every question in full](%s/QUESTIONS.md)" % rel]
    return "\n".join(body) + "\n", asked


# --- what the person says of each feature --------------------------------------------------------------------

def record(run, folder, words, decided):
    problem, text = stop_page.standing(os.path.join(run.root, run.work, folder))
    if problem:
        raise Wrong("no answer was recorded: %s. Show the page and ask again." % problem)
    at, who = time.time(), approvals.who(run.root, run.dir, COMMAND)
    entry = {"words": words, "at": at, "on": run_check.stamp(at)[:19] + "Z", "by": who, "page": stop_page.digest(text), "decided": decided}
    write_json(os.path.join(run.root, run.work, folder, "answer.json"), entry)
    approvals.add(os.path.join(run.root, run.dir), {"at": entry["on"], "command": COMMAND, "words": words,
                                                    "by": "%s, for the features of %s" % (who, folder)})


def answer(run, st, words, named, rest=False):
    """Record what the person said of each feature of the page that waits, by its label (S32). Returns `start` when a new
    product manager must apply it, else None: the caller goes on with what comes next."""
    if not run_check.words_of(words) or run_check.words_of(words) in run_check.DECIDES_NOTHING:
        raise Wrong("that reply decides nothing; ask again, each feature by its label")
    key = current(st)
    if key is None:
        raise Wrong("no page of features waits for an answer")
    g = st["groups"][key]
    page = g["pages"][-1]
    named = {lb.strip().upper(): v for lb, v in (named or {}).items()}
    unknown = [lb for lb in named if lb not in page["labels"]]
    if unknown:
        raise Wrong("the page has no %s: its features are %s" % (", ".join(unknown), ", ".join(page["labels"])))
    product = os.path.join(run.root, places.path("product", run.root))
    feats = {f["id"]: f for f in entries(product)["features"]}
    qs = about(question_blocks(product), [feats[g["labels"][lb]] for lb in page["labels"] if g["labels"][lb] in feats])
    yes, no, said = [], {}, {}
    for lb, value in named.items():
        fid = g["labels"][lb]
        if YES.match(value or ""):
            yes.append(lb)
        elif NO.match(value or ""):
            why = NO.match(value)[1].strip()
            if not why:
                raise Wrong("%s is dropped only with a reason: ask the person why, and record nothing until they say" % lb)
            no[lb] = why
        elif qs.get(fid):
            said[lb] = value.strip()
        else:
            raise Wrong("%s has no question to answer: the person says yes to it, or no and why" % lb)
    if rest or not named and SAYS_YES.match(words):
        yes += [lb for lb in page["labels"] if lb not in named]
    if not (yes or no or said):
        raise Wrong("that answer names no feature and says no yes to the rest; ask again, each feature by its label")
    decided = {lb: "yes" for lb in yes}
    decided.update({lb: "no, " + why for lb, why in no.items()})
    decided.update({lb: "answered: " + text for lb, text in said.items()})
    record(run, page["folder"], words, {lb: {"feature": g["labels"][lb], "said": d} for lb, d in decided.items()})
    today = datetime.date.today().isoformat()
    try:
        if yes:
            set_stage.apply(product, "confirmed", today, [g["labels"][lb] for lb in yes])
        for lb, why in no.items():
            set_stage.apply(product, "dropped", today, [g["labels"][lb]], why)
    except set_stage.Refused as exc:
        raise Wrong("the stages could not be set: %s" % exc) from exc
    answers = {q: "the feature was dropped: %s" % no[lb] for lb in no for q in qs.get(g["labels"][lb], [])}
    answers.update({q: said[lb] for lb in said for q in qs.get(g["labels"][lb], [])})
    only = {q for lb in yes for q in qs.get(g["labels"][lb], [])} | set(answers)
    settled = set_stage.settle(product, today, only=only, answers=answers) if only else []
    done = ["confirmed %s" % ", ".join(yes)] if yes else []
    done += ["dropped %s" % ", ".join(no)] if no else []
    done += ["answered the question of %s, which the product manager applied; it is put to you again" % ", ".join(said)] if said else []
    g["note"] = "On the page before you %s." % "; ".join(done)
    g["settled"] = settled
    if no or said:
        g["again"], g["state"] = list(said), "fixing"
        g["forms"] = len(handoff.read(run)["forms"])
        save(run, st)
        return fix_job(run, g, {lb: g["labels"][lb] for lb in list(said) + list(no)}, said, no, qs)
    g["state"] = "ready"
    save(run, st)
    return None


def fix_job(run, g, ids, said, no, qs):
    path = handoff.hand_over(run, handoff.read(run), {
        "capability": g["name"],
        "answers": [{"feature": ids[lb], "questions": qs.get(ids[lb], []), "answer": text} for lb, text in said.items()],
        "dropped": [{"feature": ids[lb], "why": why} for lb, why in no.items()]}, "the person")
    say = ("The person answered the features of %s by name: `%s` holds what they decided, and it goes before everything else you "
           "know. Each answered question is settled in QUESTIONS.md already, and each dropped feature is dropped already: its page is a "
           "stub with their reason. Apply each answer to the pages it touches, take each dropped feature out of every page that still "
           "names it, and change nothing else. A business intent that no live feature serves any more is a question for the person in "
           "QUESTIONS.md. Never mark a part confirmed. Hand in `done` with only what this round adds." % (g["name"], path))
    st = handoff.read(run)
    st["tries"] = 0  # a new pass: its one round of fixes for the check counts again (S21)
    handoff.save(run, st)
    return handoff.start(run, handoff.FIX, say, [("what the person decided", path)], st)


# --- from a brief: after the last page --------------------------------------------------------------------------

def next_step(run):
    """From a brief, after the yes to the last page: each capability's features, one page at a time (S32)."""
    if from_code.stage(run.dir, run.root) is not None:
        raise Wrong("from code, from_code.py next puts each capability's features to the person")
    if not any(s.get("answer") for s in run.data.get("stops") or []):
        if not handoff.stops_for_a_person(run):
            return {"ok": True, "next": "go-on", "plain": "human.%s is off, so nobody is asked: every feature stays proposed." % COMMAND}
        raise Wrong("the last page was not answered yet: show it, and record the person's yes first")
    st = load(run)
    _, form = from_code.lead_form(run)
    if form is not None and not form.get("used"):
        out = handoff.next_step(run, form["role"])
        if out.get("next") != "go-on":
            return out
    product = os.path.join(run.root, places.path("product", run.root))
    for c in entries(product)["capabilities"]:
        key = str(c.get("id"))
        if not live(c):
            continue
        if key not in st["groups"]:
            if not features_of(product, [key]):
                continue
            open_group(run, st, key, title_of(product, c), [key],
                       "You confirmed the capability %s on the last page. Its features come now, each by name." % title_of(product, c))
        out = step(run, st, key)
        if out is not None:
            return out
    return {"ok": True, "next": "go-on", "plain": still_open(product)}


def still_open(product):
    left = unconfirmed(product)
    if not left:
        return "Every part of the model was confirmed or dropped by name."
    return "Still not confirmed, each by name: %s. Each stays proposed until the person names it." % "; ".join(
        "the %s %s (%s)" % (word, title, i) for word, i, title in left)


# --- the last page ---------------------------------------------------------------------------------------------

def serves(every, intent, named):
    """Is the intent served by live capabilities that are each confirmed or named by this yes (S5)?"""
    mine = [c for c in every["capabilities"] if live(c) and intent.get("id") in (c.get("intents") or [])]
    return bool(mine) and all(stage_word(c) == "confirmed" or str(c.get("id")) in named for c in mine)


def assumptions(product, every):
    """The assumptions that matter most, from ASSUMPTIONS.md as it stands: the first three that are not superseded and name no
    part that was dropped or superseded (S18)."""
    gone = {str(e.get("id")) for kind, _ in KINDS for e in every[kind] if not live(e)}
    out = []
    for line in read(os.path.join(product, "ASSUMPTIONS.md")).splitlines():
        m = re.match(r"\s*[-*]\s+(\**A\d+.*)$", line)
        if not m or "superseded" in line[:60].lower() or any(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(g), line) for g in gone):
            continue
        out.append("- " + m[1].strip())
    return out[:3]


def named(issue_dir, root="."):
    """The lines of the last page that name, part by part, what its yes confirms (S5, S32), and <W>/last-named.json."""
    product = os.path.join(root, places.path("product", root, issue_dir=issue_dir))
    work = os.path.join(places.path("context", root, issue_dir=issue_dir), COMMAND)
    coded = from_code.stage(issue_dir, root) is not None
    every = entries(product)
    if coded:
        try:  # a run that reached its last page before this rule: each intent of confirmed capabilities is confirmed now (S5)
            set_stage.confirm_served(product, datetime.date.today().isoformat(), issue_dir, root)
        except set_stage.Refused as exc:
            raise Wrong("the business intents could not be confirmed: %s" % exc) from exc
        every = entries(product)
        caps = [e for e in every["capabilities"] if live(e) and proposed(e, "capabilities")][:MOST_NAMED]
        confirm = [str(e.get("id")) for e in caps]
        follow = [e for e in every["intents"] if live(e) and proposed(e, "intents") and serves(every, e, confirm)]
        shown = [("capability", e) for e in caps] + [("business intent", e) for e in follow]
        lines = ["This yes confirms the parts below, each by name, and nothing else: each capability, and each business intent "
                 "whose capabilities are all confirmed with it."] + [
            "- the %s %s (%s)" % (w, title_of(product, e), e.get("id")) for w, e in shown] if shown else [
            "This yes confirms nothing new: each capability and each feature was confirmed or dropped by name on its own page, "
            "and each business intent with every capability that serves it."]
        ids = {str(e.get("id")) for _, e in shown}
        left = [x for x in unconfirmed(product) if str(x[1]) not in ids]
        room = max(MOST_NAMED - len(shown), 0)
        lines += ["Still not confirmed, each by name; this yes does not confirm it, and it stays proposed until you name it:"] + [
            "- the %s %s (%s)" % (w, t, i) for w, i, t in left[:room]] if left[:room] else []
        rest = left[room:]
    else:
        parts = [(word, e) for kind, word in KINDS[:2] for e in every[kind] if live(e) and proposed(e, kind)]
        shown = parts[:MOST_NAMED]
        lines = ["This yes confirms the business intents and capabilities below, each by name, and nothing else. It confirms no "
                 "feature: each capability's features come next, on a page of their own, where you answer each feature by name."] if parts else [
            "This yes confirms nothing new: no business intent or capability waits for your word."]
        lines += ["- the %s %s (%s)" % (w, title_of(product, e), e.get("id")) for w, e in shown]
        confirm = [e.get("id") for _, e in shown]
        rest = [(w, e.get("id"), title_of(product, e)) for w, e in parts[MOST_NAMED:]]
    files = []
    if rest:
        lines.append("And %d more, which this yes does not confirm, each by name in the list of what is not confirmed." % len(rest))
        path = os.path.join(work, "not-confirmed.md")
        os.makedirs(os.path.join(root, work), exist_ok=True)
        with open(os.path.join(root, path), "w", encoding="utf-8") as fh:
            fh.write("# Not confirmed by this yes\n\n" + "".join("- the %s %s (%s)\n" % (w, t, i) for w, i, t in rest))
        files.append({"what": "every part this yes does not confirm", "path": path})
    write_json(os.path.join(root, work, "last-named.json"), {"confirm": confirm})
    summary = from_code.summary_of(read(os.path.join(product, "README.md")))  # what the product does, as README says it now (S18)
    return {"ok": True, "summary": summary, "approve": lines, "files": files, "assumptions": assumptions(product, every)}


def main(argv=None):
    p = argparse.ArgumentParser(description="/specify-product: each capability's features, put to the person by name.")
    p.add_argument("do", choices=("next", "answer", "named"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--answer")
    p.add_argument("--feature", action="append", default=[], help="F3=no, <why>; F2=<their answer>; F1=yes")
    p.add_argument("--rest", choices=("yes",))
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    if a.do == "named":
        try:
            print(json.dumps(named(a.issue_dir.rstrip("/")), ensure_ascii=False))
        except Wrong as exc:
            print(json.dumps({"ok": False, "plain": str(exc)}))
            return 1
        return 0
    run = run_check.Run(COMMAND, a.issue_dir, manifest=a.manifest)
    try:
        if a.do == "next":
            out = next_step(run)
        else:
            st = load(run)
            started = answer(run, st, a.answer, dict(f.split("=", 1) for f in a.feature if "=" in f), bool(a.rest))
            out = started or next_step(run)
    except (Wrong, from_code.Wrong, handoff.Wrong) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
