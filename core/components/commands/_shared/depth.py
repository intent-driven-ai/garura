#!/usr/bin/env python3
"""How deep a command works: light, standard or deep. Every command asks this script, so no
command decides it by its own reading.

Usage (from the project's root; <I> is the issue's folder):
    python3 depth.py --command <name> --issue-dir <I> [--depth light|standard|deep]

The level is the one the person typed (`--depth <level>` after the command; run_check.py start
keeps it in the run's file), else `depth:` in .garura/core/config.yaml, else standard.

A risky part is never worked on lightly. A task or a feature that touches sign-in, permissions,
money, personal data, deletion or secrets is raised from light to standard, and the answer says
which word raised it. When nothing says what the work touches, it counts as risky. What is read:
  specify-product, design-ux, design-tech, shape-work, validate-work   each live feature: its title,
                its Intent, what the product keeps and what it sends
  build-work    each task: its block in tasks/plan.md, and the features its Covers line names
  review-work   the same tasks, as one change: one risky task raises the whole review
  fix-work      the report, the builder's part of the analysis and the feature the defect breaks
  merge-work, learn-work   nothing: the level is recorded and changes no step

What each level does is in LEVELS_DO below. Every level keeps the product model, trace-or-label,
the floor guard, the run check and each stop for a person.

It writes <I>/context/<command>/depth.json and prints it as one line of JSON:
    {"ok": true, "command": "build-work", "depth": "light", "from": "config", "highest": "standard",
     "parts": {"2": "light", "3": "standard"},
     "raised": [{"part": "3", "to": "standard", "why": "it touches sign-in (\\"password\\")"}],
     "does": {...}, "plain": "Depth: light, from the config. Raised to standard: task 3 ..."}
`highest` is the deepest level any part needs; a step that is done once for the whole run follows
it. `does` holds, in this command's words, what to do. Exit 0, or 2 for a level it does not know.

Python 3 with PyYAML.
"""
import argparse
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tasks as tasklist  # noqa: E402
import tracker  # noqa: E402

LEVELS = ("light", "standard", "deep")
CONFIG = os.path.join(".garura", "core", "config.yaml")

# What a word in a task says about its risk. The first pattern of each row is the list build-work
# stops to ask about (next_task.py); the second holds the words that raise the depth only.
RISKS = (
    ("sign-in", r"auth(?!ors?\b)\w*|log ?in|sign[- ]?in|passwords?|tokens?|encrypt\w*",
     r"sessions?|cookies?|one-time codes?|code (?:sent )?by (?:text|email)|gets? in with|code sent to"),
    ("permissions", r"permissions?|roles?", r"access rights?|who may (?:see|change)"),
    ("secrets", r"secrets?|credentials?|api keys?", r"private keys?"),
    ("money", r"payments?|billing|charg\w*|refund\w*", r"fees?|invoices?|pays?|paid|paying|price[sd]?|card numbers?"),
    ("deletion", r"drop|delet\w*|purge|erase", r"wip(?:e|es|ed|ing)"),
    ("personal data", None, # ordinary contact details (a name, a phone number, an email) do not raise the depth on their own:
                            # nearly every product with customers holds them, and light would then save nothing.
                            r"personal data|birth ?dates?|dates? of birth|medical (?:record|note|histor)\w*|diagnos\w*|"
                            r"health records?|passports?|identity (?:document|number)s?|social security|tax (?:return|number)s?|bank details"),
)
UNDO = r"migrat\w*|schema change|deploy\w*|releas\w*|production|irreversible"  # git revert cannot undo it
ASK = re.compile(r"\b(%s|%s)\b" % ("|".join(r[1] for r in RISKS if r[1]), UNDO), re.I)

FEATURE_COMMANDS = ("specify-product", "design-ux", "design-tech", "shape-work", "validate-work")
REVIEWED = ("specify-product", "design-ux", "design-tech", "shape-work")
TASK_COMMANDS = ("build-work", "review-work")
DEFECT = "the defect"

LEVELS_DO = {
    "review": {"light": "no fresh-eyes review", "standard": "one round of fresh-eyes review",
               "deep": "two rounds of fresh-eyes review, each with a new reviewer"},
    "writer": {"light": "the tests and the code are written in one session, the command's own, and each test is seen to "
                        "fail before its code",
               "standard": "a separate test writer, whose tests the builder never sees",
               "deep": "a separate test writer, whose tests the builder never sees"},
    "reviewers": {"light": "one code reviewer on the five questions, and the floor guard",
                  "standard": "the code, security and coverage reviewers at once, and the floor guard",
                  "deep": "the three reviewers and a second code reviewer on another model, and the floor guard"},
    "eval": {"light": "the hidden eval covers each \"Must never\" line only",
             "standard": "the hidden eval covers every criterion and \"Must never\" line",
             "deep": "the hidden eval covers every criterion and \"Must never\" line"},
    "ux": {"light": "no UX folder: the screen notes are in the feature pages, under what the person sees and enters",
           "standard": "a flow page for each journey", "deep": "a flow page for each journey"},
    "outside": {"light": "tests, types and secrets at each checkpoint", "standard": "the full quality bar at each checkpoint",
                "deep": "the full quality bar after every task"},
}
DOES = {"specify-product": ("review", "ux"), "design-ux": ("ux", "review"), "design-tech": ("review",),
        "shape-work": ("review", "eval"), "validate-work": ("eval",), "build-work": ("writer", "outside"),
        "fix-work": ("writer",), "review-work": ("reviewers",)}
ROUNDS = {"light": 0, "standard": 1, "deep": 2}


class BadDepth(Exception):
    pass


def ask_words(text):
    """The words build-work stops to ask about, as next_task.py lists them."""
    return sorted({w.lower() for w in ASK.findall(text)})


def risk_of(text):
    """(kind, word) of the first risky word, or None."""
    for kind, asked, more in RISKS:
        m = re.search(r"\b(?:%s)\b" % "|".join(p for p in (asked, more) if p), text, re.I)
        if m:
            return kind, m.group(0)
    return None


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def read_json(path):
    try:
        return json.loads(read(path) or "null")
    except ValueError:
        return None


# --- the text that says what a part touches ------------------------------------------------------

def bullet(text, label):
    """A bullet of a page and what is nested under it: "What the product keeps: ..."."""
    out, depth = [], None
    for line in text.splitlines():
        m = re.match(r"^(\s*)[-*]\s+(?:\*\*)?(.*)$", line)
        if depth is not None:
            if line.strip() and len(line) - len(line.lstrip()) <= depth:
                break
            out.append(line)
        elif m and m.group(2).lower().startswith(label):
            depth = len(m.group(1))
            out.append(m.group(2))
    return "\n".join(out)


def feature_text(page):
    """What says what a feature touches: its title, Intent, what it keeps and what it sends. Who the
    person is and what is out of scope are on every page, so they say nothing."""
    title = re.search(r"^#\s+(.*)$", page, re.M)
    intent = re.search(r"^##\s+Intent\s*$(.*?)(?=^##\s|\Z)", page, re.M | re.S)
    return "\n".join([title.group(1) if title else "", intent.group(1) if intent else "",
                      bullet(page, "what the product keeps"), bullet(page, "what it sends")])


def live_features(root):
    """{feature id: the text that says what it touches} of the product model."""
    text = read(os.path.join(root, "product", "_index.yaml"))
    try:
        index = yaml.safe_load(text or "") or {}
    except yaml.YAMLError:
        index = {}
    out = {}
    for entry in index.get("features") or []:
        if not isinstance(entry, dict) or not entry.get("id"):
            continue
        if str(entry.get("stage") or "proposed").split()[0].lower() in ("superseded", "dropped"):
            continue
        page = read(os.path.join(root, "product", entry.get("page") or ""))
        out[entry["id"]] = feature_text(page) if page else None
    return out


def touches(text):
    """Why a part is risky, or None."""
    if text is None or not text.strip():
        return "nothing says what it touches"
    found = risk_of(text)
    return "it touches %s (\"%s\")" % (found[0], found[1]) if found else None


def feature_risks(root):
    return {fid: touches(text) for fid, text in live_features(root).items()}


def task_risks(root):
    """{task id: why it is risky, or None}, from the plan and the features each task covers."""
    plan = read(os.path.join(root, tasklist.PLAN))
    if plan is None:
        return {}
    features, out = feature_risks(root), {}
    for block in tasklist.parse_plan(plan)["blocks"]:
        if block["kind"] != "task":
            continue
        why = touches(block["section"])
        if not why:
            for fid in dict.fromkeys(i.split("/")[0] for i in block["covers"]):
                reason = features.get(fid, "no live feature page says what it touches")
                if reason:
                    why = "its feature %s is risky: %s" % (fid, reason)
                    break
        out[block["id"]] = why
    return out


def defect_risk(root, issue_dir):
    work = os.path.join(root, issue_dir, "context", "fix-work")
    report = read(os.path.join(work, "report.md"))
    if report is None:
        return "nothing says what it touches"
    text = report + "\n" + (read(os.path.join(work, "parts", "builder.md")) or "")
    analysis = json.dumps(read_json(os.path.join(work, "analysis.json")) or {})
    named = [fid for fid in live_features(root) if re.search(r"\b%s\b" % re.escape(fid), text + analysis)]
    risks = feature_risks(root)
    return touches(text) or next(("its feature %s is risky: %s" % (f, risks[f]) for f in named if risks[f]), None)


# --- the decision ------------------------------------------------------------------------------

def level(value, where):
    word = str(value).strip().lower()
    if word not in LEVELS:
        raise BadDepth("%s says the depth is %r; the levels are light, standard and deep" % (where, value))
    return word


def asked_level(root, typed):
    if typed:
        return level(typed, "the command"), "what the person typed"
    text = read(os.path.join(root, CONFIG))
    value = tracker.parse_config(text).get("depth") if text else None
    return (level(value, CONFIG), "the config") if value not in (None, {}, "") else ("standard", "the default")


def part_name(command, part):
    return "task %s" % part if command in TASK_COMMANDS and part.isdigit() else part


def decide(command, issue_dir, typed=None, root="."):
    asked, source = asked_level(root, typed)
    if command in FEATURE_COMMANDS:
        risks = feature_risks(root)
    elif command in TASK_COMMANDS:
        risks = task_risks(root)
        if command == "review-work" and not risks:
            risks = {"the change": "no task list says what it touches"}
    elif command == "fix-work":
        risks = {DEFECT: defect_risk(root, issue_dir)}
    else:
        risks = {}
    parts = {p: "standard" if why and asked == "light" else asked for p, why in risks.items()}
    raised = [{"part": part_name(command, p), "to": "standard", "why": why}
              for p, why in risks.items() if why and asked == "light"]
    highest = max(list(parts.values()) or [asked], key=LEVELS.index)
    does = {}
    for what in DOES.get(command, ()):
        does[what] = LEVELS_DO[what][highest if what in ("review", "reviewers") else asked]
        if raised and what not in ("review", "reviewers"):
            does[what] += "; for what was raised, " + LEVELS_DO[what]["standard"]
    if command in REVIEWED:
        does["rounds"] = ROUNDS[highest]
        does["say"] = ""
        if raised:
            does["say"] = "Compare only what belongs to these features, and leave the rest: %s." % ", ".join(
                r["part"] for r in raised)
    out = {"ok": True, "command": command, "depth": asked, "from": source, "highest": highest, "parts": parts,
           "raised": raised, "does": does}
    out["plain"] = in_words(out)
    return out


def in_words(out):
    text = "Depth: %s, from %s." % (out["depth"], out["from"])
    if out["raised"]:
        text += " Raised to standard: %s." % "; ".join("%s (%s)" % (r["part"], r["why"]) for r in out["raised"])
    did = [v for k, v in out["does"].items() if k not in ("rounds", "say")]
    if did:
        text += " So: %s." % "; ".join(did)
    return text


def file_of(issue_dir, command):
    return os.path.join(issue_dir, "context", command, "depth.json")


def typed_before(issue_dir, command, root="."):
    """The level the person typed for this run, as run_check.py start kept it."""
    return (read_json(os.path.join(root, issue_dir, "context", command, "run.json")) or {}).get("depth")


def write(command, issue_dir, typed=None, root="."):
    out = decide(command, issue_dir, typed or typed_before(issue_dir, command, root), root)
    path = os.path.join(root, file_of(issue_dir, command))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    return out


def load(path):
    """A depth.json another script works by, or None when there is no path; a file that cannot be read
    is an error, never a level."""
    if not path:
        return None
    data = read_json(path)
    if not isinstance(data, dict) or data.get("depth") not in LEVELS:
        raise BadDepth("%s holds no depth; run depth.py first" % path)
    return data


def deeper(now, before):
    """Is `now` a deeper level than `before`? False when one of them is not known."""
    return now in LEVELS and before in LEVELS and LEVELS.index(now) > LEVELS.index(before)


def of(decision, part=None):
    """The level of one part, else the deepest level of the run; standard when nothing was decided."""
    if not decision:
        return "standard"
    if part is None:
        return decision["highest"]
    return decision["parts"].get(str(part), "standard" if decision["depth"] == "light" else decision["depth"])


def main(argv=None):
    p = argparse.ArgumentParser(description="Decide how deep a command works.")
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--depth")
    a = p.parse_args(argv)
    try:
        out = write(a.command, a.issue_dir.rstrip("/"), a.depth)
    except BadDepth as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
