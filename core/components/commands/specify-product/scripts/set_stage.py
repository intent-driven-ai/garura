#!/usr/bin/env python3
"""Set the stage of intents and features after the person's answer, on the page and in the index.

Usage:
    python3 set_stage.py [<product-folder>] --stage confirmed --date 2026-12-12 --ids bi-1 fn-book
                     (the folder is <product> when none is given)
    python3 set_stage.py <product-folder> --stage confirmed --date 2026-12-12 --all-proposed
    python3 set_stage.py <product-folder> --stage dropped --date 2026-12-12 --ids fn-x --why "not needed"

It changes only the stage: the `stage:` of each entry in _index.yaml, and the page's
"Stage:" line. A confirmed page reads "Stage: confirmed - <date>". A dropped page keeps its
title and gets one line saying why. Only proposed parts move; an id that is not in the index, or
is not proposed, refuses the whole request and changes nothing.

It prints one line of JSON and exits 0 on success, 1 on a refusal:
    {"ok": true, "changed": ["bi-1", "fn-book"]}
"""
import argparse
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import places  # noqa: E402

KINDS = ("intents", "features")
STAGE_LINE = re.compile(r"(\**Stage:\**\s*)[a-z]+(?:\s+-\s+\d{4}-\d{2}-\d{2})?", re.I)


def refuse(message):
    print(json.dumps({"ok": False, "error": message}))
    return 1


def main(argv):
    p = argparse.ArgumentParser(description="Set the stage of intents and features.")
    p.add_argument("product", nargs="?")
    p.add_argument("--stage", required=True, choices=["confirmed", "dropped"])
    p.add_argument("--date", required=True)
    p.add_argument("--ids", nargs="*", default=[])
    p.add_argument("--all-proposed", action="store_true")
    p.add_argument("--why", default="")
    a = p.parse_args(argv)
    a.product = a.product or places.path("product")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.date):
        return refuse("--date must be YYYY-MM-DD")
    if a.stage == "dropped" and not a.why.strip():
        return refuse("a dropped part needs --why")
    index_path = os.path.join(a.product, "_index.yaml")
    with open(index_path, encoding="utf-8") as fh:
        idx = yaml.safe_load(fh) or {}
    entries = {e.get("id"): e for k in KINDS for e in (idx.get(k) or []) if isinstance(e, dict)}
    ids = [i for i, e in entries.items() if e.get("stage") == "proposed"] if a.all_proposed else a.ids
    if not ids:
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
    with open(index_path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(idx, fh, sort_keys=False, allow_unicode=True)
    print(json.dumps({"ok": True, "changed": ids}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
