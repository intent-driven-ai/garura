#!/usr/bin/env python3
"""
design_gate.py — the design stop: no test and no code before the technical lead confirms the design.

`resolve` reads the gate setting (gates.plays.build-work, then gates.classes.standard, then
gates.default; on when none is set) and the run's skip key, and writes the gate record:
  - waiting           the stop is on (on, pinned or conditional): the play waits for an answer;
  - skipped_by_config the setting is off: the record says the design was not confirmed;
  - skipped_by_key    a person skipped the stop for this run: the record says the design was not
                      confirmed, and who skipped it.
A pinned stop cannot be skipped by the key.

`record` adds the technical lead's answer (confirmed or sent_back) to the gate record, with the
time in UTC. The stop is settled when the last answer is confirmed, or when it was skipped.
With --departure and --list, `record` instead adds the answer to a builder's departure from the
design (accepted, rejected, confirmed or sent_back) to the departures list.

    python3 design_gate.py resolve --config .garura/core/config.yaml --skip-arg true|false
                                   --out <W>/design-gate.json [--by "<persona>"]
    python3 design_gate.py record --gate <W>/design-gate.json --answer confirmed|sent_back
                                  --by "<persona>" [--note "<text>"]
    python3 design_gate.py record --list <W>/departures.json --departure <W>/build/departure-<n>.json
                                  --answer accepted|rejected|confirmed|sent_back --by "<persona>"
                                  [--note "<text>"]

Exit: 0 written; 2 bad input.
"""

import argparse
import os
import sys
import time

import build_work_common as c

SCRIPT = "design_gate.py"
PLAY = "build-work"
GATE_ANSWERS = ("confirmed", "sent_back")
DEPARTURE_ANSWERS = ("accepted", "rejected", "confirmed", "sent_back")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def gate_value(cfg):
    for path in (("gates", "plays", PLAY), ("gates", "classes", "standard"), ("gates", "default")):
        v = c.cfg_get(cfg, *path)
        if v is not None and v != "" and not isinstance(v, dict):
            if isinstance(v, bool):
                v = "on" if v else "off"
            return str(v).strip().lower(), ".".join(path)
    return "on", "none set (on)"


def settle(gate):
    if gate["state"] in ("skipped_by_config", "skipped_by_key"):
        gate["settled"], gate["confirmed"] = True, False
    else:
        last = gate["answers"][-1]["answer"] if gate["answers"] else None
        gate["settled"] = gate["confirmed"] = last == "confirmed"
        gate["confirmed_at"] = gate["answers"][-1]["at"] if last == "confirmed" else None
    gate["ok"] = gate["settled"]
    return gate


def resolve(args):
    cfg = c.load_config(args.config)
    value, source = gate_value(cfg)
    skip = c.is_on(args.skip_arg, default=False)
    problems, note = [], None
    if value == "off":
        state, by = "skipped_by_config", f"the setting {source} (off)"
        note = "The design was not confirmed: the setting turns the design stop off."
    elif skip and value == "pinned":
        state, by = "waiting", None
        problems.append("The design stop is pinned, so the skip key does not apply.")
    elif skip:
        state, by = "skipped_by_key", args.by or "the person who ran the play"
        note = f"The design was not confirmed: {by} skipped the design stop for this run."
    else:
        state, by = "waiting", None
    gate = {"play": PLAY, "gate_value": value, "source": source, "skip_arg": skip, "state": state,
            "skipped_by": by, "note": note, "resolved_at": now(), "answers": [],
            "confirmed_at": None, "problems": problems}
    return settle(gate)


def record_gate(args):
    gate = c.read_json(args.gate, "gate record")
    if args.answer not in GATE_ANSWERS:
        raise c.BadInput(f"the design answer must be one of {', '.join(GATE_ANSWERS)}")
    if not args.by:
        raise c.BadInput("--by is needed: who answered")
    gate.setdefault("answers", []).append({"answer": args.answer, "by": args.by,
                                           "note": args.note or "", "at": now()})
    gate.setdefault("problems", [])
    return settle(gate)


def record_departure(args):
    dep = c.read_json(args.departure, "departure")
    missing = [k for k in ("what", "why", "design_section") if not dep.get(k)]
    if missing:
        raise c.BadInput(f"the departure {args.departure} has no {', '.join(missing)}")
    if args.answer not in DEPARTURE_ANSWERS:
        raise c.BadInput(f"a departure's answer must be one of {', '.join(DEPARTURE_ANSWERS)}")
    if not args.by:
        raise c.BadInput("--by is needed: who answered")
    data = c.read_json(args.list, "departures list") if os.path.isfile(args.list) else {"departures": []}
    data.setdefault("departures", []).append({
        "departure": dict(dep, file=args.departure), "answer": args.answer, "by": args.by,
        "note": args.note or "", "at": now()})
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description="The design stop of /build-work.")
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--config", default=".garura/core/config.yaml")
    r.add_argument("--skip-arg", default="false")
    r.add_argument("--by", default=None, help="who skipped the stop (with --skip-arg true)")
    r.add_argument("--out", required=True)
    w = sub.add_parser("record")
    w.add_argument("--gate", default=None)
    w.add_argument("--list", default=None, help="the departures list (with --departure)")
    w.add_argument("--departure", default=None)
    w.add_argument("--answer", required=True)
    w.add_argument("--by", required=True)
    w.add_argument("--note", default="")
    args = ap.parse_args(argv)
    try:
        if args.command == "resolve":
            out, data = args.out, resolve(args)
        elif args.departure or args.list:
            if not (args.departure and args.list):
                raise c.BadInput("give --departure and --list together")
            out, data = args.list, record_departure(args)
        else:
            if not args.gate:
                raise c.BadInput("record needs --gate, or --departure with --list")
            out, data = args.gate, record_gate(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    c.write_json(out, data)
    print(c.json.dumps({"script": SCRIPT, "command": args.command, "out": out,
                        "state": data.get("state"), "settled": data.get("settled")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
