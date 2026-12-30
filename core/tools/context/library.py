#!/usr/bin/env python3
"""
library.py — what the context holds, as the finder sees it: one entry for each page, note or decision.

An entry has its tier, its place (path and version), its kind, its title and, for the model that chooses, a few
lines on when it applies, taken from the page by script. Nothing outside the finder sees a place.

What is read, and nothing else:
  this issue      its ticket (specs/issue.md, or issue.md in an older folder), the questions put to a person and their answers, and every context update a
                  person approved and that was applied. A list of what may be read, never of what may not: so the hidden
                  eval, another issue's folder, a draft that waits, a review's findings, a run's record and another
                  agent's answer are out of reach whatever they are called.
  this project    the folders of project context, then the decision records that are accepted. A superseded, rejected
                  or proposed decision is never read. An answer from outside that a person approved and that was kept for the
                  project counts as a decision (learning.py). Judging a lesson (judging.py) names the folders of the project's decision
                  records and written standards itself: `records` and `standards` read those, as entries of its own search only.
  Phoenix         the pages at the approved version, and the rules for choosing (rules.py). Their list is kept on the machine (Catalogue).

Standard library only.
"""

import hashlib
import json
import os
import re
import time

import pull as phoenix_git
import rules
from gathered import folder_of, write_whole

KINDS = ["engineering-practices", "technical-standards", "domain-knowledge", "templates", "project-decisions"]
FROM = {"short-term": "this-issue", "project": "this-project", "phoenix": "phoenix"}
FOLDERS = (("knowledge/domains/", "domain-knowledge"), ("knowledge/architecture/", "technical-standards"),
           ("knowledge/technology/", "technical-standards"), ("standards/templates/", "templates"),
           ("standards/schemas/", "templates"), ("knowledge/", "engineering-practices"),
           ("standards/rules/", "engineering-practices"),
           ("design/", "technical-standards"), ("templates/", "templates"), ("domain-knowledge/", "domain-knowledge"))  # shelves of a project's own context; its standards and work-intelligence are engineering practices
DAY = 24 * 3600
ANSWERS = "answers"  # in the project's long-term context: the approved answers that were kept for the project
LEARNING = "learning"  # beside it: what the project passes on to Phoenix context. No lookup reads it
ANSWER = "## Answer"  # the heading over an answer from outside
LIST_SHAPE = 10  # raised when the cached list changes shape, so an older one is made again
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
NOTES = re.compile(r"(?:(?:specs/)?issue\.md|context/grounding-questions\.md|context/answers/[^/].*\.md)\Z", re.I)
APPLIES = re.compile(r"^#+ .*\b(when this applies|when to choose|conditions|when to use|topic)\b.*$", re.I | re.M)
NOT_WHEN = re.compile(r"^#+ .*\b(when to avoid|when it does not apply|when this does not apply|when not to)\b.*$", re.I | re.M)

# a page may say it in a paragraph of its own, at its top, instead of under a heading
APPLIES_TO = re.compile(r"^\*\*Applies\*\*.*?(?=\*\*Does\s+not|\n\s*\n|\Z)", re.S | re.M)
NOT_FOR = re.compile(r"\*\*Does\s+not\s+(?:apply|cover)\*\*.*?(?=\n\s*\n|\Z)", re.S)
OTHER_WAY = re.compile(r"^\*\*There is another way:?\*\*.*?(?=\n\s*\n|\Z)", re.S | re.M)


DECIDED = re.compile(r"^\W*\d*\W*(decision|consequences)\b", re.I)  # what binds in a decision record


def short_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def plain(text, most):
    """A few sentences of a page on one line, cut at a word."""
    text = re.sub(r"\s+", " ", re.sub(r"[*`>|#]|\[|-{3,}", " ", re.sub(r"\]\([^)]*\)", "", text))).strip()
    return text if len(text) <= most else text[:most].rsplit(" ", 1)[0] + " …"


def front_matter(text):
    """The simple `key: value` lines of a page's front matter, with one level of nesting kept as a dict."""
    found, out, inside = FRONT.match(text), {}, None
    for line in (found[1].split("\n") if found else []):
        match = re.match(r"^(\s*)([\w-]+):\s*(.*?)\s*$", line)
        if not match:
            continue
        value = re.sub(r"\s+#.*$", "", match[3]).strip().strip('"\'')
        if not match[1]:
            inside = out.setdefault(match[2], {}) if not value else None
            if value:
                out[match[2]] = value
        elif isinstance(inside, dict):
            inside[match[2]] = value
    return out


def section(text, heading, most=None):
    """What stands under the first heading that matches: cut to a few lines for the model, or whole and in its own words."""
    found = heading.search(text)
    if not found:
        return ""
    rest = text[found.end():]
    following = re.search(r"^#{1,6} ", rest, re.M)
    part = rest[:following.start()] if following else rest
    if not part.strip() and following:  # a heading with only sub-headings: the first of them
        part = re.split(r"^#{1,6} ", rest[following.end():], maxsplit=1, flags=re.M)[0]
    return plain(part, most) if most else words(re.sub(r"^\s*> ?", "", part, flags=re.M))


LINK = re.compile(r"\]\(([^)#\s]+\.(?:md|ya?ml))(?:#[^)]*)?\)|`([\w.-]+(?:/[\w.-]+)*)`")


def with_facts(part):
    """What the project is, with the facts the caller named beside it, for whoever reads it as text."""
    facts = "; ".join(f"{k}: {v}" for k, v in (part.get("facts") or {}).items())
    return f"{part['project']} ({facts})" if facts else part["project"]


def links(path, text):
    """What a page names that may be another page, for the search (search.py): the target of a link, and a name between backticks."""
    found = []
    for link, name in LINK.findall(text):
        if link and not link.startswith(("http:", "https:")):
            found.append(os.path.normpath(os.path.join(os.path.dirname(path), link)).replace(os.sep, "/"))
        elif name and re.search(r"[a-z]{4}", name):
            found.append(name)
    return list(dict.fromkeys(found))


def describe(path, text):
    """A page's title, the lines that say when it applies, and the pages it names as another way to do the same (`others`)."""
    front = front_matter(text)
    body = text[FRONT.match(text).end():] if FRONT.match(text) else text
    heading = re.search(r"^# +(.+)$", body, re.M)
    name = os.path.splitext(os.path.basename(path))[0].replace("-", " ").replace("_", " ")
    title = front.get("title") if isinstance(front.get("title"), str) else None
    title = plain(title or (heading[1] if heading else name), 160)
    conditions = front.get("conditions") if isinstance(front.get("conditions"), dict) else {}
    said = {name: found[0] for name, how in (("to", APPLIES_TO), ("not", NOT_FOR), ("other", OTHER_WAY)) if (found := how.search(body[:4000]))}
    applies = plain(said["to"], 420) if "to" in said else section(body, APPLIES, 420) or plain(body[heading.end():] if heading else body, 420)
    not_when = plain(said["not"], 420) if "not" in said else section(body, NOT_WHEN, 220)
    if "other" in said:
        not_when = f"{not_when} {plain(said['other'], 300)}".strip()
    held = {k: v for k, v in conditions.items() if v and not v.startswith("[")}
    return {"title": title, "conditions": held, "applies": applies, "not_when": not_when,
            "other_way": words(said.get("other", "")), "choose": section(body, re.compile(r"^#+ .*when to choose.*$", re.I | re.M)),
            "avoid": section(body, NOT_WHEN), "links": links(path, body), "others": [os.path.normpath(os.path.join(os.path.dirname(path), link)).replace(os.sep, "/")
                       for link in re.findall(r"\]\(([^)#]+\.md)\)", said.get("other", ""))]}


# --- a page cut into its sections and rules, in its own words -------------------------------

# sections that say when a page holds, why, or where it came from: facts about the page, not rules for the work
NOT_RULES = re.compile(r"^(related|provenance|evolve|topic|rationale|when this applies|when to choose|when to avoid|when to use|conditions|scale profile|"
                       r"where it comes|references|sources?|status|date)\b", re.I)
NOTE = re.compile(r"^\*\*(Applies|Does\s+not|There is another way)", re.I)
ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+\.)\s+(.*)$")


def unlinked(text):
    """A text without the places its links lead to: only their words."""
    return re.sub(r"\[([^\]]+)\]\((?!https?:)[^)\s]+\)", r"\1", text)


def words(text):
    """A rule as it was written, on one line: without the marks of Markdown and without the place a link leads to."""
    text = re.sub(r"^\[[ x]\] ", "", re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", text))
    return re.sub(r"\s+", " ", re.sub(r"\*\*|__", "", text)).strip()


FENCE = re.compile(r"\s*(`{3,}(?=[^`]*$)|~{3,})(.*)$")


def in_code(lines):
    """For each line, whether it belongs to a block of code, its fences too. A fence is closed only by one of the same sign that is at least as
    long and has nothing behind it."""
    fence, out = None, []
    for line in lines:
        run = FENCE.match(line)
        out.append(bool(fence or run))
        if fence is None:
            fence = run and run[1]
        elif run and run[1].startswith(fence) and not run[2].strip():
            fence = None
    return out


def cut(text, only=None):
    """The sections of a page: [{heading, text, start, end, rules: [{text, start, end}]}]. `text` is the section as it stands in the page, from line
    `start` to line `end`. Its rules are what two pages can clash on. A rule is a list item with what stands under it, a row of a table
    with the names of its columns, or a paragraph. A paragraph that ends with a colon is one rule with the list it opens. `only` keeps the
    sections whose heading matches."""
    front = FRONT.match(text)
    first, lines = (front[0].count("\n") if front else 0), text.split("\n")
    sections, heading, rules, block, header, opened = [], "", [], None, None, first

    def close():
        nonlocal block
        if block and len(words(block["text"]).split()) > 3 and not NOTE.match(block["text"]):
            rules.append({"text": words(block["text"]), "start": block["start"], "end": block["end"]})
        block = None

    def end(at):
        """Close the section that ends before line `at`."""
        nonlocal rules
        close()
        if rules and not NOT_RULES.match(heading) and (only is None or only.search(heading)):
            start, last = opened + 1, at - 1
            if not heading:  # what stands before the first heading: from its first rule, so without the lines on when the page applies
                start, last = rules[0]["start"], rules[-1]["end"]
            while start < last and not lines[start - 1].strip():
                start += 1
            while last > start and not lines[last - 1].strip():
                last -= 1
            sections.append({"heading": heading, "text": "\n".join(lines[start - 1:last]), "start": start, "end": last, "rules": rules})
        rules = []

    for n, (line, code) in enumerate(zip(lines[first:], in_code(lines[first:])), first + 1):
        if code:
            close()
            continue
        line = re.sub(r"^\s*> ?", "", line)
        title = re.match(r"^(#{1,6}) +(.+?)\s*$", line)
        item = ITEM.match(line)
        if title:
            end(n)
            heading, header, opened = words(title[2]) if len(title[1]) > 1 else "", None, n
        elif line.lstrip().startswith("|"):
            cells = [words(c) for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if re.fullmatch(r"[\s|:-]+", line):
                continue
            close()
            if header is None:
                header = cells
            elif any(cells):
                block = {"text": "; ".join(f"{h}: {c}" if h else c for h, c in zip(header, cells) if c and c != "—"), "start": n, "end": n}
                close()
        elif not line.strip():
            header = None
            if block and not block["text"].rstrip().endswith(":") and not block.get("list"):
                close()
        elif item and block and (block.get("list") or len(item[1]) > block.get("indent", 99) or block["text"].rstrip().endswith(":")):
            if block.get("list") is False and len(item[1]) <= block["indent"]:
                close()
                block = {"text": item[2], "start": n, "end": n, "indent": len(item[1]), "list": False}
                continue
            block["list"] = block.get("list") if block.get("list") is False else True
            block.update(text=block["text"].rstrip() + ("" if block["text"].rstrip().endswith((":", ";", ".")) else ";") + " " + item[2], end=n)
        elif item:
            close()
            block = {"text": item[2], "start": n, "end": n, "indent": len(item[1]), "list": False}
        elif block and (not block.get("list") or line.startswith(" ")):
            block.update(text=block["text"] + " " + line.strip(), end=n)
        else:
            close()
            block = {"text": line.strip(), "start": n, "end": n}
    end(len(lines) + 1)
    return sections


def kind_of(path):
    return next((kind for start, kind in FOLDERS if path.startswith(start)), "engineering-practices")


def is_page(path):
    """A page a person would read. Indexes, the notes on how the shelves are built and a script's own tables are not."""
    name = os.path.basename(path)
    if name.startswith((".", "_")) or name.lower() in ("readme.md", "license.md"):
        return False
    return path.startswith(("knowledge/", "standards/")) and (name.endswith(".md") or (
        kind_of(path) == "templates" and name.endswith((".yaml", ".yml", ".json"))))


def entry(tier, path, text, kind, version=None, keep=True, **more):
    """One entry; `keep` says whether it carries its text (the list of Phoenix context, kept on the machine, does not)."""
    return {**({"text": text} if keep else {}), "mark": short_hash(text), "tier": tier, "path": path, "version": version or "text-" + short_hash(text), "kind": kind,
            **describe(path, text), "sections": cut(text, DECIDED if kind == "project-decisions" and tier == "project" else None), **more}


# --- decision records -------------------------------------------------------------------

def status_of(text):
    """What a decision record says its status is, in lower case: its Status line, else its Status section, else its
    front matter."""
    line = re.search(r"^\W{0,4}status\W{1,5}(.+)$", FRONT.sub("", text), re.I | re.M)
    if line and not line[1].lstrip("* ").startswith("("):
        return line[1].strip("* ").lower()
    head = re.search(r"^#+ +status\s*\n+(.+)$", text, re.I | re.M)
    return (head[1] if head else str(front_matter(text).get("status", ""))).strip("*_ ").lower()


def is_accepted(text):
    """True for a decision that stands: accepted, and not superseded in full by a newer one."""
    status = status_of(text)
    superseded = re.search(r"superseded by [^:;]*(?::\s*(in part\b|§|decision §))?", status)
    return status.startswith("accepted") and not (superseded and not superseded[1])


def decisions(folder):
    """The accepted decision records of the project, oldest first. `name` is how an answer names one."""
    found = []
    for name in sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []:
        path = os.path.join(folder, name)
        number = re.search(r"(?:^|[^\d])(\d{2,5})(?=[^\d])", name)
        if not name.endswith(".md") or name.startswith("_") or not number or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if not is_accepted(text):
            continue
        heading = re.search(r"^# +(.+)$", text, re.M)
        title = re.sub(r"^ADR[ -]*\d+\s*[:—–-]+\s*", "", heading[1] if heading else name).strip()
        said = entry("project", name, text, "project-decisions", home="decisions", name=f"ADR {number[1]}: {title}")
        said.update(title=title, applies=section(text, re.compile(r"^#+ +decision\b.*$", re.I | re.M), 300) or said["applies"])
        found.append(said)
    return found


# --- what a project keeps outside its context, for judging a lesson (judging.py) --------------------

RECORDS, STANDARDS = "records", "standards"  # the `home` of such an entry; its path is written from the project's root
OF_RECORDS = (RECORDS, "decisions")
PART = 200  # words: a longer section of one is cut at its rules, so that the search finds the rule and not only the page


def project_root(engine):
    """The project's own folder: the one that holds its Garura folder."""
    return os.path.dirname(os.path.realpath(engine.root("project")))


def in_project(engine, folder):
    """A folder of the project, or a refusal when it leads out of the project or into the issues' notes, which only their own issue reads."""
    root, notes = project_root(engine), os.path.realpath(engine.s.get("short-term") or os.devnull) + os.sep
    rel = inside(root, folder)
    real = os.path.join(root, rel or "", "")
    if rel is None or real.startswith(notes) or notes.startswith(real):
        raise phoenix_git.Refusal("bad_request", f"{folder} is not a folder of this project that holds decision records or standards.", "project")
    return real


def records(engine, folder):
    """The accepted decision records of a folder, each with all that stands under its decision and its consequences."""
    found = []
    for e in decisions(in_project(engine, folder)):
        said = {**e, "path": f"{folder}/{e['path']}", "home": RECORDS, "sections": in_parts(e["text"], decided(e["text"]))}
        del said["name"]  # a record with a name binds every request; here its words have to fit, as those of any page
        found.append(said)
    return found


def standards(engine, folder):
    """The pages of a folder of written standards."""
    root, found = project_root(engine), []
    for at, folders, names in os.walk(in_project(engine, folder)):
        folders.sort()
        for name in sorted(names):
            path = os.path.relpath(os.path.join(at, name), root).replace(os.sep, "/")
            if not name.endswith(".md") or name.startswith((".", "_")) or name.lower() == "readme.md" or inside(root, path) != path:
                continue
            with open(os.path.join(root, path), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            found.append({**entry("project", path, text, "engineering-practices", home=STANDARDS), "sections": in_parts(text, cut(text))})
    return found


def decided(text):
    """The sections of a record that stand under its decision or its consequences, also below a heading of their own."""
    lines, binds, holds = text.split("\n"), set(), False
    for n, (line, code) in enumerate(zip(lines, in_code(lines)), 1):
        if re.match(r"##? +\S", line) and not code:
            holds = bool(DECIDED.search(line.lstrip("# ")))
        if holds:
            binds.add(n)
    return [s for s in cut(text) if s["start"] in binds]


def in_parts(text, sections):
    """The sections, a long one cut into parts of a few rules each."""
    lines, out = text.split("\n"), []
    for s in sections:
        starts, words_held = [s["start"]], 0
        for rule in s["rules"]:
            size = len(rule["text"].split())
            if words_held and words_held + size > PART and rule["start"] > starts[-1]:
                starts, words_held = [*starts, rule["start"]], 0
            words_held += size
        for start, end in zip(starts, [n - 1 for n in starts[1:]] + [s["end"]]):
            out.append({**s, "start": start, "end": end, "text": "\n".join(lines[start - 1:end]), "rules": [r for r in s["rules"] if start <= r["start"] <= end]})
    return out


# --- roles that are kept apart ---------------------------------------------------------

WRITES = {"code-builder": "builder", "builder": "builder", "test-engineer": "test writer"}
REVIEWS = ("code-reviewer", "coverage-reviewer", "security-auditor", "performance-auditor", "accessibility-auditor")
FRESH_EYES = "fresh-eyes-reviewer"


def kept_from(role, rel, update):
    """True for a note of the issue that this role must never be given: what the other of two roles found out that are kept apart (the test writer
    and the builder, the reviewers and auditors among each other). Fresh eyes see nothing of what an issue found out or asked, only its ticket."""
    if role == FRESH_EYES:
        return rel.lower() not in ("issue.md", "specs/issue.md")
    by = update["requested_by"].split(" ")[0] if update else None  # "<who> (<command>)" in one raised with propose
    if by is None or by == role:
        return False
    return role in WRITES and by in WRITES and WRITES[role] != WRITES[by] or role in REVIEWS and by in REVIEWS


# --- the near tiers ---------------------------------------------------------------------

def inside(root, path):
    """The place a path reaches, relative to a root, or None when a link leads out of it."""
    rel = os.path.relpath(os.path.realpath(os.path.join(root, path)), os.path.realpath(root)).replace(os.sep, "/")
    return None if rel.startswith("..") else rel


def decides(text):
    """What a kept answer from outside may take on for the project: only the sentence the answer opens with. Further down an answer may name a technology only in passing."""
    found = re.search(rf"^{ANSWER}\n(.+?)(?:(?<=[.!?])\s|\n|\Z)", text, re.M | re.S)
    return {"decides": found[1]} if found else {}


def issue_notes(engine, issue, role=None):
    """What this issue itself holds, for one role (kept_from). Every path is tested on the file it reaches, against the list of what may be read."""
    inside_of = folder_of(issue)
    root = os.path.join(engine.root("short-term"), inside_of)
    applied = {u["target_path"]: u for u in engine.updates().list("applied")
               if u["issue"] == issue and u.get("decided_by") and u["target_path"].startswith(f"{inside_of}/")}
    found = []
    for at, folders, names in os.walk(root):
        folders.sort()
        for name in sorted(names):
            rel = inside(root, os.path.relpath(os.path.join(at, name), root))
            path = f"{inside_of}/{rel}"
            if rel is None or engine.hidden("short-term", path) or not (NOTES.match(rel) or path in applied):
                continue
            update = applied.get(path)
            if kept_from(role, rel, update):
                continue
            text = engine.read("short-term", path)
            if text and text.strip():
                found.append(entry("short-term", path, text, "project-decisions" if update else "domain-knowledge",
                                   **({"name": f"{update['id']}: {update['missing']}", **decides(text)} if update else {})))
    return found


def project_pages(engine, issue):
    """The pages of project context: its own shelves, and the product model, which is subject knowledge."""
    found, folders = [], engine.s["project_folders"]
    for path in engine.files("project", issue):
        shelf = next((f for f in folders if path.startswith(f + "/")), "")
        rel = path[len(shelf) + 1:]
        text = engine.read("project", path) if path.endswith((".md", ".yaml", ".yml")) else None
        if not text or os.path.basename(path).startswith("_"):
            continue
        own = shelf == folders[0]
        if own and rules.is_rule(rel):
            continue
        if own and rel.startswith(ANSWERS + "/"):
            said = entry("project", path, text, "project-decisions")
            found.append({**said, "sections": cut(text), "name": f"{os.path.splitext(os.path.basename(path))[0]}: {said['title']}", **decides(text)})
            continue
        found.append(entry("project", path, text, kind_of(rel) if own else "domain-knowledge"))
    return found


def project_rules(engine):
    """The rules for choosing that the project holds itself."""
    shelf = engine.s["project_folders"][0] + "/"
    texts = {p: engine.read("project", p) or "" for p in engine.files("project", None) if p.startswith(shelf) and rules.is_rule(p[len(shelf):])}
    return [r for p, text in texts.items() if (r := rules.entry("project", p, text, "text-" + short_hash(text)))]


# --- Phoenix context, and its list kept on the machine ------------------------------------

class Catalogue:
    """The list of the pages of Phoenix context, kept on this machine. It is renewed at most once a day, and only when
    `may_renew` says that no work is under way; a renewal asks Phoenix context's source for its newest version. Every
    page is then read at the version the list names, so the list and the pages always agree."""

    def __init__(self, engine, folder):
        self.engine, self.file = engine, os.path.join(folder, "list.json")

    def kept(self):
        try:
            with open(self.file, encoding="utf-8") as fh:
                data = json.load(fh)
            return data if data["shape"] == LIST_SHAPE and data["place"] == self.place() else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def place(self):
        return short_hash(f"{self.engine.s.get('phoenix')} {self.engine.s['phoenix_ref']}")

    def get(self, may_renew=True):
        kept = self.kept()
        if kept and self.readable(kept) and (not may_renew or time.time() - kept["made"] < DAY):
            return kept
        self.engine.root("phoenix")  # downloaded on first use; out of reach is an error, never an empty list
        self.engine.refresh()  # also when there is no list: it was thrown away because something new was approved
        pages, held = [], []
        for path in self.engine.files("phoenix", None):
            if is_page(path):
                version = self.engine.version_of("phoenix", path)
                pages.append(entry("phoenix", path, self.text(path, version) or "", kind_of(path), version, keep=False))
            elif rules.is_rule(path):
                version = self.engine.version_of("phoenix", path)
                held.append(rules.entry("phoenix", path, self.text(path, version) or "", version))
        made = {"shape": LIST_SHAPE, "place": self.place(), "made": time.time(), "version": self.engine.version("phoenix"), "pages": pages, "rules": [r for r in held if r]}
        write_whole(self.file, json.dumps(made, ensure_ascii=False))
        return made

    def forget(self):
        """Make the list anew the next time it is asked for."""
        if os.path.exists(self.file):
            os.remove(self.file)

    def readable(self, kept):
        """False when the version the list names is gone from this machine, so its pages can no longer be read."""
        pages = kept["pages"]
        return bool(pages) and self.text(pages[0]["path"], pages[0]["version"]) is not None

    def text(self, path, version):
        place = self.engine.s.get("phoenix") or ""
        data = phoenix_git.show(place, path, version) if os.path.isdir(place) else None
        return None if data is None else data.decode("utf-8", errors="replace")


def read(engine, source, decisions_folder):
    """The text a source names, as it is now (for Phoenix context, as it was at its version), or None."""
    if source["tier"] == "phoenix":
        return Catalogue(engine, "").text(source["path"], source["version"])
    if source.get("home") == "decisions":
        path = os.path.join(decisions_folder or "", os.path.basename(source["path"]))
        if not decisions_folder or not os.path.isfile(path):
            return None
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    if source.get("home") in (RECORDS, STANDARDS):
        root = project_root(engine)
        if inside(root, source["path"]) != source["path"] or not os.path.isfile(os.path.join(root, source["path"])):
            return None
        with open(os.path.join(root, source["path"]), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return engine.read(source["tier"], source["path"])
