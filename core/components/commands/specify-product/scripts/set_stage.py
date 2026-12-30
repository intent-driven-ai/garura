#!/usr/bin/env python3
"""Set the stage of intents, capabilities and features after the person named them, on the page and in the index.

Usage:
    python3 set_stage.py [<product-folder>] --stage confirmed --date 2026-12-12 --ids bi-1 cap-booking fn-book
                     (the folder is <product> when none is given)
    python3 set_stage.py <product-folder> --stage dropped --date 2026-12-12 --ids fn-x --why "not needed"
    python3 set_stage.py [<product-folder>] --approve --issue-dir <I> [--date 2026-12-12]

Nothing is confirmed that the person did not name (S5, S32): there is no way to confirm every proposed part at once.

--approve is the person's yes to the last page (handoff.py runs it). It confirms exactly the parts that page named, as
features.py kept them in <W>/last-named.json when it made the page: from a brief, the business intents, the capabilities and
the features of the change, less those the person refused in the same reply; from code, nothing new, since each capability and each
feature was confirmed by name on its own page. Then each business intent whose live capabilities in _index.yaml (its
`intents:`) are all confirmed is confirmed with them, and recorded in <evidence>/approvals.md with the approvals of those
capabilities (S5): from code, the person's yes on each capability's page; from a brief, the yes to the last page. An intent
that no live capability serves, such as one served by a dropped capability alone, stays proposed. Every open question of QUESTIONS.md that has a proposed answer, all of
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
import approvals  # noqa: E402
import places  # noqa: E402
import stop_page  # noqa: E402

KINDS = ("intents", "capabilities", "features")
STAGE_LINE = re.compile(r"(?m)^([ \t]*(?:[-*][ \t]+)?(?:\**Serves:[^\n]*?)?\**Stage:\**[ \t]*)(?:proposed|confirmed|dropped|superseded)\b(?:\s+-\s+\d{4}-\d{2}-\d{2})?", re.I)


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


def reopen(product, ids):
    """A confirmed part whose page a run changed waits for the person's word again: proposed, on its page and in the index. Returns those it changed."""
    path = os.path.join(product, "_index.yaml")
    with open(path, encoding="utf-8") as fh:
        idx = yaml.safe_load(fh) or {}
    done = [e for k in KINDS for e in idx.get(k) or [] if isinstance(e, dict) and e.get("id") in ids and stage_word(e) == "confirmed"]
    for e in done:
        e["stage"] = "proposed"
        page = os.path.join(product, str(e.get("page")))
        if os.path.isfile(page):
            with open(page, encoding="utf-8") as fh:
                text = fh.read()
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(STAGE_LINE.sub(lambda m: m.group(1) + "proposed", text, count=1))
    if done:
        with open(path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(idx, fh, sort_keys=False, allow_unicode=True)
    return [e["id"] for e in done]


def back_to(product, then):
    """{id: (its entry, its page) as they were}: a part that is only proposed because its page had changed, and says what it said again, has its yes back."""
    path = os.path.join(product, "_index.yaml")
    with open(path, encoding="utf-8") as fh:
        idx = yaml.safe_load(fh) or {}
    done = [e for k in KINDS for e in idx.get(k) or [] if isinstance(e, dict) and e.get("id") in then and stage_word(e) == "proposed"]
    for e in done:
        was, text = then[e["id"]]
        e["stage"] = was["stage"]
        page, line = os.path.join(product, str(e.get("page"))), STAGE_LINE.search(text)
        if line and os.path.isfile(page):
            with open(page, encoding="utf-8") as fh:
                now = fh.read()
            with open(page, "w", encoding="utf-8") as fh:
                fh.write(STAGE_LINE.sub(lambda m: m.group(1) + line.group(0)[len(line.group(1)):], now, count=1))
    if done:
        with open(path, "w", encoding="utf-8") as fh:
            yaml.safe_dump(idx, fh, sort_keys=False, allow_unicode=True)
    return [e["id"] for e in done]


def stage_word(entry):
    return (str(entry.get("stage") or "").split() or [""])[0].lower()


def served(product):
    """{intent id: [capability entries]}: each proposed business intent that live capabilities serve (their `intents:` in the
    index), every one of them confirmed. An intent no live capability serves (a dropped capability alone) is not in it."""
    try:
        with open(os.path.join(product, "_index.yaml"), encoding="utf-8") as fh:
            idx = yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError):
        return {}
    caps = [c for c in idx.get("capabilities") or [] if isinstance(c, dict) and stage_word(c) not in ("superseded", "dropped")]
    out = {}
    for i in idx.get("intents") or []:
        if not isinstance(i, dict) or stage_word(i) != "proposed":
            continue
        mine = [c for c in caps if i.get("id") in (c.get("intents") or [])]
        if mine and all(stage_word(c) == "confirmed" for c in mine):
            out[i["id"]] = mine
    return out


def approval_of(issue_dir, cap, root="."):
    """The approval that confirmed a capability: from code, the person's yes on its own page (cap-<map>/answer.json); else the
    last approval of /specify-product, which is the yes to the last page."""
    work = os.path.join(root, places.path("context", root, issue_dir=issue_dir.rstrip("/")), "specify-product")
    try:
        with open(os.path.join(work, "cap-%s" % cap.get("map"), "answer.json"), encoding="utf-8") as fh:
            said = json.load(fh)
        return {"at": said["on"], "by": said["by"], "words": said["words"]}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    given = [e for e in approvals.read(os.path.join(root, issue_dir)) if e["command"] == "specify-product"]
    return {"at": given[-1]["at"], "by": given[-1]["by"].split(", for ")[0], "words": given[-1]["words"]} if given else None


def confirm_served(product, date, issue_dir, root="."):
    """Confirm each business intent whose live capabilities are all confirmed, and record it with their approvals (S5, S32).
    Returns the intents confirmed."""
    ready = served(product)
    if not ready:
        return []
    apply(product, "confirmed", date, list(ready))
    for bi, caps in ready.items():
        given = [(c.get("id"), approval_of(issue_dir, c, root)) for c in caps]
        given = [(c, g) for c, g in given if g]
        if not given:
            continue
        approvals.add(os.path.join(root, issue_dir), {
            "at": max(g["at"] for _, g in given), "command": "specify-product",
            "by": "%s, for business intent %s, confirmed with its capabilities %s" % (given[-1][1]["by"], bi, ", ".join(c for c, _ in given)),
            "words": "; ".join("%s: %s" % (c, g["words"]) for c, g in given)})
    return list(ready)


def named_on_last_page(issue_dir):
    """The ids the last page named for the yes to confirm, as features.py kept them when it made the page."""
    path = os.path.join(places.path("context", issue_dir=issue_dir.rstrip("/")), "specify-product", "last-named.json")
    try:
        with open(path, encoding="utf-8") as fh:
            return list(json.load(fh).get("confirm") or [])
    except (OSError, ValueError):
        return []


def asked_on_last_page(issue_dir):
    """The questions the last page asked, which are all its yes settles; None when it asked every open one (a model written from code)."""
    path = os.path.join(places.path("context", issue_dir=issue_dir.rstrip("/")), "specify-product", "last-named.json")
    try:
        with open(path, encoding="utf-8") as fh:
            asked = json.load(fh).get("questions")
    except (OSError, ValueError):
        return None
    return None if asked is None else set(asked)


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
    if a.approve and a.issue_dir:  # each intent whose capabilities are now all confirmed is confirmed with them
        try:
            out["intents"] = confirm_served(a.product, a.date, a.issue_dir)
        except Refused as exc:
            return refuse(str(exc))
    if a.approve:  # the check alone runs after the yes: no agent, and no second review (S5)
        import check_product_model
        out["settled"] = settle(a.product, a.date, only=asked_on_last_page(a.issue_dir) if a.issue_dir else None, issue_dir=a.issue_dir)
        found = check_product_model.check(a.product)
        out.update(ok=found["ok"], errors=found["errors"])
    print(json.dumps(out))
    return 0 if out["ok"] else 1


WRITTEN = "decided.json"


def decide(product, said, issue_dir=None):
    """One line for each decision under README's Decisions, when it has that part. Of a run (`issue_dir`) they are kept beside it, word for word: the
    person knows them, so they bring no page back (features.py)."""
    readme = os.path.join(product, "README.md")
    if not said or not os.path.isfile(readme):
        return
    with open(readme, encoding="utf-8") as fh:
        words = fh.read()
    found = re.search(r"(?m)^##\s+Decisions\s*$", words)
    if found:
        nxt = re.search(r"(?m)^##\s", words[found.end():])
        at = found.end() + nxt.start() if nxt else len(words)
        words = words[:at].rstrip("\n") + "\n" + "".join("- %s\n" % line for line in said) + ("\n" if nxt else "") + words[at:]
        with open(readme, "w", encoding="utf-8") as fh:
            fh.write(words)
        if issue_dir:
            path = os.path.join(places.path("context", issue_dir=issue_dir.rstrip("/")), "specify-product", WRITTEN)
            before = written_by_script(path)
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(before + list(said), fh, indent=1, ensure_ascii=False)


def written_by_script(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return list(json.load(fh))
    except (OSError, ValueError):
        return []


def settle(product, date, only=None, answers=None, issue_dir=None):
    """Each open question with a proposed answer, settled as proposed: one line at the top of Settled, and one under README's
    Decisions. A question's block goes from wherever it stands, above or below Settled. `only` limits it to those questions;
    `answers` ({Q4: the person's words}) settles a question as the person answered it."""
    answers = answers or {}
    path = os.path.join(product, "QUESTIONS.md")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    cut, lines, done = [], [], []
    for qid, start, end in stop_page.question_spans(text):
        block = text[start:end]
        head = stop_page.HEAD.match(block)
        answer = re.search(r"(?mi)^\s*[-*]\s+(?:\*\*)?proposed answer(?:\*\*)?\s*:(?:\*\*)?[ \t]*(.*)$", block)
        said = answers.get(qid)
        if (only is not None and qid not in only) or not said and (
                not answer or not answer[1].strip() or answer[1].strip().lower().startswith("none")):
            continue
        done.append(qid)
        cut.append((start, end))
        lines.append("- %s \u2014 %s: %s. Decided %s" % (qid, head[2].strip().rstrip("."), (said or answer[1]).strip().rstrip("."), date))
    if not done:
        return []
    for start, end in reversed(cut):
        text = text[:start] + text[end:]
    text = re.sub(r"\n{3,}", "\n\n", text)
    body, mark, rest = text.partition("\n## Settled")
    rest = rest.split("\n", 1)[1].lstrip("\n") if mark and "\n" in rest else ""
    text = body.rstrip("\n") + "\n\n## Settled\n" + "".join(line + "\n" for line in lines) + rest
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.rstrip("\n") + "\n")
    decide(product, [line[2:] for line in lines], issue_dir)
    return done


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
