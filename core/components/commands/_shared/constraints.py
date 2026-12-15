#!/usr/bin/env python3
"""Read the quality bar, <arch>/CONSTRAINTS.md: the rows of its "## Enforced" table.

Used by build-work (the checks at a checkpoint) and validate-work (the lenses). Python 3, standard
library only.
"""
import os
import re

COMMAND = re.compile(r"`([^`]+)`")


def enforced_rows(path):
    """The rows of the '## Enforced' table, each as a dict keyed by the lower-case header; None when
    there is no file."""
    if not path or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    rows, header, inside = [], None, False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower().startswith("enforced")
            header = None
            continue
        if not inside or not line.strip().startswith("|"):
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip()[1:].rstrip("|"))]
        if header is None:
            header = [c.lower() for c in cells]
        elif not all(re.match(r"^:?-+:?$", c) for c in cells if c):
            rows.append(dict(zip(header, cells)))
    return rows


def command_of(row):
    """The command in the row's "Checked by" cell, or an empty string."""
    found = COMMAND.findall(row.get("checked by", ""))
    return found[0].strip() if found else ""
