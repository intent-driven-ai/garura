#!/usr/bin/env python3
"""What a change of the product model changed, line by line, and the tree in which a person reads it (#1282).

The page to approve of /specify-product shows every line of the model that a run changed: under its business intent, its capability and its
feature, or below the tree when it belongs to none of them. Nobody picks the lines. features.py compares the model as it was when the run
started with the model as it is, analysis.py puts the tree on the page, and this script holds what both need:

    rows(then, now)            [[what a line said, what it says now, the heading it stands under]]: one side is None for a line that is new or gone
    grow(now, then, pages)     the parts of the tree, from the index as it is and as it was: each changed part, and what it stands under
    marks(base, pages)         what is different from the page the person saw before: the lines that changed, and those that were taken back
    draw(tree, pages, since)   the tree as text; a line that begins with "- " in a diff block is red: what was, and what is gone
    draw_below(pages, since)   the lines that belong to no branch, by page and heading

A line that says the same and only cites another source is no change. A long line that changed is cut to the words that changed; a word that
turns a sentence round ("never", "only", "unless") is never cut away from them.

Python 3, standard library only. Not run on its own.
"""
import collections
import difflib
import re
import textwrap

LONG = 40  # words: a shorter line stands whole
AROUND = 6  # words kept on each side of what changed
WIDE = 110  # letters of one line of the tree
ALIKE = 0.5  # two lines that share this much are one line that changed
TURNS = {"not", "never", "no", "nobody", "none", "nothing", "only", "except", "unless", "without", "until", "save", "cannot"}
STAGE = re.compile(r"\**Stage:\**[ \t]*(?:proposed|confirmed|dropped|superseded)\b(?:[ \t]+-[ \t]+\d{4}-\d{2}-\d{2})?[ \t]*$", re.I)  # what a script sets, and nothing more
# one source, as the Sources of a page and the line "Source:" name it: a file with its lines, a commit, a question
A_SOURCE = re.compile(r"(?:[\w@+-]+:)*[\w./@+-]*\.\w{1,5}(?::\d+(?:-\d+)?)?|\d+(?:-\d+)?|[0-9a-f]{7,40}|Q\d+|\[\d+\]|to|(?:person|document|code|test|history|web):")
OWN_ID = re.compile(r"^([ARQ]\d+)\b")
OUTSIDE = {"DATA.md": "What the product keeps", "README.md": "What the product must do, its rules and its decisions", "ASSUMPTIONS.md": "The assumptions",
           "RECOMMENDATIONS.md": "The recommendations"}
AFTER, BACK = "after your correction", "taken back"


# --- the lines of a page ----------------------------------------------------------------------------------------

def plain(line):
    """A line of the model as a person reads it: without its sources and without what only lays it out."""
    import analysis
    line = re.sub(r"^\s*(?:[-*>]|\d+[.)])\s+", "", str(line))
    line = re.sub(r"\*\*|`", "", analysis.uncited(analysis.MARKS.sub("", line)))
    return re.sub(r"\s+([.,;:])", r"\1", " ".join(line.split()))


def key(text):
    return str(text or "").rstrip(".")


def only_sources(line):
    """Does a line name sources and say nothing else? Any other word in it is one the person must read."""
    line = re.sub(r"^\s*(?:[-*]\s+)?(?:\[\d+\]\s*)?(?:\*\*Source:\*\*|person:|document:|code:|test:|history:|web:|Checked against:\s*[\w.-]+(?=\s))?\s*", "", line)
    return all(A_SOURCE.fullmatch(part) for part in re.split(r"[;,\s]+", line) if part)


def lines_of(text):
    """[(a line that says something, the heading it stands under)] of a page. A line that only names sources and the stage a script sets are none;
    a heading is a line too, and a line of a list under "Must not" or "Out of scope" has that before it, since it turns its meaning round."""
    import analysis
    under, out, head = analysis.under_a_limit(text or ""), [], ""
    for ln in analysis.paragraphs(text or ""):
        title = re.match(r"\s*(#+)\s+(.+?)\s*$", ln)
        if title:
            said = plain(title[2])
            if len(title[1]) == 1:
                out.append(("Title: " + re.sub(r"^(?:Feature|Capability|Domain|Intent|Business intent):\s*", "", said), ""))
            else:
                head = said
                out += [("Heading: " + said, head)] if said != "Sources" else []
            continue
        if re.match(r"\s*(?:Serves:|\**Stage:)", ln):
            ln = re.sub(r"[\s\u00b7]+$", "", STAGE.sub("", ln))
        if not ln.strip() or re.match(r"\s*\|[-|: ]+\|?\s*$", ln) or (head == "Sources" or ln.lstrip().startswith("**Source:**")) and only_sources(ln):
            continue
        said = plain(ln)
        turned = under.get(analysis.flat(re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", ln)))
        if said:
            out.append(("%s: %s" % (turned, said) if turned else said, head))
    return out


def alike(a, b):
    """How much two lines share, from 0 to 1, by their words."""
    x, y = a.split(), b.split()
    most = 2 * sum((collections.Counter(x) & collections.Counter(y)).values()) / max(1, len(x) + len(y))
    return difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() if most >= ALIKE else 0


def rows(then, now):
    """What changed between two texts of one page, in the order of the page as it is; what is gone stands last."""
    old, new = lines_of(then), lines_of(now)
    heads, was_heads = {h for _, h in new}, {h for _, h in old}

    def left(mine, others):
        spare, out = collections.Counter(key(t) for t, _ in others), []
        for text, head in mine:
            if spare[key(text)]:
                spare[key(text)] -= 1
            else:
                out.append((text, head))
        return out

    gone, came = left(old, new), left(new, old)
    if not then or not now or len(gone) == len(old):  # a page that is new, taken out or replaced: its headings say nothing by themselves
        gone, came = ([(t, h) for t, h in part if not t.startswith("Heading: ")] for part in (gone, came))
    pairs = []
    for i, (a, _) in enumerate(gone):
        for j, (b, _) in enumerate(came):
            same_id = OWN_ID.match(a) and OWN_ID.match(b) and OWN_ID.match(a)[1] == OWN_ID.match(b)[1]
            share = 2 if same_id else 0 if OWN_ID.match(a) and OWN_ID.match(b) else alike(a, b)
            if share >= ALIKE:
                pairs.append((-share, i, j))
    of, used = {}, set()
    for _, i, j in sorted(pairs):
        if j not in of and i not in used:
            of[j] = i
            used.add(i)
    out = [[gone[of[j]][0] if j in of else None, b, head] for j, (b, head) in enumerate(came)]
    out += [[a, None, head] for i, (a, head) in enumerate(gone) if i not in used]
    where = {}
    for text, head in old:
        where.setdefault(key(text), []).append(head)
    for text, head in new:  # the same words under another heading that was there, or is there still, say something else
        came_from = where.get(key(text)) or []
        if came_from and head not in came_from and (head in was_heads or came_from[0] in heads):
            out.append(["%s: %s" % (came_from[0] or "The top", text), "%s: %s" % (head or "The top", text), head])
    return out


def cut(was, now):
    """Both sides of a line that changed: whole when it is short, else its first words and the words that changed, with those around them."""
    x, y = was.split(), now.split()
    if max(len(x), len(y)) <= LONG:
        return was, now
    ops = [o for o in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if o[0] != "equal"]
    return pieces(x, [(o[1], o[2]) for o in ops]), pieces(y, [(o[3], o[4]) for o in ops])


def pieces(words, spans):
    keep = set(range(4))
    ends = [n + 1 for n, w in enumerate(words) if re.search(r"[.!?;]$", w)]
    for a, b in spans:
        lo, hi = max(0, a - AROUND), min(len(words), b + AROUND)
        first, last = max([e for e in ends if e <= a] or [0]), min([e for e in ends if e >= max(b, a + 1)] or [len(words)])
        turning = [n for n in range(first, last) if re.sub(r"\W", "", words[n]).lower() in TURNS]
        lo, hi = min([lo] + turning), max([hi] + [n + 1 for n in turning])
        keep |= set(range(lo, hi))
    out, before = [], -1
    for n in sorted(n for n in keep if n < len(words)):
        if n - before > 4:
            out.append("...")
        else:
            out += words[before + 1:n]
        out.append(words[n])
        before = n
    return " ".join(out + (["..."] if len(words) - before > 4 else words[before + 1:]))


# --- the tree -------------------------------------------------------------------------------------------------------

def grow(now, then, pages, title):
    """The parts to draw, from the top: {"id", "title", "deep", "page", "also"}. `now` and `then` are the index as it is and as it was;
    `pages` those that changed; `title` gives the title of an entry. A part stands once, under the first intent it serves (Q68), and a
    capability named a second time, to show where its feature belongs, says where its own lines stand (`at`)."""
    kinds = ("intents", "capabilities", "features")
    every = {k: {str(e.get("id")): e for index in (then, now) for e in index.get(k) or [] if isinstance(e, dict)} for k in kinds}
    caps, tree = every["capabilities"], {}
    serves = lambda e: [str(i) for i in e.get("intents") or []]  # noqa: E731

    def branch(intent, cap=None):
        mine = tree.setdefault(intent, {})
        return mine.setdefault(cap, []) if cap is not None else mine

    for i, e in every["intents"].items():
        if e.get("page") in pages:
            branch(i)
    for i, e in caps.items():
        if e.get("page") in pages:
            branch((serves(e) or [""])[0], i)
    for i, e in every["features"].items():
        if e.get("page") in pages:
            cap = str(e.get("capability") or "")
            branch((serves(e) or serves(caps.get(cap, {})) or [""])[0], cap).append(i)
    out, order = [], list(every["intents"])

    def part(e, deep, also=(), at=None):
        out.append({"id": str(e.get("id")), "title": title(e), "deep": deep, "page": e.get("page") if e.get("page") in pages and not at else None, "also": list(also),
                    **({"at": at} if at and e.get("page") in pages else {})})

    for intent in sorted(tree, key=lambda i: order.index(i) if i in order else len(order)):
        part(every["intents"].get(intent) or {"id": intent, "title": "Under no business intent"}, 0)
        for cap in sorted(tree[intent], key=lambda c: list(caps).index(c) if c in caps else len(caps)):
            e = caps.get(cap) or {"id": cap, "title": "Under no capability"}
            home = (serves(e) or [""])[0] == intent
            part(e, 1, serves(e)[1:] if home else (), None if home else serves(e)[0] if serves(e) else None)
            for f in tree[intent][cap]:
                part(every["features"][f], 2, serves(every["features"][f])[1:])
    return out


def marks(base, pages):
    """({page: the numbers of its rows that are not as the person saw them}, {page: the rows that were taken back})."""
    changed, back = {}, {}
    for page in sorted(set(base) | set(pages)):
        old, new = base.get(page) or [], (pages.get(page) or {}).get("rows") or []
        seen = {key(b) for _, b, _ in old if b is not None}
        went = {key(a) for a, b, _ in old if b is None}
        mine = [n for n, (a, b, _) in enumerate(new) if (key(b) not in seen if b is not None else key(a) not in went)]
        if mine:
            changed[page] = mine
        still = {key(a) for a, _, _ in new if a is not None} | {key(b) for _, b, _ in new if b is not None}
        undone = [r for r in old if key(r[0] if r[0] is not None else r[1]) not in still
                  and not (r[0] is None and any(alike(r[1], new[n][1] or "") >= ALIKE for n in mine))]
        if undone and not (pages.get(page) or {}).get("dropped"):
            back[page] = undone
    return changed, back


def line(red, indent, label, text):
    """One line of the tree, over as many lines as it needs, each of them red when it is."""
    text = " ".join(str(text).split()).replace("```", "'''")
    wide = textwrap.wrap(label + text, max(40, WIDE - 2 - indent), subsequent_indent=" " * min(len(label), 6), break_long_words=False, break_on_hyphens=False)
    return ["%s%s%s" % ("- " if red else "  ", " " * indent, part) for part in wide or [label]]


def drawn(page, pages, since, indent):
    """The lines of one page: what each said and says now, what is new and what is gone."""
    since = since or {}
    out, marked = [], set((since.get("marks") or {}).get(page) or [])
    for n, (was, now, _) in enumerate((pages.get(page) or {}).get("rows") or []):
        mark = " (%s)" % AFTER if n in marked else ""
        if was is None:
            out += line(False, indent, "new%s:  " % mark, now)
        elif now is None:
            out += line(True, indent, "gone%s: " % mark, was)
        else:
            a, b = cut(was, now)
            out += line(True, indent, "was:  ", a) + line(False, indent, "now%s:  " % mark, b)
    for was, now, _ in (since.get("back") or {}).get(page) or []:
        out += line(False, indent, BACK + ": ", now if now is not None else "it stays: " + was)
    for text in (pages.get(page) or {}).get("rests") or []:  # what this feature rests on, assumed before and not changed
        out += line(False, indent, "assumed before: ", text)
    return out


def state_of(page, pages):
    p = pages.get(page) or {}
    return " (dropped, as you said)" if p.get("dropped") else " (new)" if p.get("new") else " (replaced)" if p.get("replaced") else " (taken out)" if p.get("taken_out") else ""


def draw(tree, pages, since=None):
    out = []
    for part in tree:
        indent = 0 if part["deep"] == 0 else 5 * part["deep"] - 3
        said = drawn(part["page"], pages, since, indent + (2 if part["deep"] == 0 else 5)) if part["page"] else []
        also = " (also serves %s)" % ", ".join(part["also"]) if part.get("also") else ""
        label = ("\u2514\u2500 " if part["deep"] else "") + ("%s  " % part["id"] if part["id"] else "")
        out += line(False, indent, label, part["title"] + also + (" (its changes stand under %s)" % part["at"] if part.get("at") else state_of(part["page"], pages) or ("" if said else " (no change)"))) + said
    return "\n".join(out)


def draw_below(tree, pages, since=None):
    """What belongs to no branch of the tree, each page by its name and each line under its heading."""
    placed, out = {p["page"] for p in tree if p["page"]}, []
    for page in [p for p in dict.fromkeys([*pages, *((since or {}).get("back") or {})]) if p not in placed]:
        p, head = pages.get(page) or {}, None
        out += line(False, 0, "", (p.get("title") or OUTSIDE.get(page) or page) + state_of(page, pages))
        mine, numbered = p.get("rows") or [], set(((since or {}).get("marks") or {}).get(page) or [])
        for n in sorted(range(len(mine)), key=lambda n: [r[2] for r in mine].index(mine[n][2])):
            if mine[n][2] and mine[n][2] != head:
                head = mine[n][2]
                out += line(False, 2, "", head)
            out += drawn(page, {page: {"rows": [mine[n]]}}, {"marks": {page: [0] if n in numbered else []}}, 4)
        out += drawn(page, {}, {"back": (since or {}).get("back") or {}}, 4)
    return "\n".join(out)
