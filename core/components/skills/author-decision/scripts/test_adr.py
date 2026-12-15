#!/usr/bin/env python3
"""test_adr.py — fixture tests for adr.py: number, lint, the register (index), overlaps, forward
pointers (with and without a Status line), retiring a record superseded in full, and accept.
Markdown ADRs only.

    python3 test_adr.py
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adr  # noqa: E402

PASSED = 0
FAILED = 0


def check(name, cond):
    global PASSED, FAILED
    if cond:
        PASSED += 1
        print(f"  [PASS] {name}")
    else:
        FAILED += 1
        print(f"  [FAIL] {name}")
        if os.environ.get("PYTEST_CURRENT_TEST"):
            raise AssertionError(name)


GOOD_MD = """# ADR 003 — Keep the cache in memory for now

**Status:** Accepted
**Date:** 2026-10-15
**Level:** framework
**Decided by:** the tech lead · **Decided in:** #632 (a test)
**Amends:** ADR 001 — the storage section
**Affects:** `core/cache.py`, `/design-tech`
**ICE impact:** none — no agent intent changes
**Business intent check:** none

## Context

The cache is small.

## Decision

Keep it in memory.

## Consequences

### Positive

- Simple.

## Alternatives Considered

- **A database** — too heavy for now.
"""

OLD_MD = """# ADR 001: Store the cache on disk

**Status:** Accepted
**Date:** 2026-01-01

## Context

Text about `core/cache.py`.

## Decision

On disk.
"""

LEGACY_MD = """# ADR 002: A record with no status line

## Context

Old text about `/design-tech`.
"""

def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def folder(tmp):
    d = os.path.join(tmp, "adr")
    os.makedirs(d)
    write(os.path.join(d, "001-cache-on-disk.md"), OLD_MD)
    write(os.path.join(d, "002-legacy.md"), LEGACY_MD)
    write(os.path.join(d, "003-cache-in-memory.md"), GOOD_MD)
    write(os.path.join(d, "SUPERSEDED-004-gone.md"), "# ADR 004: Gone\n")
    return d


def run(argv):
    from io import StringIO
    old, sys.stdout = sys.stdout, StringIO()
    try:
        code = adr.main(argv)
        out = sys.stdout.getvalue()
    finally:
        sys.stdout = old
    try:
        return code, json.loads(out)
    except ValueError:
        return code, out


def test_number_and_index():
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        code, out = run(["number", "--dir", d])
        check("the next number counts superseded files too", code == 0 and out["next"] == "005")
        idx = os.path.join(tmp, "_index.md")
        code, _ = run(["index", "--dir", d, "--out", idx])
        text = open(idx).read()
        check("the index lists every ADR with its status",
              code == 0 and "| [001](001-cache-on-disk.md) | Store the cache on disk | Accepted |\n" in text
              and "(not recorded)" in text and "| Superseded |" in text)
        check("the register holds no date, summary or reason", "| Date |" not in text and "2026-10-15" not in text)
    status = ("Accepted — amended in part by [ADR 007](007-a.md): §2; and by [ADR 009](009-b.md): §3; "
              "and superseded by [ADR 012](012-c.md): in part — §4")
    check("the index names the newer ADRs that supersede or amend an accepted one",
          adr.index_status(status, "005-x.md") == "Accepted; superseded in part by 012; amended in part by 007, 009")
    check("an accepted ADR with no pointer stays plain",
          adr.index_status("Accepted", "005-x.md") == "Accepted")
    check("a full supersede names the newer ADR",
          adr.index_status("Superseded by [ADR 012](012-c.md)", "005-x.md") == "Superseded by 012")
    check("a pointer to a retired record still counts",
          adr.index_status("Accepted — amended in part by ADR 012 (retired): §2", "005-x.md") == "Accepted; amended in part by 012")


def test_lint():
    with tempfile.TemporaryDirectory() as tmp:
        good = write(os.path.join(tmp, "003-x.md"), GOOD_MD)
        code, out = run(["lint", "--adr", good])
        check("a Markdown ADR written from the template is valid", code == 0 and out["valid"])
        for label, broken in (
                ("a missing ICE impact line", GOOD_MD.replace("**ICE impact:** none — no agent intent changes\n", "")),
                ("a bad status", GOOD_MD.replace("**Status:** Accepted", "**Status:** Maybe")),
                ("a bad business intent check", GOOD_MD.replace("**Business intent check:** none",
                                                                  "**Business intent check:** perhaps")),
                ("a missing section", GOOD_MD.replace("## Alternatives Considered\n\n- **A database** — too heavy for now.\n", "")),
                ("an accepted ADR with no one who accepted it", GOOD_MD.replace("**Decided by:** the tech lead · ", "")),
                ("a bad title line", GOOD_MD.replace("# ADR 003 — ", "# Decision: "))):
            path = write(os.path.join(tmp, "bad.md"), broken)
            code, out = run(["lint", "--adr", path])
            check(f"{label} is caught", code == 2 and out["problems"])
        check("an unreadable file exits 3", run(["lint", "--adr", os.path.join(tmp, "nope.md")])[0] == 3)
        point = ("\n## For the Person Who Accepts This\n\n### The cache page is out of date\n\n"
                 "- **What and where:** the cache page, docs/cache.md\n"
                 "- **What is wrong, or worth knowing:** it says ten minutes; the code says one hour\n"
                 "- **Why it matters:** an operator tunes the wrong value\n"
                 "- **What this decision does:** nothing — a later change fixes the page\n"
                 "- **What you decide:** nothing\n")
        with_point = GOOD_MD.replace("\n## Decision", point + "\n## Decision", 1)
        code, out = run(["lint", "--adr", write(os.path.join(tmp, "005-p.md"), with_point)])
        check("a Markdown ADR whose accepter points have their five parts is valid", code == 0)
        short = with_point.replace("- **Why it matters:** an operator tunes the wrong value\n", "")
        code, out = run(["lint", "--adr", write(os.path.join(tmp, "006-p.md"), short)])
        check("an accepter point with a part missing is caught",
              code == 2 and any("Why it matters" in p for p in out["problems"]))


def test_overlaps():
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        code, out = run(["overlaps", "--adr", os.path.join(d, "003-cache-in-memory.md"), "--dir", d])
        got = {c["adr"]: c for c in out["candidates"]}
        check("an ADR it names is a candidate", "001" in got and got["001"]["named_in_new"])
        check("an ADR sharing a path or command is a candidate", "002" in got and got["002"]["shared_paths"] == ["/design-tech"])
        check("the new ADR is not its own candidate", "003" not in got)


def test_pointer():
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        new = os.path.join(d, "003-cache-in-memory.md")
        old = os.path.join(d, "001-cache-on-disk.md")
        code, _ = run(["pointer", "--older", old, "--newer", new, "--kind", "amended", "--what", "the storage section"])
        text = open(old).read()
        check("an amended ADR gains a forward pointer on its Status line only",
              code == 0 and "**Status:** Accepted — amended in part by [ADR 003](003-cache-in-memory.md): "
              "the storage section" in text and text.replace(text.split("\n")[2], "") ==
              OLD_MD.replace(OLD_MD.split("\n")[2], ""))
        code, out = run(["pointer", "--older", old, "--newer", new, "--kind", "amended"])
        check("pointing twice changes nothing", code == 0 and out.get("unchanged"))
        dotted = write(os.path.join(d, "005-dotted.md"), OLD_MD.replace("**Status:** Accepted",
                                                                        "**Status:** Accepted — amended by ADR 004."))
        run(["pointer", "--older", dotted, "--newer", new, "--kind", "amended"])
        check("a Status line ending in a full stop is joined cleanly",
              "amended by ADR 004; and amended in part by [ADR 003]" in open(dotted).read())
        legacy = os.path.join(d, "002-legacy.md")
        run(["pointer", "--older", legacy, "--newer", new, "--kind", "superseded", "--what", "the context"])
        text = open(legacy).read()
        check("an ADR with no Status line gains one under its title, nothing else",
              text.startswith("# ADR 002: A record with no status line\n\n**Status:** (not recorded) — "
                              "superseded by [ADR 003](003-cache-in-memory.md): the context"))
        check("the rest of that ADR is unchanged", text.endswith(LEGACY_MD.split("\n", 1)[1]))


RETIRED_001 = ("| 001 | Store the cache on disk | Retired, replaced by ADR 003; "
               "deleted in the commit that accepted ADR 003 |")


def test_retire():
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        new = os.path.join(d, "003-cache-in-memory.md")
        old = os.path.join(d, "001-cache-on-disk.md")
        code, out = run(["pointer", "--older", old, "--newer", new, "--kind", "superseded", "--what", "full"])
        register = open(os.path.join(d, "_index.md")).read()
        check("a record superseded in full is deleted", code == 0 and not os.path.exists(old) and out["retired"] == "001")
        check("the register gains its one retired line", RETIRED_001 in register)
        check("the register no longer links the deleted file", "001-cache-on-disk.md" not in register)
        run(["index", "--dir", d, "--out", os.path.join(d, "_index.md")])
        register = open(os.path.join(d, "_index.md")).read()
        check("a rebuilt register keeps the retired line", RETIRED_001 in register
              and "| [003](003-cache-in-memory.md) | Keep the cache in memory for now | Accepted |" in register)
        code, out = run(["pointer", "--older", old, "--newer", new, "--kind", "superseded"])
        check("retiring it again with the same record changes nothing", code == 0 and out.get("unchanged"))
        other = write(os.path.join(d, "006-other.md"), GOOD_MD.replace("ADR 003", "ADR 006"))
        check("a retired record cannot be superseded by another",
              run(["pointer", "--older", old, "--newer", other, "--kind", "superseded"])[0] == 2)
        os.remove(os.path.join(d, "006-other.md"))
        os.remove(os.path.join(d, "SUPERSEDED-004-gone.md"))
        run(["retire", "--adr", new, "--by", "009"])
        code, out = run(["number", "--dir", d])
        check("a retired number is never given out again", code == 0 and out["next"] == "004")
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        new = os.path.join(d, "003-cache-in-memory.md")
        old = os.path.join(d, "001-cache-on-disk.md")
        run(["pointer", "--older", old, "--newer", new, "--kind", "superseded", "--what", "in full — the whole store"])
        check("\"in full\" with a note is a full supersede", not os.path.exists(old))
        legacy = os.path.join(d, "002-legacy.md")
        run(["pointer", "--older", legacy, "--newer", new, "--kind", "superseded", "--what", "the context"])
        check("a record superseded only in part stays", os.path.exists(legacy))
        code, out = run(["retire", "--adr", legacy, "--by", "003", "--deleted-in", "commit 1a2b3c4"])
        check("retire names the commit it is given",
              code == 0 and "| 002 | A record with no status line | Retired, replaced by ADR 003; deleted in commit 1a2b3c4 |"
              in open(os.path.join(d, "_index.md")).read())


def test_accept_retires():
    with tempfile.TemporaryDirectory() as tmp:
        d = folder(tmp)
        prop = (GOOD_MD.replace("**Status:** Accepted", "**Status:** Proposed")
                .replace("**Decided by:** the tech lead · ", "")
                .replace("**Amends:** ADR 001 — the storage section",
                         "**Supersedes:** ADR 001 (in full) · ADR 002 (in part — the context)"))
        new = write(os.path.join(d, "003-cache-in-memory.md"), prop)
        code, out = run(["accept", "--adr", new, "--by", "the tech lead", "--date", "2026-10-16"])
        check("accepting a record retires each record it supersedes in full",
              code == 0 and out["retired"] == ["001"] and not os.path.exists(os.path.join(d, "001-cache-on-disk.md"))
              and RETIRED_001 in open(os.path.join(d, "_index.md")).read())
        check("a record it supersedes in part stays", os.path.exists(os.path.join(d, "002-legacy.md")))


def test_accept():
    with tempfile.TemporaryDirectory() as tmp:
        prop = GOOD_MD.replace("**Status:** Accepted", "**Status:** Proposed").replace("**Decided by:** the tech lead · ", "")
        path = write(os.path.join(tmp, "003-x.md"), prop)
        code, _ = run(["accept", "--adr", path, "--by", "the tech lead", "--date", "2026-10-16"])
        text = open(path).read()
        check("a proposed ADR is accepted, naming the person and the date",
              code == 0 and "**Status:** Accepted" in text and "**Decided by:** the tech lead" in text
              and "**Date:** 2026-10-16" in text and run(["lint", "--adr", path])[0] == 0)
        check("an ADR already accepted is not accepted again",
              run(["accept", "--adr", path, "--by", "the tech lead", "--date", "2026-10-16"])[0] == 2)
        path = write(os.path.join(tmp, "004-y.md"), prop)
        check("no person, no acceptance", run(["accept", "--adr", path, "--by", " ", "--date", "x"])[0] == 2)


def test_edges():
    with tempfile.TemporaryDirectory() as tmp:
        prop = GOOD_MD.replace("**Status:** Accepted", "**Status:** Proposed").replace("**Decided by:** the tech lead · ", "")
        path = write(os.path.join(tmp, "003-x.md"), prop)
        code, _ = run(["accept", "--adr", path, "--by", "CORP\\lead", "--date", "2026-10-16"])
        check("a name with a backslash is accepted as written", code == 0 and "**Decided by:** CORP\\lead" in open(path).read())
        binary = os.path.join(tmp, "b.md")
        with open(binary, "wb") as fh:
            fh.write(b"\xff\xfe\x00garbage")
        check("a file that is not text exits 3", run(["lint", "--adr", binary])[0] == 3)
        d = folder(tmp)
        new = os.path.join(d, "003-cache-in-memory.md")
        old = os.path.join(d, "001-cache-on-disk.md")
        run(["pointer", "--older", old, "--newer", new, "--kind", "superseded"])
        other = write(os.path.join(d, "006-other.md"), GOOD_MD.replace("ADR 003", "ADR 006"))
        check("a second full supersede is refused", run(["pointer", "--older", old, "--newer", other, "--kind", "superseded"])[0] == 2)


def main():
    for test in (test_number_and_index, test_lint, test_overlaps, test_pointer, test_retire, test_accept_retires, test_accept, test_edges):
        print(test.__name__)
        test()
    print(f"\n{PASSED} passed, {FAILED} failed")
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
