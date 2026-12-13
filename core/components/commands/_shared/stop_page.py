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
    Also open, each with its proposed answer in the file: Q7, Q8
    ## Full files
    - [<what it is>](<path from the project's root, or an address>)

What it checks:
  - at most 600 words, the targets of links left out;
  - every part is there, in this order, and none is blank ("None." and "First time." are answers);
  - the first part names no file: what the person decides comes first, in their words;
  - every question has its answer, what the answer rests on, why it matters and an example; a
    question with nothing behind an answer says that none is proposed, and why;
  - no open question is left out. The open questions are read from --questions, else from the file
    the command keeps them in: product/QUESTIONS.md for specify-product, design/ux/QUESTIONS.md for
    design-ux, <I>/context/grounding-questions.md for the others. Each is on the page in full or on
    the "Also open" line, and one that is only on that line has a proposed answer and what it rests
    on in its file;
  - every link leads to a file that exists, or is an address, and there is at least one.

With --doubt it is the page before risky work (doubt-check.md): it also has a part "## What the doubt check
found", and with --task it is kept in <W>/task-<id>/.

With --files it is no page: it is merge-work's question about uncommitted files nobody can place, kept in
<W>/files/. One short paragraph for each file <W>/left.json is not sure about, with no heading: what the file
is, what is proposed and why, and what to type ("commit it", "leave it out" or "ignore it"), in at most 60 words
a file.

It writes <W>/stop.md and <W>/stop.json ({"ok", "words", "sha256", "questions"}) and prints one line
of JSON. With a problem it writes no page and takes away an older one, so a person never approves a
page that was not checked: {"ok": false, "errors": [...]}, exit 1. Exit 2: the draft cannot be read.

run_check.py records an answer only when this page is there, and closes the run only when the
session shows that the person saw it. At evidence `off` and `summary` the command does not run this
script: it shows the draft, and run_check.py stop checks and keeps it when the answer comes.

Python 3 with PyYAML.
"""
import argparse
import hashlib
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import word_limits  # noqa: E402

PARTS = ("What you approve", "What changed since last time", "Assumptions that matter most", "Open questions",
         "Full files")
QUESTION_PARTS = (("Answer", r"answer\s*(?:\(proposed\))?"), ("Rests on", r"rests on"),
                  ("Why it matters", r"why it matters"), ("Example", r"examples?"))
DOUBTED = "What the doubt check found"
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
    return {"specify-product": "product/QUESTIONS.md", "design-ux": "design/ux/QUESTIONS.md"}.get(
        command, os.path.join(issue_dir, "context", "grounding-questions.md"))


def open_questions(path):
    """{question id: is it backed}, for each question of a file that waits for an answer. Backed: it
    has a proposed answer and says what the answer rests on."""
    if not os.path.isfile(path):
        return {}
    text = read(path)
    out = {}
    for block in re.split(r"(?m)^(?=#{2,4}\s+%s\b)" % QID, text):
        head = re.match(r"#{2,4}\s+(%s)\b" % QID, block)
        if not head:
            continue
        body = block.split("\n## Settled", 1)[0]
        if re.search(r"^\s*(?:>\s*|[-*]\s+)?\**(?:Decided|Superseded|Settled|Answer \((?!proposed))", body, re.I | re.M):
            continue
        answer = part(body, r"proposed answer") or ""
        out[head.group(1)] = bool(answer and not answer.lower().startswith("none") and part(body, r"rests on"))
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

    named = FILE_NAME.search(body.get("what you approve", ""))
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
        for name, pattern in QUESTION_PARTS:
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
        errors.append("'Full files' holds no link, such as [the product model](product/README.md)")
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


def folder_of(command, issue_dir, task=None, files=False):
    """Where a page is kept: the command's working folder, or the one of a task or of left files in it."""
    work = os.path.join(issue_dir, "context", command)
    return os.path.join(work, "task-%s" % task if task else "files") if task or files else work


def keep(command, issue_dir, draft, questions=None, root=".", doubt=False, task=None, files=False):
    """Check the draft and keep it as <W>/stop.md; with a problem, keep no page and take an older one away."""
    place = folder_of(command, issue_dir, task, files)
    work = os.path.join(root, place)
    page, kept = os.path.join(work, "stop.md"), os.path.join(work, "stop.json")
    text = read(os.path.join(root, draft)).strip() + "\n"
    if files:
        left = json.loads(read(os.path.join(root, issue_dir, "context", command, "left.json")))
        result = check_files(text, [u["file"] for u in left["unsure"]])
    else:
        waiting = {}
        for path in questions or [default_questions(command, issue_dir)]:
            waiting.update(open_questions(os.path.join(root, path)))
        result = check(text, waiting, root)
    if doubt and not dict(sections(text, "##")).get(DOUBTED):
        result["errors"].append("the page has no part '## %s'; say each finding and what changed, or that it found no fault" % DOUBTED)
        result["ok"] = False
    if not result["ok"]:
        for path in (page, kept):
            if os.path.exists(path):
                os.remove(path)
        return result
    os.makedirs(work, exist_ok=True)
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(text)
    result.update(page=os.path.join(place, "stop.md"), sha256=digest(text))
    with open(kept, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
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
    a = p.parse_args(argv)
    try:
        result = keep(a.command, a.issue_dir.rstrip("/"), a.draft, a.questions, doubt=a.doubt, task=a.task, files=a.files)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
