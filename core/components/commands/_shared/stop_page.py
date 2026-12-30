#!/usr/bin/env python3
"""Check the one page a person approves at a command's stop, and keep it as <W>/stop.md.

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/<command>):
    python3 stop_page.py --command <name> --issue-dir <I> --draft <W>/stop-draft.md
                         [--questions <file> ...] [--doubt [--task <id>]]

The page of /fix-work shows the analysis of the fix, and the last one of /specify-product what was asked and what changes in the product model
(analysis.py). A script makes them from it:
in place of "Assumptions that matter most" they hold the parts of it (ANALYSED; of a fix only those it has), and a page that says anything else than the analysis is
refused. The last page of a model written from code has neither (FROM_CODE). Every other page is drafted by its command:

The command drafts the page in the shape of _shared/asking-a-person.md ("The page at a stop"), runs
this script, and then shows <W>/stop.md to the person exactly as it is. The page is:

    # <what the person approves, in plain words>

    ## What you approve
    ## What changed since last time
    ## Assumptions that matter most
    ## Open questions
    ### Q3: <the one thing to decide>
    - Answer (proposed): <a real answer>            or  - Answer: none proposed, because <why>
    - Rests on: <the line, file or answer behind it>
    - Why it matters: <what goes wrong if the answer is wrong>
    - Example: <several, from different domains>
    ### Q4: <an area of architecture>               (a technical choice, for an architect)
    - To decide: **<sub-question>**: <short answer>; ...
    - Recommendation: <...>
    - Because: <the facts of the product, and the engineering reason>
    - Rejected: **<alternative>**: <why it lost>; ...
    - Revisit when: <...>
    - Source: <where the options come from, and who recommends>
    Also open, and asked on another page: Q7, Q8
    ## Full files
    - [<what it is>](<path from the project's root, or an address>)

What it checks:
  - every part is there, in this order, and none is blank ("None." and "First time." are answers);
  - the first part names no file: what the person decides comes first, in their words;
  - every question has its answer, what the answer rests on, why it matters and an example; a
    question with nothing behind an answer says that none is proposed, and why. A technical choice, which
    has a "To decide" or a "Recommendation" line, has the six parts of its own form instead;
  - no open question is left out. The open questions are read from --questions, else from the file
    the command keeps them in: <product>/QUESTIONS.md for specify-product, <ux>/QUESTIONS.md for
    design-ux, <I>/context/grounding-questions.md for the others. Each is on the page in full. Only one
    that another page of this run asks may be named on the "Also open" line instead;
  - every link leads to a file that exists, or is an address, and there is at least one. What stands in backticks is code and no link, and
    a script that quotes an agent or a person writes their words with `literal`, so nothing they say turns into a link.

With --doubt it is the page before risky work (doubt-check.md): it also has a part "## What the doubt check
found", and with --task it is kept in <W>/task-<id>/. After two looks that part says what the first look and the
second look found. With checks.doubt-check off no findings are asked for, nor are those of a look before the last yes. When an
earlier yes counts no longer (doubt.py), the script itself writes under "What changed since last time" when the person said yes,
what it was then and what it is now. The page of /design-ux links the screens, and says how to open the ones that are HTML.

A command whose roles collect their own context has a page before the work too, on which a person settles what the work
rests on. handoff.py writes it and keeps it in <W>/choices/ (`beside`).

With --ask it is a page that only asks: a fix that stopped before there was anything to approve. It is kept in <W>/ask/.

With --files it is no page: it is merge-work's question about uncommitted files nobody can place, kept in
<W>/files/. One short paragraph for each file <W>/left.json is not sure about, with no heading: what the file
is, what is proposed and why, and what to type ("commit it", "leave it out" or "ignore it").

A page has no limit of length: how it is written stands in asking-a-person.md.

Under "Assumptions that matter most" the script itself adds one line for each ask of this run (in <I>/context/asked/, kept after the
run's start) that the finder did not answer itself: one the plain word search answered (degraded), or one nothing answered
(unanswered_because). It adds them after the check, so they never stop a run, and says how many in "context_notes".

It writes <W>/stop.md and <W>/stop.json ({"ok", "sha256", "questions"}, with --doubt also "covers", what
the page is about) and prints one line
of JSON. With a problem it writes no page and takes away an older one, so a person never approves a
page that was not checked: {"ok": false, "errors": [...]}, exit 1. Exit 2: the draft cannot be read.

run_check.py records an answer only when this page is there, and closes the run only when the
session shows that the person saw it. At evidence `off` and `summary` the command does not run this
script: it shows the draft, and run_check.py stop checks and keeps it when the answer comes.

Python 3 with PyYAML.
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402
import places  # noqa: E402

PARTS = ("What you approve", "What changed since last time", "Assumptions that matter most", "Open questions",
         "Full files")
ANALYSED = PARTS[:2] + ("Expectations", "Context", "Where it came from", "Changes to the intent", "The approach", "The blast radius", "Assumptions") + PARTS[3:]
FROM_CODE = PARTS[:2] + PARTS[3:]
QUESTION_PARTS = (("Answer", r"answer\s*(?:\(proposed\))?"), ("Rests on", r"rests on"),
                  ("Why it matters", r"why it matters"), ("Example", r"examples?"))
AREA_PARTS = tuple((n, n.lower()) for n in ("To decide", "Recommendation", "Because", "Rejected", "Revisit when", "Source"))
DOUBTED = "What the doubt check found"
ANSWERS = {"off": [], "once": ["doubt.md"], "twice": ["doubt.md", "doubt-2.md"]}  # of doubt-check.md, by checks.doubt-check
# a file name is no word for a person; the name of a technology is one
A_TECHNOLOGY = re.compile(r"\b(?:Node|Next|Vue|Nuxt|React|Three|Express|Ember)\.js\b", re.I)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
FILE_NAME = re.compile(r"[\w-]+\.(?:md|json|ya?ml|py|ts|tsx|js|feature)\b")
QID = r"Q(?:-[\w-]+|\d+)"
NONE = re.compile(r"^\s*none proposed\W+because\s+\S", re.I)
# code of Markdown: a block between fences, or what stands between two equal runs of backticks inside one paragraph or list item
_CODE = (r"^[ \t]*(?P<fence>`{3,})[^`\n]*\n(?:.*\n)*?[ \t]*(?P=fence)`*[ \t]*$"
         r"|(?<![\\`])(?P<ticks>`+)(?!`)(?:(?!\n[ \t]*(?:\n|[#>|]|[-*+][ \t]|\d+[.)][ \t]))[\s\S])+?(?<!`)(?P=ticks)(?!`)")
CODE = re.compile(_CODE, re.M)
_CODE_OR_LINK = re.compile(_CODE + r"|\]\((?=(?:(?P<target>[^)\s]+)\))?)", re.M)
# where a real link leads: an address, a path with a folder in it, or the name of a file
A_PLACE = re.compile(r"[a-z][a-z0-9+.-]*://\S+$|(?:[\w.~@%+-]*/)+[\w.~@%+-]*(?:#\S*)?$|[\w.@%+-]+\.(?:md|json|ya?ml|toml|py|tsx?|jsx?|feature|html?|"
                     r"css|txt|csv|pdf|png|svg|sh|sql|xml|go|rs|rb|java|kt|cs|php)(?:#\S*)?$", re.I)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def literal(text, links=False):
    """Words of an agent or a person as a page shows them: just as written, so that `handlers[name](request)` is no link. With
    `links`, for a field that may hold a real link, one that leads to an address or a file stays a link."""
    def shown(m):
        if m["fence"] or m["ticks"] or links and m["target"] and A_PLACE.match(m["target"]):
            return m[0]
        return "]\\("
    return _CODE_OR_LINK.sub(shown, str(text or ""))


def links_of(text):
    """Where each link of a page, or of a part of it, leads."""
    return [target for _, target in LINK.findall(CODE.sub("`", text))]


def sections(text, mark):
    """[(title, body)] of the headings that start with `mark`, in order."""
    out = []
    for line in text.splitlines():
        if line.startswith(mark + " "):
            out.append((line[len(mark):].strip(), []))
        elif out:
            out[-1][1].append(line)
    return [(t, "\n".join(b).strip()) for t, b in out]


def without_doubt(text):
    """The page without what a doubt check found, which stands under Context on a page of an analysis."""
    return re.sub(r"(?ms)^#{2,3} %s[ \t]*\n.*?(?=^#{2,3} |\Z)" % DOUBTED, "", text)


def doubted(text):
    """What a page says the doubt check found, as a part of its own or under Context; None when it says nothing of it."""
    m = re.search(r"(?ms)^#{2,3} %s[ \t]*\n(.*?)(?=^#{2,3} |\Z)" % DOUBTED, text)
    return m[1].strip() or None if m else None


def part(body, pattern):
    """What a line such as "- Rests on: ..." says, with the lines it runs on over; None when there is no such line."""
    m = re.search(r"^([ \t]*)[-*]\s+(?:\*\*)?%s(?:\*\*)?\s*:(?:\*\*)?[ \t]*(.*)$" % pattern, body, re.I | re.M)
    if not m:
        return None
    said, blank = [m.group(2).strip()], False
    for line in body[m.end():].split("\n")[1:]:
        deeper = len(line) - len(line.lstrip()) > len(m.group(1))
        if line.strip() and not deeper and (blank or not said[0] or re.match(r"\s*(?:[-*]\s|#|```)", line)):
            break
        blank = not line.strip()
        said.append(line.strip())
    return " ".join(s for s in said if s)


# --- the questions that are open -----------------------------------------------------------------

def default_questions(command, issue_dir):
    return {"specify-product": places.path("product", issue_dir=issue_dir) + "/QUESTIONS.md",
            "design-ux": places.path("ux", issue_dir=issue_dir) + "/QUESTIONS.md"}.get(
        command, os.path.join(places.path("context", issue_dir=issue_dir), "grounding-questions.md"))


# A question's block starts at a heading of level 2 to 4 that names its id ("## Q6 — ...", "### Q7: ...", "## **Q6** ...")
# and runs to the next heading of level 1 to 4, a settled line ("- Q4 — ..."), or the end of the file, wherever it stands.
HEAD = re.compile(r"#{2,4}[ \t]+\**(%s)\**(?![\w-])[ \t]*[:—–-]?[ \t]*(.*)" % QID)
_ENDS = re.compile(r"(?m)^(?:#{1,4}[ \t]|[ \t]*[-*][ \t]+\**%s\**(?![\w-])[ \t]*[—–:-])" % QID)
_SETTLED = re.compile(r"(?m)^##[ \t]+Settled\b")
_DONE = re.compile(r"^\s*(?:>\s*|[-*]\s+)?\**(?:Decided|Superseded|Settled|Answer \((?!proposed))", re.I | re.M)


def question_spans(text):
    """[(id, start, end)] of each open question's block in `text`, in file order, from above and below '## Settled'."""
    out = []
    for m in re.finditer(r"(?m)^(?=#{2,4}[ \t])", text):
        head = HEAD.match(text, m.start())
        if not head:
            continue
        line_end = text.find("\n", m.start())
        nxt = _ENDS.search(text, line_end + 1) if line_end >= 0 else None
        end = nxt.start() if nxt else len(text)
        if not _DONE.search(text[m.start():end]):
            out.append((head.group(1), m.start(), end))
    return out


def question_blocks(path):
    """{question id: its block, with a trailing newline} of each open question of a file, in file order."""
    if not os.path.isfile(path):
        return {}
    text = read(path)
    return {q: text[start:end].rstrip() + "\n" for q, start, end in question_spans(text)}


def below_settled(path):
    """[question id] of each open question whose block stands below '## Settled'."""
    if not os.path.isfile(path):
        return []
    text = read(path)
    mark = _SETTLED.search(text)
    return [q for q, start, _ in question_spans(text) if mark and start > mark.start()]


def open_questions(path):
    """{question id: is it backed}, for each question of a file that waits for an answer. Backed: it
    has a proposed answer and says what the answer rests on."""
    out = {}
    for qid, body in question_blocks(path).items():
        answer = part(body, r"proposed answer") or ""
        out[qid] = bool(answer and not answer.lower().startswith("none") and part(body, r"rests on"))
    out.update({str(q["id"]): bool(q.get("proposed_answer") and q.get("basis")) for q in listed_questions(path)})
    return out


def listed_questions(path):
    """Each open question a file holds as an item of a list, the way handoff.py writes one."""
    if not os.path.isfile(path):
        return []
    text, out = read(path), []
    for block in [text] + re.findall(r"```ya?ml\n(.*?)```", text, re.S):
        try:
            data = yaml.safe_load(block)
        except yaml.YAMLError:
            continue
        out += [q for q in (data if isinstance(data, list) else []) if isinstance(q, dict) and q.get("id") and
                q.get("user_answer") in (None, "") and q.get("user_decision") in (None, "", "deferred")]
    return out


def part_or_blank(block, name):
    return part(block, name) or ""


def item_line(q, key):
    """What an item of a list says under one key, on one line."""
    return " ".join(str(q.get(key) or "").split())


def questions_in_full(path, missing=""):
    """{question id: the question as a page shows it} of each open question of a file: the question, the proposed answer or why
    none is, what it rests on, why it matters and an example. `missing` stands where the file does not say one of them: a page
    made by a script that nobody can send back says so, and any other page is refused for it."""
    out = {}
    for qid, block in question_blocks(path).items():
        head = HEAD.match(block)
        question, *rest = [part_or_blank(block, name) for name in (
            "question", "proposed answer", "rests on", "why it matters", "examples?", "options(?:, and when each fits)?")]
        out[qid] = in_full(qid, question or head[2].strip(), *rest, missing)
    for q in listed_questions(path):
        out[str(q["id"])] = in_full(q["id"], *[item_line(q, key) for key in (
            "question", "proposed_answer", "basis", "impact_if_unknown", "example", "options")], missing)
    return out


def in_full(qid, question, answer, rests_on, matters, example, options, missing):
    question, answer, matters, example, options = (literal(t) for t in (question, answer, matters, example, options))
    rests_on = literal(rests_on, links=True)
    lines = ["### %s: %s" % (qid, question or "the file does not say what it asks")]
    if not answer or answer.lower().startswith("none"):
        lines.append("- Answer: none proposed, because %s" % (re.sub(r"(?i)^none\W*(?:proposed\W*)?(?:because\s+)?", "", answer) or "nothing backs one"))
    else:
        lines += ["- Answer (proposed): %s" % answer, "- Rests on: %s" % (rests_on or missing)]
    lines += ["- Options: %s" % options] if options else []
    return "\n".join(lines + ["- Why it matters: %s" % (matters or missing), "- Example: %s" % (example or missing)])


NOT_SAID = "not said where the question is kept"  # for a page made by a script, whose questions nobody can send back


def open_part(path):
    """The part "Open questions" of a page a script makes: every open question of a file, in full."""
    return "\n\n".join(questions_in_full(path, missing=NOT_SAID).values()) or "None."


# --- the check -----------------------------------------------------------------------------------

def check(text, waiting, root=".", elsewhere=(), parts=PARTS):
    """`waiting`: the open questions the page must hold; `elsewhere`: those another page asks, which this one may only name."""
    errors = []
    if not re.search(r"^#\s+\S", text, re.M):
        errors.append("the page has no title that says what the person approves (a line that starts with '# ')")
    found = sections(text, "##")
    titles = [t for t, _ in found]
    body = {t.lower(): b for t, b in found}
    for name in parts:
        if name.lower() not in body:
            errors.append("the page has no part '## %s'" % name)
        elif not body[name.lower()]:
            errors.append("the part '## %s' is blank; write None when there is nothing" % name)
    known = [t.lower() for t in titles if t.lower() in [p.lower() for p in parts]]
    if known != [p.lower() for p in parts if p.lower() in known]:
        errors.append("the parts come in this order: %s" % ", ".join(parts))

    named = FILE_NAME.search(A_TECHNOLOGY.sub("", body.get("what you approve", "")))
    if named and parts in (PARTS, FROM_CODE):  # else a line of the model may stand there word for word, and analysis.py holds the opening to this rule
        errors.append("'What you approve' names the file %s: say it in the person's words and link to it under "
                      "Full files" % named.group(0))

    asked = body.get("open questions", "")
    shown = []
    for title, question in sections(asked, "###"):
        m = re.match(r"(%s)\s*[:—–-]\s*(.+)$" % QID, title)
        if not m:
            errors.append("the question '%s' does not start with its id, such as 'Q3: ...'" % title)
            continue
        shown.append(m.group(1))
        technical = any(part(question, pattern) is not None for _, pattern in AREA_PARTS[:2])
        for name, pattern in AREA_PARTS if technical else QUESTION_PARTS:
            value = part(question, pattern)
            if name == "Rests on" and NONE.match(part(question, QUESTION_PARTS[0][1]) or ""):
                continue
            if not value:
                errors.append("%s has no '%s' line" % (m.group(1), name))
        answer = part(question, QUESTION_PARTS[0][1]) or ""
        if answer.lower().startswith("none") and not NONE.match(answer):
            errors.append("%s has no proposed answer and does not say why: write 'none proposed, because ...'" % m.group(1))
    also = re.search(r"^\W*Also open\b[^\n]*", asked, re.M | re.I)
    listed = re.findall(QID, also.group(0)) if also else []
    for qid in waiting:
        if qid not in shown + listed:
            errors.append("%s is open and is not on the page" % qid)
        elif qid not in shown and qid not in elsewhere:
            errors.append("%s is only named, and no other page asks it: show it in full" % qid)

    if not links_of(body.get("full files", "")) and "full files" in body:
        errors.append("'Full files' holds no link, such as [the product model](%s/README.md)" % places.path("product", root))
    for target in links_of(text):
        if "://" not in target and not os.path.exists(os.path.join(root, target.split("#")[0])):
            errors.append("the link %s leads to no file" % target)
    return {"ok": not errors, "questions": shown, "also_open": listed, "errors": errors}


TO_TYPE = ("commit it", "leave it out", "ignore it")


def check_files(text, files):
    """The question about files nobody can place: a plain paragraph about every one of them."""
    errors = []
    if re.search(r"(?m)^#", text):
        errors.append("it has a heading; ask in one short paragraph for each file, and no page around it")
    blocks = [b for b in re.split(r"\n\s*\n", text) if b.strip()]
    for name in files:
        about = next((b for b in blocks if name in b), None)
        if about is None:
            errors.append("it does not ask about %s" % name)
            continue
        missing = [t for t in TO_TYPE if t not in about.lower()]
        if missing:
            errors.append("for %s it does not say that the person can type: %s" % (name, ", ".join(missing)))
    return {"ok": not errors, "questions": files, "errors": errors}


def answers_of(decided):
    """The files that hold what the doubt check answered; one when nothing says how many looks there are."""
    return ANSWERS.get(depths.now(decided, depths.DOUBT) if decided else "once", ["doubt.md"])


def screens_problem(text, root="."):
    """What is wrong with how a page of /design-ux shows the screens, or None."""
    index, wires = places.path("ux", root) + "/index.html", places.path("ux", root) + "/SCREENS.md"
    for path, what in ((index, "the screens, which the person looks at before they say yes"), (wires, "the page of screens")):
        if os.path.isfile(os.path.join(root, path)):
            line = next((ln for ln in text.splitlines() if path in links_of(ln)), None)
            if line is None:
                return "the page does not link %s, %s" % (path, what)
            if path == index and not re.search(r"(?i)double-click|\bopen\b", LINK.sub("", line)):
                return "the page links %s and does not say how to open it: \"double-click it, or type open %s\"" % (path, path)
    return None


def finder_failed(reason):
    return "the finder reached its spending cap" if "budget cap" in reason else "the finder could not run (%s)" % reason.rstrip(".")


def started_at(command, issue_dir, root="."):
    """When the command's run started; 0 when nothing says so."""
    try:
        return json.loads(read(os.path.join(root, folder_of(command, issue_dir), "run.json"))).get("started") or 0
    except (OSError, ValueError, AttributeError):
        return 0


def asks_of_run(issue_dir, command, root="."):
    """[(role, kept ask)] of each ask of this run that the finder did not answer itself: degraded, or with unanswered_because."""
    started = started_at(command, issue_dir, root)
    folder = os.path.join(root, places.path("asked", root, issue_dir=issue_dir))
    out = []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        try:
            records = json.loads(read(os.path.join(folder, name)))["asked"] if name.endswith(".json") else []
        except (OSError, ValueError, KeyError, TypeError):
            continue
        for r in records if isinstance(records, list) else []:
            try:
                at = datetime.datetime.strptime(r["at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
            except (KeyError, TypeError, ValueError):
                continue
            if at + 1 >= started and (r.get("degraded") or r.get("unanswered_because")):
                out.append((name[:-5], r))
    return out


def context_notes(issue_dir, command, root="."):
    """One line for each ask of this run that the finder did not answer itself."""
    lines = []
    for role, r in asks_of_run(issue_dir, command, root):
        who = "The " + role.replace("-", " ")
        if r.get("degraded"):
            lines.append('- %s\'s ask for "%s" was answered by the plain word search, not the finder: %s. Check the guidance it rests on.'
                         % (who, r.get("work"), finder_failed(str(r["degraded"].get("reason") or ""))))
        else:
            lines.append('- %s could not get the guidance for "%s": %s The work went on without it.' % (who, r.get("work"), r["unanswered_because"]))
    return lines


def with_notes(text, lines, part="Assumptions that matter most"):
    """The page with the lines at the end of a part; "None." or "First time." there gives way to them."""
    if not lines:
        return text
    m = re.search(r"(?mi)^## %s[ \t]*\n" % part, text)
    if not m:
        return text
    end = re.search(r"(?m)^## ", text[m.end():])
    stop = m.end() + end.start() if end else len(text)
    body = text[m.end():stop].strip()
    said = "\n".join(([body] if body.lower() not in ("", "none.", "none", "first time.", "first time") else []) + lines) + "\n"
    return text[:m.end()] + said + ("\n" + text[stop:] if end else "")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def standing(work):
    """What is wrong with the page in a command's working folder, and its text: (problem, text)."""
    page = os.path.join(work, "stop.md")
    try:
        text = read(page)
        kept = json.loads(read(os.path.join(work, "stop.json")))
    except (OSError, ValueError):
        return "the page the person approves (%s) was not written by stop_page.py" % page, None
    if not kept.get("ok") or kept.get("sha256") != digest(text):
        return "the page the person approves (%s) was changed after stop_page.py checked it" % page, text
    return None, text


def folder_of(command, issue_dir, task=None, files=False, beside=None):
    """Where a page is kept: the command's working folder, or the one of a task, of left files or of choices in it."""
    import where
    work = where.mine(os.path.join(places.path("context", issue_dir=issue_dir), command))
    if beside:
        return os.path.join(work, beside)
    return os.path.join(work, "task-%s" % task if task else "files") if task or files else work


def asked_beside(work, page, started=0):
    """The questions the other pages of this run ask in full, which this page may only name."""
    out = set()
    for other in glob.glob(os.path.join(work, "stop.md")) + glob.glob(os.path.join(work, "*", "stop.md")):
        if os.path.abspath(other) != os.path.abspath(page) and os.path.getmtime(other) + 1 >= started and standing(os.path.dirname(other))[0] is None:
            with open(os.path.join(os.path.dirname(other), "stop.json"), encoding="utf-8") as fh:
                out |= set(json.load(fh).get("questions") or [])
    return out


def parts_of(command, issue_dir, root=".", beside=False):
    """The parts the page of a command has: those of its analysis where one is approved, and no assumptions on the last one from code."""
    if beside or command not in ("fix-work", "specify-product"):
        return PARTS
    work = os.path.join(root, folder_of(command, issue_dir))
    if command == "fix-work":
        try:  # a lowered quality bar, fixed alone, is put back by a script, and nobody analyses it
            finding = json.loads(read(os.path.join(work, "finding.json")))
        except (OSError, ValueError):
            finding = {}
        return PARTS if finding.get("kind") == "bar" else ANALYSED
    try:
        coded = json.loads(read(os.path.join(work, "map", "state.json")))
    except (OSError, ValueError):
        return ANALYSED
    return FROM_CODE if (coded.get("started") or 0) == started_at(command, issue_dir, root) else ANALYSED


def parts_said(said, text):
    """The parts the page of an analysis has: only those with something in them. What was asked of the product says what changed since last
    time only when the page was shown before."""
    import analysis
    first = PARTS[:1] if analysis.is_ask(said) and not re.search(r"(?m)^## %s" % PARTS[1], text) else PARTS[:2]
    return first + tuple(n for n, _ in analysis.page_parts(said)) + PARTS[3:]


def keep(command, issue_dir, draft, questions=None, root=".", doubt=False, task=None, files=False, beside=None, elsewhere=()):
    """Check the draft and keep it as <W>/stop.md; with a problem, keep no page and take an older one away. `elsewhere`: the
    questions that a page still to come asks."""
    place = folder_of(command, issue_dir, task, files, beside)
    work = os.path.join(root, place)
    page, kept = os.path.join(work, "stop.md"), os.path.join(work, "stop.json")
    text = read(os.path.join(root, draft)).strip() + "\n"
    parts = parts_of(command, issue_dir, root, beside=bool(beside or task or files))
    analysed, said, wrong = parts is ANALYSED, None, None
    if analysed:
        import analysis
        try:
            said = analysis.read(os.path.join(root, folder_of(command, issue_dir), analysis.FILE))
            parts = parts_said(said, text)
        except analysis.Bad as exc:
            wrong = str(exc)
    if files:
        left = json.loads(read(os.path.join(root, folder_of(command, issue_dir), "left.json")))
        result = check_files(text, [u["file"] for u in left["unsure"]])
    else:
        waiting = [q for path in questions or [default_questions(command, issue_dir)] for q in open_questions(os.path.join(root, path))]
        result = check(text, waiting, root, set(elsewhere) | asked_beside(os.path.join(root, folder_of(command, issue_dir)), page, started_at(command, issue_dir, root)), parts)
    if analysed:
        result["errors"] += [wrong] if wrong else ["the part '## %s' does not say what the analysis says: make the page from it again" % n for n in analysis.said_otherwise(said, text)]
    if doubt and not doubted(text):
        result["errors"].append("the page has no part '## %s'; say each finding and what changed, or that it found no fault" % DOUBTED)
        result["ok"] = False
    import agent_brief
    import doubt as doubts
    own = os.path.join(root, folder_of(command, issue_dir))
    looks = answers_of(agent_brief.decision_of(own)) if doubt else []
    if looks and doubts.is_found(own, "doubt-2.md", task, root) and not all(
            re.search(r"(?i)\b%s look\b" % n, doubted(text) or "") for n in ("first", "second")):
        result["errors"].append("'%s' does not say what the first look and the second look found, each in its own words" % DOUBTED)
    shows = screens_problem(text, root) if command == "design-ux" and not doubt and not files and not beside else None
    result["errors"] += [shows] if shows else []
    result["ok"] = not result["errors"]
    notes = [] if files else context_notes(issue_dir, command, root)
    result["context_notes"] = len(notes) if result["ok"] else 0
    if not result["ok"]:
        for path in (page, kept):
            if os.path.exists(path):
                os.remove(path)
        return result
    os.makedirs(work, exist_ok=True)
    text = with_notes(text, ([""] + ["### What the context did not answer"] if notes and analysed else []) + [literal(n) for n in notes],
                      PARTS[2] if parts is PARTS else "Context" if "Context" in parts and analysed else PARTS[1] if PARTS[1] in parts else PARTS[0])
    about = doubt or analysed and command == "fix-work"  # a yes is given to what the page is about, word for word
    differs = doubts.changed(own, task, root) if about else None
    text = with_notes(text, ["- " + literal(differs)], PARTS[1]) if differs else text
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(text)
    result.update(page=os.path.join(place, "stop.md"), sha256=digest(text))
    with open(kept, "w", encoding="utf-8") as fh:
        json.dump(dict(result, **({"covers": doubts.covers(own, task, root)} if about else {}), **({"analysis": analysis.digest(said)} if analysed else {})), fh, indent=1)
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description="Check the one page a person approves at a stop.")
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--draft", required=True)
    p.add_argument("--questions", action="append")
    p.add_argument("--doubt", action="store_true")
    p.add_argument("--task")
    p.add_argument("--files", action="store_true")
    p.add_argument("--ask", action="store_true", help="a page that only asks, because the work stopped: kept in <W>/ask, and no analysis is approved on it")
    import where
    a = where.own_paths(p.parse_args(argv))
    try:
        result = keep(a.command, a.issue_dir.rstrip("/"), a.draft, a.questions, doubt=a.doubt, task=a.task, files=a.files, beside="ask" if a.ask else None)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
