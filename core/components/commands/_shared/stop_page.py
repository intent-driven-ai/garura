#!/usr/bin/env python3
"""Check the one page a person approves at a command's stop, and keep it as <W>/stop.md.

Usage (from the project's root; <I> is the issue's folder, <W> is <I>/context/<command>):
    python3 stop_page.py --command <name> --issue-dir <I> --draft <W>/stop-draft.md
                         [--questions <file> ...] [--doubt [--task <id>]]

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
    Also open, each with its proposed answer in the file: Q7, Q8
    ## Full files
    - [<what it is>](<path from the project's root, or an address>)

What it checks:
  - at most 600 words, the targets of links left out;
  - every part is there, in this order, and none is blank ("None." and "First time." are answers);
  - the first part names no file: what the person decides comes first, in their words;
  - every question has its answer, what the answer rests on, why it matters and an example; a
    question with nothing behind an answer says that none is proposed, and why. A technical choice, which
    has a "To decide" or a "Recommendation" line, has the six parts of its own form instead;
  - no open question is left out. The open questions are read from --questions, else from the file
    the command keeps them in: <product>/QUESTIONS.md for specify-product, <ux>/QUESTIONS.md for
    design-ux, <I>/context/grounding-questions.md for the others. Each is on the page in full or on
    the "Also open" line, and one that is only on that line has a proposed answer and what it rests
    on in its file;
  - every link leads to a file that exists, or is an address, and there is at least one.

With --doubt it is the page before risky work (doubt-check.md): it also has a part "## What the doubt check
found", and with --task it is kept in <W>/task-<id>/. After two looks that part says what the first look and the
second look found. With checks.doubt-check off no findings are asked for, nor are those of a look before the last yes. When an
earlier yes counts no longer (doubt.py), the script itself writes under "What changed since last time" when the person said yes,
what it was then and what it is now. The page of /design-ux links the screens, and says how to open the ones that are HTML.

A command whose roles collect their own context has a page before the work too, on which a person settles what the work
rests on. handoff.py writes it and keeps it in <W>/choices/ (`beside`).

With --files it is no page: it is merge-work's question about uncommitted files nobody can place, kept in
<W>/files/. One short paragraph for each file <W>/left.json is not sure about, with no heading: what the file
is, what is proposed and why, and what to type ("commit it", "leave it out" or "ignore it"), in at most 60 words
a file.

Under "Assumptions that matter most" the script itself adds one line for each ask of this run (in <I>/context/asked/, kept after the
run's start) that the finder did not answer itself: one the plain word search answered (degraded), or one nothing answered
(unanswered_because). It adds them after the check, so they never stop a run, and says how many in "context_notes".

It writes <W>/stop.md and <W>/stop.json ({"ok", "words", "sha256", "questions"}, with --doubt also "covers", what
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
import word_limits  # noqa: E402

PARTS = ("What you approve", "What changed since last time", "Assumptions that matter most", "Open questions",
         "Full files")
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


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sections(text, mark):
    """[(title, body)] of the headings that start with `mark`, in order."""
    out = []
    for line in text.splitlines():
        if line.startswith(mark + " "):
            out.append((line[len(mark):].strip(), []))
        elif out:
            out[-1][1].append(line)
    return [(t, "\n".join(b).strip()) for t, b in out]


def part(body, pattern):
    m = re.search(r"^\s*[-*]\s+(?:\*\*)?%s(?:\*\*)?\s*:(?:\*\*)?[ \t]*(.*)$" % pattern, body, re.I | re.M)
    return m.group(1).strip() if m else None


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
    if not os.path.isfile(path):
        return {}
    text = read(path)
    out = {}
    for qid, body in question_blocks(path).items():
        answer = part(body, r"proposed answer") or ""
        out[qid] = bool(answer and not answer.lower().startswith("none") and part(body, r"rests on"))
    for block in [text] + re.findall(r"```ya?ml\n(.*?)```", text, re.S):
        try:
            data = yaml.safe_load(block)
        except yaml.YAMLError:
            continue
        for q in data if isinstance(data, list) else []:
            if isinstance(q, dict) and q.get("id") and q.get("user_answer") in (None, "") and \
                    q.get("user_decision") in (None, "", "deferred"):
                out[str(q["id"])] = bool(q.get("proposed_answer") and q.get("basis"))
    return out


# --- the check -----------------------------------------------------------------------------------

def check(text, waiting, root="."):
    errors, warnings = [], []
    if not re.search(r"^#\s+\S", text, re.M):
        errors.append("the page has no title that says what the person approves (a line that starts with '# ')")
    found = sections(text, "##")
    titles = [t for t, _ in found]
    body = {t.lower(): b for t, b in found}
    for name in PARTS:
        if name.lower() not in body:
            errors.append("the page has no part '## %s'" % name)
        elif not body[name.lower()]:
            errors.append("the part '## %s' is blank; write None when there is nothing" % name)
    known = [t.lower() for t in titles if t.lower() in [p.lower() for p in PARTS]]
    if known != [p.lower() for p in PARTS if p.lower() in known]:
        errors.append("the parts come in this order: %s" % ", ".join(PARTS))
    words = word_limits.judge("stop page", "the page", LINK.sub(r"\1", text), errors, warnings)

    named = FILE_NAME.search(A_TECHNOLOGY.sub("", body.get("what you approve", "")))
    if named:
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
    for qid, backed in waiting.items():
        if qid in shown:
            continue
        if qid not in listed:
            errors.append("%s is open and is not on the page" % qid)
        elif not backed:
            errors.append("%s is only named, and its file gives no proposed answer with what it rests on: show it "
                          "in full" % qid)

    links = LINK.findall(body.get("full files", ""))
    if not links and "full files" in body:
        errors.append("'Full files' holds no link, such as [the product model](%s/README.md)" % places.path("product", root))
    for _, target in LINK.findall(text):
        if "://" not in target and not os.path.exists(os.path.join(root, target.split("#")[0])):
            errors.append("the link %s leads to no file" % target)
    return {"ok": not errors, "words": words, "questions": shown, "also_open": listed, "errors": errors}


WORDS_A_FILE = 60
TO_TYPE = ("commit it", "leave it out", "ignore it")


def check_files(text, files):
    """The question about files nobody can place: short, plain, and about every one of them."""
    errors, words = [], len(LINK.sub(r"\1", text).split())
    if re.search(r"(?m)^#", text):
        errors.append("it has a heading; ask in one short paragraph for each file, and no page around it")
    blocks = [b for b in re.split(r"\n\s*\n", text) if b.strip()]
    if words > WORDS_A_FILE * max(len(files), 1) or any(
            len(b.split()) > WORDS_A_FILE * max(1, sum(f in b for f in files)) for b in blocks):
        errors.append("it has %d words; at most %d words a file" % (words, WORDS_A_FILE))
    for name in files:
        about = next((b for b in blocks if name in b), None)
        if about is None:
            errors.append("it does not ask about %s" % name)
            continue
        missing = [t for t in TO_TYPE if t not in about.lower()]
        if missing:
            errors.append("for %s it does not say that the person can type: %s" % (name, ", ".join(missing)))
    return {"ok": not errors, "words": words, "questions": files, "errors": errors}


def answers_of(decided):
    """The files that hold what the doubt check answered; one when nothing says how many looks there are."""
    return ANSWERS.get(depths.now(decided, depths.DOUBT) if decided else "once", ["doubt.md"])


def screens_problem(text, root="."):
    """What is wrong with how a page of /design-ux shows the screens, or None."""
    index, wires = places.path("ux", root) + "/index.html", places.path("ux", root) + "/SCREENS.md"
    for path, what in ((index, "the screens, which the person looks at before they say yes"), (wires, "the page of screens")):
        if os.path.isfile(os.path.join(root, path)):
            line = next((ln for ln in text.splitlines() if path in [t for _, t in LINK.findall(ln)]), None)
            if line is None:
                return "the page does not link %s, %s" % (path, what)
            if path == index and not re.search(r"(?i)double-click|\bopen\b", LINK.sub("", line)):
                return "the page links %s and does not say how to open it: \"double-click it, or type open %s\"" % (path, path)
    return None


def finder_failed(reason):
    return "the finder reached its spending cap" if "budget cap" in reason else "the finder could not run (%s)" % reason.rstrip(".")


def asks_of_run(issue_dir, command, root="."):
    """[(role, kept ask)] of each ask of this run that the finder did not answer itself: degraded, or with unanswered_because."""
    try:
        started = json.loads(read(os.path.join(root, folder_of(command, issue_dir), "run.json"))).get("started") or 0
    except (OSError, ValueError, AttributeError):
        started = 0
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


def keep(command, issue_dir, draft, questions=None, root=".", doubt=False, task=None, files=False, beside=None):
    """Check the draft and keep it as <W>/stop.md; with a problem, keep no page and take an older one away."""
    place = folder_of(command, issue_dir, task, files, beside)
    work = os.path.join(root, place)
    page, kept = os.path.join(work, "stop.md"), os.path.join(work, "stop.json")
    text = read(os.path.join(root, draft)).strip() + "\n"
    if files:
        left = json.loads(read(os.path.join(root, folder_of(command, issue_dir), "left.json")))
        result = check_files(text, [u["file"] for u in left["unsure"]])
    else:
        waiting = {}
        for path in questions or [default_questions(command, issue_dir)]:
            waiting.update(open_questions(os.path.join(root, path)))
        result = check(text, waiting, root)
    if doubt and not dict(sections(text, "##")).get(DOUBTED):
        result["errors"].append("the page has no part '## %s'; say each finding and what changed, or that it found no fault" % DOUBTED)
        result["ok"] = False
    import agent_brief
    import doubt as doubts
    own = os.path.join(root, folder_of(command, issue_dir))
    looks = answers_of(agent_brief.decision_of(own)) if doubt else []
    if looks and doubts.is_found(own, "doubt-2.md", task, root) and not all(
            re.search(r"(?i)\b%s look\b" % n, dict(sections(text, "##")).get(DOUBTED) or "") for n in ("first", "second")):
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
    text = with_notes(text, notes)
    differs = doubts.changed(own, task, root) if doubt else None
    text = with_notes(text, ["- " + differs], PARTS[1]) if differs else text
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(text)
    result.update(page=os.path.join(place, "stop.md"), sha256=digest(text))
    with open(kept, "w", encoding="utf-8") as fh:  # beside a risky approach, what the page is about: a yes is given to that
        json.dump(dict(result, **({"covers": doubts.covers(own, task, root)} if doubt else {})), fh, indent=1)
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
    import where
    a = where.own_paths(p.parse_args(argv))
    try:
        result = keep(a.command, a.issue_dir.rstrip("/"), a.draft, a.questions, doubt=a.doubt, task=a.task, files=a.files)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
