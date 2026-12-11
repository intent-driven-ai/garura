#!/usr/bin/env python3
"""
fix_gate.py — the agree stop: no fix code before the technical lead agrees the fix, when the
project's setting asks for it.

`resolve` reads the gate setting (gates.plays.fix-work, then gates.classes.standard, then
gates.default; off when none is set, because the stop is off by default) and the run's skip key,
and writes the gate record:
  - waiting           the stop is on (on, pinned or conditional): the play waits for an answer;
  - skipped_by_config the setting is off: the record says the fix was not agreed by a person;
  - skipped_by_key    a person skipped the stop for this run with --skip-agree: the record says
                      the fix was not agreed by a person, and who skipped it.
A pinned stop cannot be skipped by the key.

`record` adds the technical lead's answer (agreed or sent_back) to the gate record, with the time
in UTC. The stop is settled when the last answer is agreed, or when it was skipped.

This is /build-work's design_gate.py with the words changed (confirmed is agreed, the design is
the fix) and its departures list left out, because a fix has no design to depart from.

    python3 fix_gate.py resolve --config .garura/core/config.yaml --skip-agree true|false
                                --out <W>/fix-gate.json [--by "<persona>"]
    python3 fix_gate.py record --gate <W>/fix-gate.json --answer agreed|sent_back
                               --by "<persona>" [--note "<text>"]

--skip-arg is the same flag as --skip-agree.
Exit: 0 written; 2 bad input.
"""

import argparse
import sys
import time

import fix_work_common as c

SCRIPT = "fix_gate.py"
PLAY = "fix-work"
GATE_ANSWERS = ("agreed", "sent_back")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def gate_value(cfg):
    for path in (("gates", "plays", PLAY), ("gates", "classes", "standard"), ("gates", "default")):
        v = c.cfg_get(cfg, *path)
        if v is not None and v != "" and not isinstance(v, dict):
            if isinstance(v, bool):
                v = "on" if v else "off"
            return str(v).strip().lower(), ".".join(path)
    return "off", "none set (off)"


def settle(gate):
    if gate["state"] in ("skipped_by_config", "skipped_by_key"):
        gate["settled"], gate["agreed"] = True, False
    else:
        last = gate["answers"][-1]["answer"] if gate["answers"] else None
        gate["settled"] = gate["agreed"] = last == "agreed"
        gate["agreed_at"] = gate["answers"][-1]["at"] if last == "agreed" else None
    gate["ok"] = gate["settled"]
    return gate


def resolve(args):
    cfg = c.load_config(args.config)
    value, source = gate_value(cfg)
    skip = c.is_on(args.skip_agree, default=False)
    problems, note = [], None
    if value == "off":
        state, by = "skipped_by_config", f"the setting {source} (off)"
        note = "The fix was not agreed by a person: the setting turns the agree stop off."
    elif skip and value == "pinned":
        state, by = "waiting", None
        problems.append("The agree stop is pinned, so the skip key does not apply.")
    elif skip:
        state, by = "skipped_by_key", args.by or "the person who ran the play"
        note = f"The fix was not agreed by a person: {by} skipped the agree stop for this run."
    else:
        state, by = "waiting", None
    gate = {"play": PLAY, "gate_value": value, "source": source, "skip_arg": skip, "state": state,
            "skipped_by": by, "note": note, "resolved_at": now(), "answers": [],
            "agreed_at": None, "problems": problems}
    return settle(gate)


def record_gate(args):
    gate = c.read_json(args.gate, "gate record")
    if args.answer not in GATE_ANSWERS:
        raise c.BadInput(f"the answer must be one of {', '.join(GATE_ANSWERS)}")
    if not args.by:
        raise c.BadInput("--by is needed: who answered")
    gate.setdefault("answers", []).append({"answer": args.answer, "by": args.by,
                                           "note": args.note or "", "at": now()})
    gate.setdefault("problems", [])
    return settle(gate)


def main(argv=None):
    ap = argparse.ArgumentParser(description="The agree stop of /fix-work.")
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("--config", default=".garura/core/config.yaml")
    r.add_argument("--skip-agree", "--skip-arg", dest="skip_agree", default="false")
    r.add_argument("--by", default=None, help="who skipped the stop (with --skip-agree true)")
    r.add_argument("--out", required=True)
    w = sub.add_parser("record")
    w.add_argument("--gate", required=True)
    w.add_argument("--answer", required=True)
    w.add_argument("--by", required=True)
    w.add_argument("--note", default="")
    args = ap.parse_args(argv)
    try:
        if args.command == "resolve":
            out, data = args.out, resolve(args)
        else:
            out, data = args.gate, record_gate(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    c.write_json(out, data)
    print(c.json.dumps({"script": SCRIPT, "command": args.command, "out": out,
                        "state": data.get("state"), "settled": data.get("settled")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
