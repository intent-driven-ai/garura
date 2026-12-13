#!/usr/bin/env python3
"""Check the product model /specify writes. Prints JSON; exit 1 when it fails."""
import json, os, re, sys
from collections import Counter

import yaml

BANNED = r"\b(react|vue|angular|django|rails|postgres\w*|mysql|mongodb|sqlite|aws|gcp|azure|firebase|stripe|twilio|kubernetes|docker|graphql|rest api|next\.js|node\.js|typescript|database table|endpoint|microservice|sql)\b"
INTENT_PARTS = ["**Outcome:**", "**Why:**", "**Asked by:**", "**Proof it is met:**", "**Must not:**", "**Stage:**", "**Source:**"]
FEATURE_PARTS = ["## Intent", "## Context", "## Expectation", "## Sources", "Must never"]
NUM = re.compile(r"(?<![\w.:-])(\d+(?:[.,]\d+)?)(?:\s*%|\s*(?:euros?|minutes?|hours?|days?|weeks?|months?|years?))?")
SKIP = {"README.md", "ASSUMPTIONS.md", "QUESTIONS.md"}


def md_files(base):
    for root, _d, files in os.walk(base):
        if os.path.basename(root) == "sources":
            continue
        for fn in files:
            if fn.endswith(".md"):
                yield os.path.join(root, fn)


def main(base):
    errors, warnings = [], []
    idx = yaml.safe_load(open(os.path.join(base, "_index.yaml"))) or {}
    for kind in ("intents", "domains", "capabilities", "features"):
        for e in idx.get(kind) or []:
            if not e.get("page") or not os.path.isfile(os.path.join(base, e["page"])):
                errors.append(f"{kind} {e.get('id')}: page {e.get('page')!r} does not exist")
    live = lambda e: e.get("stage") not in ("superseded", "dropped")
    served = set()
    for f in idx.get("features") or []:
        if live(f):
            served.update(f.get("intents") or [])
    for i in idx.get("intents") or []:
        if live(i) and i.get("id") not in served:
            errors.append(f"intent {i.get('id')} is served by no live feature")
    for kind in ("intents", "features", "capabilities"):
        for e in idx.get(kind) or []:
            if e.get("stage") == "superseded":
                if not e.get("replaced_by"):
                    errors.append(f"{e.get('id')}: superseded without replaced_by")
                page = os.path.join(base, e.get("page", ""))
                if os.path.isfile(page):
                    body = open(page).read()
                    if "Superseded" not in body[:400]:
                        errors.append(f"{e.get('page')}: superseded but the page does not say so at the top")
                    if len([l for l in body.splitlines() if l.strip()]) > 6:
                        errors.append(f"{e.get('page')}: superseded page must be a stub of at most five lines")

    # numbers must come from a source or carry an assumption tag on the same line
    src_text = ""
    sdir = os.path.join(base, "sources")
    for fn in os.listdir(sdir) if os.path.isdir(sdir) else []:
        src_text += open(os.path.join(sdir, fn)).read()
    src_nums = set(m.group(1) for m in NUM.finditer(src_text))
    for path in md_files(base):
        rel = os.path.relpath(path, base)
        if os.path.basename(path) in ("ASSUMPTIONS.md", "QUESTIONS.md"):
            continue
        for ln, line in enumerate(open(path), 1):
            if re.search(r"\(A\d+|\bA\d+\b|\bQ\d+\b|\.md:\d", line) or line.lstrip().startswith(("Serves:", "- brief", "- change", "#")):
                continue
            for m in NUM.finditer(line):
                n = m.group(1)
                if n in src_nums or n in ("0", "1", "2"):
                    continue
                if re.match(r"bi-|fn-|cap-|dom-", line[max(0, m.start() - 4):m.start()]):
                    continue
                warnings.append(f"{rel}:{ln}: number {n} is not in a source and has no (A#) tag")
                break

    texts = {}
    for path in md_files(base):
        rel = os.path.relpath(path, base)
        text = open(path).read()
        texts[rel] = text
        if os.path.basename(path) not in SKIP:
            hit = re.search(BANNED, text.lower())
            if hit:
                errors.append(f"{rel}: names a technology ({hit.group(0)})")
    for i in idx.get("intents") or []:
        t = texts.get(i.get("page"), "")
        for part in INTENT_PARTS:
            if part not in t:
                errors.append(f"{i.get('page')}: missing {part}")
    for f in idx.get("features") or []:
        if not live(f):
            continue
        t = texts.get(f.get("page"), "")
        for part in FEATURE_PARTS:
            if part not in t:
                errors.append(f"{f.get('page')}: missing {part}")
        if re.search(r"done means:\s*all", t, re.I):
            errors.append(f"{f.get('page')}: 'Done means: all criteria pass' adds nothing")

    # a sentence copied onto many pages belongs in README
    sentences = Counter()
    for rel, t in texts.items():
        if os.path.basename(rel) in SKIP:
            continue
        for s in set(x.strip().lower() for x in re.split(r"[.\n]", t) if len(x.strip()) > 40):
            sentences[s] += 1
    for s, n in sentences.most_common(5):
        if n >= 4:
            warnings.append(f"the same sentence appears on {n} pages; say it once in README: '{s[:80]}'")

    # every cited line must exist in its source
    for rel, t in texts.items():
        for fn, ln in re.findall(r"(\w[\w.-]*\.md):(\d+)", t):
            sp = os.path.join(base, "sources", fn)
            if os.path.isfile(sp) and int(ln) > len(open(sp).read().splitlines()):
                errors.append(f"{rel}: cites {fn}:{ln}, but {fn} has fewer lines")
    for f in idx.get("features") or []:
        t = texts.get(f.get("page"), "")
        if live(f) and t and "When it is refused" not in t:
            errors.append(f"{f.get('page')}: missing 'When it is refused'")
    if not os.path.isfile(os.path.join(base, "README.md")):
        errors.append("README.md is missing")
    if not os.path.isfile(os.path.join(base, "DATA.md")):
        errors.append("DATA.md is missing")
    for c in idx.get("capabilities") or []:
        t = texts.get(c.get("page"), "")
        if live(c) and t and "| Action |" not in t:
            errors.append(f"{c.get('page')}: missing the Actions table")
    ok = not errors
    print(json.dumps({"ok": ok, "errors": errors, "warnings": warnings[:40]}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "product"))
