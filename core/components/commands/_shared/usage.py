#!/usr/bin/env python3
"""What a run used, by each start of an agent and by the command itself, from the session's own record (#1108).

Usage (from the project's root; <I> is the issue's folder):
    python3 usage.py --command <name> --issue-dir <I>

run_check.py writes it for every command, the older way and the newer one, when a person answers the stop and when the run is
checked, at each value of `evidence` that has such a call. Run it by hand at any time after: the session's record stays. One
file for a command, <checkpoint>/<command>-usage.json, holds each run by the time it started:
    {"runs": {"<start>": {"depth": ..., "starts": [{"who", "job", "brief", "how", "model", "calls", "read", "from_cache", "written", "seconds", "usd",
                                                    "context_usd", "handed_in"}], "total": {...}}}}
    how          started, or woken: the same agent went on with its next brief, with all it had read
    read         tokens the model read that were in no cache (new ones, and the ones it put into a cache)
    from_cache   tokens it read from a cache
    written      tokens it wrote, its thinking included
    usd          what that costs at the list prices of prices.yaml; an estimate, not a bill
    context_usd  what the context tool said its own runs of a model cost, inside this start
    handed_in    the tokens written in the turns that handed the work in (handoff.py hand-in)
    shown        the characters of text that files and commands gave the agent to read
    context      the size of what the agent held at the end of this start: the input of its last call, cached and not
    largest      the largest context of any call of this start, or what a compaction found, whichever is larger
    compacted    how many times Claude Code compacted the conversation in this start (the record marks each one)
    context, largest and compacted are no sums, so the total leaves them out.

Beside it, .garura/project/agent-usage.json keeps, for each agent (by its starts) and each command (by its runs), how many times,
how many compacted, and the average tokens read, from the cache and written and the average largest context: so that a person can
see later which jobs make an agent compact and what each costs on average. It only records; nothing decides by it.

Python 3 with PyYAML.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places  # noqa: E402
import session_reads  # noqa: E402

NUMBERS = ("calls", "read", "from_cache", "written", "seconds", "usd", "context_usd", "handed_in", "shown")


def prices():
    with open(os.path.join(HERE, "prices.yaml"), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def price_of(model, table):
    return next((p for name, p in table.items() if name in (model or "")), None)


def seconds_of(stamp):
    return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def measure(path, since=None, table=None, until=None):
    """The numbers of one conversation, or of a part of it, from a record's file."""
    table, turns, times = table or prices(), {}, []
    out = dict.fromkeys(NUMBERS, 0)
    out.update(compacted=0, largest=0)
    for rec in session_reads.records(path):
        at = rec.get("timestamp")
        if at and (since and at < since or until and at >= until) or session_reads.copied(rec):
            continue  # what Claude Code copied in from the session that started an agent is no part of its work
        times += [seconds_of(at)] if at else []
        if rec.get("type") == "system" and rec.get("subtype") == "compact_boundary":
            out["compacted"] += 1
            out["largest"] = max(out["largest"], (rec.get("compactMetadata") or {}).get("preTokens") or 0)
        for _, text in session_reads.results(rec):
            out["shown"] += len(text)
        message = rec.get("message") or {}
        if rec.get("type") == "assistant" and message.get("usage") and not (message.get("model") or "").startswith("<"):
            turn = turns.setdefault(message.get("id"), {"model": message.get("model"), "hands_in": False})
            turn["usage"] = message["usage"]  # a turn is written in several lines, and the last one has the whole count
            turn["hands_in"] |= any("handoff.py" in json.dumps(c.get("input") or {}) and "hand-in" in json.dumps(c.get("input") or {}) for c in session_reads.calls(rec))
    models = {}
    for turn in turns.values():
        u, price = turn["usage"], price_of(turn["model"], table)
        made = u.get("cache_creation_input_tokens") or 0
        long = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
        new, cached, wrote = u.get("input_tokens") or 0, u.get("cache_read_input_tokens") or 0, u.get("output_tokens") or 0
        out["calls"] += 1
        out["largest"] = max(out["largest"], new + cached + made)
        out["read"] += new + made
        out["from_cache"] += cached
        out["written"] += wrote
        out["handed_in"] += wrote if turn["hands_in"] else 0
        models[turn["model"]] = models.get(turn["model"], 0) + wrote
        if price:
            out["usd"] += (new * price["input"] + (made - long) * price["cache_write"] + long * price["cache_write"] * 1.6 + cached * price["cache_read"] + wrote * price["output"]) / 1e6
        else:
            out["no_price"] = True
    last = list(turns.values())[-1]["usage"] if turns else {}
    out["context"] = sum(last.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    out["seconds"] = round(max(times) - min(times)) if times else 0
    out["usd"] = round(out["usd"], 4)
    return {"model": max(models, key=models.get) if models else None, **out}


def label_of(root, words):
    """(the job of the brief an agent was started from, the brief's name)."""
    found = re.search(r"(\S+/%s/\S+)\.md" % re.escape(places.INSIDE["briefs"][1]), words or "")
    if not found:
        return None, None
    try:
        with open(os.path.join(root, found[1] + ".json"), encoding="utf-8") as fh:
            return json.load(fh).get("job"), os.path.basename(found[1])
    except (OSError, ValueError):
        return None, os.path.basename(found[1])


def asked_for(run):
    """(role, when, US dollars) of each request to the context tool that ran a model, from what the tool keeps for the issue."""
    out = []
    for path in glob.glob(os.path.join(run.root, places.path("asked", run.root, issue_dir=run.dir), "*.json")):
        with open(path, encoding="utf-8") as fh:
            out += [(os.path.basename(path)[:-5], seconds_of(r["at"]), (r.get("cost") or {}).get("usd") or 0) for r in json.load(fh)["asked"]]
    return out


def of_this_run(run, projects, since):
    """The ids of the sessions that did this run: of those the run names, each one kept in the project's own folder of
    sessions, or that worked at the project's root after the run began. A session that only looked at the run from
    elsewhere (a person's other conversation, a script that drove it) is no part of what the run used."""
    projects = projects or session_reads.projects_dir()
    root = os.path.realpath(run.root)
    out = []
    for i in dict.fromkeys(run.data.get("sessions") or []):
        if not i:
            continue
        if os.path.exists(os.path.join(projects, session_reads.folder_of(root), i + ".jsonl")):
            out.append(i)
            continue
        for path in glob.glob(os.path.join(projects, "*", i + ".jsonl")):
            if any(rec.get("timestamp", "") >= since and rec.get("cwd") and os.path.realpath(rec["cwd"]) == root for rec in session_reads.records(path)):
                out.append(i)
                break
    return out


def of_run(run, projects=None):
    """Each start of the run and the command itself, with the whole; None when the session's record cannot be read."""
    since = datetime.datetime.fromtimestamp(run.data["started"], datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    session = session_reads.Session(of_this_run(run, projects, since), run.root, projects, since)
    if not session.found:
        return None
    table = prices()
    starts = [{"who": "the command itself", "job": None, "brief": None, **measure(f, since, table)} for f in session.files]
    spans = []
    for agent in sorted(session.agents, key=lambda a: a.started or ""):
        # an agent that was woken for its next brief did one start after the other in one conversation
        turns = [i for i, words in enumerate(agent.told) if i == 0 or label_of(run.root, words)[1]]
        for n, i in enumerate(turns):
            job, brief = label_of(run.root, agent.told[i])
            since_, until = agent.told_at[i] if n else None, agent.told_at[turns[n + 1]] if n + 1 < len(turns) else None
            starts.append({"who": (agent.type or "an agent").split(":")[-1], "job": job, "brief": brief, "how": "woken" if n else "started", **measure(agent.path, since_, table, until)})
            began = seconds_of(since_ or agent.started) if since_ or agent.started else 0
            spans.append((starts[-1], began, seconds_of(until) if until else float("inf")))
    for s, since_, until in spans:
        s["context_usd"] = round(sum(usd for who, at, usd in asked_for(run) if who == s["who"] and since_ <= at <= until + 1), 4)
    total = {k: round(sum(s[k] for s in starts), 4) for k in NUMBERS}
    total["context_usd"] = round(sum(usd for _, at, usd in asked_for(run) if at + 1 >= run.data["started"]), 4)
    total["seconds"] = sum(s["seconds"] for s in starts if s["who"] == "the command itself")  # the agents work inside that time
    return {"starts": starts, "total": total}


def keep(run, projects=None):
    """Write the run's numbers; returns them in one line, or None."""
    if not run.data.get("started"):
        return None
    try:
        found = of_run(run, projects)
    except (OSError, ValueError, KeyError, yaml.YAMLError):
        return None  # the numbers are for a person who compares; a run never fails for want of them
    if not found:
        return None
    path = os.path.join(run.root, places.path("checkpoint", run.root, issue_dir=run.dir), run.command + "-usage.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        data = {"runs": {}}
    started = datetime.datetime.fromtimestamp(run.data["started"]).isoformat(timespec="seconds")
    data["runs"][started] = {"depth": run.data.get("depth"), "evidence": run.data.get("evidence"), "roles_collect": "context" not in run.manifest(), **found}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    averages(run, data)
    t = found["total"]
    agents = [s for s in found["starts"] if s.get("how")]
    return "%d starts of an agent, %d of them by waking it; %d tokens read, %d from the cache, %d written; about %.2f US dollars and %d seconds: %s" % (
        len(agents), sum(s["how"] == "woken" for s in agents), t["read"], t["from_cache"], t["written"], t["usd"] + t["context_usd"], t["seconds"], os.path.relpath(path, run.root))


AVERAGED = ("read", "from_cache", "written", "largest")


def averages(run, data):
    """Keep this command's runs in the project's one small file, and the counts and averages of every agent and command from them."""
    path = os.path.join(run.root, ".garura", "project", "agent-usage.json")
    try:
        with open(path, encoding="utf-8") as fh:
            kept = json.load(fh)
    except (OSError, ValueError):
        kept = {}
    runs = kept.get("runs") or {}
    for started, r in data["runs"].items():
        runs["%s %s" % (run.command, started)] = [{k: s.get(k, 0) for k in ("who", "job") + AVERAGED + ("compacted",)} for s in r["starts"]]
    groups = {"agents": {}, "commands": {}}
    for key, starts in runs.items():
        for s in starts:
            if s["who"] != "the command itself":
                groups["agents"].setdefault(s["who"], []).append(s)
        whole_run = {k: sum(s[k] for s in starts) for k in ("read", "from_cache", "written", "compacted")}
        groups["commands"].setdefault(key.split(" ", 1)[0], []).append(dict(whole_run, largest=max([s["largest"] for s in starts] or [0])))
    summary = {name: {who: {"times": len(ss), "compacted": sum(1 for s in ss if s["compacted"]),
                            **{"average_" + k: round(sum(s[k] for s in ss) / len(ss)) for k in AVERAGED}} for who, ss in sorted(g.items())}
               for name, g in groups.items()}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({**summary, "runs": runs}, fh, indent=1)
        fh.write("\n")


def main(argv=None):
    import run_check
    p = argparse.ArgumentParser(description="What a run used, by each start of an agent.")
    p.add_argument("--command", required=True)
    p.add_argument("--issue-dir", required=True)
    a = p.parse_args(argv)
    run = run_check.Run(a.command, a.issue_dir)
    line = keep(run)
    print(json.dumps({"ok": bool(line), "plain": line or "The session's record of this run cannot be read, or it was never started."}))
    return 0 if line else 1


if __name__ == "__main__":
    sys.exit(main())
