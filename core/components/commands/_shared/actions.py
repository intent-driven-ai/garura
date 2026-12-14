#!/usr/bin/env python3
"""Read the Actions tables of the product model, where every refusal has its one message.

A capability page holds a table with the columns Action, Who, Gives, Gets back and Refused when.
A refusal in that last cell is a case and its message, and refusals are split by a semicolon:

    the time is taken: "That time has just gone."; it has started: "That time has passed."

When two actions refuse for the same reason in the same words, the second one points to the first
instead of writing the message again:

    the time is taken: as in Book a visit

A refusal that no person sees, of work the product does by itself, says so and why:

    the visit is cancelled: no message, because the product sends the reminder by itself

Every other page names a refusal by its row and never copies the message:

    Book a visit > the time is taken

Used by the checks of specify-product, design-ux and design-tech. Python 3, standard library only.
"""
import os
import re

EMPTY = {"", "-", "—", "–", "none", "never", "n/a", "nothing"}
QUOTE = re.compile(r"\"([^\"\n]+)\"|“([^”\n]+)”")
AS_IN = re.compile(r"\bas in\s+[\"“*`]*(.+?)[\"”*`]*\s*\.?\s*$", re.I)
SILENT = re.compile(r":\s*no message,?\s+because\s+\S", re.I)
REFERENCE = re.compile(r"^\s*(?:[-*]\s+)?[*`\"“]*([^>\"“”|]+?)[*`\"”]*\s+>\s+(.+)$")


def norm(text):
    """Lower case, straight quotes, one kind of dash, single spaces, no mark-up and no closing stop."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[–—-]+", "-", re.sub(r"[*`]", "", text))
    return re.sub(r"\s+", " ", text).strip().lower().rstrip(".!")


def quoted(text):
    return [a or b for a, b in QUOTE.findall(text)]


def cells(line):
    inner = line.strip()
    inner = inner[1:] if inner.startswith("|") else inner
    inner = inner[:-1] if inner.endswith("|") else inner
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def split_refusals(text):
    """A 'Refused when' cell as its refusals; a semicolon inside quotes does not split."""
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    parts, cur, inside = [], "", False
    for ch in text:
        if ch in "\"“”":
            inside = not inside if ch == '"' else ch == "“"
        if ch in ";\n" and not inside:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return [p.strip() for p in parts + [cur] if p.strip().strip(".").lower() not in EMPTY]


def case_of(refusal):
    """The words before the message: 'the time is taken' of 'the time is taken: "..."'."""
    head = re.split(r":\s|:$|[\"“]", refusal, maxsplit=1)[0]
    return head.strip(" :.,*`")


def rows(text):
    """Every row of every Actions table on a page: {"action", "refusals": [text]}."""
    out, block = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2 and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", block[1]):
            header = [norm(c) for c in cells(block[0])]
            if "action" in header:
                a = header.index("action")
                r = next((i for i, h in enumerate(header) if h.startswith("refused")), None)
                for row in (cells(b) for b in block[2:]):
                    if a < len(row) and row[a].strip("`* "):
                        cell = row[r] if r is not None and r < len(row) else ""
                        out.append({"action": row[a].strip("`* "), "refusals": split_refusals(cell)})
        block = []
    return out


class Refusals:
    """Every refusal of a product model, by its action and its case."""

    def __init__(self, pages):
        """pages: {path: text} of the live capability pages."""
        self.cases = {}      # (action, case) -> {"message", "page", "action", "case", "as_in"}
        self.problems = []
        self.actions = {}    # normalised action -> its name
        for path in sorted(pages):
            for row in rows(pages[path]):
                self.actions[norm(row["action"])] = row["action"]
                for refusal in row["refusals"]:
                    self.add(path, row["action"], refusal)
        for key, entry in self.cases.items():
            if entry["as_in"]:
                first = self.cases.get((norm(entry["as_in"]), key[1]))
                if not first or not first["message"]:
                    self.problems.append("%s: \"%s > %s\" says it is as in %s, and that row gives no message for it"
                                         % (entry["page"], entry["action"], entry["case"], entry["as_in"]))
                else:
                    entry["message"], entry["same_as"] = first["message"], (norm(entry["as_in"]), key[1])

    def add(self, path, action, refusal):
        silent = bool(SILENT.search(refusal.split('"')[0]))  # the reason may quote something; that is no message
        case, messages = case_of(refusal), [] if silent else quoted(refusal)
        points = AS_IN.search(refusal) if not messages else None
        key = (norm(action), norm(case))
        if len(messages) > 1:
            self.problems.append("%s: \"%s > %s\" has %d messages; a refusal has exactly one"
                                 % (path, action, case, len(messages)))
        elif not messages and not points and not silent:
            self.problems.append("%s: \"%s > %s\" gives no message: quote it, write \"as in <action>\" when another "
                                 "row refuses in the same words, or \"no message, because <why>\" when no person sees it"
                                 % (path, action, case))
        if key in self.cases:
            self.problems.append("%s: \"%s > %s\" is there twice; a refusal has exactly one message" % (path, action, case))
        self.cases[key] = {"message": messages[0] if messages else None, "page": path, "action": action,
                           "case": case, "as_in": points.group(1) if points else None,
                           "silent": silent}

    def first(self, key):
        """The row that holds the message, for a refusal that points to another row."""
        return self.cases[key].get("same_as", key)

    def find(self, line):
        """The key of the refusal a line names as 'Action > case', None when the line names none, or
        False when it looks like a name and no row holds it."""
        m = REFERENCE.match(line)
        if not m:
            return None
        action, rest = norm(m.group(1)), norm(m.group(2))
        hits = [k for k in self.cases if k[0] == action and re.match(re.escape(k[1]) + r"(?![\w-])", rest)]
        return max(hits, key=lambda k: len(k[1])) if hits else False

    def by_message(self, message):
        """The key of the row whose message this is, or None."""
        wanted = norm(message)
        hits = [k for k, e in self.cases.items() if e["message"] and not e["as_in"] and norm(e["message"]) == wanted]
        return hits[0] if hits else None

    def names(self):
        return ["%s > %s" % (e["action"], e["case"]) for e in self.cases.values()]


def refusal_items(page_text):
    """Each item under "When it is refused" on a feature page, as its own line of text."""
    lines, items = page_text.splitlines(), []
    for i, line in enumerate(lines):
        m = re.match(r"^(\s*)[-*]\s+(?:\*\*)?When it is refused(?:\*\*)?\s*:?(?:\*\*)?\s*(.*)$", line, re.I)
        if not m:
            continue
        nested = []
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            if len(nxt) - len(nxt.lstrip()) <= len(m.group(1)):
                break
            if re.match(r"^\s*[-*]\s", nxt) or not nested:
                nested.append(re.sub(r"^\s*[-*]\s+", "", nxt).strip())
            else:
                nested[-1] += " " + nxt.strip()
        inline = m.group(2).strip()
        found = nested or ([inline] if inline else [])
        if not nested and " > " in inline:
            found = split_refusals(inline)
        items += [t for t in found if norm(t) not in EMPTY | {"nothing is refused", "never refused"}]
    return items


def capability_pages(product, live_pages):
    """{path inside product: text} of the capability pages that are there."""
    out = {}
    for rel in live_pages:
        path = os.path.join(product, rel)
        if os.path.isfile(path):
            with open(path, encoding="utf-8", errors="replace") as fh:
                out[rel] = fh.read()
    return out
