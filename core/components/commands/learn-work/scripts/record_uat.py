#!/usr/bin/env python3
"""Record a person's UAT sign-off on the issue, only on an explicit yes (S7).

Usage:
    python3 record_uat.py --issue 42 --issue-dir .garura/project/issues/42 --words "<the person's words>"
                          --by "<who signs>" [--checked "<what they checked>"] [--despite <verdict>|none]
                          [--time 2026-12-12T10:30Z] [--dry-run] [--config .garura/core/config.yaml]

1. The words must be an explicit yes: they hold a sign-off ("signed off", "approved", "accepted",
   "UAT passed", "yes") and no hedge ("sounds good", "whatever you think", "I guess", "probably",
   "up to you", "sure", "fine I suppose", "lgtm") and no negation ("not signed off", "can't
   approve"). Anything else is refused, and nothing is posted.
2. What was checked comes from --checked, else from the words after the sign-off ("signed off:
   I booked a visit on the test site"). With neither, it is refused: a sign-off says what it rests on.
3. The sign-off rests on validate-work's last verdict: the "Overall verdict" of the newest
   <evidence>/validate-work-*.md, else the `overall` of <checkpoint>/validate-work.json, else the newest verdict
   comment on the issue or its pull request (no run record is kept with `evidence` off). With no verdict, or a
   verdict that is not a pass, it is refused unless --despite names that verdict ("none" for no
   verdict); the comment then says plainly what it was signed off despite.
   What that verdict did not check (its "Not checked" line, for example "hidden tests are off at light")
   goes into the comment, and into `not_checked`, so the person signs knowing it.
4. Every review finding a person accepted instead of fixing (<review>/accepted.md) is listed in the
   comment as still owed, and in `owed`, so the person signs knowing it. So is a quality guard that was
   off when the change was reviewed: --input is the lessons-input.json that says so.
5. One comment goes on the issue through the shared tracker client (comment-issue): who, when,
   what was checked, their words, and the verdict it rests on. The status file
   <checkpoint>/learn-work.json keeps a fingerprint of what was posted, so a rerun with the same words
   posts nothing again.

Prints one line of JSON. Exit 0 posted (or already posted, or --dry-run), 1 refused or the
tracker refused, 2 bad input. Python 3, standard library only.
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import issue_id  # noqa: E402
import places  # noqa: E402
import review_record as rr  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402

SIGN = re.compile(r"\b(signed off|sign off|i sign off|uat passed|uat pass|passed uat|approved|i approve|"
                  r"accepted|i accept|yes)\b")
HEDGE = re.compile(r"\b(sounds good|whatever|i guess|probably|up to you|if you think|sure|i suppose|"
                   r"maybe|lgtm|looks ok|looks fine|seems fine|seems ok|fine by me|go ahead)\b")
NEGATION = re.compile(r"\b(not|never|dont|cant|cannot|wont|isnt|havent|no longer)\s+(\w+\s+)?"
                      r"(signed|sign|approve|approved|accept|accepted|pass|passed|yes)\b")
QA_HEAD = re.compile(r"(?m)^##\s+QA verdict for (?:%s|[a-z0-9-]+):\s*(\w+)" % issue_id.ANY)
VERDICT = re.compile(r"Overall verdict:\s*(\w+)")
NOT_CHECKED = re.compile(r"Not checked:(?:\*\*)? ([^\n]+)")


def normal(words):
    text = (words or "").lower().replace("'", "").replace("’", "")
    return " ".join(re.sub(r"[^a-z0-9: ]+", " ", text).split())


def classify(words):
    """("yes", None) for an explicit sign-off, else ("not-a-yes", why)."""
    text = normal(words)
    if not text:
        return "not-a-yes", "there are no words to record"
    if NEGATION.search(text):
        return "not-a-yes", "the words say the work is not signed off"
    if HEDGE.search(text):
        return "not-a-yes", "\"%s\" hands the choice back or hedges; it is not a sign-off" % words.strip()
    if not SIGN.search(text):
        return "not-a-yes", "the words hold no sign-off (say \"signed off\", \"approved\" or \"yes\")"
    return "yes", None


def checked_from(words, checked):
    if checked and checked.strip():
        return checked.strip()
    m = re.search(r"(?i)\b(?:signed off|approved|accepted|uat passed|yes)\b[\s,:;.\-—]+(.+)$", words or "")
    return m.group(1).strip() if m and len(m.group(1).split()) >= 3 else None


def verdicts_apart(issue_dir):
    """The verdict of the whole issue where its code is in repositories of its own: the worst of them, and one nobody checked counts too."""
    parts = sorted(where.parts(".", issue_dir))
    kept = {n: read_json(os.path.join(places.path("checkpoint", issue_dir=issue_dir), "validate-work@%s.json" % n)) for n in parts}
    said = {n: k.get("overall") for n, k in kept.items()}
    if not any(said.values()):
        return None
    left = ["%s: %s" % (n, kept[n].get("not_checked") if said[n] else "never checked") for n in parts if not said[n] or kept[n].get("not_checked")]
    overall = "fail" if "fail" in said.values() else "pass" if set(said.values()) == {"pass"} else "incomplete"
    return {"overall": overall, "source": "the verdicts of %s" % " and ".join(parts), "not_checked": "; ".join(left) or None}


def last_verdict(issue_dir):
    """{"overall", "source", "not_checked"} from the newest validate-work run record, else its status; or None."""
    if where.setting(".") and where.parts(".", issue_dir):
        return verdicts_apart(issue_dir)
    kept = os.path.join(places.path("checkpoint", issue_dir=issue_dir), "validate-work.json")
    status = read_json(kept)
    of_status = {"overall": status.get("overall"), "source": "the validate-work status file", "not_checked": status.get("not_checked")}
    for path in sorted(glob.glob(os.path.join(places.path("evidence", issue_dir=issue_dir), "validate-work-*.md")), reverse=True):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        m, left = VERDICT.search(text), NOT_CHECKED.search(text)
        at = re.search(r"-(\d{8}-\d{4})", path)
        if m and of_status["overall"] not in (None, m.group(1).lower().rstrip(".")) and at and \
                datetime.datetime.fromtimestamp(os.path.getmtime(kept)) >= datetime.datetime.strptime(at.group(1), "%Y%m%d-%H%M"):
            return of_status  # a later run left no run record, and its verdict is another one
        if m:
            return {"overall": m.group(1).lower().rstrip("."), "source": "the validate-work run record %s" % os.path.basename(path),
                    "not_checked": status.get("not_checked") or (left.group(1).strip() if left else None)}
    return of_status if of_status["overall"] else None


def comment(issue, by, when, checked, words, verdict, despite, owed=(), unguarded=False):
    rests = ("QA verdict **%s**, from %s" % (verdict["overall"], verdict["source"])) if verdict \
        else "no QA verdict: validate-work has not run on this work"
    lines = ["## UAT signed off for %s" % issue_id.shown(issue), "",
             "- Who: %s" % by, "- When: %s" % when, "- What was checked: %s" % checked,
             "- Their words: \"%s\"" % " ".join(words.split()), "- It rests on: %s" % rests]
    if verdict and verdict.get("not_checked"):
        lines.append("- What QA did not check: %s" % verdict["not_checked"])
    if despite:
        lines.append("- Signed off despite the QA verdict (%s), by the person's own choice." % despite)
    if owed:
        lines += ["- Still owed, accepted in the review and not fixed:"] + ["  - %s" % o for o in owed]
    if unguarded:
        lines.append("- Not checked, and owed: %s" % rr.GUARD_OFF)
    return "\n".join(lines) + "\n"


def comments_of(client, issue):
    """(the comments of the issue, the comments of its newest pull request); empty when the tracker cannot say."""
    try:
        found = client.view_issue(issue, comments=True) or {}
        pulls = client.find_prs(issue=issue)
        pick = next((p for p in pulls if p["state"] == "merged"), pulls[0] if pulls else None)
        pr = (client.view_pr(pick["number"]) or {}) if pick else {}
    except (tracker.HostError, tracker.Unsupported, ValueError, KeyError, TypeError):
        return [], []
    return found.get("comments") or [], pr.get("comments") or []


def verdict_in(comments):
    for c in reversed(rr.trusted(comments)):
        m, left = QA_HEAD.search(c.get("body") or ""), NOT_CHECKED.search(c.get("body") or "")
        if m:
            return {"overall": m.group(1).lower(), "source": "the verdict comment", "not_checked": left.group(1).strip() if left else None}
    return None


def status_path(issue_dir):
    return os.path.join(places.path("checkpoint", issue_dir=issue_dir), "learn-work.json")


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def read_status(issue_dir):
    return read_json(status_path(issue_dir))


def write_status(issue_dir, status):
    os.makedirs(os.path.dirname(status_path(issue_dir)), exist_ok=True)
    with open(status_path(issue_dir), "w", encoding="utf-8") as fh:
        json.dump(status, fh, indent=1)


def record(args, client):
    answer, why = classify(args.words)
    if answer != "yes":
        return {"ok": False, "posted": False, "refused": "not-a-yes", "plain": why}
    checked = checked_from(args.words, args.checked)
    if not checked:
        return {"ok": False, "posted": False, "refused": "nothing-checked",
                "plain": "the sign-off does not say what was checked; ask what the person tried"}
    if not (args.by or "").strip():
        return {"ok": False, "posted": False, "refused": "no-one", "plain": "the sign-off names no person"}
    verdict = last_verdict(args.issue_dir)
    if verdict is None:  # no run record is kept: the verdict is the comment validate-work posted
        on_issue, on_pr = comments_of(client, args.issue)
        verdict = verdict_in(on_issue) or verdict_in(on_pr)
    overall = verdict["overall"] if verdict else "none"
    despite = None
    if overall != "pass":
        if (args.despite or "").lower() != overall:
            return {"ok": False, "posted": False, "refused": "verdict", "verdict": overall,
                    "plain": "the QA verdict is %s; record the sign-off only when the person says they sign "
                             "off despite it (--despite %s)" % (overall, overall)}
        despite = overall
    key = hashlib.sha256(("%s|%s|%s" % (args.by.strip(), normal(args.words), checked)).encode()).hexdigest()
    status = read_status(args.issue_dir)
    waits = status.get("uat_waits") or {}  # the comment waits to be sent, and its words must stay the same until it is
    when = args.time or (waits.get("at") if waits.get("key") == key else None) or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    owed = [rr.owed_line(r) for r in rr.owed(rr.acceptances(issue_dir=args.issue_dir))]
    unguarded = rr.GUARD_OFF in (read_json(args.input).get("owed") or []) if getattr(args, "input", None) else False
    body = comment(args.issue, args.by.strip(), when, checked, args.words, verdict, despite, owed, unguarded)
    if (status.get("uat") or {}).get("key") == key:
        return {"ok": True, "posted": False, "plain": "this sign-off is already on the issue", "body": body}
    if args.dry_run:
        return {"ok": True, "posted": False, "dry_run": True, "not_checked": (verdict or {}).get("not_checked"), "owed": owed + ([rr.GUARD_OFF] if unguarded else []), "body": body}
    try:
        client.comment_issue(args.issue, body)
    except tracker.Waiting as exc:
        write_status(args.issue_dir, dict(status, uat_waits={"key": key, "at": when}))
        return {"ok": False, "posted": False, "plain": str(exc), "waits": exc.waits()}
    except tracker.HostError as exc:
        return {"ok": False, "posted": False, "refused": "tracker", "plain": str(exc)}
    status["uat"] = {"key": key, "by": args.by.strip(), "at": when, "verdict": overall, "despite": despite}
    status.pop("uat_waits", None)
    write_status(args.issue_dir, status)
    return {"ok": True, "posted": True, "on": "issue", "number": args.issue, "verdict": overall, "body": body}


def main(argv, run=tracker.default_run):
    p = argparse.ArgumentParser(description="Record a UAT sign-off on the issue.")
    p.add_argument("--issue", type=issue_id.argument, required=True)
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--words", required=True)
    p.add_argument("--by", required=True)
    p.add_argument("--checked")
    p.add_argument("--despite")
    p.add_argument("--time")
    p.add_argument("--input")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--config", default=".garura/core/config.yaml")
    a = p.parse_args(argv)
    client = tracker.Tracker(tracker.read_config(a.config), run=run)
    result = record(a, client)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
