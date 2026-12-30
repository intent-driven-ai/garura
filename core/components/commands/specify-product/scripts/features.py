#!/usr/bin/env python3
"""/specify-product: what the last page confirms, a feature the person refuses there, and, from code, each capability's features put to the
person by name; nothing is confirmed that they did not see and say yes to (#1146, #1283, S32). The command holds the workflow.

Usage (from the project's root; <I> is the issue's folder, <W> its working folder <I>/context/specify-product):
    python3 features.py refuse --issue-dir <I> --answer "<their words>" --feature fn-x="<why>" [--feature fn-y="<why>" ...]
    python3 features.py next   --issue-dir <I>
    python3 features.py named  --issue-dir <I>
    python3 features.py kind   --issue-dir <I>
    python3 features.py keep   --issue-dir <I>

refuse  from a brief, in place of `run_check.py stop`, when the person says yes to the last page and no to a feature on it. The yes is recorded and
        confirms every other part the page names. A refused feature that this change added is dropped, and its page keeps why; one that was there
        before says again what it said, and README's Decisions keep why (Q69). A no with no reason is refused, and nothing is recorded. Then a
        product manager takes the refused change out of every other page: `start`.
next    from a brief, after the yes to the last page, again after each agent: `start` or `stop` as handoff.py says; the last page once more
        (`again`) when any line of the model or word of the analysis is another than the yes was given to; else `go-on`, with `plain` naming each
        part still not confirmed. The change that only follows from a refusal does not bring the page back: `plain` names its lines.
From code, from_code.py puts the features of each capability to the person, one page for each capability, once the person answered every
capability's own page. It uses `step` and `answer` of this script: each proposed feature stands in one line, labelled F1, F2 ...: its title, what
it does and whether a test proves it; each question about it is asked under its label. Of the person's words, F1=yes confirms it; F3="no, <why>"
drops it, and its page keeps the reason; F2="<words>" answers the question asked about it, a new product manager applies that, and F2 is put to
the person again. A yes to the rest, or a plain yes, confirms every feature they do not name. The labels of a page are kept in
<page folder>/features.json; what was said in <page folder>/answer.json and <evidence>/approvals.md.
named   what the yes to the last page confirms (handoff.py runs it, the lead's `names`), as JSON {"approve":
        [lines], "files": [{what, path}]}, and <W>/last-named.json with the ids its yes confirms and the questions it settles. It
        summarises nothing and picks nothing: from a brief the page says why the change is needed, from the run's analysis
        (_shared/analysis.py; `analysis`: true), and shows every line of the model that changed, in one tree (_shared/model_tree.py);
        the yes confirms the business intents, capabilities and features it names, by name, while each part an earlier run left proposed is named as one that stays so (#1262). From code, each capability still proposed, by name, and the
        page names with them each business intent whose capabilities are then all confirmed (set_stage.py confirms it
        after the yes, with their approvals), and each part the yes leaves proposed. From code it first confirms each
        business intent whose live capabilities are all confirmed, with their approvals as the record (S5), so a run
        that reached its last page earlier lists only what truly waits.
check   what is wrong with the run's analysis: what is asked, whether the source it names for the reason holds the words it quotes, whether the
        questions of this change are named, and whether the run assumed something new, which nobody may (check_product_model.py asks it).
        It also writes into the analysis every line of the model that changed, and the tree it stands in (`changed`).
keep    what the person gave is copied word for word from <W>/input to <I>/context/sources/, under a free name, so that no earlier source is ever
        written over (S33). A file that looks like it holds a secret is not kept, and `plain` says so. It also keeps the whole model
        as it is before this run writes, in <W>/before.zip: what a run changed, and what a refused feature says again, is measured from that.
kind    what was asked, once the product manager handed in: `go-on`, or for a bug `stop` with what to say. A bug changes nothing in the
        product model; the lines it breaks are written to <I>/context/model-parts.md, where /fix-work starts its search for the cause (S8).

A question is about a feature when its block in QUESTIONS.md names the feature's id, best on a line "- Feature: <id>".

Python 3 with PyYAML.
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import time
import zipfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import approvals  # noqa: E402
import handoff  # noqa: E402
import issue_id  # noqa: E402
import model_tree  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import secret_check  # noqa: E402
import set_stage  # noqa: E402
import stop_page  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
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


STAGE_LINE = re.compile(r"(?i)\**Stage:\**[ \t]*(?:proposed|confirmed|dropped|superseded)\b(?:[ \t]+-[ \t]+\d{4}-\d{2}-\d{2})?")


def base_of(run):
    """The commit the run started from: what it changed stays its change when somebody commits it before the person's yes."""
    return run.data.get("home_head") or run.data.get("head") or "HEAD"


BEFORE = "before.zip"  # one file, so that no search of the issue's folder finds an old page


def before_file(run):
    """The model as it was when this run started, or None for a run that kept none."""
    path = os.path.join(run.root, run.work, BEFORE)
    try:
        with zipfile.ZipFile(path) as z:
            return path if z.comment.decode() == str(run.data.get("started")) else None
    except (OSError, zipfile.BadZipFile):
        return None


def keep_before(run):
    """Copy the model as it is, once in a run: also what an earlier run left uncommitted is there."""
    if before_file(run):
        return
    path, product = os.path.join(run.root, run.work, BEFORE), os.path.join(run.root, places.path("product", run.root))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.comment = str(run.data.get("started")).encode()
        for folder, _, names in os.walk(product):
            for full in [os.path.join(folder, n) for n in names]:
                if os.path.isfile(full) and not os.path.islink(full):
                    z.writestr(os.path.relpath(full, product), open_bytes(full))
    written = os.path.join(run.root, run.work, set_stage.WRITTEN)
    if os.path.isfile(written):
        os.remove(written)  # what a script decided in an earlier run


def at_base(run, path):
    """A file as it was when the run started; "" when it was not there. A file outside the model is read from the commit it started from."""
    kept, inside = before_file(run), os.path.relpath(path, places.path("product", run.root))
    if kept and not inside.startswith(".."):
        with zipfile.ZipFile(kept) as z:
            return z.read(inside).decode("utf-8", errors="replace").replace("\r\n", "\n") if inside in z.namelist() else ""
    done = subprocess.run(["git", "-C", run.root, "show", "%s:./%s" % (base_of(run), path)], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else ""


def files_changed(run):
    """Every file of the model this run changed, added or took out, under the product. What lay there before the run is none of its work."""
    rel, names, kept = places.path("product", run.root), set(), before_file(run)
    product = os.path.join(run.root, rel)
    if kept:
        there = {os.path.relpath(os.path.join(d, n), product): os.path.join(d, n) for d, _, found in os.walk(product) for n in found if os.path.isfile(os.path.join(d, n))}
        with zipfile.ZipFile(kept) as z:
            then = set(z.namelist())
            return sorted(n for n in then | set(there) if n not in there or n not in then or z.read(n) != open_bytes(there[n]))
    for args in (("diff", "--name-only", "--no-renames", "--relative", "-z", base_of(run), "--", rel), ("ls-files", "--others", "--exclude-standard", "-z", "--", rel)):
        names |= set(subprocess.run(["git", "-C", run.root, *args], capture_output=True, text=True).stdout.split("\0")) - {""}
    return [os.path.relpath(p, rel) for p in sorted(names)
            if not os.path.isfile(os.path.join(run.root, p)) or os.path.getmtime(os.path.join(run.root, p)) + 1 >= (run.data.get("started") or 0)]


def pages_changed(run):
    """The pages of the model whose words this run changed, under the product: a stage a script set is no change of words, and an open question
    stands with the open questions."""
    rel, out = places.path("product", run.root), []
    for name in files_changed(run):
        path = os.path.join(rel, name)
        if name.startswith("sources") or not name.endswith(".md") or name == "QUESTIONS.md":
            continue  # a page that was taken out changed too: all of it went away
        if STAGE_LINE.sub("", at_base(run, path)).split() != STAGE_LINE.sub("", read(os.path.join(run.root, path))).split():
            out.append(name)
    return out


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


def index_at_base(run):
    try:
        return yaml.safe_load(at_base(run, os.path.join(places.path("product", run.root), "_index.yaml"))) or {}
    except yaml.YAMLError:
        return {}


def index_rows(then, now):
    """{page: [what only the index says of a part, as it was and as it is]}: its title, what it serves and where it stands."""
    out = {}
    for kind, _ in KINDS:
        old = {e.get("id"): e for e in then.get(kind) or [] if isinstance(e, dict)}
        for e in now[kind]:
            was = old.get(e.get("id"))
            for name, words in (("title", "Title: %s"), ("intents", "Serves: %s"), ("capability", "Under the capability: %s")) if was else ():
                a, b = (", ".join(map(str, x)) if isinstance(x, list) else str(x or "") for x in (was.get(name), e.get(name)))
                if a != b:
                    out.setdefault(e.get("page"), []).append([words % a if a else None, words % b if b else None, ""])
    return out


def fill(run, a):
    """The analysis with every line of the model this run changed and the tree they stand in, written into its file: the page shows them all. Of a
    part that this run added and the person dropped only its name is left."""
    product = os.path.join(run.root, places.path("product", run.root))
    dropped = dropped_pages(product)
    known = [model_tree.key(model_tree.plain(x)) for x in set_stage.written_by_script(os.path.join(run.root, run.work, set_stage.WRITTEN))]  # what a script wrote for the person's own words
    now, then = entries(product), index_at_base(run)
    replaced = {e.get("page") for kind, _ in KINDS for e in now[kind] if stage_word(e) == "superseded"}
    only_index, pages = index_rows(then, now), {}
    for page in dict.fromkeys(pages_changed(run) + sorted(str(p) for p in only_index)):
        text, was_text = read(os.path.join(product, page)), at_base(run, os.path.join(places.path("product", run.root), page))
        rows = [r for r in model_tree.rows(was_text, text) if not (page == "README.md" and r[0] is None and r[2] == "Decisions" and model_tree.key(r[1]) in known)]
        rows += [r for r in only_index.get(page) or [] if r[1] not in [x[1] for x in rows]]
        undone = page in dropped and not was_text
        rows = [r for r in rows if not str(r[1]).startswith(("Title: ", "Dropped on "))] if undone else rows  # of the stub nothing is new to the person
        if rows or undone:
            title = model_tree.OUTSIDE.get(page) or title_of(product, {"page": page, "id": page}) if text else (re.search(r"(?m)^#\s+(.+)$", was_text) or [page, page])[1]
            pages[page] = {"title": re.sub(r"^Domain:\s*", "", title), "new": not was_text, "dropped": page in dropped, "replaced": page in replaced, "taken_out": not text, "rows": rows}

    def title(e):
        return title_of(product, e) if e.get("title") or os.path.isfile(os.path.join(product, str(e.get("page")))) else (pages.get(e.get("page")) or {}).get("title") or str(e.get("id"))

    shown = set(pages) | set(analysis.block(analysis.shown_before(run) or {}, "seen").get("rows") or {}) | set(
        analysis.block(analysis.shown_before(run, analysis.APPROVED) or {}, "seen").get("rows") or {})  # a change that was taken back still has its place
    held = {m[1]: model_tree.plain(m[0]) for m in re.finditer(r"(?m)^\s*[-*]\s+\**(A\d+)\b.*$", read(os.path.join(product, "ASSUMPTIONS.md"))) if m[1] in assumptions_in(m[0])}
    for f in now["features"]:  # what a changed feature rests on that was only assumed, read before it is confirmed (Q70)
        page = f.get("page")
        rests = [i for i in dict.fromkeys(re.findall(r"\bA\d+\b", read(os.path.join(product, str(page))))) if i in held] if page in pages and live(f) else []
        if rests:
            pages[page]["rests"] = [held[i] for i in rests]
    changed = {"pages": dict(sorted(pages.items())), "tree": model_tree.grow(now, then, shown, title)}
    why = analysis.block(a, "why")
    named = reason_of(run, why)[0] if why else None
    if a.get("changed") != changed or named and why.get("name") != named:
        a["changed"] = changed
        if named:
            why["name"] = named
        write_json(analysis_file(run), a)
    return a


def reason_of(run, why):
    """(what a person calls the source of the reason, its text, or None): what the person gave, an issue, a page of the model, any other file of
    the project, or a section the context gave in this issue. What this run wrote itself is no source of a reason: a page of the model and a file of the
    project are read as they were before it."""
    said, root = str(why.get("from") or "").strip(), os.path.realpath(run.root)
    found = re.fullmatch(r"(?:issue\s+)?(#\d+|[A-Z][A-Z0-9_]*-\d+)", said, re.I)
    folders = [places.path("given", run.root, issue_dir=run.dir)] + from_code.given_folders(run.root)
    began, by_script = run.data.get("started") or 0, (read_json(os.path.join(run.root, run.work, GIVEN)) or {}).values()
    given = lambda path: os.path.isfile(path) and (os.path.getmtime(path) < began or os.path.relpath(path, root) in by_script)  # and no page a sub-agent wrote  # noqa: E731
    if not found and re.fullmatch(r"issue-(.+)\.md(?::[\d-]+)?", said) and not any(given(os.path.realpath(os.path.join(root, f, said.split(":")[0]))) for f in folders):
        return reason_of(run, dict(why, **{"from": issue_id.shown(re.match(r"issue-(.+)\.md", said)[1])}))
    if found:
        number = found[1].lstrip("#")
        for folder in folders:
            path = os.path.realpath(os.path.join(root, folder, "issue-%s.md" % number))
            if given(path):
                return "Issue %s says" % found[1], read(path)
        try:
            issue = tracker.Tracker(where.tracker_config(where.of_run(run.root, run.dir))).view_issue(number, comments=True) or {}
        except (tracker.HostError, tracker.Unsupported, where.Stop, OSError, ValueError):
            return "Issue %s says" % found[1], None
        return "Issue %s says" % found[1], "\n".join([str(issue.get(k) or "") for k in ("title", "body")] + [str(c.get("body") or "") for c in issue.get("comments") or []])
    if re.fullmatch(r"c[\w-]*-[0-9a-f]{6,}", said):
        for file in sorted(glob.glob(os.path.join(run.root, places.path("asked", run.root, issue_dir=run.dir), "*.json"))):
            for one in [x for ask in (read_json(file) or {}).get("asked") or [] for x in ask.get("sections") or []]:
                if one.get("id") == said:
                    return "What the context says of \"%s\"" % (one.get("subject") or one.get("heading")), str(one.get("text") or "")
    path = re.sub(r":\d+(?:-\d+)?$", "", said)
    product = places.path("product", run.root)
    for folder in folders + [product, "."]:
        full = os.path.realpath(os.path.join(root, folder, path))
        inside = os.path.relpath(full, root)
        if not full.startswith(root + os.sep) or not os.path.isfile(full) or "/eval/" in full.lower() or full.startswith(os.path.join(root, run.work) + os.sep):
            continue
        name = re.fullmatch(r"issue-(.+)\.md", os.path.basename(path))
        if folder in folders and given(full):
            return "Issue %s says" % issue_id.shown(name[1]) if name else "What was given says (%s)" % os.path.basename(path), read(full)
        if folder in folders:  # a restatement or a one-pager that a sub-agent wrote: only what the person answered counts, as a script recorded it
            state = handoff.read(run)
            return "You answered", "\n".join([str(x.get("chosen") or "") for x in state["settled"] if x.get("by") == "person"] + [str(c["said"]) for c in state.get("corrections") or []]) or None
        model = inside.startswith(product + os.sep)
        text = at_base(run, inside) or (None if model or os.path.getmtime(full) >= began else read(full))
        return "The product model says of \"%s\"" % title_of(os.path.join(root, product), {"page": os.path.relpath(inside, product)}) if model else "%s says" % inside, text or None
    return said, None


def reason_problems(run, a):
    """A reason is never made up: the source it names is there, and holds the words it quotes."""
    why = analysis.block(a, "why")
    if not why:
        return []
    _, text = reason_of(run, why)
    if text is None:
        return ["The analysis takes the reason from %s, which cannot be read: name what the person gave, an issue, a page of the model, a file of the project or the id of a section of "
                "the context, or say that nothing gives a reason (why: null)" % why["from"]]
    words = analysis.flat(why["words"])
    return [] if len(words.split()) >= 3 and " %s " % words in " %s " % analysis.flat(text) else [
        "The analysis gives the reason in words that %s does not hold: \"%s\". Quote it word for word, at least three words, or say that nothing gives a reason (why: null)" % (why["from"], why["words"])]


def assumptions_in(text):
    """{A3: what it takes for granted} of each assumption that still stands."""
    found = re.findall(r"(?m)^\s*[-*]\s+\**(A\d+)\b\**\s*[\u2014-]*\s*(.*)$", text)
    return {i: analysis.flat(re.split(r"\bBasis:", said)[0]) for i, said in found if not said.lower().startswith("superseded")}


def assumption_problems(run):
    """Nothing new is assumed, from a brief or from code: what no source says is a question to the person (S12)."""
    before, now = assumptions_in(at_base(run, os.path.join(places.path("product", run.root), "ASSUMPTIONS.md"))), assumptions_in(read(os.path.join(run.root, places.path("product", run.root), "ASSUMPTIONS.md")))
    return ["%s %s, and nothing new is assumed: cite the source that says it, ask it as a question in QUESTIONS.md, or leave it out when it changes nothing that gets built" % (
        i, "says something else than before" if i in before else "is a new assumption") for i in now if now[i] != before.get(i)]


def analysis_problems(run):
    """What is wrong with the analysis of this run, before the person reads it."""
    try:
        a = analysis.read(analysis_file(run))
    except analysis.Bad as exc:
        return [str(exc)]
    out = analysis.ask_problems(a)
    if out:
        return out  # what it says is compared with the model once it says something
    product = os.path.join(run.root, places.path("product", run.root))
    if analysis.is_bug(a):
        return analysis.bug_problems(a, product, files_changed(run)) + reason_problems(run, a)
    fill(run, a)
    return reason_problems(run, a) + assumption_problems(run) + analysis.question_problems(a, product, questions_of_change(run, pages_changed(run)))


MODEL_PARTS, GIVEN = "model-parts.md", "given.json"  # GIVEN: under which name each file of this run's input is kept


def parts_file(run):
    return os.path.join(places.path("context", run.root, issue_dir=run.dir), MODEL_PARTS)


def keep_given(run):
    """What the person gave, copied word for word from <W>/input to <I>/context/sources, where the model cites it. A name that an earlier source
    has gets a number, so nothing that was kept is written over; the same file is never kept twice. A file that looks like it holds a secret stays out.
    What an earlier run was given lies there too, and is no part of this one: only what came after that run ended counts."""
    keep_before(run)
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
    """The ids of the parts whose pages this run changed, or None when it has none (a model written from code)."""
    if from_code.stage(run.dir, run.root) is not None:
        return None
    try:
        pages = set(fill(run, analysis.read(analysis_file(run)))["changed"]["pages"])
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

LAST = "last-named.json"


def refuse(run, words, refused):
    """The yes to the last page, less the features the person refuses in the same reply (S32). Returns `start` for the product manager who takes
    what they refused out of every other page."""
    kept = os.path.join(run.root, run.work, LAST)
    last, product = read_json(kept) or {}, os.path.join(run.root, places.path("product", run.root))
    now = {str(f.get("id")): f for f in entries(product)["features"]}
    then = {str(f.get("id")): f for f in index_at_base(run).get("features") or [] if isinstance(f, dict)}
    on_page = [i for i in last.get("confirm") or [] if i in now]
    unknown = [i for i in refused if i not in on_page]
    if unknown or not refused:
        raise Wrong("the page confirms no feature %s: its features are %s" % (", ".join(unknown) or "of that name", ", ".join(on_page) or "none"))
    for i, why in refused.items():
        if not run_check.words_of(why):
            raise Wrong("%s is refused only with a reason: ask the person why, and record nothing until they say" % i)
    blocks = question_blocks(product)
    named_by = {q: re.findall(r"(?mi)^\s*[-*]\s+\**Feature:\**\s*(fn-[\w-]+)", b) for q, b in blocks.items()}  # a question belongs to the feature its own line names, before any it only speaks of
    of = about({q: b for q, b in blocks.items() if not named_by[q]}, list(now.values()))
    for q in [q for q in blocks if named_by[q]]:
        of.setdefault(named_by[q][0], []).append(q)
    asked = {q: "the %s was refused: %s" % ("feature" if not then.get(i) else "change of the feature", refused[i].strip()) for i in refused for q in of.get(i, [])}
    write_json(kept, dict(last, confirm=[i for i in last["confirm"] if i not in refused], questions=[q for q in last.get("questions") or [] if q not in asked]))
    said = run_check.record_stop(run, words)
    if "stop" not in said:
        write_json(kept, last)
        return said
    today = datetime.date.today().isoformat()
    new, decided = [i for i in refused if i not in then], []
    for i in refused:
        if i in new:
            set_stage.apply(product, "dropped", today, [i], refused[i].strip())
        else:
            put_back(run, product, then[i])
            decided.append("%s: the change of \"%s\" (%s) was refused, and it says what it said before: %s" % (today, title_of(product, then[i]), i, refused[i].strip()))
    set_stage.decide(product, decided, run.dir)
    if asked:
        set_stage.settle(product, today, only=set(asked), answers=asked, issue_dir=run.dir)
    left = {str(f.get("id")): f for f in entries(product)["features"] if str(f.get("id")) in refused}  # as the person left them: nobody changes them after this
    st = load(run)
    before, every = st.get("refused") or {}, {str(f.get("id")): f for f in entries(product)["features"]}
    kept_left = {i: x for i, x in (before.get("left") or {}).items() if [every.get(i), read(os.path.join(product, str((every.get(i) or {}).get("page"))))] == x}
    earlier = {i: why for i, why in (before.get("features") or {}).items() if i in kept_left}  # refused on the page before this one, and no correction changed it since
    st["refused"] = {"forms": len(handoff.read(run)["forms"]), "features": dict(earlier, **refused), "left": {**kept_left, **{i: [e, read(os.path.join(product, str(e.get("page"))))] for i, e in left.items()}}}
    save(run, st)
    path = handoff.hand_over(run, handoff.read(run), {"refused": [{"feature": i, "why": why, "now": "dropped, its page is a stub with the reason" if i in new else
                                                                   "as it was before this change: its page and its entry in the index are put back"} for i, why in refused.items()]}, "the person")
    say = ("The person said yes to the change and refused what `%s` names. Each refused feature is dropped or put back already: leave its page and its entry as they are. Take the "
           "refused change out of every other page this work changed for it: the rules, the Actions table, what the product keeps, the README. Change nothing else: the "
           "person approved every other line, and is not asked again. What the refusal leaves unclear is a question in QUESTIONS.md, which you name in the analysis. Never mark a "
           "part confirmed. Hand in `done` with only what this round adds." % path)
    state = handoff.read(run)
    state["tries"] = 0  # its one round of fixes for the check counts again (S21)
    handoff.save(run, state)
    return handoff.start(run, handoff.FIX, say, [("what the person refused", path)], state)


def put_back(run, product, entry, text=None):
    """A feature as it was when the run started, or with `text` as the person's refusal left it: its page and its entry in the index."""
    path = os.path.join(product, "_index.yaml")
    with open(path, encoding="utf-8") as fh:
        index = yaml.safe_load(fh)
    others = [f for f in index["features"] if not isinstance(f, dict) or f.get("id") != entry.get("id")]
    at = next((n for n, f in enumerate(index["features"]) if isinstance(f, dict) and f.get("id") == entry.get("id")), len(others))
    index["features"] = others[:at] + [entry] + others[at:]
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(index, fh, sort_keys=False, allow_unicode=True)
    page = os.path.join(product, entry["page"])
    os.makedirs(os.path.dirname(page), exist_ok=True)
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(at_base(run, os.path.join(places.path("product", run.root), entry["page"])) if text is None else text)


def next_step(run):
    """From a brief, after the yes to the last page (S32)."""
    if from_code.stage(run.dir, run.root) is not None:
        raise Wrong("from code, from_code.py next puts each capability's features to the person")
    if not any(s.get("answer") for s in run.data.get("stops") or []):
        if not handoff.stops_for_a_person(run):
            return {"ok": True, "next": "go-on", "plain": "human.%s is off, so nobody is asked: every part stays proposed." % COMMAND}
        raise Wrong("the last page was not answered yet: show it, and record the person's yes first")
    st, said = load(run), ""
    refused = st.get("refused")
    _, form = from_code.lead_form(run)
    if refused and refused.get("forms") is not None and len(handoff.read(run)["forms"]) <= refused["forms"]:
        raise Wrong("the product manager handed nothing in yet; start it again with the same line")
    if form is not None and (not form.get("used") or refused and refused.get("forms") is not None):
        out = handoff.next_step(run, form["role"])
        if out.get("next") != "go-on":
            return out
    if refused:
        said = after_refusal(run, st)
        if st["refused"].get("again") == run.data["stops"][-1].get("at"):  # the refusal raised something the person did not read: the page comes again until they answered it
            return dict(handoff.page(run), again=True, why=said)
    product = os.path.join(run.root, places.path("product", run.root))
    if analysis_changed(run):  # a yes holds for the words it was given to: the page is made again, and its answer is the last page's
        return dict(handoff.page(run), again=True)
    return {"ok": True, "next": "go-on", "plain": (said + " " + still_open(product)).strip()}


def after_refusal(run, st):
    """What changed only because the person refused a feature belongs to their yes, and nobody is asked again: they are told which lines. The refused
    features stay as the refusal left them. A new question, or another word on what is asked or why, is something they did not read: `again`."""
    refused = st["refused"]
    if refused.get("forms") is None:
        return refused["said"]
    product = os.path.join(run.root, places.path("product", run.root))
    for entry, text in refused["left"].values():
        put_back(run, product, entry, text)
    a, last = fill(run, analysis.read(analysis_file(run))), read_json(os.path.join(run.root, run.work, LAST)) or {}
    approved, pages = analysis.block(analysis.shown_before(run, analysis.APPROVED) or {}, "seen"), a["changed"]["pages"]
    marked, back = model_tree.marks(analysis.block(approved, "rows"), pages)
    own = {entry.get("page") for entry, _ in refused["left"].values()}
    lines = ["%s: %s" % (pages[p]["title"], pages[p]["rows"][n][1] or "gone: " + pages[p]["rows"][n][0]) for p in marked if p not in own for n in marked[p]]
    lines += ["%s: taken back: %s" % ((pages.get(p) or {}).get("title") or model_tree.OUTSIDE.get(p) or p, r[1] or r[0]) for p in back if p not in own for r in back[p]]
    new = set(stop_page.open_questions(os.path.join(product, "QUESTIONS.md"))) & (set(a.get("questions") or []) | set(questions_of_change(run, pages_changed(run)))) - set(last.get("questions") or [])
    refused.update(forms=None, said="You refused %s." % ", ".join(refused["features"]) + (" Because of that these lines changed too: %s." % "; ".join(x.rstrip(".") for x in lines) if lines else ""))
    if new or analysis.seen(a)["text"] != approved.get("text"):
        refused["again"] = run.data["stops"][-1].get("at")
    else:
        next(s for s in reversed(run.data["stops"]) if s.get("analysis"))["analysis"] = analysis.digest(a)
        run.save()
        analysis.keep_shown(run, a, analysis.APPROVED)
    save(run, st)
    return refused["said"]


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
        write_json(os.path.join(root, work, LAST), {"confirm": confirm})
        return {"ok": True, "approve": lines, "files": []}
    run = run_check.Run(COMMAND, issue_dir, root)
    mine = touched(run)
    if mine is None:
        raise Wrong("this run has no analysis of the change, so there is nothing a person can approve")
    pending = (load(run).get("refused") or {}).get("forms") is not None  # a yes stands, and a sub-agent applies what was refused with it
    if not pending:
        then = {str(e.get("id")): (e, at_base(run, os.path.join(places.path("product", root), str(e.get("page"))))) for kind, _ in KINDS for e in index_at_base(run).get(kind) or [] if isinstance(e, dict)}
        set_stage.reopen(product, mine)
        set_stage.back_to(product, {i: x for i, x in then.items() if i not in mine and stage_word(x[0]) == "confirmed"})  # its change was taken back, so its yes stands
        every = entries(product)
    waits = [(word, e) for kind, word in KINDS for e in every[kind] if live(e) and proposed(e, kind)]
    shown = [(w, e) for w, e in waits if str(e.get("id")) in mine]
    line = lambda w, e: "- the %s %s (%s)" % (w, title_of(product, e), e.get("id"))  # noqa: E731
    lines = ["This yes confirms the parts below, each by name, and nothing else." + (" To refuse a feature, say in the same reply which one and why: the yes then holds for the rest."
             if any(w == "feature" for w, _ in shown) else "")] if shown else ["This yes confirms no part of the model: this change touches none that waits for your word."]
    lines += [line(w, e) for w, e in shown]
    left = [x for x in unconfirmed(product) if str(x[1]) not in mine]
    lines += ["No part of this change, and still proposed after your yes:"] + ["- the %s %s (%s)" % (w, t, i) for w, i, t in left] if left else []
    said = fill(run, analysis.read(analysis_file(run)))
    yes = next((s["on"][:10] for s in reversed(run.data.get("stops") or []) if s.get("analysis")), None)
    since = analysis.since_shown(run, said, handoff.changed_lines(handoff.read(run)), yes)
    if said.get("since") != since:
        said["since"] = since
        write_json(analysis_file(run), said)
    asks = said.get("questions") or []
    if not pending:
        write_json(os.path.join(root, work, LAST), {"confirm": [e.get("id") for _, e in shown], "questions": asks})
    rel = places.path("product", root)
    files = [{"what": p["title"], "path": os.path.join(rel, page)} for page, p in said["changed"]["pages"].items() if os.path.isfile(os.path.join(root, rel, page)) and page not in model_tree.OUTSIDE]
    return {"ok": True, "approve": lines, "files": files, "analysis": True, "questions": page_questions(run, "last", asks)}


def main(argv=None):
    p = argparse.ArgumentParser(description="/specify-product: each capability's features, put to the person by name.")
    p.add_argument("do", choices=("next", "refuse", "named", "check", "kind", "keep"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--answer")
    p.add_argument("--feature", action="append", default=[], help="fn-x=<why they refuse it>")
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
            out = refuse(run, a.answer, dict((f.partition("=")[0].strip(), f.partition("=")[2]) for f in a.feature))
    except (Wrong, from_code.Wrong, handoff.Wrong, analysis.Bad, set_stage.Refused) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
