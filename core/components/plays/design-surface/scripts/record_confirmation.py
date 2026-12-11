#!/usr/bin/env python3
"""
record_confirmation.py — record the person's answer to each proposed item.

Only the person confirms a choice, and the answer is kept per item, so that write_version.py puts
into force only what was confirmed. The play writes answers.json from the person's typed reply:

    { "all": "confirm" }
    { "part:web": "confirm", "seam:web->api": "send_back", "notes": { "seam:web->api": "..." } }

"all" sets the answer for every item, and a named key overrides it. Each answer is confirm,
send_back or drop. An item with no answer is not confirmed. Only the items marked
status: proposed are asked about; an item kept unchanged from the version in force is already
confirmed and needs no answer. The record also keeps the
proposal's fingerprint, so a confirmation is never applied to a different proposal.

Item keys: style, part:<id>, seam:<from>-><to>, surface:<id>, property:<surface>/<id>,
guideline:<surface>/<id>.

    python3 record_confirmation.py --kind architecture|surfaces --proposal <W>/proposal.yaml
                                   --answers <answers.json> --by "<persona>"
                                   --out <W>/confirmation.json [--at <UTC time>]

The record reads ok false only when the answers name a key the proposal does not propose (a key
it lacks, or a kept item), give an answer that is not one of the three, or give no answer at all.

Exit: 0 ok; 1 the record is not ok; 2 bad input.
"""

import argparse
import datetime
import sys

import design_common as c

SCRIPT = "record_confirmation.py"


def record(args):
    proposal = c.read_yaml(args.proposal, "proposal")
    answers_in = c.read_json(args.answers, "answers file")
    if not isinstance(answers_in, dict):
        raise c.BadInput(f"the answers file {args.answers} does not hold an object")
    if c.blank(args.by):
        raise c.BadInput("--by names no one; only a person confirms")
    keys = c.proposed_keys(proposal, args.kind)
    every = c.item_keys(proposal, args.kind)
    notes = answers_in.get("notes") if isinstance(answers_in.get("notes"), dict) else {}
    given = {k: v for k, v in answers_in.items() if k != "notes"}
    problems = []
    if not given:
        problems.append("The answers give no answer.")
    for key, value in given.items():
        if key != "all" and key not in keys:
            if key in every:
                problems.append(f"The answers name {key}, which is kept from the version in force and not asked about.")
            else:
                problems.append(f"The answers name {key}, which the proposal does not have.")
        if value not in c.ANSWERS:
            problems.append(f"The answer for {key} is {value!r}, not one of {', '.join(c.ANSWERS)}.")
    for key in notes:
        if key not in keys:
            problems.append(f"The notes name {key}, which the proposal does not have.")
    default = given.get("all")
    answers = {}
    for key in keys:
        value = given.get(key, default)
        if value in c.ANSWERS:
            answers[key] = value
    confirmed = [k for k in keys if answers.get(k) == "confirm"]
    at = args.at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"kind": args.kind, "by": args.by, "at": at,
            "proposal_sha256": c.sha256_file(args.proposal),
            "answers": answers, "notes": {k: str(v) for k, v in notes.items()},
            "confirmed": confirmed, "not_confirmed": [k for k in keys if k not in confirmed],
            "problems": problems}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record the person's answer to each proposed item.")
    c.add_kind_arg(ap)
    ap.add_argument("--proposal", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--by", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--at", default=None, help="the UTC time of the answer (default now)")
    args = ap.parse_args(argv)
    try:
        report = record(args)
    except c.BadInput as exc:
        return c.bad_input(SCRIPT, exc)
    return c.finish(args.out, report, SCRIPT)


if __name__ == "__main__":
    sys.exit(main())
