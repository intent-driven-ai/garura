#!/usr/bin/env python3
"""How much work a run does: the depth and the settings beside it, decided once for each part. Every
command and script asks this one, so no command decides a setting by its own reading.

Usage (from the project's root; <I> is the issue's folder):
    python3 depth.py --command <name> --issue-dir <I> [--depth light|standard|deep] [--rc]

The depth is the one the person typed (`--depth <level>` after the command; run_check.py start keeps it
in the run's file), else `depth:` in .garura/core/config.yaml, else standard. It is a preset: each
setting of settings.py that a person did not set takes the value the depth gives it.

A risky part is a feature or a task that touches sign-in, permissions, secrets, money, deletion, or
health or identity records. When nothing says what a part touches, it counts as risky. At light, a risky
part takes the standard values, that part alone and never the whole run; a value a person set applies
to it too. What is read:
  specify-product, design-ux, design-tech, shape-work, validate-work   each live feature: its title,
                its Intent, what the product keeps and what it sends
  build-work, review-work   each task: its block in <specs>/plan.md, and the features its Covers line names
  fix-work      the report, the builder's part of the analysis and the feature the defect breaks
  merge-work, learn-work    nothing

It writes <I>/context/<command>/depth.json and prints it as one line of JSON:
    {"ok": true, "command": "build-work", "depth": "light", "from": "config",
     "risky": {"3": "it touches sign-in (\\"password\\")"}, "raised": [{"part": "task 3", "to": "standard", "why": ...}],
     "parts": {"2": "light", "3": "standard"}, "highest": "standard",
     "settings": {"checks.test-writer": {"value": "same", "from": "the depth", "now": "separate",
                                         "parts": {"2": "same", "3": "separate"}}, ...},
     "does": {"checks.test-writer": "..."}, "plain": "Depth: light, from the config. ..."}
A release candidate (`--rc` after the command; run_check.py start keeps it in the run's file as `"rc": true`) runs
the whole test suite: checks.test-scope is then `full`, from "the release candidate", whatever the config says.
In a setting, `value` is for an ordinary part, `parts` for each part, and `now` is the most any part
needs: a step done once for the whole run follows it. `from` says who decided: "you set it", "the depth"
or "the default". `does` says in plain words what each setting this command uses comes to. Exit 0, or 2
for a value or a setting it does not know.

Python 3 with PyYAML.
"""
import argparse
import glob
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places  # noqa: E402
import settings  # noqa: E402
import tasks as tasklist  # noqa: E402

LEVELS, CONFIG, BadDepth = settings.LEVELS, settings.CONFIG, settings.BadSetting

# What a word in a task says about its risk. The first pattern of each row is the list build-work
# stops to ask about (next_task.py); the second holds the words that raise the depth only.
RISKS = (
    ("sign-in", r"auth(?!ors?\b)\w*|log ?in|sign[- ]?in|passwords?|tokens?|encrypt\w*",
     r"sessions?|cookies?|one-time codes?|code (?:sent )?by (?:text|email)|gets? in with|code sent to"),
    ("permissions", r"permissions?|roles?", r"access rights?|who may (?:see|change)"),
    ("secrets", r"secrets?|credentials?|api keys?", r"private keys?"),
    ("money", r"payments?|billing|charg\w*|refund\w*", r"fees?|invoices?|pays?|paid|paying|price[sd]?|card numbers?"),
    ("deletion", r"drop|delet\w*|purge|erase", r"wip(?:e|es|ed|ing)"),
    ("health or identity records", None, # ordinary contact details (a name, a phone number, an email) do not raise the depth on their own:
                            # nearly every product with customers holds them, and light would then save nothing.
                            r"personal data|birth ?dates?|dates? of birth|medical (?:record|note|histor)\w*|diagnos\w*|"
                            r"health records?|passports?|identity (?:document|number)s?|social security|tax (?:return|number)s?|bank details"),
)
UNDO = r"migrat\w*|schema change|deploy\w*|releas\w*|production|irreversible"  # git revert cannot undo it
ASK = re.compile(r"\b(%s|%s)\b" % ("|".join(r[1] for r in RISKS if r[1]), UNDO), re.I)

FEATURE_COMMANDS = ("specify-product", "design-ux", "design-tech", "shape-work", "validate-work")
REVIEWED = ("specify-product", "design-ux", "design-tech", "shape-work")
TASK_COMMANDS = ("build-work", "review-work")
DEFECT, WHOLE = "the defect", "the change"

# what each value comes to, in plain words
DO = {
    "evidence": {"off": "no run record is kept and nothing is checked at the end",
                 "summary": "one short run record and one check at the end",
                 "full": "a full run record, and every step is proved at the end"},
    "checks.fresh-review": {"off": "no fresh-eyes review, so the person is the only one who checks it", "risky": "fresh eyes read what is risky, and nothing else, once",
                            "once": "one round of fresh-eyes review",
                            "twice": "two rounds of fresh-eyes review, each with a new reviewer"},
    "checks.reviewer-thinking": {"low": "reviewers think briefly", "medium": "reviewers think at a medium level",
                                 "high": "reviewers think hard"},
    "checks.code-reviewers": {"1": "one code reviewer on the five questions",
                              "3": "the code, security and coverage reviewers at once",
                              "4": "the three reviewers and a second code reviewer on another model"},
    "checks.test-writer": {"same": "one builder writes the tests and the code, and each test is seen to fail before its code",
                           "separate": "a separate test writer, whose tests the builder never sees"},
    "checks.hidden-tests": {"off": "no hidden tests are written or run",
                            "must-never": "the hidden tests cover each \"Must never\" line only",
                            "all": "the hidden tests cover every criterion and \"Must never\" line"},
    "checks.quality-bar": {"basic": "tests, types and secrets at each checkpoint",
                           "end": "the quality bar's checks once, before the run ends",
                           "checkpoint": "the full quality bar at each checkpoint",
                           "every-task": "the full quality bar after every task"},
    "checks.quality-guard": {"on": "the quality guard reads every change",
                             "off": "the quality guard does not run, so nobody looks for a weakened quality bar, and that stays owed"},
    "checks.doubt-check": {"once": "before work that touches something risky, fresh eyes doubt the approach, and the person then says yes once",
                           "twice": "before work that touches something risky, fresh eyes doubt the approach twice, each time a new reviewer, "
                                    "and the person then says yes once",
                           "off": "nobody doubts the approach to risky work before its code"},
    "screen-flows": {"off": "one page that lists every screen, and no drawing",
                     "wires": "one page that lists every screen and draws each one in text",
                     "wireframes": "wireframes of every screen that a person opens in a browser",
                     "designed": "designed pages of every screen, with the design system, that a person opens in a browser"},
    "checks.test-scope": {"checkpoint": "a checkpoint runs the tests of what changed since the last one, and the end those of the "
                                        "whole branch; the whole suite at a release candidate (--rc)",
                          "branch": "each checkpoint runs the tests of what the branch touched since it began; the whole suite at a "
                                    "release candidate (--rc)",
                          "full": "the whole test suite runs"},
    "checks.test-level": {"unit": "tests call the smallest piece of code the design names, and Must-never tests go through the "
                                  "product's interface",
                          "interface": "every test goes through the product's interface"},
}
THINKS, GUARD, DOUBT, SCOPE = "checks.reviewer-thinking", "checks.quality-guard", "checks.doubt-check", "checks.test-scope"
LEVEL = "checks.test-level"
RC = "the release candidate"
USES = {
    "specify-product": ("evidence", "screen-flows", "checks.fresh-review", THINKS),
    "design-ux": ("evidence", "screen-flows", "checks.fresh-review", THINKS),
    "design-tech": ("evidence", "checks.fresh-review", THINKS),
    "shape-work": ("evidence", "checks.hidden-tests", "checks.fresh-review", THINKS),
    "build-work": ("evidence", "checks.test-writer", "checks.quality-bar", LEVEL, DOUBT, GUARD, SCOPE),
    "fix-work": ("evidence", "checks.test-writer", DOUBT, GUARD, SCOPE),
    "review-work": ("evidence", "checks.code-reviewers", THINKS, GUARD, SCOPE),
    "merge-work": ("evidence",),
    "validate-work": ("evidence", "checks.hidden-tests", THINKS),
    "learn-work": ("evidence",),
}
ROUNDS = {"off": 0, "risky": 1, "once": 1, "twice": 2}
REVIEWERS = ("fresh-eyes-reviewer", "code-reviewer", "security-auditor", "coverage-reviewer", "accessibility-auditor",
             "performance-auditor")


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
    text = read(os.path.join(root, places.path("product", root), "_index.yaml"))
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
        page = read(os.path.join(root, places.path("product", root), entry.get("page") or ""))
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


def task_risks(root, issue_dir=None, repository=None):
    """{task id: why it is risky, or None}, from the issue's plan and the features each task covers."""
    plan = read(os.path.join(root, tasklist.plan_of(root, issue_dir=issue_dir)))
    if plan is None:
        return {}
    features, out = feature_risks(root), {}
    for block in tasklist.parse_plan(plan)["blocks"]:
        if block["kind"] != "task" or not tasklist.is_of(block, repository):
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


def defect_risk(root, issue_dir, reviewed=False):
    """`reviewed`: the whole fix is judged, so the defect as first reported counts, which a finding's run keeps in defect.md."""
    work = own(root, issue_dir, "fix-work")
    report = (read(os.path.join(work, "defect.md")) if reviewed else None) or read(os.path.join(work, "report.md"))
    if report is None:
        return "nothing says what it touches"
    text = report + "\n" + (read(os.path.join(work, "parts", "builder.md")) or "")
    analysis = json.dumps(read_json(os.path.join(work, "analysis.json")) or {})
    named = [fid for fid in live_features(root) if re.search(r"\b%s\b" % re.escape(fid), text + analysis)]
    risks = feature_risks(root)
    return touches(text) or next(("its feature %s is risky: %s" % (f, risks[f]) for f in named if risks[f]), None)


# --- the decision ------------------------------------------------------------------------------

def part_name(command, part):
    return "task %s" % part if command in TASK_COMMANDS and part.isdigit() else part


def risks_of(command, issue_dir, root="."):
    """{part: why it is risky, or None}."""
    if command in FEATURE_COMMANDS:
        return feature_risks(root)
    if command in TASK_COMMANDS:
        import where
        found = task_risks(root, issue_dir, where.repository_here(root, issue_dir))
        if found or command != "review-work":
            return found
        if read(own(root, issue_dir, "fix-work", "report.md")) is not None:  # a fix has no task list, and its defect says it (#1155)
            return {DEFECT: defect_risk(root, issue_dir, reviewed=True)}
        return {WHOLE: "no task list says what it touches"}
    return {DEFECT: defect_risk(root, issue_dir)} if command == "fix-work" else {}


def resolve(name, given, asked, parts, risky):
    """One setting: {"value", "from", "now", "parts"}."""
    if given is not None:
        value, source = given, "you set it"
    else:
        value, source = settings.for_level(name, asked), "the default" if name in settings.NO_AUTO else "the depth"
    each = {p: value if given is not None or name in settings.WHOLE_RUN else settings.for_level(name, level)
            for p, level in parts.items()}
    now = settings.more(name, list(each.values()) + [value])
    if name == "checks.fresh-review" and value == "risky" and not any(risky.values()):
        now = "off"  # nothing is risky, so there is nothing to read
    return {"value": value, "from": source, "now": now, "parts": each}


def decide(command, issue_dir, typed=None, root=".", rc=None):
    """The decision; `rc` None reads whether the run is a release candidate from its file."""
    given = settings.read(root)
    rc = rc_before(issue_dir, command, root) if rc is None else rc
    asked, source = (settings.level(typed, "The command"), "what the person typed") if typed else \
        (given["depth"], "the config") if given["depth"] else ("standard", "the default")
    risks = risks_of(command, issue_dir, root)
    parts = {p: "standard" if why and asked == "light" else asked for p, why in risks.items()}
    out = {"ok": True, "command": command, "depth": asked, "from": source,
           "highest": max(list(parts.values()) or [asked], key=LEVELS.index), "parts": parts,
           "risky": {p: why for p, why in risks.items() if why},
           "settings": {name: resolve(name, given[name], asked, parts, risks) for name in settings.AUTO}}
    if rc:
        out["rc"] = True
        out["settings"][SCOPE] = {"value": "full", "from": RC, "now": "full", "parts": dict.fromkeys(parts, "full")}
    uses = [n for n in USES.get(command, ()) if given[n] is None and n not in ("evidence", GUARD, SCOPE)]
    out["raised"] = [{"part": part_name(command, p), "to": "standard", "why": why}
                     for p, why in out["risky"].items() if asked == "light" and uses]
    out["does"] = {name: in_effect(out, name) for name in USES.get(command, ())}
    if command in REVIEWED:
        out["does"]["rounds"] = ROUNDS[now(out, "checks.fresh-review")]
    out["plain"] = in_words(out, [n for n in USES.get(command, ()) if given[n] is not None and not (rc and n == SCOPE)])
    return out


def in_effect(out, name):
    s = out["settings"][name]
    if name == "checks.fresh-review":
        if s["value"] == "risky" and not out["parts"]:
            return "fresh eyes read what is risky, and nothing else, once the features are written"
        return DO[name][s["now"]] + (", because nothing here is risky" if s["now"] != s["value"] else "")
    more = [part_name(out["command"], p) for p, v in s["parts"].items() if v != s["value"]]
    if more and len(more) == len(s["parts"]):
        return DO[name][s["now"]]
    return DO[name][s["value"]] + ("; for %s, %s" % (", ".join(more), DO[name][s["now"]]) if more else "")


def in_words(out, yours):
    text = "Depth: %s, from %s." % (out["depth"], out["from"])
    if yours:
        text += " You set %s%s." % (", ".join("%s: %s" % (n, out["settings"][n]["value"]) for n in yours),
                                    ", and it applies to what is risky too" if out["risky"] else "")
    if out.get("rc") and SCOPE in USES.get(out["command"], ()):
        text += " A release candidate (--rc): the whole test suite runs."
    if out["raised"]:
        text += " Raised to standard: %s." % "; ".join("%s (%s)" % (r["part"], r["why"]) for r in out["raised"])
    did = [v for k, v in out["does"].items() if k != "rounds"]
    return text + (" So: %s." % "; ".join(did) if did else "")


# --- what the other scripts ask ------------------------------------------------------------------

def entry(decision, name):
    """One setting of a decision; when the decision holds levels and no settings, what they give."""
    found = (decision.get("settings") or {}).get(name)
    if found:
        return found
    value = settings.for_level(name, decision["depth"])
    if name in settings.WHOLE_RUN:
        return {"value": value, "from": "the depth", "parts": dict.fromkeys(decision.get("parts") or {}, value), "now": value}
    parts = {p: settings.for_level(name, level) for p, level in (decision.get("parts") or {}).items()}
    return {"value": value, "from": "the depth", "parts": parts,
            "now": settings.more(name, [value, settings.for_level(name, decision.get("highest") or decision["depth"])])}


def now(decision, name):
    """The most any part of the run needs; standard's value when nothing was decided."""
    return entry(decision, name)["now"] if decision else settings.for_level(name, "standard")


def value(decision, name, part=None):
    """What a setting is for one part. A part the decision does not name is treated as risky."""
    if not decision:
        return settings.for_level(name, "standard")
    found = entry(decision, name)
    if part is None:
        return found["value"]
    if str(part) in found["parts"]:
        return found["parts"][str(part)]
    raised = decision["depth"] == "light" and found["from"] != "you set it" and name not in settings.WHOLE_RUN
    return settings.for_level(name, "standard") if raised else found["value"]


def why_off(decision, name):
    """Who turned a setting off, in the words a person reads: the depth, or they themselves."""
    return "at %s" % decision["depth"] if entry(decision, name)["from"] != "you set it" else "because you set %s" % name


def turned_off(decision):
    """The checks of this command that a person turned off."""
    return [n for n in USES.get(decision["command"], ()) if n.startswith("checks.")
            and entry(decision, n)["from"] == "you set it" and entry(decision, n)["value"] == "off"]


def risky_parts(decision):
    """The parts of a review that get more reviewers than the rest; none when every part does, because
    then every reviewer reads the whole change."""
    more = entry(decision, "checks.code-reviewers") if decision else {"parts": {}}
    found = [p for p, v in more["parts"].items() if v != more["value"]]
    return [] if len(found) == len(more["parts"]) else found


def for_whole(decision, name):
    """What a setting is for work on the run as a whole: an ordinary part's value, unless every part is raised."""
    found = entry(decision, name)
    raised = found["parts"] and all(v != found["value"] for v in found["parts"].values())
    return found["now"] if raised else found["value"]


def effort(decision, agent, only_risky=False):
    """How hard a reviewer thinks, or None for an agent that reviews nothing. One that reads the risky
    parts alone thinks as hard as they ask for."""
    if agent not in REVIEWERS:
        return None
    return now(decision, THINKS) if only_risky or not decision else for_whole(decision, THINKS)


def reads_only_risky(decision):
    """Does the fresh-eyes review of this run read the risky features alone?"""
    return bool(decision) and now(decision, "checks.fresh-review") == "risky"


def narrow(decision, path, root="."):
    """The files of a folder that the risky features are in, and what they touch: their page and the
    capability page beside it, the data, the assumptions and the sources; the flows that name them. A
    folder that cannot be split this way stays whole."""
    ids, path = list(decision["risky"]), path.rstrip("/")
    full = os.path.join(root, path)
    if path == places.path("product", root):
        index = yaml.safe_load(read(os.path.join(full, "_index.yaml")) or "") or {}
        pages = [f.get("page") for f in index.get("features") or [] if f.get("id") in ids and f.get("page")]
        found = [x for p in pages for x in (p, os.path.join(os.path.dirname(p), "capability.md"))]
        found += ["DATA.md", "ASSUMPTIONS.md", "sources"]
    elif path == places.path("ux", root):
        flows = [os.path.relpath(f, full) for place in ("screens", "flows") for f in sorted(glob.glob(os.path.join(full, place, "*.md")))]
        found = [f for f in flows if any(i in (read(os.path.join(full, f)) or "") for i in ids)]
        found += ["SCREENS.md", "DESIGN-SYSTEM.md", "QUESTIONS.md"]
    else:
        return [path]
    found = [os.path.normpath(os.path.join(path, f)) for f in dict.fromkeys(found)]
    return [f for f in found if os.path.exists(os.path.join(root, f))] or [path]


def without_html(path, root="."):
    """A folder of the design as what is written in it, without the HTML the screens were drawn as: that is made
    by a script from the sources beside it, and costs a reader many times their words."""
    ux = places.path("ux", root) + "/"
    drawn = lambda p: p.endswith(".html") and (p.startswith(ux) or "/" + ux in p)  # noqa: E731
    path = os.path.normpath(path)
    full = os.path.join(root, path)
    if not os.path.isdir(full) or not any(drawn(os.path.join(r, f)) for r, _, fs in os.walk(full) for f in fs):
        return [path]
    found = [os.path.join(path, f) for f in sorted(os.listdir(full)) if not f.startswith(".")]
    return [p for f in found if not drawn(f) for p in without_html(f, root)]


def say_only(decision):
    return ("Read only what belongs to these features and what they touch, and leave the rest: %s. In a file that holds "
            "more, read only the parts that name them. Leave out every question about the whole." % ", ".join(decision["risky"]))


def own(root, issue_dir, *names):
    """A command's own file or folder in the issue, from the root (where.mine)."""
    import where
    return os.path.join(root, where.mine(os.path.join(issue_dir, "context", *names), root))


def file_of(issue_dir, command, root="."):
    return os.path.relpath(own(root, issue_dir, command, "depth.json"), root)


def rc_before(issue_dir, command, root="."):
    """True when run_check.py start kept this run as a release candidate (--rc)."""
    return bool((read_json(own(root, issue_dir, command, "run.json")) or {}).get("rc"))


def typed_before(issue_dir, command, root="."):
    """The level the person typed for this run, as run_check.py start kept it."""
    return (read_json(own(root, issue_dir, command, "run.json")) or {}).get("depth")


def write(command, issue_dir, typed=None, root=".", rc=None):
    out = decide(command, issue_dir, typed or typed_before(issue_dir, command, root), root, rc)
    path = os.path.join(root, file_of(issue_dir, command, root))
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


def reviewed_at(decision):
    """The depth a whole-change review comes to, by how many reviewers read all of it."""
    return {"1": "light", "3": "standard", "4": "deep"}[for_whole(decision, "checks.code-reviewers")]


def main(argv=None):
    p = argparse.ArgumentParser(description="Decide how deep a command works.")
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--depth")
    p.add_argument("--rc", action="store_true", help="a release candidate: the whole test suite runs")
    a = p.parse_args(argv)
    try:
        out = write(a.command, a.issue_dir.rstrip("/"), a.depth, rc=True if a.rc else None)
    except BadDepth as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
