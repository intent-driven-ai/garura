#!/usr/bin/env python3
"""Set the stage of intents, capabilities and features after the person named them, on the page and in the index.

Usage:
    python3 set_stage.py [<product-folder>] --stage confirmed --date 2026-12-12 --ids bi-1 cap-booking fn-book
                     (the folder is <product> when none is given)
    python3 set_stage.py <product-folder> --stage dropped --date 2026-12-12 --ids fn-x --why "not needed"
    python3 set_stage.py [<product-folder>] --approve --issue-dir <I> [--date 2026-12-12]

Nothing is confirmed that the person did not name (S5, S32): there is no way to confirm every proposed part at once.

--approve is the person's yes to the last page (handoff.py runs it). It confirms exactly the parts that page named, as
features.py kept them in <W>/last-named.json when it made the page: from a brief, the business intents and capabilities
(their features come next, each by name, on a page of their own); from code, nothing new, since each capability and each
feature was confirmed by name on its own page. Every open question of QUESTIONS.md that has a proposed answer, all of
which the page shows, is settled as proposed: its block goes, and it becomes one line under "## Settled", "- Q3 — <topic>:
<the answer>. Decided <date>", and one line under the Decisions of README.md. A question with no proposed answer stays
open. The date is today when none is given. Then the model's check runs, and only the check: the answer is not ok when it
finds an error.

It changes only the stage: the `stage:` of each entry in _index.yaml, and the page's "Stage:" line. A confirmed page reads
"Stage: confirmed - <date>"; a capability page that has no Stage line keeps its words, and its entry reads "confirmed -
<date>". A dropped page keeps its title and gets one line saying why. Only proposed parts move (a capability with no stage
is proposed); an id that is not in the index, or is not proposed, refuses the whole request and changes nothing.

It prints one line of JSON and exits 0 on success, 1 on a refusal:
    {"ok": true, "changed": ["bi-1", "fn-book"]}
"""
import argparse
import datetime
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places  # noqa: E402

KINDS = ("intents", "capabilities", "features")
STAGE_LINE = re.compile(r"(\**Stage:\**\s*)[a-z]+(?:\s+-\s+\d{4}-\d{2}-\d{2})?", re.I)


class Refused(Exception):
    pass


def refuse(message):
    print(json.dumps({"ok": False, "error": message}))
    return 1


def proposed(entry):
    stage = str(entry.get("stage") or "").split()[:1]
    return stage == ["proposed"] or not stage and entry.get("_kind") == "capabilities"


def apply(product, stage, date, ids, why=""):
    """Set `stage` on each of `ids`, all or none. Returns the ids changed; raises Refused."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date or ""):
        raise Refused("--date must be YYYY-MM-DD")
    if stage == "dropped" and not why.strip():
        raise Refused("a dropped part needs --why")
    index_path = os.path.join(product, "_index.yaml")
    with open(index_path, encoding="utf-8") as fh:
        idx = yaml.safe_load(fh) or {}
    entries = {}
    for k in KINDS:
        for e in idx.get(k) or []:
            if isinstance(e, dict):
                entries[e.get("id")] = e
                e["_kind"] = k
    try:
        for i in ids:
            if i not in entries:
                raise Refused("%s is not an intent, capability or feature in the index" % i)
            if not proposed(entries[i]):
                raise Refused("%s is %s, not proposed" % (i, entries[i].get("stage")))
        pages, plain = {}, set()
        for i in ids:
            path = os.path.join(product, entries[i]["page"])
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            if stage == "confirmed":
                new, n = STAGE_LINE.subn(lambda m: "%sconfirmed - %s" % (m.group(1), date), text, count=1)
                if not n and entries[i]["_kind"] != "capabilities":
                    raise Refused("%s has no Stage: line" % entries[i]["page"])
                if not n:
                    plain.add(i)
            else:
                title = text.splitlines()[0] if text.strip() else "# %s" % i
                new = "%s\n\n> Dropped on %s: %s\n" % (title, date, why.strip())
            pages[path] = new
    finally:
        for e in entries.values():
            e.pop("_kind", None)
    for path, text in pages.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    for i in ids:
        entries[i]["stage"] = "%s - %s" % (stage, date) if i in plain else stage
    if ids:
        with open(index_path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(idx, fh, sort_keys=False, allow_unicode=True)
    return list(ids)


def named_on_last_page(issue_dir):
    """The ids the last page named for the yes to confirm, as features.py kept them when it made the page."""
    path = os.path.join(places.path("context", issue_dir=issue_dir.rstrip("/")), "specify-product", "last-named.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return list(json.load(fh).get("confirm") or [])
    except (OSError, ValueError):
        return []


def main(argv):
    p = argparse.ArgumentParser(description="Set the stage of intents, capabilities and features.")
    p.add_argument("product", nargs="?")
    p.add_argument("--stage", choices=["confirmed", "dropped"])
    p.add_argument("--date")
    p.add_argument("--approve", action="store_true")
    p.add_argument("--issue-dir")
    p.add_argument("--ids", nargs="*", default=[])
    p.add_argument("--why", default="")
    a = p.parse_args(argv)
    a.product = a.product or places.path("product")
    if a.approve:
        a.stage, a.date = "confirmed", a.date or datetime.date.today().isoformat()
        a.ids = named_on_last_page(a.issue_dir) if a.issue_dir else []
    if not a.stage or not a.date:
        return refuse("say --stage and --date, or --approve")
    if not a.ids and not a.approve:
        return refuse("no ids given: name each part the person named")
    try:
        changed = apply(a.product, a.stage, a.date, a.ids, a.why)
    except Refused as exc:
        return refuse(str(exc))
    out = {"ok": True, "changed": changed}
    if a.approve:  # the check alone runs after the yes: no agent, and no second review (S5)
        import check_product_model
        out["settled"] = settle(a.product, a.date)
        found = check_product_model.check(a.product)
        out.update(ok=found["ok"], errors=found["errors"])
    print(json.dumps(out))
    return 0 if out["ok"] else 1


OPEN = re.compile(r"(?m)^(?=#{2,4}\s+Q\d+\b)")


def settle(product, date, only=None, answers=None):
    """Each open question with a proposed answer, settled as proposed: one line under Settled, and one under README's Decisions.
    `only` limits it to those questions; `answers` ({Q4: the person's words}) settles a question as the person answered it."""
    answers = answers or {}
    path, readme = os.path.join(product, "QUESTIONS.md"), os.path.join(product, "README.md")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    body, mark, settled = text.partition("\n## Settled")
    keep, lines, done = [], [], []
    for block in OPEN.split(body):
        head = re.match(r"#{2,4}\s+(Q\d+)\b\s*[:\u2014\u2013-]?\s*(.*)", block)
        answer = re.search(r"(?mi)^\s*[-*]\s+(?:\*\*)?proposed answer(?:\*\*)?\s*:(?:\*\*)?[ \t]*(.*)$", block)
        said = answers.get(head[1]) if head else None
        if not head or (only is not None and head[1] not in only) or not said and (
                not answer or not answer[1].strip() or answer[1].strip().lower().startswith("none")):
            keep.append(block)
            continue
        done.append(head[1])
        lines.append("- %s \u2014 %s: %s. Decided %s" % (head[1], head[2].strip().rstrip("."), (said or answer[1]).strip().rstrip("."), date))
    if not done:
        return []
    rest = settled.lstrip("\n") if mark else ""
    text = "".join(keep).rstrip("\n") + "\n\n## Settled\n" + "".join(line + "\n" for line in lines) + rest
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as fh:
            words = fh.read()
        found = re.search(r"(?m)^##\s+Decisions\s*$", words)
        if found:
            nxt = re.search(r"(?m)^##\s", words[found.end():])
            at = found.end() + nxt.start() if nxt else len(words)
            words = words[:at].rstrip("\n") + "\n" + "".join(line[2:].join(("- ", "\n")) for line in lines) + ("\n" if nxt else "") + words[at:]
            with open(readme, "w", encoding="utf-8") as fh:
                fh.write(words)
    return done


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
