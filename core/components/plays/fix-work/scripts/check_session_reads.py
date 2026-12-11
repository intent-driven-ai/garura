#!/usr/bin/env python3
"""
check_session_reads.py — flag each time the builder read the evals or a test file.

No part that builds the work may look at the evals or the tests. This script reads the build
session's record (the Claude Code session ledger, JSONL) for the part this run wrote, and flags
every tool call whose path or command names a plan's evals folder or a test file of
harness.test_files, made in a builder sub-agent's turn. It never stops the build: it always exits
0, and a clean session gets no flag.

The session stamp (written by session_stamp.py --phase start) gives the ledger file, its start
offset and the start time. Builder turns are told apart by the sub-agent ledgers beside the
session (<ledger folder>/<session id>/subagents/agent-*.jsonl with agent-*.meta.json, whose
agentType names code-builder). When the ledger cannot tell the turns apart, every turn of the
run is read, and the note says so. With no ledger, it writes "ledger": null and no flags.

    python3 check_session_reads.py --stamp {stm_base}{issue}/status/session-stamp-fix-work.json
                                   --harness <W>/harness.json --plans-dir <plans_base>
                                   --out <W>/session-reads.json [--builder-type code-builder]

This is /build-work's check_session_reads.py, unchanged. A new need has no builder, so nothing
is flagged.

Exit: always 0.
"""

import argparse
import glob
import json
import os
import re
import sys

import fix_work_common as c

SCRIPT = "check_session_reads.py"


def tool_calls(line):
    """Every (tool name, [strings in its input]) in one ledger line."""
    try:
        rec = json.loads(line)
    except ValueError:
        return rec_none()
    msg = rec.get("message") or {}
    content = msg.get("content") if isinstance(msg, dict) else None
    out = []
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                out.append((part.get("name"), list(_strings(part.get("input")))))
    return rec, out


def rec_none():
    return None, []


def _strings(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)
    elif isinstance(obj, str):
        yield obj


def matcher(plans_dir, test_files):
    plans = re.escape(os.path.normpath(plans_dir).replace(os.sep, "/").rstrip("/"))
    evals = re.compile(r"(?:" + plans + r"|plans)/[^/\s'\"]+/evals\b")

    def hits(text):
        found = [m.group(0) for m in evals.finditer(text)]
        found += [f for f in test_files if f and f in text]
        return found
    return hits


def read_lines(path, start=0, end=None):
    with open(path, "rb") as fh:
        fh.seek(start or 0)
        data = fh.read() if end is None else fh.read(max(0, end - (start or 0)))
    return data.decode("utf-8", errors="replace").splitlines()


def scan(lines, hits, started_at, agent, flags):
    for line in lines:
        rec, calls = tool_calls(line)
        if rec is None:
            continue
        at = rec.get("timestamp")
        if started_at and at and at < started_at:
            continue
        for tool, texts in calls:
            for text in texts:
                for h in hits(text):
                    flags.append({"path": h, "at": at, "tool": tool, "agent": agent})


def check(args):
    stamp = c.read_json(args.stamp, "session stamp") if os.path.isfile(args.stamp) else {}
    ledger = stamp.get("ledger_file")
    report = {"ok": True, "problems": [], "ledger": None, "flags": [], "note": ""}
    if not ledger or not os.path.isfile(ledger):
        report["note"] = "No session ledger was found, so no read could be checked."
        return report
    report["ledger"] = ledger
    try:
        h = c.read_json(args.harness, "harness")
    except c.BadInput as exc:
        h = {}
        report["problems"].append(str(exc))
    hits = matcher(args.plans_dir, [f for f in h.get("test_files") or []])
    started_at = stamp.get("started_at")
    start = stamp.get("start_offset") or stamp.get("ledger_start_offset") or 0
    end = stamp.get("ledger_end_offset") or stamp.get("end_offset")

    sub_dir = os.path.join(os.path.dirname(ledger),
                           os.path.splitext(os.path.basename(ledger))[0], "subagents")
    metas = sorted(glob.glob(os.path.join(sub_dir, "agent-*.meta.json")))
    flags = []
    if metas:
        builders = 0
        for meta_path in metas:
            try:
                meta = c.read_json(meta_path)
            except c.BadInput:
                continue
            kind = str(meta.get("agentType") or "")
            if not (kind == args.builder_type or kind.endswith(":" + args.builder_type)):
                continue
            jsonl = meta_path[:-len(".meta.json")] + ".jsonl"
            if os.path.isfile(jsonl):
                builders += 1
                scan(read_lines(jsonl), hits, started_at, os.path.basename(jsonl)[:-6], flags)
        report["note"] = (f"Builder turns were told apart by the sub-agent ledgers: "
                          f"{builders} {args.builder_type} ledger(s) read since the run began.")
    else:
        scan(read_lines(ledger, start, end), hits, None, None, flags)
        report["note"] = ("The ledger cannot tell the builder's turns from the others, so every "
                          "turn since the run began was read.")
    report["flags"] = flags
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Flag reads of the evals or a test file by the builder.")
    ap.add_argument("--stamp", required=True)
    ap.add_argument("--harness", required=True)
    ap.add_argument("--plans-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--builder-type", default="code-builder")
    args = ap.parse_args(argv)
    try:
        report = check(args)
    except (c.BadInput, OSError) as exc:
        report = {"ok": True, "problems": [str(exc)], "ledger": None, "flags": [],
                  "note": "The session record could not be read."}
    c.write_json(args.out, report)
    print(json.dumps({"script": SCRIPT, "ok": True, "flags": len(report["flags"]),
                      "ledger": report["ledger"], "out": args.out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
