#!/usr/bin/env python3
"""Write the brief an agent starts from, and refuse anything that agent must never receive.

Usage:
    python3 agent_brief.py --agent <name> --job <name> --run <W> [--task <id> --plan <specs>/plan.md]
                           [--input <label>=<path> ...] [--text <file> ...] [--say "<words>" ...]
                           [--plain <a check's JSON answer>] [--base <commit>]
                           [--limits agent_limits.yaml] [--manifest reference/run.yaml]
    python3 agent_brief.py --check <brief>

A command never writes an agent's instructions by hand. It names the inputs, this script checks
each one against the agent's limits (agent_limits.yaml, beside this file: the agent's "Never
receives" list as paths), and the command then gives the agent one sentence and nothing else:
    Read <brief> and do what it says.

--run     the command's working folder, <I>/context/<command>. The brief goes beside it, to
          <I>/context/briefs/<command>/<agent>-<n>.md, the next free number: an agent may open its own
          brief, and nothing else under <I>/context/
--job     what the brief is for: one of the names under `jobs` in the command's reference/run.yaml
--task    the task's number; its block of the plan (--plan, else the issue's <specs>/plan.md) is copied into the brief. For an agent that must
          not know the tests, each test path in the block is replaced by "[a test file]"
--input   a file or folder the agent works from, with what it is. It must exist. Refused when a
          limit names it, or when it is a folder that holds something a limit names
--text    a file whose words go into the brief as they are: the request, the review questions
--say     a short request or fact given on the command line
--plain   the "plain" line of a check's saved JSON answer: what still fails, in the product's words
--base    for an agent that must not see the code written since <commit> (the test writer): every
          file changed since then, tests and Garura's own places left out, is named in the
          brief as never to open, and refused as an input
Words from --text, --say and --plain are refused too when they name a path the agent must never open.

In a command whose roles collect their own context (no `context` list in its manifest) the brief says how the
agent learns what it must know and how it hands its work in (handoff.py), the same words for every role.

Else the brief also lists the practice pages gathered for that agent in this run (gather.py): the copies
whose `for` in gather.json names it, and no other. It may open those and nothing else of the working
folder. When the command's manifest has a page for the agent and none was gathered, no brief is written.

Beside each brief this script writes its label, <agent>-<n>.json: the agent, the job, the task, the
round (how many briefs this run wrote for that agent, job and task), the depth, the inputs, the texts,
the practice pages and the files kept back, with a hash over the label and the brief. run_check.py reads the label and
never the brief's words, so the words can say anything; a brief or a label written or changed by hand
is found by the hash. --check reads one brief again: its hash, and its inputs against the limits.

A job can name the setting it waits for. Where one builder writes the tests and the code (checks.test-writer
is `same`), a brief for the separate test writer or builder is refused, and so is one for a fresh-eyes review
that is off. A job can have limits of its own in agent_limits.yaml (`jobs`), and the brief follows them. When the fresh-eyes review reads only what is risky, this script narrows each input to the
files of those features and what they touch, and adds the words that say so. The fresh-eyes reviewer gets the sources
of the screens, never the HTML a script drew from them.

The brief of the job that writes a task's tests (`test-engineer` job `tests`, `code-builder` job `tests-and-code`) carries
`test_level`, checks.test-level for the task from depth.json, in its label and in its words (build-work S11).

It also prints `effort`, how hard the agent thinks, and the command passes it as the Agent tool's `effort`: for a
reviewer or an auditor it follows checks.reviewer-thinking, for every other agent it is the `effort:` of its own file. The environment variable
CLAUDE_CODE_EFFORT_LEVEL wins over it in Claude Code, and `note` says so when it is set.

It prints one line of JSON. Exit 0 written: {"ok": true, "brief": ..., "prompt": "Read ...", "effort": "low"};
exit 1 refused: {"ok": false, "refused": [{"what", "why"}]}; exit 2 an unknown agent or job, or
limits that cannot be read.

Python 3 with PyYAML.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import depth as depths  # noqa: E402
import gather  # noqa: E402
import git_plain  # noqa: E402
import handoff  # noqa: E402
import places  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402

LIMITS = os.path.join(HERE, "agent_limits.yaml")
NOT_CODE = (".garura/", ".claude/", "docs/")
PATH_IN_WORDS = re.compile(r"(?:~|\.{1,2})?/?[\w.@<>*-]+(?:/[\w.@<>*-]+)+/?|[\w-]+\.[A-Za-z][\w.]{0,9}\b")


class BadLimits(Exception):
    pass


# --- the limits --------------------------------------------------------------------------------

def to_regex(pattern):
    """A path pattern as a regular expression; "a/**" also matches the folder "a" itself."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out, i = out + "(?:/.*)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile("^%s$" % out)


OF_REPOSITORY = re.compile(r"(/context/(?:briefs/)?[a-z]+-[a-z]+)@[a-z0-9-]+(?=/|$)")


class Limits:
    """One agent's limits. `denied` holds paths refused for one brief only, `pages` the copies of the
    practice pages that one brief lists."""

    def __init__(self, agent, data, root=".", denied=(), pages=(), job=None):
        if agent not in (data.get("agents") or {}):
            raise BadLimits("the agent %s has no entry in agent_limits.yaml; add its Never receives list there" % agent)
        entry = data["agents"][agent] or {}
        own = (entry.get("jobs") or {}).get(job) or {}  # a job with limits of its own: its `never`, and more it may open
        entry = dict(entry, never=own.get("never", entry.get("never")), may_open=(entry.get("may_open") or []) + (own.get("may_open") or []))
        self.agent, self.root = agent, os.path.realpath(root)
        self.kinds = entry.get("never") or []
        self.says = {}
        self.paths, self.commands = [], []
        for kind in self.kinds:
            k = (data.get("kinds") or {}).get(kind)
            if not k:
                raise BadLimits("%s names the kind %s, which agent_limits.yaml does not hold" % (agent, kind))
            self.says[kind] = k["says"]
            self.paths += [(to_regex(places.pattern(p, root)), p.startswith("~/"), kind) for p in k.get("paths") or []]
            self.commands += [(re.compile(c), kind) for c in k.get("commands") or []]
        self.may_open_paths = entry.get("may_open") or []
        self.may_open = [to_regex(places.pattern(p, root)) for p in entry.get("may_open") or []]
        # what this run wrote for this agent alone: the answers, the findings or the result of a check it starts from
        self.may_open.append(to_regex(places.pattern("<issues>/*/<context>/*/to-%s-*.json" % agent, root)))
        # and the handoff an agent of its own role wrote when it stopped in the middle of its job (handoff.py)
        self.may_open.append(to_regex(places.pattern("<issues>/*/<context>/*/%s/handoff.md" % agent, root)))
        self.denied = [self.relative(d) for d in denied]
        page = to_regex(places.pattern("<issues>/*/<context>/*/pages/**", root))
        self.pages = [p for p in (self.relative(p) for p in pages) if page.match(p)]

    def relative(self, path, cwd=None):
        """The path from the project's root; "~/..." or an absolute path when it is outside."""
        path = os.path.expanduser(str(path).strip())
        full = path if os.path.isabs(path) else os.path.join(cwd or self.root, path)
        full = os.path.realpath(full)
        if full == self.root:
            return "."
        if full.startswith(self.root + os.sep):
            return full[len(self.root) + 1:]
        home = os.path.realpath(os.path.expanduser("~"))
        return "~" + full[len(home):] if full.startswith(home + os.sep) else full

    def why(self, path, cwd=None):
        """The reason the agent must not have the path, in plain words, or None."""
        rel = self.relative(path, cwd)
        if rel in self.denied:
            return "the code written since the tests were asked for"
        named, rel = rel, OF_REPOSITORY.sub(r"\1", rel)  # a limit names the command's folder, whichever repository it is for
        if named in self.pages or any(p.match(rel) for p in self.may_open):
            return None
        if rel.startswith(".claude/"):
            return None  # the installed commands, skills and agents are no one's work
        outside = rel.startswith("~") or os.path.isabs(rel)
        for pattern, is_outside, kind in self.paths:
            if outside == is_outside and pattern.match(rel):
                return self.says[kind]
        return None

    def why_command(self, command):
        for pattern, kind in self.commands:
            if pattern.search(command):
                return self.says[kind]
        return None

    def why_folder(self, path):
        """(file, reason) for the first thing in a folder the agent must not have."""
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__"))
            for name in sorted(files) + dirs:
                reason = self.why(os.path.join(root, name))
                if reason:
                    return self.relative(os.path.join(root, name)), reason
        return None


def read_limits(path=LIMITS):
    try:
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except (OSError, yaml.YAMLError) as exc:
        raise BadLimits("the agents' limits cannot be read: %s" % exc) from exc
    if not isinstance(data, dict) or not data.get("agents"):
        raise BadLimits("%s holds no agents" % path)
    return data


def paths_in(words):
    return [m.group(0).rstrip(".") for m in PATH_IN_WORDS.finditer(words) if "://" not in m.group(0)]


# --- the brief ---------------------------------------------------------------------------------

def changed_since(root, base):
    """The project's own code files changed since a commit, untracked ones included."""
    out = []
    for args in (["diff", "--name-only", "--no-renames", "-z", base], ["ls-files", "-z", "--others", "--exclude-standard"]):
        p = subprocess.run(["git", "-C", root] + args, capture_output=True, text=True)
        if p.returncode != 0:
            raise BadLimits("git cannot list what changed since %s: %s" % (base, p.stderr.strip()))
        out += git_plain.names(p.stdout)
    return sorted({f for f in out if f and not f.startswith(NOT_CODE)})


def is_test(path, data):
    return any(to_regex(p).match(path) for p in data["kinds"]["tests"]["paths"])


def task_block(plan_path, task, limits):
    plan = tasklist.parse_plan(tasklist.read(plan_path))
    block = next((b for b in plan["blocks"] if b["id"] == str(task)), None)
    if block is None:
        raise BadLimits("%s holds no block for task %s" % (plan_path, task))

    def hide(m):
        return "[a test file]" if limits.why(m.group(0)) else m.group(0)
    return PATH_IN_WORDS.sub(hide, block["section"]).strip()


def digest(label, text):
    """The hash over a brief and its label."""
    told = json.dumps({k: v for k, v in label.items() if k != "hash"}, sort_keys=True)
    return hashlib.sha256((told + "\n" + text).encode("utf-8")).hexdigest()


def text_hash(words):
    return hashlib.sha256(words.strip().encode("utf-8")).hexdigest()


def folder_of(run):
    """The folder of a command's briefs, from its working folder <I>/context/<command>."""
    context, command = os.path.split(os.path.normpath(run))
    issue, name = os.path.split(context)
    if name != "context" or not command:
        raise BadLimits("--run is the command's working folder, <I>/context/<command>; got %s" % run)
    return os.path.join(context, places.INSIDE["briefs"][1], command)


def label_of(brief):
    return os.path.splitext(brief)[0] + ".json"


def jobs_in(manifest):
    """{job: {"agents": [...], "task": bool, "when": {setting, is} or None}} of a command's manifest."""
    jobs = manifest.get("jobs") if isinstance(manifest, dict) else None
    out = {}
    for name, job in (jobs or {}).items():
        job = job if isinstance(job, dict) else {"agent": job}
        agents = job.get("agent") or []
        out[name] = {"agents": agents if isinstance(agents, list) else [agents], "task": bool(job.get("task")),
                     "when": job.get("when")}
    return out


def read_job(args):
    """The job a brief is for, as the command's manifest holds it, with `reads`: does the manifest have
    a practice page for the agent?"""
    path = args.manifest or os.path.join(HERE, "..", where.command_of(os.path.basename(os.path.normpath(args.run)))[0], "reference", "run.yaml")
    try:
        with open(path, encoding="utf-8") as fh:
            manifest = places.fill_all(yaml.safe_load(fh), ".", issue_of(args.run))
        jobs, block = jobs_in(manifest), gather.block_of(manifest)
    except (OSError, yaml.YAMLError) as exc:
        raise BadLimits("the command's manifest cannot be read: %s" % exc) from exc
    if args.job not in jobs:
        raise BadLimits("%s is not a job of this command; --job is one of: %s" % (args.job or "nothing", ", ".join(jobs)))
    job = dict(jobs[args.job], collects=handoff.asks(manifest), reads=any(args.agent in gather.as_list(e.get("for")) for e in block["must"] + block["may"]))
    if args.agent not in job["agents"]:
        raise BadLimits("the job %s is done by %s, not by %s" % (args.job, " or ".join(job["agents"]), args.agent))
    if job["task"] and not args.task:
        raise BadLimits("the job %s is for one task; name it with --task <id>" % args.job)
    return job


def decision_of(run):
    path = os.path.join(run, "depth.json")
    return depths.load(path) if os.path.exists(path) else None


def not_for_an_agent(job, decided, args):
    """Why this job starts no agent in this run, or None."""
    name = job["when"]["setting"]
    found = depths.value(decided, name, args.task) if args.task else depths.now(decided, name)
    if gather.same(found, job["when"]["is"]):
        return None
    if name == "checks.test-writer":
        return "%s is built by one builder, its tests and its code, in the job tests-and-code (checks.test-writer is %s for it)" % (
            "task %s" % args.task if args.task else "this", found)
    return "%s is %s for this run" % (name, found)


TESTS_JOBS = {("test-engineer", "tests"), ("code-builder", "tests-and-code")}  # the jobs that write a task's tests
LEVEL_SAYS = {"unit": "Test level: unit. A test of an acceptance criterion calls the smallest piece of code DESIGN.md names "
                      "for it (a function, a module, a class); where it names none, the test goes through the product's "
                      "interface and your notes say so. A \"Must never\" test goes through the interface.",
              "interface": "Test level: interface. Every test goes through the product's interface."}


def test_level_of(decided, args):
    """checks.test-level for the task, or None for a job that writes no task's tests."""
    if (args.agent, args.job) not in TESTS_JOBS:
        return None
    name = "checks.test-level"
    return depths.value(decided, name, args.task) if args.task else depths.now(decided, name)


def level_of(decided, task=None):
    """The depth a part is worked at: its own, else the run's."""
    if not decided:
        return "standard"
    return (decided.get("parts") or {}).get(str(task), decided["depth"])


def round_of(folder, run, label):
    """Which brief of this run it is for its agent, job and task."""
    try:
        with open(os.path.join(run, "run.json"), encoding="utf-8") as fh:
            began = json.load(fh).get("started") or 0
    except (OSError, ValueError):
        began = 0
    earlier = 0
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if name.endswith(".json") and os.path.getmtime(path) >= began:
            with open(path, encoding="utf-8") as fh:
                other = json.load(fh)
            earlier += all(other.get(k) == label[k] for k in ("agent", "job", "task"))
    return earlier + 1


def yours(limits, run, root):
    """The files of this command's own working folder that the agent may open although a kind of thing it never gets holds them: a brief that
    only forbids would keep it from the file it has to correct (#1280)."""
    context, command = os.path.split(os.path.normpath(run))
    mine = "<context>/%s/" % OF_REPOSITORY.sub(r"\1", "/context/" + command).rsplit("/", 1)[1]
    paths = [os.path.join(context, command, p.split(mine, 1)[1]) for p in limits.may_open_paths if mine in p]
    return [p for p in paths if p.endswith("**") or "*" not in p and os.path.isfile(os.path.join(root, p))]


def compose(label, number, limits, words, own=()):
    lines = ["# Brief: %s %d" % (label["agent"], number), "",
             "Job: %s%s%s." % (label["job"], " for task %s" % label["task"] if label["task"] else "",
                               "" if label["job"] == "doubt" else ", round %d" % label["round"])]  # a doubter is not told it is the second
    lines += ["", "## Where you work", "", label["where"]] if label.get("where") else []
    lines += ["", "## What you receive", ""]
    lines += ["- %s: `%s`" % (i["is"], i["path"]) for i in label["inputs"]] or ["Only what this brief says."]
    if label.get("collects"):
        lines += ["", "## What you must know, and how you hand in", "", label["collects"]]
    if label["pages"]:
        lines += ["", "## The practice you follow", "",
                  "Read each of these before you start. They are copies made for this run, and they are all the",
                  "context you get: look for no other page, and say so when one you need is not here.", ""]
        lines += ["- `%s`: %s" % (p["path"], p["why"]) for p in label["pages"]]
    lines += ["", "## What to do", ""]
    lines += ["\n\n".join(w.strip() for w in words) or "Do the work your agent file describes, on what you received."]
    lines += ["", "## Never open", "",
              "Open nothing below, and leave it out of every search you run over the project. If any of it",
              "reaches you, say so in one line and do not use it.%s" % (
                  " The pages listed above are yours to open." if label["pages"] else ""), ""]
    lines += ["- %s" % limits.says[k] for k in limits.kinds]
    lines += ["- written since the tests were asked for: `%s`" % d for d in limits.denied]
    lines += ["", "These are yours all the same, to open and, where your job asks for it, to change:", ""] + ["- `%s`" % p for p in own] if own else []
    return "\n".join(lines) + "\n"


def refusals(limits, inputs, words):
    out = []
    for label, path in inputs:
        reason = limits.why(path)
        if reason:
            out.append({"what": path, "why": "%s never receives %s" % (limits.agent, reason)})
        elif not os.path.exists(path if os.path.isabs(path) else os.path.join(limits.root, path)):
            out.append({"what": path, "why": "it does not exist"})
        elif limits.relative(path) != "." and os.path.isdir(os.path.join(limits.root, path)):
            found = limits.why_folder(os.path.join(limits.root, path))
            if found:
                out.append({"what": path, "why": "the folder holds %s, and %s never receives %s" % (
                    found[0], limits.agent, found[1])})
    for text in words:
        for path in dict.fromkeys(paths_in(text)):
            reason = limits.why(path)
            if reason:
                out.append({"what": path, "why": "the words name it, and %s never receives %s" % (limits.agent, reason)})
    return out


def issue_of(run):
    """The issue's folder of a command's working folder <I>/context/<command>."""
    return os.path.dirname(os.path.dirname(os.path.normpath(run)))


def place_of(run, root="."):
    """The home and the code of the command whose working folder this is (where.py)."""
    command, repository = where.command_of(os.path.basename(os.path.normpath(run)))
    if command not in where.WORKS_APART:
        return where.Place(root, root)
    try:
        place = where.of_run(root, issue_of(run), repository, command=command)
        return where.built(place) if command == "validate-work" else place  # what landed is checked in a folder of its own
    except where.Stop as exc:
        raise BadLimits(str(exc)) from exc


def folders_in_words(place):
    """What a brief says when the code is in a repository of its own."""
    if place.whole:
        known = where.entries(where.setting(place.home), place.home)
        return "\n".join(["The code is not in this folder, Garura's home. It is in:"] + ["- %s, at `%s/`" % (n, e["path"]) for n, e in known.items()] + [
            "Read the code there, and change nothing in it: it is the team's own folder. A file of the code is named as it stands in its repository, "
            "such as `src/app.ts`, never with that folder before it. `.garura/` and the paths of this brief are here, in the home."])
    said = ["The code is in a repository of its own, %s, and not in this folder." % place.repository]
    if place.code:
        at = where.seen(place)
        said += ["- What this work reads and checks is in `%s/`. Change nothing there. Run commands in it: `cd %s && <command>`." % (at, at)] if at.endswith(
            where.AT + "landed") else ["- Its copy for this work is `%s/`. Read, change and run the code there and nowhere else: `cd %s && <command>`." % (at, at)]
        said += ["- A file of the code is named as it stands in that repository, such as `src/app.ts`, in what you write and hand in; to open it, "
                 "put the copy's folder before it."]
        said += ["- When the cause or the work turns out to be in another repository, change nothing: say which one, as a point a person must decide."]
    said += ["- `.garura/` and the paths of this brief are in this folder, Garura's home. Put no file of Garura into the code."]
    return "\n".join(said)


def write_brief(args, root="."):
    data = read_limits(args.limits)
    job, decided = read_job(args), decision_of(args.run)
    why = not_for_an_agent(job, decided, args) if job["when"] else None
    if why:
        return {"ok": False, "refused": [{"what": args.job, "why": why}], "plain": "No brief was written: %s." % why}
    # a review of the documents can be of what is risky alone; a doubt is always about one risky piece of work
    only_risky = args.agent == "fresh-eyes-reviewer" and args.job != "doubt" and depths.reads_only_risky(decided)
    folder = folder_of(args.run)
    if job["reads"] and gather.read_list(args.run, root) is None:
        why = "the pages it must read were not gathered; run run_check.py start, then the gatherer"
        return {"ok": False, "refused": [{"what": args.agent, "why": why}], "plain": "No brief was written: %s." % why}
    pages = gather.pages_for(args.run, args.agent, root)
    denied, place = [], place_of(args.run, root)
    if args.base:
        prefix = where.seen(place) + "/" if place.apart else ""
        denied = [prefix + f for f in changed_since(place.code or root, args.base) if not is_test(f, data)]
    limits = Limits(args.agent, data, root, denied, [p for p, _ in pages], args.job)
    inputs = []
    for pair in args.input or []:
        label, eq, path = pair.partition("=")
        path = places.fill(path, root, issue_of(args.run))
        if not eq or not path.strip():
            raise BadLimits("--input is <label>=<path>; got %r" % pair)
        paths = depths.narrow(decided, path.strip(), root) if only_risky else [path.strip()]
        if args.agent == "fresh-eyes-reviewer":
            paths = [p for path_ in paths for p in depths.without_html(path_, root)]
        inputs += [(label.strip(), p) for p in paths]
    texts = [(t, tasklist.read(t)) for t in args.text or []]
    words = [text for _, text in texts] + list(args.say or []) + ([depths.say_only(decided)] if only_risky else [])
    test_level = test_level_of(decided, args)
    if test_level:
        words.append(LEVEL_SAYS[test_level])
    if args.plain:
        with open(args.plain, encoding="utf-8") as fh:
            words.append("What the check says now:\n\n" + str(json.load(fh)["plain"]))
    if args.task:
        plan = args.plan or tasklist.plan_of(root, issue_dir=issue_of(args.run))
        words.insert(0, "The task:\n\n" + task_block(os.path.join(root, plan), args.task, limits))
    refused = refusals(limits, inputs, words)
    if refused:
        return {"ok": False, "refused": refused,
                "plain": "No brief was written: " + "; ".join("%s (%s)" % (r["what"], r["why"]) for r in refused)}
    os.makedirs(folder, exist_ok=True)
    numbers = [int(m.group(1)) for m in (re.match(r"%s-(\d+)\.md$" % re.escape(args.agent), f)
                                         for f in os.listdir(folder)) if m]
    number = max(numbers, default=0) + 1
    path = os.path.join(folder, "%s-%d.md" % (args.agent, number))
    label = {"agent": args.agent, "job": args.job, "task": str(args.task) if args.task else None, "round": None,
             "depth": level_of(decided, args.task), "inputs": [{"is": what, "path": p} for what, p in inputs],
             "texts": [{"path": t, "hash": text_hash(text)} for t, text in texts], "pages": [{"path": p, "why": why} for p, why in pages],
             "kept_back": limits.denied}
    if test_level:
        label["test_level"] = test_level
    if job["collects"]:
        import run_check
        context, command = os.path.split(os.path.normpath(args.run))
        command, code = where.command_of(command)
        label["collects"] = handoff.words(run_check.Run(command, os.path.dirname(context), root, args.manifest, code), args.agent, args.job)
        # its own brief goes into the line it hands in with: two agents of one role at once are told apart by it
        label["collects"] = label["collects"].replace(" --role %s <<'JSON'" % args.agent, " --role %s --brief %s <<'JSON'" % (args.agent, path))
    label["round"] = round_of(folder, args.run, label)
    if place.apart or place.whole:
        label["where"] = folders_in_words(place)
    text = compose(label, number, limits, words, yours(limits, args.run, root))
    label["hash"] = digest(label, text)
    with open(path, "x", encoding="utf-8") as fh:
        fh.write(text)
    with open(label_of(path), "w", encoding="utf-8") as fh:
        json.dump(label, fh, indent=1)
        fh.write("\n")
    out = {"ok": True, "brief": path, "prompt": "Read %s and do what it says." % path}
    think = depths.effort(decided, args.agent, only_risky or args.job == "doubt" or any("/inputs/risky" in p for _, p in inputs)) or own_effort(args.agent)
    if think:
        out["effort"] = think
        forced = os.environ.get("CLAUDE_CODE_EFFORT_LEVEL", "")
        if forced and forced not in (think, "auto", "unset"):
            out["note"] = "CLAUDE_CODE_EFFORT_LEVEL is %s in this session, and Claude Code uses it instead of %s." % (forced, think)
    return out


def own_effort(agent):
    """The `effort:` of an agent's own front matter, for an agent that reviews nothing; None when it says none."""
    try:
        with open(os.path.join(HERE, "..", "..", "agents", agent + ".md"), encoding="utf-8") as fh:
            head = fh.read().split("\n---", 1)[0]
    except OSError:
        return None
    found = re.search(r"(?m)^effort:\s*(low|medium|high|xhigh|max)\s*$", head)
    return found[1] if found else None


def read_brief(path, limits_path=LIMITS, root="."):
    """One brief, read again by its label: the label's fields, with "path", "limits" and "problems"."""
    out = {"path": path, "agent": None, "job": None, "task": None, "texts": [], "limits": None, "problems": []}
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    try:
        with open(label_of(path), encoding="utf-8") as fh:
            label = json.load(fh)
    except (OSError, ValueError):
        label = None
    if not isinstance(label, dict) or label.get("hash") != digest(label, text):
        out["problems"].append("the brief was not written by agent_brief.py, or was changed after")
    if not isinstance(label, dict) or not label.get("agent"):
        return out
    out.update(label)
    out["limits"] = limits = Limits(label["agent"], read_limits(limits_path), root, label.get("kept_back") or [],
                                    [p["path"] for p in label.get("pages") or []], label.get("job"))
    for item in label.get("inputs") or []:
        reason = limits.why(item["path"])
        if reason:
            out["problems"].append("it hands over %s: %s never receives %s" % (item["path"], limits.agent, reason))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Write an agent's brief and refuse what it must never receive.")
    p.add_argument("--agent")
    p.add_argument("--job")
    p.add_argument("--run")
    p.add_argument("--input", action="append")
    p.add_argument("--text", action="append")
    p.add_argument("--say", action="append")
    p.add_argument("--plain")
    p.add_argument("--task")
    p.add_argument("--plan")
    p.add_argument("--base")
    p.add_argument("--check")
    p.add_argument("--limits", default=LIMITS)
    p.add_argument("--manifest")
    args = where.own_paths(p.parse_args(argv))
    try:
        if args.check:
            brief = read_brief(args.check, args.limits)
            result = {"ok": not brief["problems"], "agent": brief["agent"], "problems": brief["problems"]}
        elif not args.agent or not args.run:
            raise BadLimits("--agent and --run are needed")
        else:
            result = write_brief(args)
    except (BadLimits, depths.BadDepth, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
