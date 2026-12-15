#!/usr/bin/env python3
"""Set the stage of intents and features after the person's answer, on the page and in the index.

Usage:
    python3 set_stage.py [<product-folder>] --stage confirmed --date 2026-12-12 --ids bi-1 fn-book
                     (the folder is <product> when none is given)
    python3 set_stage.py <product-folder> --stage confirmed --date 2026-12-12 --all-proposed
    python3 set_stage.py <product-folder> --stage dropped --date 2026-12-12 --ids fn-x --why "not needed"
    python3 set_stage.py [<product-folder>] --approve [--date 2026-12-12]

--approve is the person's plain yes to the whole model, after the last page (handoff.py runs it): every proposed part is
confirmed (none proposed is no refusal), and every open question of QUESTIONS.md that has a proposed answer is settled as
proposed. Its block goes, and it becomes one line under "## Settled", "- Q3 — <topic>: <the answer>. Decided <date>", and
one line under the Decisions of README.md. A question with no proposed answer stays open. The date is today when none is given.
Then the model's check runs, and only the check: the answer is not ok when it finds an error.

It changes only the stage: the `stage:` of each entry in _index.yaml, and the page's
"Stage:" line. A confirmed page reads "Stage: confirmed - <date>". A dropped page keeps its
title and gets one line saying why. Only proposed parts move; an id that is not in the index, or
is not proposed, refuses the whole request and changes nothing.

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

KINDS = ("intents", "features")
STAGE_LINE = re.compile(r"(\**Stage:\**\s*)[a-z]+(?:\s+-\s+\d{4}-\d{2}-\d{2})?", re.I)


def refuse(message):
    print(json.dumps({"ok": False, "error": message}))
    return 1


def main(argv):
    p = argparse.ArgumentParser(description="Set the stage of intents and features.")
    p.add_argument("product", nargs="?")
    p.add_argument("--stage", choices=["confirmed", "dropped"])
    p.add_argument("--date")
    p.add_argument("--approve", action="store_true")
    p.add_argument("--ids", nargs="*", default=[])
    p.add_argument("--all-proposed", action="store_true")
    p.add_argument("--why", default="")
    a = p.parse_args(argv)
    a.product = a.product or places.path("product")
    if a.approve:
        a.stage, a.all_proposed, a.date = "confirmed", True, a.date or datetime.date.today().isoformat()
    if not a.stage or not a.date:
        return refuse("say --stage and --date, or --approve")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
        return refuse("--date must be YYYY-MM-DD")
    if a.stage == "dropped" and not a.why.strip():
        return refuse("a dropped part needs --why")
    index_path = os.path.join(a.product, "_index.yaml")
    with open(index_path, encoding="utf-8") as fh:
        idx = yaml.safe_load(fh) or {}
    entries = {e.get("id"): e for k in KINDS for e in (idx.get(k) or []) if isinstance(e, dict)}
    ids = [i for i, e in entries.items() if e.get("stage") == "proposed"] if a.all_proposed else a.ids
    if not ids and not a.approve:
        return refuse("no ids given and none proposed")
    for i in ids:
        if i not in entries:
            return refuse("%s is not an intent or feature in the index" % i)
        if entries[i].get("stage") != "proposed":
            return refuse("%s is %s, not proposed" % (i, entries[i].get("stage")))

    pages = {}
    for i in ids:
        path = os.path.join(a.product, entries[i]["page"])
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if a.stage == "confirmed":
            new, n = STAGE_LINE.subn(lambda m: "%sconfirmed - %s" % (m.group(1), a.date), text, count=1)
            if not n:
                return refuse("%s has no Stage: line" % entries[i]["page"])
        else:
            title = text.splitlines()[0] if text.strip() else "# %s" % i
            new = "%s\n\n> Dropped on %s: %s\n" % (title, a.date, a.why.strip())
        pages[path] = new
    for path, text in pages.items():
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    for i in ids:
        entries[i]["stage"] = a.stage
    if ids:
        with open(index_path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(idx, fh, sort_keys=False, allow_unicode=True)
    out = {"ok": True, "changed": ids}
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
