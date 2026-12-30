#!/usr/bin/env python3
"""/specify-product: each capability's features, put to the person by name, and nothing confirmed that they did not name
(#1146, S32). The command holds the workflow; this script makes the feature pages, records what the person says of each
feature, and names what the last page confirms.

Usage (from the project's root; <I> is the issue's folder, <W> its working folder <I>/context/specify-product):
    python3 features.py next   --issue-dir <I>
    python3 features.py answer --issue-dir <I> --answer "<their words>" [--feature F3="no, <why>" ...] [--rest yes]
    python3 features.py named  --issue-dir <I>
    python3 features.py kind   --issue-dir <I>
    python3 features.py keep   --issue-dir <I>

next    from a brief, once the person's yes to the last page confirmed the business intents and capabilities it named:
        one page for each capability. A page lists the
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
named   what the yes to the last page confirms (handoff.py runs it, the lead's `names`), as JSON {"approve":
        [lines], "files": [{what, path}]}, and <W>/last-named.json with the ids its yes confirms and the questions it settles. It
        summarises nothing and picks nothing: from a brief all the page says of the change comes from the run's analysis
        (_shared/analysis.py; `analysis`: true), and the yes confirms only the business intents and capabilities it names, by name,
        while each part an earlier run left proposed is named as one that stays so (#1262). From code, each capability still proposed, by name, and the
        page names with them each business intent whose capabilities are then all confirmed (set_stage.py confirms it
        after the yes, with their approvals), and each part the yes leaves proposed. From code it first confirms each
        business intent whose live capabilities are all confirmed, with their approvals as the record (S5), so a run
        that reached its last page earlier lists only what truly waits.
check   what is wrong with the run's analysis: what is asked and why, and whether it names each business intent, capability and
        feature this run changed, quoted as the model held it and holds it (check_product_model.py asks it, until the person said yes).
        It also writes into the analysis every line of the model that changed (`changed`), so that the page counts what it does not quote.
keep    what the person gave is copied word for word from <W>/input to <I>/context/sources/, under a free name, so that no earlier source is ever
        written over (S33). A file that looks like it holds a secret is not kept, and `plain` says so.
kind    what was asked, once the product manager handed in: `go-on`, or for a bug `stop` with what to say. A bug changes nothing in the
        product model; the lines it breaks are written to <I>/context/model-parts.md, where /fix-work starts its search for the cause (S8).

A question is about a feature when its block in QUESTIONS.md names the feature's id, best on a line "- Feature: <id>".

Python 3 with PyYAML.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import approvals  # noqa: E402
import handoff  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import secret_check  # noqa: E402
import set_stage  # noqa: E402
import stop_page  # noqa: E402
import from_code  # noqa: E402

COMMAND = "specify-product"
YES = re.compile(r"^\s*(?:yes|yep|confirm(?:ed)?|approved?)\s*[.!]?\s*$", re.I)
SAYS_YES = re.compile(r"^\s*(?:yes|yep|approved?|confirm(?:ed)?)\b", re.I)
NO = re.compile(r"^\s*(?:no|drop(?:\s+it)?|reject(?:ed)?)\b[\s,.:;-]*(.*)$", re.I | re.S)
KINDS = (("intents", "business intent"), ("capabilities", "capability"), ("features", "feature"))


literal = stop_page.literal  # an agent's or a person's words, as a page shows them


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
    return stop_page.question_blocks(os.path.join(product, "QUESTIONS.md"))


def about(blocks, features):
    """{feature id: [Q<n>]}: a question is about the first of `features` whose id its block names."""
    out = {}
    for q, block in blocks.items():
        for f in features:
            if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(str(f.get("id"))), block):
                out.setdefault(f["id"], []).append(q)
                break
    return out


KEPT_BESIDE = ("README.md", "ASSUMPTIONS.md", "QUESTIONS.md", "RECOMMENDATIONS.md")  # what lists the pages, and is none of them
STAGE_LINE = re.compile(r"(?i)\**Stage:\**[ \t]*(?:proposed|confirmed|dropped|superseded)\b(?:[ \t]+-[ \t]+\d{4}-\d{2}-\d{2})?")


def base_of(run):
    """The commit the run started from: what it changed stays its change when somebody commits it before the person's yes."""
    return run.data.get("home_head") or run.data.get("head") or "HEAD"


def at_base(run, path):
    """A file as it was when the run started; "" when it was not there."""
    done = subprocess.run(["git", "-C", run.root, "show", "%s:./%s" % (base_of(run), path)], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else ""


def files_changed(run):
    """Every file of the model this run changed or added, under the product. What lay there uncommitted before the run is none of its work."""
    rel, names = places.path("product", run.root), set()
    for args in (("diff", "--name-only", "--no-renames", "--relative", "-z", base_of(run), "--", rel), ("ls-files", "--others", "--exclude-standard", "-z", "--", rel)):
        names |= set(subprocess.run(["git", "-C", run.root, *args], capture_output=True, text=True).stdout.split("\0")) - {""}
    return [os.path.relpath(p, rel) for p in sorted(names)
            if not os.path.isfile(os.path.join(run.root, p)) or os.path.getmtime(os.path.join(run.root, p)) + 1 >= (run.data.get("started") or 0)]


def pages_changed(run):
    """The pages of the model whose words this run changed, under the product: a stage a script set is no change of words."""
    rel, out = places.path("product", run.root), []
    for name in files_changed(run):
        path = os.path.join(rel, name)
        if name.startswith("sources") or not name.endswith(".md") or name in KEPT_BESIDE:
            continue  # a page that was taken out changed too: all of it went away
        if STAGE_LINE.sub("", at_base(run, path)).split() != STAGE_LINE.sub("", read(os.path.join(run.root, path))).split():
            out.append(name)
    return out


def new_in(run, name, ids_of):
    """The ids a file of the model holds now and did not hold when the run started, in its order."""
    path = os.path.join(places.path("product", run.root), name)
    before = set(ids_of(at_base(run, path)))
    return [i for i in ids_of(read(os.path.join(run.root, path))) if i not in before]


def counted(text):
    """The lines of a page that say something: no heading, no line of its sources, and no stage, which a script sets."""
    text = re.sub(r"(?ms)^## Sources\b.*?(?=^## |\Z)", "", text)
    lines = [ln.strip() for ln in analysis.paragraphs(text) if not re.match(r"\s*(?:#|Serves:|\*\*(?:Stage|Source):\*\*|\|[-|: ]+\|?\s*$)", ln)]
    return [ln for ln in lines if analysis.flat(ln)]


def new_lines(run, page):
    """Those of a page that were not there in the same words when the run started."""
    path = os.path.join(places.path("product", run.root), page)
    before = {analysis.flat(ln) for ln in counted(at_base(run, path))}
    return [ln for ln in counted(read(os.path.join(run.root, path))) if analysis.flat(ln) not in before]


def gone_lines(run, page):
    """Those that were there when the run started and are not there any more in the same words."""
    path = os.path.join(places.path("product", run.root), page)
    now = {analysis.flat(ln) for ln in counted(read(os.path.join(run.root, path)))}
    return [ln for ln in counted(at_base(run, path)) if analysis.flat(ln) not in now]


def questions_of_change(run, changed):
    """The open questions that belong to this change (A93): new or worded anew in this run, or named among what a changed page depends on."""
    path = os.path.join(places.path("product", run.root), "QUESTIONS.md")
    blocks = lambda t: {q: " ".join(t[a:b].split()) for q, a, b in stop_page.question_spans(t)}  # noqa: E731
    before, now = blocks(at_base(run, path)), blocks(read(os.path.join(run.root, path)))
    product = os.path.join(run.root, places.path("product", run.root))
    needs = set(re.findall(r"\bQ\d+\b", "\n".join(ln for p in changed for ln in read(os.path.join(product, p)).splitlines() if re.match(r"\s*[-*]\s+Depends on:", ln))))
    return [q for q in now if now[q] != before.get(q) or q in needs]


def analysis_file(run):
    return os.path.join(run.root, run.work, analysis.FILE)


def dropped_pages(product):
    """The pages of the parts a person dropped: a script cut them, and the person knows."""
    every = entries(product)
    return {e.get("page") for kind, _ in KINDS for e in every[kind] if stage_word(e) == "dropped"}


def fill(run, a):
    """The analysis with every line of the model this run changed, written into its file, so that the page says how many it does not quote.
    A page a person dropped since stays as it was shown."""
    product = os.path.join(run.root, places.path("product", run.root))
    was, gone = analysis.block(analysis.block(a, "changed"), "pages"), dropped_pages(product)
    replaced = {e.get("page") for kind, _ in KINDS for e in entries(product)[kind] if stage_word(e) == "superseded"}
    pages = {}
    for page in pages_changed(run):
        if page in gone:
            continue
        text = read(os.path.join(product, page))
        was_text = at_base(run, os.path.join(places.path("product", run.root), page))
        title = "What the product keeps" if page == "DATA.md" else title_of(product, {"page": page, "id": page}) if text else (re.search(r"(?m)^#\s+(.+)$", was_text) or [page, page])[1]
        pages[page] = {"title": re.sub(r"^Domain:\s*", "", title), "new": not was_text, "replaced": page in replaced, "taken_out": not text, "under_then": analysis.under_a_limit(was_text), "under": analysis.under_a_limit(text),
                       "lines": new_lines(run, page) if text else [], "gone": gone_lines(run, page)}
    pages.update({p: was[p] for p in was if p in gone})
    new = new_in(run, "ASSUMPTIONS.md", lambda t: re.findall(r"(?m)^\s*[-*]\s+\**(A\d+)\b(?! \S superseded)", t))
    changed = {"pages": dict(sorted(pages.items())), "assumptions": new}
    if a.get("changed") != changed:
        a["changed"] = changed
        write_json(analysis_file(run), a)
    return a


def analysis_problems(run):
    """What is wrong with the analysis of this run, before the person reads it."""
    try:
        a = analysis.read(analysis_file(run))
    except analysis.Bad as exc:
        return [str(exc)]
    out = analysis.ask_problems(a)
    if out:
        return out  # what it says is compared with the model once it says something
    rel = places.path("product", run.root)
    product = os.path.join(run.root, rel)
    if analysis.is_bug(a):
        return analysis.bug_problems(a, product, files_changed(run))
    changed = pages_changed(run)
    fill(run, a)
    return analysis.change_problems(a, product, changed, lambda page: at_base(run, os.path.join(rel, str(page))), questions_of_change(run, changed), dropped_pages(product))


MODEL_PARTS, GIVEN = "model-parts.md", "given.json"  # GIVEN: under which name each file of this run's input is kept


def parts_file(run):
    return os.path.join(places.path("context", run.root, issue_dir=run.dir), MODEL_PARTS)


def keep_given(run):
    """What the person gave, copied word for word from <W>/input to <I>/context/sources, where the model cites it. A name that an earlier source
    has gets a number, so nothing that was kept is written over; the same file is never kept twice. A file that looks like it holds a secret stays out.
    What an earlier run was given lies there too, and is no part of this one: only what came after that run ended counts."""
    given, kept = os.path.join(run.root, run.work, "input"), places.path("given", run.root, issue_dir=run.dir)
    if os.path.isfile(os.path.join(run.root, parts_file(run))):
        os.remove(os.path.join(run.root, parts_file(run)))  # what an earlier run found of another bug
    folders = [os.path.join(run.root, places.path("product", run.root), "sources")] + from_code.given_folders(run.root)
    out, held, names = {}, [], sorted(os.listdir(given)) if os.path.isdir(given) else []
    newest = [n for n in names if os.path.getmtime(os.path.join(given, n)) + 1 >= (run.data.get("since") or 0)] if run.data.get("since") else names
    for name in newest or names:
        path = os.path.join(given, name)
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        with open(path, "rb") as fh:
            words = fh.read()
        if secret_check.in_words(words.decode("utf-8", errors="replace")):
            held.append(name)
            continue
        stem, ext, n = *os.path.splitext(name), 1
        while True:
            free = name if n == 1 else "%s-%d%s" % (stem, n, ext)
            there = [os.path.join(d, free) for d in folders + [os.path.join(run.root, kept)] if os.path.lexists(os.path.join(d, free))]
            if not there or all(os.path.isfile(f) and not os.path.islink(f) and open_bytes(f) == words for f in there):
                break
            n += 1
        target = os.path.join(run.root, kept, free)
        if not os.path.lexists(target):
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(words)
        out[name] = os.path.join(kept, free)
    if held:
        return {"ok": False, "kept": out, "plain": "%s looks like it holds a key or a password, and what you give is kept with the issue and committed. Take it out there and start again." % (
            ", ".join(os.path.join(run.work, "input", n) for n in held))}
    write_json(os.path.join(run.root, run.work, GIVEN), out)
    return {"ok": True, "kept": out}


def open_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def kind_step(run):
    """What comes after the product manager's work: the page, or, for a bug, /fix-work, with the lines of the model it breaks kept for it."""
    if from_code.stage(run.dir, run.root) is not None:
        return {"ok": True, "next": "go-on"}
    a = analysis.read(analysis_file(run))
    if not analysis.is_bug(a):  # `keep` took away what an earlier run found
        return {"ok": True, "next": "go-on", "kind": a.get("kind")}
    path = parts_file(run)
    rel, lines = places.path("product", run.root), ["# What the product model says of this bug", "", "What is asked: " + analysis.dot(analysis.one_line(a["asked"])), "",
                                                      "Done before: " + analysis.dot(analysis.one_line(a["earlier"]))]
    lines += ["", "The product model does not speak of it: " + analysis.dot(analysis.one_line(a["not_in_model"]))] if not analysis.listed(a.get("model")) else []
    kept = read_json(os.path.join(run.root, run.work, GIVEN)) or {}
    lines += ["", "What the person gave:"] + ["- " + p for p in kept.values()] if kept else []
    for m in analysis.listed(a.get("model")):
        lines += ["", "## %s" % analysis.one_line(m["title"]), "", "%s:%d" % (os.path.join(rel, m["page"]), m["line"]), "", "> " + " ".join(str(m["words"]).split())]
    os.makedirs(os.path.join(run.root, os.path.dirname(path)), exist_ok=True)
    with open(os.path.join(run.root, path), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    issue = os.path.basename(run.dir)
    return {"ok": True, "next": "stop", "kind": analysis.BUG, "parts": path, "plain": "This is a bug: %s Nothing in the product model changed. "
            "What the model says of it is kept with the issue. Type /fix-work%s to find the cause and fix it." % (
                analysis.dot(analysis.one_line(a["asked"])), "" if issue.startswith("_") else " " + issue_id.shown(issue))}


def touched(run):
    """The ids of the parts whose pages the analysis of this run names, or None when it has none (a model written from code)."""
    if from_code.stage(run.dir, run.root) is not None:
        return None
    try:
        pages = {c.get("page") for c in analysis.read(analysis_file(run)).get("changes") or []}
    except analysis.Bad:
        return None
    every = entries(os.path.join(run.root, places.path("product", run.root)))
    return {str(e.get("id")) for kind, _ in KINDS for e in every[kind] if e.get("page") in pages}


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
    mine = touched(run)
    feats = [f for f in features_of(product, cap_ids) if mine is None or f["id"] in mine]  # one an earlier run left proposed is no part of this change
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
    """(the page, the labels it shows, the questions it asks): every feature still to show, each in one line, and each question
    about one of them, in full, under its label."""
    rel = places.path("product", run.root)
    product = os.path.join(run.root, rel)
    feats = {f["id"]: f for f in entries(product)["features"]}
    todo = [lb for lb in g["todo"] if g["labels"][lb] in feats]
    if not todo:
        raise Wrong("no feature of %s is left to put to the person" % g["name"])
    qs = about(question_blocks(product), [feats[g["labels"][lb]] for lb in todo])
    written = dict(handoff.written_questions(run))
    text, asked = draw(g, todo, feats, qs, written, product, rel)
    return text, todo, asked


def draw(g, labels, feats, qs, written, product, rel):
    lines, asked, blocks = [], [], []
    for lb in labels:
        f = feats[g["labels"][lb]]
        text, title = read(os.path.join(product, f["page"])), literal(title_of(product, f))
        mine = [q for q in qs.get(f["id"], []) if q in written]
        lines.append("- **%s %s**: %s%s%s" % (lb, title, literal(does_of(text)), " " + proof_of(text) if g.get("coded") else "",
                                               " Asked about it: %s." % ", ".join(mine) if mine else ""))
        asked += mine
        blocks += [re.sub(r"^### (Q\d+): ", lambda m: "### %s: about %s %s: " % (m[1], lb, title), written[q], count=1) for q in mine]
    first, name = labels[0], literal(g["name"])
    head = ["# Approve: the features of %s, each by name" % name, "", "## What you approve",
            "Each feature of %s that waits for your word, one line each: what it does%s. Answer each by its label: \"%s: yes\" "
            "confirms it, \"%s: no, <why>\" drops it and keeps your reason, \"%s: <your answer>\" answers the question asked about "
            "it, and a plain \"yes\" confirms every feature you do not name. Only a feature you say yes to is confirmed; one you "
            "neither name nor cover by a yes stays proposed." % (name, " and whether a test proves it" if g.get("coded") else "",
                                                                  first, first, first), ""] + lines
    leaned = sorted({a for lb in labels for a in re.findall(r"\bA\d+\b", read(os.path.join(product, feats[g["labels"][lb]]["page"])))},
                    key=lambda a: int(a[1:]))
    part = "\n\n".join(blocks) or "None."
    body = head + ["", "## What changed since last time", g.get("note") or "First time.", "", "## Assumptions that matter most",
                   assumed(product, leaned) or "None new.",
                   "", "## Open questions", part, "", "## Full files"]
    body += ["- [%s %s](%s/%s)" % (lb, literal(title_of(product, feats[g["labels"][lb]])), rel, feats[g["labels"][lb]]["page"]) for lb in labels]
    body += ["- [every question in full](%s/QUESTIONS.md)" % rel]
    return "\n".join(body) + "\n", asked


def assumed(product, ids):
    """Each of these assumptions in full, as the model holds it."""
    held = {m[1]: m[0] for m in re.finditer(r"(?m)^\s*[-*]\s+\**(A\d+)\b.*$", read(os.path.join(product, "ASSUMPTIONS.md")))}
    return "\n".join(literal(held[i].strip(), links=True) for i in ids if i in held)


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
           "names it, and change nothing else. When that changes what the run's analysis of the change says, put the analysis right too, and the person reads its page again. A business intent that no live feature serves any more is a question for the person in "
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
    if analysis_changed(run) and current(st) is None:  # a yes holds for the words it was given to (A89): the page is made again, and its answer is the last page's
        return dict(handoff.page(run), again=True)
    for c in entries(product)["capabilities"]:
        key = str(c.get("id"))
        if not live(c):
            continue
        if key not in st["groups"]:
            mine = touched(run)
            if not [f for f in features_of(product, [key]) if mine is None or f["id"] in mine]:
                continue
            open_group(run, st, key, title_of(product, c), [key],
                       "You confirmed the capability %s on the last page. Its features come now, each by name." % title_of(product, c))
        out = step(run, st, key)
        if out is not None:
            return out
    return {"ok": True, "next": "go-on", "plain": still_open(product)}


def analysis_changed(run):
    """Does the run's analysis say anything else than the page the person said yes to?"""
    kept = next((s["analysis"] for s in reversed(run.data.get("stops") or []) if s.get("analysis")), None)  # of the yes, not of a page made since
    try:
        return bool(kept) and analysis.digest(fill(run, analysis.read(analysis_file(run)))) != kept
    except analysis.Bad:
        return False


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
        caps = [e for e in every["capabilities"] if live(e) and proposed(e, "capabilities")]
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
        lines += ["Still not confirmed, each by name; this yes does not confirm it, and it stays proposed until you name it:"] + [
            "- the %s %s (%s)" % (w, t, i) for w, i, t in left] if left else []
        write_json(os.path.join(root, work, "last-named.json"), {"confirm": confirm})
        return {"ok": True, "approve": lines, "files": []}
    run = run_check.Run(COMMAND, issue_dir, root)
    mine = touched(run)
    if mine is None:
        raise Wrong("this run has no analysis of the change, so there is nothing a person can approve")
    waits = [(word, e) for kind, word in KINDS[:2] for e in every[kind] if live(e) and proposed(e, kind)]
    shown = [(w, e) for w, e in waits if str(e.get("id")) in mine]
    line = lambda w, e: "- the %s %s (%s)" % (w, title_of(product, e), e.get("id"))  # noqa: E731
    lines = ["This yes confirms the business intents and capabilities below, each by name, and nothing else. It confirms no "
             "feature: the features of this change come next, on a page of their own, where you answer each by name."] if shown else [
        "This yes confirms no business intent and no capability: this change touches none that waits for your word."]
    lines += [line(w, e) for w, e in shown]
    left = [x for x in unconfirmed(product) if str(x[1]) not in mine]
    lines += ["No part of this change, and still proposed after your yes:"] + ["- the %s %s (%s)" % (w, t, i) for w, i, t in left] if left else []
    said = fill(run, analysis.read(analysis_file(run)))
    asks = said.get("questions") or []
    write_json(os.path.join(root, work, "last-named.json"), {"confirm": [e.get("id") for _, e in shown], "questions": asks})
    rel = places.path("product", root)
    files = [{"what": p["title"], "path": os.path.join(rel, page)} for page, p in said["changed"]["pages"].items() if os.path.isfile(os.path.join(root, rel, page)) and page != "DATA.md"]
    return {"ok": True, "approve": lines, "files": files, "analysis": True, "questions": page_questions(run, "last", asks)}


def main(argv=None):
    p = argparse.ArgumentParser(description="/specify-product: each capability's features, put to the person by name.")
    p.add_argument("do", choices=("next", "answer", "named", "check", "kind", "keep"))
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
    if a.do == "check":
        found = analysis_problems(run)
        print(json.dumps({"ok": not found, "errors": found}, ensure_ascii=False))
        return 1 if found else 0
    try:
        if a.do == "kind":
            out = kind_step(run)
        elif a.do == "keep":
            out = keep_given(run)
        elif a.do == "next":
            out = next_step(run)
        else:
            st = load(run)
            started = answer(run, st, a.answer, dict(f.split("=", 1) for f in a.feature if "=" in f), bool(a.rest))
            out = started or next_step(run)
    except (Wrong, from_code.Wrong, handoff.Wrong, analysis.Bad) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
