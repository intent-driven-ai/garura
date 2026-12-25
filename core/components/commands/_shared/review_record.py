#!/usr/bin/env python3
"""What a review left on the pull request, and what a person accepted: one reader for every command.

review-work ends its verdict comment with a hidden block that holds each finding and its id:
    <!-- review-work:findings {"commit": ..., "findings": [{"id": "F1", "severity": "Required",
         "file", "line", "what", "fix", "sources", "criterion", "move"}], "criteria": [...],
         "last_id": 4} -->
accept_findings.py writes one comment for each acceptance, and the same text in the issue's record,
<review>/accepted.md (committed), each with its own block:
    <!-- review-work:accepted {"pr": 7, "by": ..., "at": ..., "why": ..., "until": null,
         "findings": [...]} -->

Anyone can write a comment, so both blocks count only from someone who may write to the repository
(`member` of tracker.py; `not_counted` names the ones left out), and a verdict only when the comment
starts with its mark. A verdict that names no commit is about no commit.

An acceptance stands until its end date; one with no end date stands. An accepted finding no longer
blocks the merge, and it is owed until the work is done. An id means one finding of one pull
request, in every later review too.

fix-work names the finding it fixed in its commit's subject, "(F3, #12)"; fixed_since reads that.

Used by review-work (the last review), fix-work (which finding to fix), merge-work (is it ready),
view-work (what comes next) and learn-work (what is still owed at the sign-off). It writes nothing. Python 3, standard library only.
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import changelog_parts  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402

MARK = re.compile(r"<!--\s*review-work:verdict\s+([0-9a-fA-F]{6,40})\s*-->")
SAID = re.compile(r"(?im)^#+\s*review:\s*(approved?|changes requested)\b")
BLOCK = r"<!--\s*review-work:%s\s+(\{.*?\})\s*-->"
GUARD_OFF = ("The quality guard was off (checks.quality-guard), so no script looked for a weakened quality bar: a skipped or "
             "deleted test, a silenced check, unfinished work, a lowered number or a new exception.")
MUST = ("Critical", "Required")
# an issue's run record (<evidence>/*.md) or its record of accepted findings (<review>/*.md)
RUN_RECORD = re.compile(r"^%s/[^/]+/(?:%s|%s)/[^/]+\.md$" % (
    re.escape(places.path("issues")), re.escape(places.in_issue("evidence")), re.escape(places.in_issue("review"))))
ACCEPTED = os.path.join(places.in_issue("review"), "accepted.md")
# What fix-work ends a commit's subject with: "fix(cart): pay a refund once (F3, #12)".
FIXES = re.compile(r"^fix\b.*\((F\d+(?:,\s*F\d+)*)(?:,\s*%s)?\)" % issue_id.ANY)


def pack(kind, data):
    """The data as a hidden block of a comment. Nothing in it can end the comment early."""
    text = json.dumps(data, sort_keys=True)
    for char, safe in (("--", "\\u002d\\u002d"), ("<", "\\u003c"), (">", "\\u003e")):
        text = text.replace(char, safe)
    return "<!-- review-work:%s %s -->" % (kind, text)


def unpack(kind, text):
    out = []
    for m in re.finditer(BLOCK % kind, text or "", re.S):
        try:
            out.append(json.loads(m.group(1)))
        except ValueError:
            continue
    return out


def trusted(comments):
    """The comments of people who may write to the repository. One with no `member` was not read from a host."""
    return [c for c in comments or [] if c.get("member", True) is True]


def not_counted(comments):
    """One line for each verdict or acceptance that does not count because of who wrote it."""
    return ["%s by %s does not count: %s." % (
        "A verdict" if MARK.match((c.get("body") or "").lstrip()) else "An acceptance", c.get("author") or "someone",
        "%s may not write to this repository" % (c.get("author") or "the author") if c["member"] is False
        else "the host cannot tell whether %s may write to this repository" % (c.get("author") or "the author"))
        for c in comments or [] if c.get("member", True) is not True
        and (MARK.match((c.get("body") or "").lstrip()) or unpack("accepted", c.get("body")))]


def newest_review(comments):
    """The newest review-work verdict: {"value": "approve"|"changes_requested", "sha", "at", "data"},
    or None. `data` is its findings block, None in a comment that holds none."""
    for c in reversed(trusted(comments)):
        body = (c.get("body") or "").lstrip()
        mark, said = MARK.match(body), SAID.search(body)
        if mark and said:
            blocks = unpack("findings", body)
            return {"value": "approve" if said.group(1).lower().startswith("approv") else "changes_requested",
                    "sha": mark.group(1).lower(), "at": c.get("at"), "data": blocks[-1] if blocks else None}
    return None


def acceptances(comments=(), issue_dir=None, text=None, repository=None):
    """Every acceptance, oldest first, from the pull request's comments and the issue's record. An issue may have a request in several
    repositories, and two of them may have one number: with `repository`, the record gives only those of that one."""
    if issue_dir and text is None:
        try:
            with open(os.path.join(issue_dir, ACCEPTED), encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            text = None
    found = {}
    for body in [c.get("body") for c in trusted(comments)] + [text]:
        for a in unpack("accepted", body):
            if a.get("findings") and a.get("at") and (not repository or a.get("repository") in (None, repository)):
                found[json.dumps(a, sort_keys=True)] = a
    return sorted(found.values(), key=lambda a: a["at"])


def today():
    return datetime.date.today().isoformat()


def guard_off(comments=(), config=None):
    """What is owed because the quality guard did not run: one line, or None. Read from the newest review;
    with no review that says, from the project's setting."""
    review = newest_review(comments)
    if review and review["data"]:
        return GUARD_OFF if review["data"].get("guard") == "off" else None
    checks = (config or {}).get("checks")
    value = (checks or {}).get("quality-guard") if isinstance(checks, dict) else (config or {}).get("checks.quality-guard")
    return GUARD_OFF if str(value).strip().lower() in ("off", "false", "no") else None


def owed(accepted, on=None):
    """One row for each accepted finding, the newest acceptance of it: what is still owed."""
    rows = {}
    for a in accepted:
        for f in a["findings"]:
            rows[(a.get("repository"), a.get("pr"), f["id"])] = dict(
                f, repository=a.get("repository"), pr=a.get("pr"), by=a.get("by"), at=a.get("at"), why=a.get("why"), until=a.get("until"),
                expired=bool(a.get("until")) and a["until"] < (on or today()))
    return list(rows.values())


def must_fix(review):
    """The must-fix findings of a review, accepted ones too."""
    return [f for f in ((review or {}).get("data") or {}).get("findings", []) if f.get("severity") in MUST]


def standing(accepted, pr, on=None):
    """{finding id: its row} for the acceptances of this pull request that still stand."""
    return {r["id"]: r for r in owed(accepted, on) if str(r["pr"]) == str(pr) and not r["expired"]}


def not_accepted(review, accepted, pr, on=None):
    stands = standing(accepted, pr, on)
    return [f for f in must_fix(review) if f["id"] not in stands]


def fixed_since(git, sha, head="HEAD"):
    """{finding id: commit}: the findings a commit after the verdict says it fixed. No review has checked
    them yet. Commits a merge of the base brought in are other work. `git` as for is_fresh."""
    code, out = git("log", "--first-parent", "--no-merges", "--format=%h %s", "%s..%s" % (sha, head))
    found = {}
    for line in (out or "").splitlines() if code == 0 else []:
        commit, _, subject = line.partition(" ")
        m = FIXES.match(subject)
        for fid in re.findall(r"F\d+", m.group(1)) if m else []:
            found.setdefault(fid, commit)
    return found


def place(f):
    if not f.get("file"):
        return "`%s`" % f["criterion"] if f.get("criterion") else "the change as a whole"
    return "`%s:%s`" % (f["file"], f["line"]) if f.get("line") is not None else "`%s`" % f["file"]


def owed_line(row):
    """One accepted finding in plain words."""
    line = "%s%s, %s: %s Accepted by %s on %s, because %s" % (
        row["id"], " in %s" % row["repository"] if row.get("repository") else "", place(row), row["what"].rstrip(". ") + ".", row["by"], row["at"][:10], row["why"].rstrip(". "))
    if row.get("until"):
        line += "; %s %s" % ("the acceptance ended on" if row["expired"] else "until", row["until"])
    return line + "."


def needs_end_date(finding):
    """A weakened quality bar is accepted only for a time (quality-floor.md, Exceptions)."""
    return "floor-guard" in (finding.get("sources") or [])


def base_ref(git, name, remote="origin"):
    """The branch a pull request lands on, as git knows it here: the remote's, else this checkout's; None when it is not here."""
    return next((r for r in ("%s/%s" % (remote, name), name) if name and git("rev-parse", "--verify", "--quiet", r)[0] == 0), None)


def is_fresh(git, sha, head, base=None, line=True):
    """(is the verdict still about this head, why). `git` takes the arguments of one git call and
    gives (exit code, text). Merges of the base and commits that hold only run records or the change's changelog line may follow. `base` names the branch
    it lands on: with it, this change's line may get other words or go. With `line` False not even that line may follow (a yes to a page that showed it)."""
    if not sha:
        return False, "the verdict names no commit"
    if head and head.lower().startswith(sha):
        return True, "the verdict is on the head commit"
    code, out = git("rev-list", "--first-parent", "--no-merges", "%s..%s" % (sha, head))
    if code != 0:
        return False, "the verdict names commit %s, which is not on this branch" % sha
    later = out.split()
    # review-work commits its own run record after it posts the verdict, and an acceptance is one too.
    # A run record never ships, so it leaves the verdict standing, and so does the line of the change in the changelog, which
    # the person reads on the merge page. Anything else does not.
    shipping, lines = [], 0
    for c in reversed(later):
        more = None if only_run_records(git, c) else changelog_line(git, c, base) if line else None
        lines += more or 0
        if more is None and not only_run_records(git, c) or lines > 1:  # one change has one line, however many commits write it
            shipping.append(c)
    if shipping:
        return False, "the verdict is on %s; %d commit(s) that change more than the run records came after it" \
            % (sha, len(shipping))
    if later:
        return True, "only run records, the change's changelog line and merges of the base came after the verdict's commit"
    return True, "only merges of the base came after the verdict's commit"


def changelog_line(git, commit, base=None):
    """How many entries more the changelog has after a commit that touches nothing but this change's own line in it, 0 or less when that
    line got other words or went; None for every other commit, and when CHANGELOG.md is no regular file."""
    code, names = git("show", "--no-renames", "--name-only", "-z", "--format=", commit)
    if code != 0 or [f.strip() for f in (names or "").split("\0") if f.strip()] != [changelog_parts.FILE]:
        return None

    def text_at(ref):
        code, said = git("ls-tree", ref, "--", changelog_parts.FILE)
        if code != 0 or not said.strip():
            return None, code == 0
        return git("show", "%s:%s" % (ref, changelog_parts.FILE))[1], said.startswith("100")
    (old, was_file), (new, is_file) = text_at(commit + "^"), text_at(commit)
    if not was_file or not is_file or new is None:
        return None
    code, left = git("merge-base", base, commit) if base else (1, "")
    return changelog_parts.own_line_only(old, new, (text_at(left.strip())[0] or "") if code == 0 else None)


def only_run_records(git, commit):
    """True when the commit changes at least one file and every file is an issue's run record."""
    code, out = git("show", "--no-renames", "--name-only", "-z", "--format=", commit)
    files = [f.strip() for f in (out or "").split("\0") if f.strip()]
    return code == 0 and bool(files) and all(RUN_RECORD.match(f) for f in files)
