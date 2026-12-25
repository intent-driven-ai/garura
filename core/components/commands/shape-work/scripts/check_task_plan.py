#!/usr/bin/env python3
"""Check the plan and the task list that shape-work writes, and the hidden eval beside them.

Usage:
    check_task_plan.py begin    --issue-dir <I>          run_check.py start runs it: the product model and the design must be
                                                         there; it fingerprints <product>, <ux> and <arch> (S11)
    check_task_plan.py check    --issue-dir <I>          the plan's check on the issue's places, the snapshot of begin included;
                                                         the result is kept in the run's folder as check.json. It never looks at the eval
    check_task_plan.py check-eval --issue-dir <I>        the eval's check alone, for the features the plan names, with the step
                                                         libraries copied beside the eval and the run's depth; kept as eval-check.json
    check_task_plan.py criteria [--product <product>] [--features fn-a,fn-b]
    check_task_plan.py guard    [--tasks <specs>] --issue 42
    check_task_plan.py snapshot --out <file> [--paths <product> <ux> <arch>]
    check_task_plan.py check    [--product <product>] [--tasks <specs>] --issue 42
                                [--constraints <arch>/CONSTRAINTS.md] [--eval <evidence>/eval]
                                [--steps steps-command-line.yaml ...] [--snapshot <file>]
                                [--depth-file <W>/depth.json]

A folder left out is its place, from _shared/places.py: <specs> is the issue's, the others the project's.
Each subcommand prints one JSON object. `check` exits 0 when there is no error and 1 when there
is one; every finding starts with the id of the check that raised it, in square brackets.

The ids of what a plan must cover come from the product model: for each live feature in
<product>/_index.yaml, the n-th acceptance criterion of its page is `<feature-id>/criterion-<n>`
and the n-th "Must never" line is `<feature-id>/never-<n>`, both counted from 1.

The checks of `check`:
  [plan-head]    <specs>/plan.md starts with "Source spec: <product>" and "Issue: #<n>"  (S7)
  [plan-parts]   <specs>/plan.md holds Overview, Decisions, Dependency graph, Risks and Open
                 questions, and a block for each task and checkpoint
  [todo]         <specs>/todo.md lists each task and checkpoint of <specs>/plan.md once, as
                 "- [ ] Task <n>: <title>" or "- [ ] Checkpoint: <name>", in the same order
  [scope]        every feature named on the plan's "Features:" line is a live feature
  [task-parts]   each task block in <specs>/plan.md has Delivers, Covers, Files likely touched,
                 Check, Depends on, Size, Estimate and Risk; a Check with no checkbox fails (S5)
  [coverage]     every criterion and Must-never id of the planned features is covered by a task,
                 and no task covers an id the product does not have                        (S4)
  [size]         every task is XS, S or M: an L or an XL is split                           (S5)
  [size-files]   no size letter is smaller than the task's files: XS one, S two, M five     (S5)
  [estimate]     every task has an **Estimate:** of at most two hours of agent work         (S5)
  [title-and]    no task title holds "and"                                                  (S5)
  [criteria]     no task covers more than three acceptance criteria, counted across features
                 ("Must never" ids are not counted), and a task that lists its own
                 acceptance criteria lists at most three                                    (S5)
  [task-size]    a task block is at most 110 words, the set-up task left out: a warning over it, an
                 error over 1.25 times it                                                 (S19)
  [files]        no task touches more than five files                                       (S5)
  [task-count]   (warning) the plan holds more than twice as many tasks as planned features, the
                 set-up task left out: aim for about one task per feature                 (S13)
  [xs-join]      (warning) a task of size XS shares a file with another XS task: join them (S13)
  [depends]      a task depends only on tasks that exist and come before it; no cycle      (S6)
  [risk-order]   a riskier task never comes after a less risky one it does not depend on   (S6)
  [checkpoint]   a checkpoint after every three tasks at most, and after the last task      (S6)
  [test-only]    no task whose files are only tests and whose Covers ids are all covered by
                 earlier tasks: such a check belongs to the checkpoint after them          (S15)
  [setup]        when <arch>/CONSTRAINTS.md lists tools under "To set up", task 1 covers "setup"
                 and names each tool                                                       (S6)
  [eval]         with --eval: one <feature-id>.feature per planned feature, one scenario per
                 criterion and Must-never id or an Untestable line with its reason, every step
                 a sentence of the step library, every [name] listed under Names            (S8).
                 With --depth-file, a feature whose checks.hidden-tests is must-never needs a scenario for its
                 "Must never" lines only                                                   (S18)
  [eval-place]   the eval is outside <specs>, and nothing under <specs> points to it      (S8)
  [unchanged]    with --snapshot: <product>, <ux> and <arch> are as they were             (S11)

The plan and the task list are read by the shared reader, _shared/tasks.py, the same one
build-work, review-work, merge-work and view-work use.

Python 3 and PyYAML, like the rest of Garura's scripts.
"""
import argparse
import hashlib
import json
import os
import re
import sys

try:
    import yaml
except ImportError:  # pragma: no cover - reported to the person, not a crash
    print(json.dumps({"ok": False, "errors": ["[index] PyYAML is not installed: pip install pyyaml"]}))
    sys.exit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402
import word_limits  # noqa: E402

LIVE_OFF = ("superseded", "dropped")
SIZES = ("XS", "S", "M")
FILES_FOR = {"XS": 1, "S": 2, "M": 5}  # the most files each size letter holds
MOST_HOURS = 2
HOURS = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*h", re.I)
RISK = {"low": 1, "medium": 2, "high": 3}
TASK_PARTS = ("delivers", "covers", "files likely touched", "check", "depends on", "size", "estimate", "risk")
BOX = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s*(.*)$")
BULLET = re.compile(r"^(\s*)[-*]\s+(.*)$")
AND_TITLE = re.compile(r"\band\b|&", re.I)
PLAN_SECTIONS = ("Overview", "Decisions", "Dependency graph", "Risks", "Open questions")
TAG_LINE = re.compile(r"^`(@[\w-]+(?:\s+@[\w-]+)*)`\s*$")
SCENARIO_HEAD = re.compile(r"^##\s+Scenario\s*:", re.I)
STEP = re.compile(r"^\*\s+(Given|When|Then|And|But)\s+(.*)$")
NAME_REF = re.compile(r"\[([^\]]+)\]")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def stage_word(entry):
    stage = entry.get("stage")
    return str(stage).split()[0].lower() if stage else "proposed"


# --- the product model: what a plan must cover ------------------------------------------------

def section(text, title):
    """The lines of a level-2 section, up to the next level-2 heading."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith(title.lower())
            continue
        if inside:
            out.append(line)
    return out


def page_lines(text):
    """The acceptance criteria and the "Must never" lines of a feature page, in order."""
    criteria, never = [], []
    lines = section(text, "Expectation")
    in_ac, ac_indent, heading_form = False, 0, False
    for line in lines:
        if re.match(r"^#{3,}\s+Acceptance criteria", line, re.I):
            in_ac, heading_form = True, True
            continue
        if heading_form and line.startswith("#"):
            in_ac, heading_form = False, False
        m = BULLET.match(line)
        if not m:
            continue
        indent, body = len(m.group(1)), m.group(2).strip()
        if re.match(r"^\**Acceptance criteria:?\**:?\s*$", body, re.I):
            in_ac, ac_indent = True, indent
            continue
        if in_ac and not heading_form and indent <= ac_indent:
            in_ac = False
        never_m = re.match(r"^\**Must never\**:?\**\s*(.*)$", body, re.I)
        if never_m:
            never.append(never_m.group(1).strip())
        elif in_ac:
            criteria.append(body)
    return criteria, never


def criteria(product, features=None):
    """Every live feature with its ids: {feature-id: {"page", "title", "ids": {id: text}}}."""
    idx = yaml.safe_load(read(os.path.join(product, "_index.yaml"))) or {}
    out = {}
    for entry in idx.get("features") or []:
        if not isinstance(entry, dict) or stage_word(entry) in LIVE_OFF:
            continue
        fid = entry.get("id")
        if features and fid not in features:
            continue
        path = os.path.join(product, entry.get("page") or "")
        text = read(path) if os.path.isfile(path) else ""
        title = re.search(r"^#\s+(?:Feature:\s*)?(.*)$", text, re.M)
        crit, never = page_lines(text)
        ids = {"%s/criterion-%d" % (fid, n): t for n, t in enumerate(crit, 1)}
        ids.update({"%s/never-%d" % (fid, n): t for n, t in enumerate(never, 1)})
        out[fid] = {"page": entry.get("page"), "title": title.group(1).strip() if title else fid, "ids": ids}
    return out


def live_ids(product):
    idx = yaml.safe_load(read(os.path.join(product, "_index.yaml"))) or {}
    return {e.get("id"): stage_word(e) for e in idx.get("features") or [] if isinstance(e, dict)}


# --- the plan and the task list ---------------------------------------------------------------

def plan_features(plan_text):
    m = re.search(r"^Features:\s*(.+)$", plan_text, re.M)
    if not m:
        return None
    return [f.strip(" `") for f in re.split(r"[,\s]+", m.group(1)) if f.strip(" `")]


def plan_items(plan_text):
    """The task and checkpoint blocks of <specs>/plan.md, in order, from the shared reader."""
    items = []
    for b in tasklist.parse_plan(plan_text)["blocks"]:
        item = dict(b, text=b["section"])
        items.append(item)
    return items


def field_value(task, name):
    return tasklist.field_text(task, name)


def task_numbers(value):
    if value is None or re.match(r"^\s*(none|-|—)?\s*$", value, re.I):
        return []
    return [int(n) for n in re.findall(r"\d+", value)]


def depends_closure(tasks):
    deps = {t["n"]: set(task_numbers(field_value(t, "depends on"))) for t in tasks}
    closure = {}

    def walk(n, seen):
        for d in deps.get(n, ()):
            if d not in seen:
                seen.add(d)
                walk(d, seen)
        return seen
    for n in deps:
        closure[n] = walk(n, set())
    return deps, closure


def find_cycle(deps):
    state = {}

    def visit(n, path):
        state[n] = 1
        for d in deps.get(n, ()):
            if d not in deps:
                continue
            if state.get(d) == 1:
                return path + [n, d]
            if state.get(d) is None:
                found = visit(d, path + [n])
                if found:
                    return found
        state[n] = 2
        return None
    for n in sorted(deps):
        if state.get(n) is None:
            found = visit(n, [])
            if found:
                return found
    return None


def to_set_up(constraints):
    """The tools <arch>/CONSTRAINTS.md lists under "To set up": the text before each bullet's colon."""
    if not constraints or not os.path.isfile(constraints):
        return []
    tools = []
    for line in section(read(constraints), "To set up"):
        m = BULLET.match(line)
        if m and not re.match(r"^\s*(none|nothing)\b", m.group(2), re.I):
            tools.append(m.group(2).split(":")[0].strip(" `*"))
    return [t for t in tools if t and not t.startswith("<")]


TEST_FILE = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|e2e)/|(^|/)test_[^/]*$|_test\.[\w]+$|\.(test|spec)\.[\w]+$"
    r"|(^|/)conftest\.py$", re.I)


def only_tests(files):
    return bool(files) and all(TEST_FILE.search(f) for f in files)


def check_tasks(tasks, items, wanted, known_ids, tools, errors, warnings, feature_count=None):
    covered = set()
    for t in tasks:
        n, name = t["n"], "Task %d" % t["n"]
        if t["covers"] and only_tests(t["files"]) and set(t["covers"]) <= covered:
            errors.append("[test-only] %s only tests what earlier tasks built: its files are only tests and "
                          "every id it covers is covered already; move the check to the checkpoint after "
                          "them and drop the task" % name)
        for part in TASK_PARTS:
            if part not in t["fields"] and part == "estimate":
                errors.append("[estimate] %s has no **Estimate:** line; give the hours of agent work, such as "
                              "**Estimate:** 1.5h" % name)
            elif part not in t["fields"]:
                errors.append("[task-parts] %s has no **%s:** line" % (name, part.capitalize()))
        boxes = [i for i in (t["fields"].get("check") or {}).get("items", []) if BOX.match(i)]
        if "check" in t["fields"] and not boxes:
            errors.append("[task-parts] %s has a Check with no checkbox: say how the task is checked" % name)
        acs = [i for i in (t["fields"].get("acceptance criteria") or {}).get("items", []) if BOX.match(i)]
        if len(acs) > 3:
            errors.append("[criteria] %s has %d acceptance criteria; split it (at most three)" % (name, len(acs)))
        if AND_TITLE.search(t["title"]):
            errors.append("[title-and] %s: '%s' holds 'and'; that is two tasks" % (name, t["title"]))
        size = (field_value(t, "size") or "").split()[0:1]
        size = size[0].strip("*`").upper() if size else ""
        if size in ("L", "XL"):
            errors.append("[size] %s is %s; split it: a task is M or smaller" % (name, size))
        elif size and size not in SIZES:
            errors.append("[size] %s: size %r is not one of XS, S, M" % (name, size))
        if not t["setup"]:
            word_limits.judge("task", name, t["section"], errors, warnings, "[task-size] ")
        files = t["files"]
        if len(files) > FILES_FOR["M"]:
            errors.append("[files] %s touches %d files; split it: a task touches at most five" % (name, len(files)))
        elif size in FILES_FOR and len(files) > FILES_FOR[size]:
            bigger = next(s for s in SIZES if FILES_FOR[s] >= len(files))
            errors.append("[size-files] %s is %s but touches %d files; %s is at most %s, so the task is %s at least"
                          % (name, size, len(files), size, "one file" if FILES_FOR[size] == 1 else
                             "%s files" % {2: "two", 5: "five"}[FILES_FOR[size]], bigger))
        estimate = field_value(t, "estimate")
        if "estimate" in t["fields"]:
            hours = HOURS.match((estimate or "").strip("*` "))
            if not hours:
                errors.append("[estimate] %s: estimate %r is not hours; give the hours of agent work, such as "
                              "**Estimate:** 1.5h" % (name, (estimate or "").strip()))
            elif float(hours.group(1)) > MOST_HOURS:
                errors.append("[estimate] %s is estimated at %sh; split it: a task is about two hours of agent "
                              "work or less" % (name, hours.group(1)))
        risk = (field_value(t, "risk") or "").split(":")[0].split()[0:1]
        t["risk"] = RISK.get(risk[0].lower().strip("*`")) if risk else None
        if "risk" in t["fields"] and t["risk"] is None:
            errors.append("[task-parts] %s: risk must be high, medium or low" % name)
        ids = t["covers"]
        for i in ids:
            if i not in known_ids:
                errors.append("[coverage] %s covers %s, which no live feature page has" % (name, i))
        covered.update(ids)
        features = {i.split("/")[0] for i in ids}
        criteria_ids = [i for i in ids if re.search(r"/criterion-\d+$", i)]
        if len(criteria_ids) > 3:
            errors.append("[criteria] %s covers %d acceptance criteria; split it (at most three)"
                          % (name, len(criteria_ids)))
        elif len(ids) > 3 and len(features) > 1:
            errors.append("[criteria] %s covers %d criteria of %d features; split it by feature"
                          % (name, len(ids), len(features)))
        if not ids and not t["setup"] and "covers" in t["fields"]:
            errors.append("[coverage] %s covers no criterion; a task that changes what no feature asks "
                          "for is not planned" % name)
    for i in sorted(wanted - covered):
        errors.append("[coverage] %s is covered by no task" % i)

    work = [t for t in tasks if not t["setup"]]
    if feature_count and len(work) > 2 * feature_count:
        warnings.append("[task-count] the plan holds %d tasks for %d features, more than twice as many; "
                        "aim for about one task per feature and join the small ones"
                        % (len(work), feature_count))
    xs = [t for t in tasks if (field_value(t, "size") or "").split()[0:1] and
          field_value(t, "size").split()[0].strip("*`").upper() == "XS"]
    for i, a in enumerate(xs):
        for b in xs[i + 1:]:
            shared = sorted(set(a["files"]) & set(b["files"]))
            if shared:
                warnings.append("[xs-join] Task %d and Task %d are both XS and share %s; join them"
                                % (a["n"], b["n"], ", ".join(shared)))

    numbers = [t["n"] for t in tasks]
    if numbers != list(range(1, len(numbers) + 1)):
        errors.append("[depends] tasks are numbered %s; number them 1, 2, 3 in order" % numbers)
    deps, closure = depends_closure(tasks)
    for n, ds in deps.items():
        for d in sorted(ds):
            if d not in deps:
                errors.append("[depends] Task %d depends on Task %d, which does not exist" % (n, d))
            elif d >= n:
                errors.append("[depends] Task %d depends on Task %d, which comes later" % (n, d))
    cycle = find_cycle(deps)
    if cycle:
        errors.append("[depends] dependency cycle: %s" % " -> ".join("Task %d" % c for c in cycle))

    ordered = [t for t in tasks if not t["setup"] and t.get("risk")]
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if b["risk"] > a["risk"] and a["n"] not in closure.get(b["n"], set()):
                errors.append("[risk-order] Task %d is riskier than Task %d but comes after it, and does "
                              "not depend on it: riskiest first" % (b["n"], a["n"]))

    run = 0
    for item in items:
        if item["kind"] == "task":
            run += 1
            if run > 3:
                errors.append("[checkpoint] Task %d is the fourth task since the last checkpoint; add a "
                              "checkpoint every three tasks" % item["n"])
        else:
            run = 0
    if tasks and items and items[-1]["kind"] != "checkpoint":
        errors.append("[checkpoint] the last task has no checkpoint after it")

    if tools:
        first = tasks[0] if tasks else None
        if not first or not first["setup"]:
            errors.append("[setup] CONSTRAINTS.md lists %s under To set up; task 1 must install them "
                          "(Covers: setup)" % ", ".join(tools))
        else:
            for tool in tools:
                if tool.lower() not in first["text"].lower():
                    errors.append("[setup] task 1 does not name %s from CONSTRAINTS.md's To set up" % tool)
    return covered


# --- the hidden eval ---------------------------------------------------------------------------

def step_patterns(step_files):
    out = []
    for path in step_files or []:
        lib = yaml.safe_load(read(path)) or {}
        for s in lib.get("steps") or []:
            pat = re.escape(s["text"])
            pat = pat.replace(re.escape("{value}"), r'(?:"[^"]*"|\[[^\]]+\])')
            pat = pat.replace(re.escape("{name}"), r"\[[^\]]+\]").replace(re.escape("{n}"), r"\d+")
            out.append((s["keyword"], re.compile("^%s$" % pat), s.get("id")))
    return out


def parse_eval(text):
    scenarios, untestable, names, covered_lines = [], {}, set(), {}
    pending, current, part = [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        tag = TAG_LINE.match(line)
        if tag:
            pending = tag.group(1).split()
            continue
        if SCENARIO_HEAD.match(line):
            current = {"tags": pending, "title": line, "steps": []}
            scenarios.append(current)
            pending, part = [], "scenario"
            continue
        if line.startswith("## "):
            title = line[3:].strip().lower().rstrip(":")
            if title == "background":
                current, part = {"tags": [], "title": line, "steps": [], "background": True}, "scenario"
                scenarios.append(current)
            else:
                current, part = None, title if title in ("names", "untestable", "lines covered") else "other"
            continue
        if part == "scenario" and current is not None and line.startswith("* "):
            current["steps"].append(line)
        elif part == "names":
            for n in re.findall(r"`\[([^\]]+)\]`", line):
                names.add(n)
        elif part in ("untestable", "lines covered"):
            m = re.match(r"^[-*]\s+`(@[\w-]+)`\s*:?\s*(.*)$", line)
            if m:
                (untestable if part == "untestable" else covered_lines)[m.group(1)] = m.group(2).strip()
    return scenarios, untestable, names, covered_lines


def check_eval(eval_dir, plan, patterns, errors, warnings, decided=None):
    for fid, feature in sorted(plan.items()):
        only_never = depths.value(decided, "checks.hidden-tests", fid) == "must-never"
        path = os.path.join(eval_dir, "%s.feature" % fid)
        if not os.path.isfile(path):
            errors.append("[eval] %s has no hidden eval: %s.feature is missing" % (fid, fid))
            continue
        scenarios, untestable, names, covered_lines = parse_eval(read(path))
        tags = {}
        for s in scenarios:
            for t in s["tags"]:
                tags.setdefault(t, []).append(s)
        for i, text in feature["ids"].items():
            tag = "@" + i.split("/")[1]
            if only_never and tag.startswith("@criterion") and tag not in tags:
                continue  # checks.hidden-tests is must-never: only what must never happen
            if tag not in tags and tag not in untestable:
                errors.append("[eval] %s: %s has no scenario and no Untestable line" % (fid, i))
            if tag in untestable and not untestable[tag]:
                errors.append("[eval] %s: the Untestable line for %s gives no reason" % (fid, tag))
            if tag not in covered_lines:
                errors.append("[eval] %s: %s has no Lines covered line" % (fid, tag))
            elif " ".join(covered_lines[tag].split()) != " ".join(text.split()):
                warnings.append("[eval] %s: the page line for %s changed since the scenario was written; "
                                "a person decides whether it still fits" % (fid, tag))
        own = {"@" + i.split("/")[1] for i in feature["ids"]}
        for tag, found in sorted(tags.items()):
            if re.match(r"^@(criterion|never)-\d+$", tag) and tag not in own:
                errors.append("[eval] %s: %s is a scenario for a line the page does not have" % (fid, tag))
        for s in scenarios:
            if "@untestable" in s["tags"]:
                for t in s["tags"]:
                    if t in own and not untestable.get(t):
                        errors.append("[eval] %s: %s is marked @untestable with no reason under Untestable"
                                      % (fid, s["title"]))
                continue
            if not s.get("background") and not any(re.match(r"^\*\s+Then\b", st) for st in s["steps"]):
                errors.append("[eval] %s: %s has no Then step" % (fid, s["title"]))
            keyword = None
            for st in s["steps"]:
                m = STEP.match(st)
                if not m:
                    errors.append("[eval] %s: step %r does not start with Given, When, Then, And or But" % (fid, st))
                    continue
                keyword = keyword if m.group(1) in ("And", "But") else m.group(1)
                for n in NAME_REF.findall(m.group(2)):
                    if n not in names:
                        errors.append("[eval] %s: [%s] is not listed under Names" % (fid, n))
                if patterns:
                    hits = [p for p in patterns if p[0] == keyword and p[1].match(m.group(2))]
                    if len(hits) != 1:
                        errors.append("[eval] %s: %r is not one sentence of the step library" % (fid, st))


def check_eval_place(tasks_dir, eval_dir, errors):
    if eval_dir and os.path.abspath(eval_dir).startswith(os.path.abspath(tasks_dir) + os.sep):
        errors.append("[eval-place] the eval folder is inside %s; builders read it" % tasks_dir)
    for root, _dirs, files in os.walk(tasks_dir):
        for name in files:
            path = os.path.join(root, name)
            if name.endswith(".feature") or name.endswith(".feature.md"):
                errors.append("[eval-place] %s is an eval file inside %s" % (path, tasks_dir))
                continue
            text = read(path)
            if re.search(r"/eval/|@criterion-\d|@never-\d|^##\s+Scenario:", text, re.M):
                errors.append("[eval-place] %s points to the hidden eval or holds its scenarios" % path)


# --- snapshot ----------------------------------------------------------------------------------

def digest(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def fingerprint(paths):
    out = {}
    for base in paths:
        if os.path.isfile(base):
            out[base] = digest(base)
            continue
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for name in sorted(files):
                full = os.path.join(root, name)
                out[full] = digest(full)
    return out


def compare(snapshot_file, errors):
    before = json.loads(read(snapshot_file))
    now = fingerprint(before.get("paths", []))
    for path in sorted(set(before["files"]) | set(now)):
        if before["files"].get(path) != now.get(path):
            what = "removed" if path not in now else "added" if path not in before["files"] else "changed"
            errors.append("[unchanged] %s was %s by the run; shape-work never changes it" % (path, what))


# --- the subcommands ---------------------------------------------------------------------------

def check_repositories(blocks, errors, home="."):
    """With the code in several repositories, each task and checkpoint names the one it is in, and each has a checkpoint after its last task."""
    known = sorted(where.entries(where.setting(home), home))
    if not known:
        return
    for b in blocks:
        name = "Task %s" % b["id"] if b["kind"] == "task" else "Checkpoint '%s'" % b["title"]
        if b["repository"] and b["repository"] not in known:
            errors.append("[repository] %s names %s, which is not set under `code:`; it is one of %s" % (name, b["repository"], ", ".join(known)))
        elif not b["repository"] and len(known) > 1:
            errors.append("[repository] %s has no **Repository:** line; name the one repository it works in: %s" % (name, ", ".join(known)))
    for repository in list(dict.fromkeys(b["repository"] for b in blocks if b["repository"])):
        if [b for b in blocks if b["repository"] == repository][-1]["kind"] != "checkpoint":
            errors.append("[repository] the last task of %s has no checkpoint of that repository after it" % repository)


def guard(tasks_dir, issue):
    """Whether <specs> may be written: none, done, same-issue, or other-work-open (stop and ask).
    The open work is the unticked tasks and checkpoints of <specs>/todo.md; with no todo, every
    task block of <specs>/plan.md is open."""
    plan_path, todo_path = os.path.join(tasks_dir, "plan.md"), os.path.join(tasks_dir, "todo.md")
    plan_text = read(plan_path) if os.path.isfile(plan_path) else None
    todo_text = read(todo_path) if os.path.isfile(todo_path) else None
    if plan_text is None and todo_text is None:
        return {"state": "none", "open": 0}
    if todo_text is not None:
        open_items = len(tasklist.open_items(tasklist.parse_todo(todo_text)["items"]))
    else:
        open_items = len([b for b in tasklist.parse_plan(plan_text)["blocks"] if b["kind"] == "task"])
    owner = tasklist.parse_plan(plan_text)["issue"] if plan_text is not None else None
    if owner == issue:
        return {"state": "same-issue", "open": open_items, "issue": owner}
    if open_items == 0:
        return {"state": "done", "open": 0, "issue": owner}
    return {"state": "other-work-open", "open": open_items, "issue": owner}


def check(args):
    errors, warnings = [], []
    plan_path, todo_path = os.path.join(args.tasks, "plan.md"), os.path.join(args.tasks, "todo.md")
    for p in (plan_path, todo_path):
        if not os.path.isfile(p):
            return {"ok": False, "errors": ["[plan-parts] %s is missing" % p], "warnings": []}
    plan_text, todo_text = read(plan_path), read(todo_path)
    head = [l.strip() for l in plan_text.splitlines() if l.strip() and not l.startswith("# ")][:5]
    source = places.path("product")
    # the model of a product: its own folder, or the single model of the layout before #1137
    named = r"%s(?:/[a-z0-9][a-z0-9-]*)?" % re.escape(places.top("product"))
    if not any(re.match(r"^Source spec:\s*`?%s/?`?\s*$" % named, l) for l in head):
        errors.append("[plan-head] %s does not start with 'Source spec: %s/'" % (plan_path, source))
    if not any(re.match(r"^Issue:\s*%s\b" % issue_id.shown(args.issue), l) for l in head):
        errors.append("[plan-head] %s does not start with 'Issue: %s'" % (plan_path, issue_id.shown(args.issue)))
    for part in PLAN_SECTIONS:
        if not re.search(r"^##\s+%s" % re.escape(part), plan_text, re.M | re.I):
            errors.append("[plan-parts] %s has no '## %s' section" % (plan_path, part))

    stages = live_ids(args.product)
    scope = plan_features(plan_text)
    for fid in scope or []:
        if fid not in stages:
            errors.append("[scope] the plan names %s, which %s/_index.yaml does not have" % (fid, args.product))
        elif stages[fid] in LIVE_OFF:
            errors.append("[scope] the plan names %s, which is %s" % (fid, stages[fid]))
    all_live = criteria(args.product)
    plan = {f: v for f, v in all_live.items() if scope is None or f in scope}
    for fid in sorted(set(all_live) - set(plan)):
        warnings.append("[scope] %s is live but not planned here" % fid)
    wanted = {i for f in plan.values() for i in f["ids"]}
    known = {i for f in all_live.values() for i in f["ids"]}

    items = plan_items(plan_text)
    tasks = [i for i in items if i["kind"] == "task"]
    if not tasks:
        errors.append("[plan-parts] %s holds no '## Task <n>: <title>' block" % plan_path)
    joined = tasklist.join(tasklist.parse_plan(plan_text), tasklist.parse_todo(todo_text))
    for m in joined["mismatches"]:
        errors.append("[todo] %s" % m)
    if tasks and not joined["items"]:
        errors.append("[todo] %s lists no '- [ ] Task <n>: <title>' line" % todo_path)
    check_repositories(tasklist.parse_plan(plan_text)["blocks"], errors)
    covered = check_tasks(tasks, items, wanted, known, to_set_up(args.constraints), errors, warnings,
                           feature_count=len(plan))

    if args.eval:
        if not os.path.isdir(args.eval):
            errors.append("[eval] the eval folder %s does not exist" % args.eval)
        else:
            check_eval(args.eval, plan, step_patterns(args.steps), errors, warnings, depths.load(args.depth_file))
    check_eval_place(args.tasks, args.eval, errors)
    if args.snapshot:
        compare(args.snapshot, errors)
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "summary": {"tasks": len(tasks), "checkpoints": len(items) - len(tasks),
                        "ids": len(wanted), "covered": len(wanted & covered)}}


def run_places(issue_dir):
    """(the snapshot of the run, its working folder) of an issue's folder."""
    return (os.path.join(places.path("checkpoint", issue_dir=issue_dir), "shape-work-snapshot.json"),
            os.path.join(places.path("context", issue_dir=issue_dir), "shape-work"))


def issue_number(issue_dir):
    name = os.path.basename(os.path.normpath(issue_dir))
    if issue_id.of_folder(name) is None:
        raise SystemExit(json.dumps({"ok": False, "errors": ["[issue] %s is no issue's folder: the plan needs the issue's number" % issue_dir]}))
    return issue_id.of_folder(name)


def save(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")


def begin(issue_dir):
    """What a run starts from: the product model and the design are there, and their fingerprint proves the run changed neither."""
    if not os.path.isfile(os.path.join(places.path("product"), "README.md")):
        return {"ok": False, "plain": "There is no product model yet, so there is nothing to plan. /specify-product comes first."}
    if not os.path.isfile(places.path("design")):
        return {"ok": False, "plain": "There is no technical design yet, so there is nothing to plan from. /design-tech comes first."}
    paths = [p for p in (places.path(w) for w in ("product", "ux", "arch")) if os.path.exists(p)]
    save(run_places(issue_dir)[0], {"paths": paths, "files": fingerprint(paths)})
    return {"ok": True}


def eval_steps(eval_dir):
    """The step libraries the eval was written with: the copies beside it, never those it could choose from."""
    return sorted(os.path.join(eval_dir, n) for n in os.listdir(eval_dir) if re.match(r"steps-[\w-]+\.ya?ml$", n)) if os.path.isdir(eval_dir) else []


def held_depth(issue_dir):
    """The run's depth.json, when the run has one."""
    path = os.path.join(run_places(issue_dir)[1], "depth.json")
    return path if os.path.isfile(path) else None


def check_hidden_eval(issue_dir, depth_file=None):
    """[eval] alone, for the features the plan names: what the eval engineer runs, and what shape-work's script runs after it."""
    issue, errors, warnings = issue_number(issue_dir), [], []
    tasks_dir, eval_dir = places.path("specs", issue_dir=issue_dir), places.path("eval", issue_dir=issue_dir)
    plan_path = os.path.join(tasks_dir, "plan.md")
    scope = plan_features(read(plan_path)) if os.path.isfile(plan_path) else None
    plan = {f: v for f, v in criteria(places.path("product")).items() if scope is None or f in scope}
    if not os.path.isdir(eval_dir):
        errors.append("[eval] the eval folder %s does not exist" % eval_dir)
    else:
        check_eval(eval_dir, plan, step_patterns(eval_steps(eval_dir)), errors, warnings, depths.load(depth_file or held_depth(issue_dir)))
    check_eval_place(tasks_dir, eval_dir, errors)
    return {"ok": not errors, "errors": errors, "warnings": warnings, "issue": issue}


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("begin")
    b.add_argument("--issue-dir", required=True)
    e = sub.add_parser("check-eval")
    e.add_argument("--issue-dir", required=True)
    e.add_argument("--depth-file")
    c = sub.add_parser("criteria")
    c.add_argument("--product")
    c.add_argument("--features")
    g = sub.add_parser("guard")
    g.add_argument("--tasks")
    g.add_argument("--issue", type=issue_id.argument, required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--out", required=True)
    s.add_argument("--paths", nargs="+")
    k = sub.add_parser("check")
    k.add_argument("--product")
    k.add_argument("--tasks")
    k.add_argument("--issue", type=issue_id.argument)
    k.add_argument("--issue-dir")
    k.add_argument("--constraints")
    k.add_argument("--eval")
    k.add_argument("--steps", nargs="*")
    k.add_argument("--snapshot")
    k.add_argument("--depth-file")
    args = ap.parse_args(argv[1:])
    if args.cmd in ("begin", "check-eval"):
        result = begin(args.issue_dir) if args.cmd == "begin" else check_hidden_eval(args.issue_dir, args.depth_file)
        if args.cmd == "check-eval":
            save(os.path.join(run_places(args.issue_dir)[1], "eval-check.json"), result)
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    if args.cmd == "check" and args.issue_dir:
        args.issue = issue_number(args.issue_dir)
        args.tasks = args.tasks or places.path("specs", issue_dir=args.issue_dir)
        snapshot = run_places(args.issue_dir)[0]
        args.snapshot = args.snapshot or (snapshot if os.path.isfile(snapshot) else None)
    if args.cmd in ("guard", "check") and args.issue is None:
        ap.error("--issue or --issue-dir is needed")
    # a folder left out is its place (places.py)
    if getattr(args, "product", "") is None:
        args.product = places.path("product")
    if getattr(args, "tasks", "") is None:
        args.tasks = places.path("specs", issue=args.issue)
    if getattr(args, "constraints", "") is None:
        args.constraints = places.path("constraints")
    if getattr(args, "paths", "") is None:
        args.paths = [places.path(w) for w in ("product", "ux", "arch")]

    if args.cmd == "criteria":
        wanted = [f for f in args.features.split(",") if f] if args.features else None
        print(json.dumps(criteria(args.product, wanted), indent=2))
        return 0
    if args.cmd == "guard":
        result = guard(args.tasks, args.issue)
        print(json.dumps(result))
        return 0 if result["state"] != "other-work-open" else 3
    if args.cmd == "snapshot":
        paths = [p for p in args.paths if os.path.exists(p)]
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump({"paths": paths, "files": fingerprint(paths)}, fh, indent=1)
        print(json.dumps({"ok": True, "paths": paths}))
        return 0
    try:
        result = check(args)
    except depths.BadDepth as exc:
        result = {"ok": False, "errors": ["[depth] %s" % exc], "warnings": []}
    if args.issue_dir:
        save(os.path.join(run_places(args.issue_dir)[1], "check.json"), result)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
