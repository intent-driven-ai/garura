#!/usr/bin/env python3
"""Write the brief an agent starts from, and refuse anything that agent must never receive.

Usage:
    python3 agent_brief.py --agent <name> --run <W> [--for "<what it is for>"]
                           [--input <label>=<path> ...] [--text <file> ...] [--say "<words>" ...]
                           [--plain <a check's JSON answer>]
                           [--task <id> --plan tasks/plan.md] [--base <commit>]
                           [--limits agent_limits.yaml]
    python3 agent_brief.py --check <brief>

A command never writes an agent's instructions by hand. It names the inputs, this script checks
each one against the agent's limits (agent_limits.yaml, beside this file: the agent's "Never
receives" list as paths), and the command then gives the agent one sentence and nothing else:
    Read <brief> and do what it says.

--run     the command's working folder, <I>/context/<command>; the brief goes to
          <W>/briefs/<agent>-<n>.md, the next free number
--input   a file or folder the agent works from, with what it is. It must exist. Refused when a
          limit names it, or when it is a folder that holds something a limit names
--text    a file whose words go into the brief as they are: the request, the review questions
--say     a short request or fact given on the command line
--plain   the "plain" line of a check's saved JSON answer: what still fails, in the product's words
--task    the task's block of the plan, copied into the brief. For an agent that must not know
          the tests, each test path in the block is replaced by "[a test file]"
--base    for an agent that must not see the code written since <commit> (the test writer): every
          file changed since then, tests, product/, design/ and tasks/ left out, is named in the
          brief as never to open, and refused as an input
Words from --text, --say and --plain are refused too when they name a path the agent must never open.

At the light depth one builder agent writes the failing test and the code. That is not asked for
here: when <W>/depth.json (depth.py) says the task, or the defect of fix-work, is light, the brief of
an agent with "light" limits is written by those limits and says "Depth: light". run_check.py checks
that depth.py still says so.

The brief carries a hash of itself, so a brief written or changed by hand is found by
run_check.py. --check reads one brief again: its hash, and its inputs against the limits.

It prints one line of JSON. Exit 0 written: {"ok": true, "brief": ..., "prompt": "Read ..."};
exit 1 refused: {"ok": false, "refused": [{"what", "why"}]}; exit 2 an unknown agent, or limits
that cannot be read.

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
import tasks as tasklist  # noqa: E402

LIMITS = os.path.join(HERE, "agent_limits.yaml")
HASH = re.compile(r"^Hash: sha256:([0-9a-f]{64})\n", re.M)
NOT_CODE = (".garura/", ".claude/", "product/", "design/", "tasks/", "docs/")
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


class Limits:
    """One agent's limits. `denied` holds paths refused for one brief only."""

    def __init__(self, agent, data, root=".", denied=(), light=False):
        if agent not in (data.get("agents") or {}):
            raise BadLimits("the agent %s has no entry in agent_limits.yaml; add its Never receives list there" % agent)
        entry = data["agents"][agent] or {}
        self.light = light and bool(entry.get("light"))
        entry = entry["light"] if self.light else entry
        self.agent, self.root = agent, os.path.realpath(root)
        self.kinds = entry.get("never") or []
        self.says = {}
        self.paths, self.commands = [], []
        for kind in self.kinds:
            k = (data.get("kinds") or {}).get(kind)
            if not k:
                raise BadLimits("%s names the kind %s, which agent_limits.yaml does not hold" % (agent, kind))
            self.says[kind] = k["says"]
            self.paths += [(to_regex(p), p.startswith("~/"), kind) for p in k.get("paths") or []]
            self.commands += [(re.compile(c), kind) for c in k.get("commands") or []]
        self.may_open = [to_regex(p) for p in entry.get("may_open") or []]
        self.denied = [self.relative(d) for d in denied]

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
        if any(p.match(rel) for p in self.may_open):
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
    for args in (["diff", "--name-only", base], ["ls-files", "--others", "--exclude-standard"]):
        p = subprocess.run(["git", "-C", root] + args, capture_output=True, text=True)
        if p.returncode != 0:
            raise BadLimits("git cannot list what changed since %s: %s" % (base, p.stderr.strip()))
        out += p.stdout.splitlines()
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


def digest(text):
    return hashlib.sha256(HASH.sub("", text, count=1).encode("utf-8")).hexdigest()


def compose(agent, number, limits, inputs, words, purpose):
    lines = ["# Brief: %s %d" % (agent, number), "", "Agent: %s" % agent]
    if purpose:
        lines.append("For: %s" % purpose)
    if limits.light:
        lines.append("Depth: light")
    lines += ["", "## What you receive", ""]
    lines += ["- %s: `%s`" % (label, path) for label, path in inputs] or ["Only what this brief says."]
    lines += ["", "## What to do", ""]
    lines += ["\n\n".join(w.strip() for w in words) or "Do the work your agent file describes, on what you received."]
    lines += ["", "## Never open", "",
              "Open nothing below, and leave it out of every search you run over the project. If any of it",
              "reaches you, say so in one line and do not use it.", ""]
    lines += ["- %s" % limits.says[k] for k in limits.kinds]
    lines += ["- written since the tests were asked for: `%s`" % d for d in limits.denied]
    text = "\n".join(lines) + "\n"
    return text.replace("\n\nAgent: ", "\n\nHash: sha256:%s\nAgent: " % digest(text), 1)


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


def is_light(run, task=None):
    """Does depth.py say the work of this brief is light?"""
    path = os.path.join(run, "depth.json")
    if not os.path.exists(path):
        return False
    decided = depths.load(path)
    part = task or (depths.DEFECT if decided.get("command") == "fix-work" else None)
    return part is not None and depths.of(decided, part) == "light"


def write_brief(args, root="."):
    data = read_limits(args.limits)
    denied = []
    if args.base:
        denied = [f for f in changed_since(root, args.base) if not is_test(f, data)]
    limits = Limits(args.agent, data, root, denied, is_light(args.run, args.task))
    inputs = []
    for pair in args.input or []:
        label, eq, path = pair.partition("=")
        if not eq or not path.strip():
            raise BadLimits("--input is <label>=<path>; got %r" % pair)
        inputs.append((label.strip(), path.strip()))
    words = [tasklist.read(t) for t in args.text or []] + list(args.say or [])
    if args.plain:
        with open(args.plain, encoding="utf-8") as fh:
            words.append("What the check says now:\n\n" + str(json.load(fh)["plain"]))
    purpose = args.purpose
    if args.task:
        words.insert(0, "The task:\n\n" + task_block(args.plan, args.task, limits))
        purpose = purpose or "task %s" % args.task
    refused = refusals(limits, inputs, words)
    if refused:
        return {"ok": False, "refused": refused,
                "plain": "No brief was written: " + "; ".join("%s (%s)" % (r["what"], r["why"]) for r in refused)}
    folder = os.path.join(args.run, "briefs")
    os.makedirs(folder, exist_ok=True)
    numbers = [int(m.group(1)) for m in (re.match(r"%s-(\d+)\.md$" % re.escape(args.agent), f)
                                         for f in os.listdir(folder)) if m]
    number = max(numbers, default=0) + 1
    path = os.path.join(folder, "%s-%d.md" % (args.agent, number))
    with open(path, "x", encoding="utf-8") as fh:
        fh.write(compose(args.agent, number, limits, inputs, words, purpose))
    return {"ok": True, "brief": path, "prompt": "Read %s and do what it says." % path}


def read_brief(path, limits_path=LIMITS, root="."):
    """One brief, read again: {"agent", "for", "text", "limits", "problems"}."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    found = HASH.search(text)
    problems = []
    if not found or found.group(1) != digest(text):
        problems.append("the brief was not written by agent_brief.py, or was changed after")
    agent = re.search(r"^Agent: (\S+)$", text, re.M)
    purpose = re.search(r"^For: (.*)$", text, re.M)
    out = {"path": path, "agent": agent.group(1) if agent else None,
           "for": purpose.group(1).strip() if purpose else None, "text": text, "limits": None, "light": False,
           "problems": problems}
    if not agent:
        return out
    received = text.partition("## What you receive\n")[2].partition("\n## What to do\n")[0]
    never = text.rpartition("\n## Never open\n")[2]
    denied = re.findall(r"^- written since the tests were asked for: `(.*)`$", never, re.M)
    out["limits"] = limits = Limits(
        agent.group(1), read_limits(limits_path), root, denied, bool(re.search(r"^Depth: light$", text, re.M)))
    out["light"] = limits.light
    for item in re.findall(r"^- .*?: `(.*)`$", received, re.M):
        reason = limits.why(item)
        if reason:
            problems.append("it hands over %s: %s never receives %s" % (item, limits.agent, reason))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="Write an agent's brief and refuse what it must never receive.")
    p.add_argument("--agent")
    p.add_argument("--run")
    p.add_argument("--for", dest="purpose")
    p.add_argument("--input", action="append")
    p.add_argument("--text", action="append")
    p.add_argument("--say", action="append")
    p.add_argument("--plain")
    p.add_argument("--task")
    p.add_argument("--plan", default=tasklist.PLAN)
    p.add_argument("--base")
    p.add_argument("--check")
    p.add_argument("--limits", default=LIMITS)
    args = p.parse_args(argv)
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
