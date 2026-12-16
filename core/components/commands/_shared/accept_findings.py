#!/usr/bin/env python3
"""Record that a person accepts review findings instead of fixing them. They stay owed.

Usage:
    python3 accept_findings.py --pr <n> --issue <n> --issue-dir <I> --out <W>/accept.json
        (--accept F1,F2|all --reason "<their words>" [--until 2027-01-31] | --from-stop <W>/run.json)
        [--by "<who>"] [--repo .] [--config .garura/core/config.yaml] [--no-commit] [--not-a-problem]

--accept     the ids of the newest review on the pull request, or `all` for every finding of it that
             must still be fixed. /review-work --accept uses it.
--from-stop  the answer the person gave at merge-work's stop, as run_check.py recorded it. It must
             name what it accepts and why: "accept F1, F2 because the tests come next week", or
             "accept all because ... until 2027-01-31" (the day may come before "because" too). "approved" or "yes" alone accepts nothing.

--not-a-problem  the person says the findings are false alarms, with the reason (review-work S17): any finding of the
             newest review, not only one that must be fixed. They block no longer and are not raised again, like an
             acceptance, but nothing is owed: the record goes to <review>/false-alarms.md (false_alarms.py), where
             /learn-work finds it, and not to accepted.md. A weakened quality bar is never a false alarm, and is refused.

Refused, with nothing written: an id the review does not hold or that need not be fixed, no reason, a
reason that says nothing, and an end date that is not a date, is past or is more than a year away. A
finding of the floor guard (the quality bar was weakened) needs an end date.

It writes one comment on the pull request (who, when, why, until when and each finding), the same
text in the issue's record, <review>/accepted.md, commits that file alone and pushes it, never with
force. It never changes the verdict, and a finding already accepted is not recorded twice.

Prints one line of JSON, also kept in --out: {"ok", "accepted": [...], "left": [ids that must still
be fixed], "words": "<the reason or the answer, as typed>", "plain"}. Exit 0 recorded, 1 refused,
2 the pull request cannot be read. Python 3, standard library only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import false_alarms  # noqa: E402
import review_record as rr  # noqa: E402
import secret_check  # noqa: E402
import tracker  # noqa: E402

ID = re.compile(r"\bF\d+\b", re.I)
UNTIL = re.compile(r"(?i)[\s,;(]*\buntil\s+(\d{4}-\d{2}-\d{2})\b[\s).]*")
ANSWER = re.compile(r"(?is)^\W*(?:(?:yes|ok|okay|approved?|merge it)\b\W+)*(?:i\s+|we\s+)?accept\b(?P<ids>.*?)"
                    r"(?:\b(?:because|since|as|reason\s*:)|[:;])\s*(?P<why>.+)$")
LEAVES_OUT = re.compile(r"(?i)\b(?:but|except|not|without|apart from)\b")
SAYS_NOTHING = {"ok", "yes", "fine", "sure", "approved", "whatever", "because", "none", "na", "lgtm",
                "sounds good", "looks good", "whatever you think", "no reason", "your call", "up to you"}
LONGEST = 366
HEAD = ("# Accepted and owed: #%s\n\nFindings of the review that a person accepted instead of fixing. "
        "Each stays owed until it is done.\n")


class Refused(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def read_answer(words):
    """(ids or ["all"], why, until) from the person's answer at a stop."""
    m = ANSWER.match(words or "")
    until, words_left = None, {}
    for name in ("ids", "why") if m else ():  # the day it ends can come before the reason or after it
        found = UNTIL.search(m.group(name))
        until = found.group(1) if found else until
        words_left[name] = (m.group(name)[:found.start()] + " " + m.group(name)[found.end():]).strip() if found else m.group(name).strip()
    if m and LEAVES_OUT.search(words_left["ids"]):
        raise Refused('"%s" leaves findings out, so it is not clear what is accepted; name each one' % words.strip())
    ids = [i.upper() for i in ID.findall(words_left["ids"])] if m else []
    if m and not ids and re.search(r"\ball\b", words_left["ids"], re.I):
        ids = ["all"]
    if not ids:
        raise Refused('"%s" does not name a finding and a reason, so nothing was accepted. Type: accept F1, F2 '
                      'because <why>; or: accept all because <why>' % (words or "").strip())
    return ids, words_left["why"], until


def stop_answer(path):
    try:
        with open(path, encoding="utf-8") as fh:
            stops = json.load(fh).get("stops") or []
    except (OSError, ValueError) as exc:
        raise Refused("the person's answer cannot be read: %s" % exc) from exc
    if not stops or not stops[-1].get("answer"):
        raise Refused("no answer of the person is recorded at the stop, so nothing was accepted")
    return stops[-1]["answer"]


def check_reason(why):
    plain = " ".join(re.findall(r"[^\W_]+", (why or "").lower()))
    if not plain or plain in SAYS_NOTHING:
        raise Refused("an acceptance needs a reason: say why it is right to go on with the finding as it is")
    return " ".join(why.split()).strip("\"'")


def check_until(until, weakened, on):
    if not until:
        if weakened:
            raise Refused("%s weakened the quality bar, and that is accepted only for a time: add the day it ends "
                          "(until YYYY-MM-DD)" % " and ".join(weakened))
        return None
    try:
        end = datetime.date.fromisoformat(until)
    except ValueError as exc:
        raise Refused("%s is not a date; write it as YYYY-MM-DD" % until) from exc
    start = datetime.date.fromisoformat(on)
    if end <= start or end > start + datetime.timedelta(days=LONGEST):
        raise Refused("the end date %s must be after today and at most a year away" % until)
    return until


def choose(review, accepted, pr, ids, on, any_finding=False):
    """(the findings to accept, the ids already accepted). A false alarm may be any finding."""
    if not review or not review.get("data"):
        raise Refused("the pull request holds no review whose findings have ids; run /review-work first")
    must = {f["id"]: f for f in (review["data"]["findings"] if any_finding else rr.must_fix(review))}
    stands = rr.standing(accepted, pr, on)
    if ids == ["all"]:
        ids = list(must)
        if not ids:
            raise Refused("the newest review holds nothing that must be fixed, so there is nothing to accept")
    others = {f["id"] for f in review["data"]["findings"]} - set(must)
    wrong = ["%s need not be fixed, so there is nothing to accept" % i for i in ids if i in others]
    wrong += ["the newest review holds no finding %s" % i for i in ids if i not in must and i not in others]
    if wrong:
        raise Refused("; ".join(dict.fromkeys(wrong)))
    return [must[i] for i in dict.fromkeys(ids) if i not in stands], [i for i in ids if i in stands]


def body_of(entry):
    names = ", ".join(f["id"] for f in entry["findings"])
    if entry.get("false_alarm"):
        lines = ["## Not a problem: %s" % names, "", "- Who: %s" % entry["by"], "- When: %s" % entry["at"], "- Why: %s" % entry["why"], "",
                 "These are false alarms: they no longer block the merge, later reviews do not raise them again, and nothing is "
                 "owed. /learn-work turns each into a lesson for the project's context.", ""]
        lines += ["- %s (%s), %s: %s" % (f["id"], f["severity"], rr.place(f), f["what"]) for f in entry["findings"]]
        return "\n".join(lines + ["", rr.pack("accepted", entry), ""])
    lines = ["## Accepted: %s" % names, "", "- Who: %s" % entry["by"], "- When: %s" % entry["at"], "- Why: %s" % entry["why"],
             "- Until: %s" % (entry["until"] or "no end date"), "",
             "These no longer block the merge, and later reviews do not raise them again. They are still owed:", ""]
    lines += ["- %s (%s), %s: %s" % (f["id"], f["severity"], rr.place(f), f["what"]) for f in entry["findings"]]
    return "\n".join(lines + ["", rr.pack("accepted", entry), ""])


RAISED_AS = {"second-reviewer": "code-reviewer", "mechanical-scan": "scan"}


def dismissed(issue_dir, issue, entry):
    """The issue's record of the false alarms (false_alarms.py), one section for each finding."""
    return false_alarms.write(issue_dir, issue, [false_alarms.entry(
        "review-work", [RAISED_AS.get(s, s) for s in f.get("sources") or ["code-reviewer"]], f["what"], entry["why"], entry["by"],
        at=entry["at"], fid=f["id"], where=rr.place(f).strip("`"), pr=entry["pr"]) for f in entry["findings"]])


def write_record(issue_dir, issue, body):
    path = os.path.join(issue_dir, rr.ACCEPTED)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write((HEAD % issue if new else "") + "\n" + body)
    return path


def commit(repo, path, issue, names, fork=False, how="accepted, still owed"):
    path = os.path.relpath(os.path.realpath(path), os.path.realpath(repo))
    if secret_check.refusal(repo, [path]):
        return "The record in %s was not committed, because it looks like it holds a secret; look at it." % path
    if git(repo, "add", "--", path)[0] or git(repo, "commit", "-q", "-m", "docs(runs): %s %s for #%s"
                                              % (", ".join(names), how, issue), "--", path)[0]:
        return "The record is written to %s but could not be committed; commit it." % path
    if "origin" not in git(repo, "remote")[1].split():
        return "There is no git remote, so the record was committed here and not pushed."
    if fork:
        return "The pull request comes from a fork, so the record was committed here and not pushed."
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")[1]
    code, _, err = git(repo, "push", "origin", "HEAD:refs/heads/%s" % branch)
    return "The push was refused: %s" % err[:200] if code else None


def accept(args, client):
    on = rr.today()
    if args.from_stop:
        words = stop_answer(args.from_stop)
        ids, why, until = read_answer(words)
        until = args.until or until
    else:
        words, why, until = args.reason or "", args.reason, args.until
        ids = [i.upper() for i in ID.findall(args.accept or "")] or \
            (["all"] if (args.accept or "").strip().lower() == "all" else [])
        if not ids:
            raise Refused("name the findings to accept: F1,F2 or all")
    why = check_reason(why)
    by = (args.by or git(args.repo, "config", "user.name")[1]).strip()
    if not by:
        raise Refused("no one is named as the person who accepts; ask who it is and pass --by")
    pr = client.view_pr(args.pr)
    if not pr:
        raise tracker.HostError("no pull request %s" % args.pr)
    branch = git(args.repo, "rev-parse", "--abbrev-ref", "HEAD")[1]
    if not args.no_commit and branch != pr["head"]:
        raise Refused("the record is committed on the pull request's branch, and this checkout is on %s; switch to %s"
                      % (branch, pr["head"]))
    review = rr.newest_review(pr.get("comments"))
    before = rr.acceptances(pr.get("comments"))  # what counts is on the pull request; the file is the record of it
    dismiss = bool(getattr(args, "not_a_problem", False))
    if dismiss and args.from_stop:
        raise Refused("a false alarm is named with --accept and --reason, never read from a stop's answer")
    chosen, already = choose(review, before, pr["number"], ids, on, any_finding=dismiss)
    result = {"ok": True, "pr": pr["number"], "already": already, "words": words, "notes": []}
    if not chosen:
        result.update(accepted=[], left=[f["id"] for f in rr.not_accepted(review, before, pr["number"], on)],
                      plain="%s was already accepted; nothing new was recorded." % ", ".join(already))
        return result
    weakened = [f["id"] for f in chosen if rr.needs_end_date(f)]
    if dismiss and weakened:
        raise Refused("%s weakened the quality bar, which is never a false alarm: fix it, or accept it for a time with "
                      "--accept and --until" % " and ".join(weakened))
    until = None if dismiss else check_until(until, weakened, on)
    keep = ("id", "severity", "file", "line", "what", "criterion", "sources")
    entry = {"pr": pr["number"], "by": by, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "why": why, "until": until, "findings": [{k: f.get(k) for k in keep} for f in chosen]}
    if dismiss:
        entry["false_alarm"] = True
    body = body_of(entry)
    client.comment_pr(pr["number"], body)
    path = dismissed(args.issue_dir, args.issue, entry) if dismiss else write_record(args.issue_dir, args.issue, body)
    names = [f["id"] for f in chosen]
    if not args.no_commit:
        note = commit(args.repo, path, args.issue, names, pr.get("fork"), "not a problem, a false alarm" if dismiss else "accepted, still owed")
        result["notes"] += [note] if note else []
    left = [f["id"] for f in rr.not_accepted(review, before + [entry], pr["number"], on)]
    result.update(accepted=names, left=left, record=path, until=until, false_alarm=dismiss, plain="%s %s by %s%s. %s" % (
        ", ".join(names), "dismissed as not a problem" if dismiss else "accepted", by,
        ", and nothing is owed: /learn-work turns each into a lesson" if dismiss else ", and still owed", "Still to fix or accept: %s." % ", ".join(left) if left
        else "Nothing is left that blocks the merge in the review."))
    return result


def main(argv=None, client=None):
    ap = argparse.ArgumentParser(description="Record the review findings a person accepts.")
    for name in ("pr", "issue", "issue-dir", "out"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--accept")
    ap.add_argument("--reason")
    ap.add_argument("--until")
    ap.add_argument("--from-stop")
    ap.add_argument("--by")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--config", default=".garura/core/config.yaml")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--not-a-problem", action="store_true")
    args = ap.parse_args(argv)
    client = client or tracker.Tracker(tracker.read_config(args.config, root=args.repo))
    try:
        result, code = accept(args, client), 0
    except (Refused, false_alarms.Refused) as exc:
        result, code = {"ok": False, "accepted": [], "plain": "Nothing was accepted: %s." % str(exc).rstrip(".")}, 1
    except (tracker.HostError, tracker.Unsupported, ValueError, OSError) as exc:
        result, code = {"ok": False, "accepted": [], "cannot_run": str(exc)}, 2
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main())
