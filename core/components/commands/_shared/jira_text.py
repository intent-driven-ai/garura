#!/usr/bin/env python3
"""Markdown to the document format Jira keeps its text in, and back (#1203).

    document(markdown)   the Atlassian Document Format of a text, as a dict
    markdown(document)   the Markdown of such a document; plain text is given back as it is
    same(a, b)           True when two texts say the same words, whatever their formatting

It knows what Garura writes: headings, paragraphs, lists in lists, tables, code, quotes, rules, bold, italic, code words and
links. A comment for scripts (<!-- ... -->) is left out, since Jira would show it. Of what a person wrote in Jira it reads
the words of any kind of block, also one it does not know.

The format: https://developer.atlassian.com/cloud/jira/platform/apis/document/structure/
Python 3, standard library only. Not run on its own.
"""
import re

FENCE = re.compile(r"^\s*(```+|~~~+)\s*([\w+-]*)\s*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])(?:\s+(.*))?$")
RULE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
DIVIDER = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")
MARKED = re.compile(r"(?P<code>`+)(?P<c>.+?)(?P=code)|\[(?P<l>[^\]\n]+)\]\((?P<href>[^()\s]+)\)|"
                    r"\*\*(?=\S)(?P<b>.+?)(?<=\S)\*\*|(?<![\w*])\*(?=[^\s*])(?P<i>[^*\n]+?)(?<=\S)\*(?![\w*])")


# --- to Jira -----------------------------------------------------------------------------------

def _text(text, marks=()):
    return [dict({"type": "text", "text": text}, **({"marks": list(marks)} if marks else {}))] if text else []


def inline(text, marks=()):
    out, at = [], 0
    for m in MARKED.finditer(text):
        out += _text(text[at:m.start()], marks)
        at = m.end()
        if m.group("c"):  # a word in code takes no mark but a link
            out += _text(m.group("c"), [k for k in marks if k["type"] == "link"] + [{"type": "code"}])
        elif m.group("l"):
            out += inline(m.group("l"), list(marks) + [{"type": "link", "attrs": {"href": m.group("href")}}])
        else:
            out += inline(m.group("b") or m.group("i"), list(marks) + [{"type": "strong" if m.group("b") else "em"}])
    return out + _text(text[at:], marks)


def _lines(lines):
    out = []
    for n, line in enumerate(lines):
        out += ([{"type": "hardBreak"}] if n else []) + inline(line)
    return out


def _cells(line):
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)]


def _table(rows):
    wide = max(len(r) for r in rows)
    return {"type": "table", "content": [{"type": "tableRow", "content": [
        {"type": "tableHeader" if n == 0 else "tableCell", "content": [{"type": "paragraph", "content": inline(c)}]}
        for c in row + [""] * (wide - len(row))]} for n, row in enumerate(rows)]}


def _list(lines, at):
    """(the list that starts at a line, the line after it)."""
    first = ITEM.match(lines[at])
    indent, ordered, items = len(first.group(1)), first.group(2)[0].isdigit(), []
    while at < len(lines):
        m = ITEM.match(lines[at])
        if m and len(m.group(1)) > indent and items:
            inner, at = _list(lines, at)
            items[-1].append(inner)
        elif m and len(m.group(1)) == indent and m.group(2)[0].isdigit() == ordered:
            items.append([{"type": "paragraph", "content": inline(m.group(3) or "")}])
            at += 1
        elif not m and lines[at].strip() and lines[at].startswith(" " * (indent + 1)) and items:
            items[-1][0]["content"] += _text(" ") + inline(lines[at].strip())  # a line that goes on
            at += 1
        else:
            break
    return {"type": "orderedList" if ordered else "bulletList", "content": [{"type": "listItem", "content": i} for i in items]}, at


def _starts_block(lines, at):
    line = lines[at]
    return bool(FENCE.match(line) or HEADING.match(line) or ITEM.match(line) or RULE.match(line) or line.startswith(">")
                or "|" in line and at + 1 < len(lines) and "|" in lines[at + 1] and DIVIDER.match(lines[at + 1]))


def blocks(lines):
    out, at = [], 0
    while at < len(lines):
        line = lines[at]
        fence, head = FENCE.match(line), HEADING.match(line)
        if not line.strip():
            at += 1
        elif fence:
            end = next((n for n in range(at + 1, len(lines)) if lines[n].strip() == fence.group(1)), len(lines))
            out.append(dict({"type": "codeBlock", "content": _text("\n".join(lines[at + 1:end]))},
                            **({"attrs": {"language": fence.group(2)}} if fence.group(2) else {})))
            at = end + 1
        elif head:
            out.append({"type": "heading", "attrs": {"level": len(head.group(1))}, "content": inline(head.group(2))})
            at += 1
        elif RULE.match(line):
            out.append({"type": "rule"})
            at += 1
        elif line.startswith(">"):
            end = at
            while end < len(lines) and lines[end].startswith(">"):
                end += 1
            inside = []
            for b in blocks([re.sub(r"^>\s?", "", l) for l in lines[at:end]]) + [None]:
                if b and b["type"] == "heading":  # a quote holds no heading, table or rule in Jira: the one is set in bold, the others stand after it
                    b = {"type": "paragraph", "content": [dict(n, marks=(n.get("marks") or []) + [{"type": "strong"}]) if n["type"] == "text" and
                                                          not any(m["type"] in ("strong", "code") for m in n.get("marks") or []) else n for n in b["content"]]}
                if b and b["type"] in ("paragraph", "bulletList", "orderedList", "codeBlock"):
                    inside.append(b)
                    continue
                out += [{"type": "blockquote", "content": inside}] if inside else []
                out += [b] if b else []
                inside = []
            at = end
        elif ITEM.match(line):
            found, at = _list(lines, at)
            out.append(found)
        elif _starts_block(lines, at):
            end = at + 2
            while end < len(lines) and "|" in lines[end]:
                end += 1
            out.append(_table([_cells(l) for l in [line] + lines[at + 2:end]]))
            at = end
        else:
            end = at + 1
            while end < len(lines) and lines[end].strip() and not _starts_block(lines, end):
                end += 1
            out.append({"type": "paragraph", "content": _lines(lines[at:end])})
            at = end
    return out


def document(text):
    text = re.sub(r"(?s)<!--.*?-->\n?", "", (text or "").replace("\r\n", "\n"))
    return {"type": "doc", "version": 1, "content": blocks(text.expandtabs(4).splitlines())}


# --- from Jira ---------------------------------------------------------------------------------

def _said(nodes):
    out = []
    for n in nodes or []:
        kind, attrs = n.get("type"), n.get("attrs") or {}
        if kind == "text":
            text, marks = n.get("text") or "", {m.get("type"): m.get("attrs") or {} for m in n.get("marks") or []}
            for mark, form in (("code", "`%s`"), ("em", "*%s*"), ("strong", "**%s**")):
                text = form % text if mark in marks else text
            out.append("[%s](%s)" % (text, marks["link"].get("href")) if "link" in marks else text)
        elif kind == "hardBreak":
            out.append("\n")
        elif n.get("content"):
            out.append(_said(n["content"]))
        else:
            out.append(str(attrs.get("text") or attrs.get("shortName") or attrs.get("url") or ""))
    return "".join(out)


def _block(n):
    kind, inside = n.get("type"), n.get("content") or []
    if kind == "heading":
        return "%s %s" % ("#" * int((n.get("attrs") or {}).get("level") or 1), _said(inside))
    if kind == "codeBlock":
        return "```%s\n%s\n```" % ((n.get("attrs") or {}).get("language") or "", _said(inside))
    if kind == "rule":
        return "---"
    if kind == "blockquote":
        return "\n".join(("> " + l).rstrip() for l in _blocks(inside).splitlines())
    if kind in ("bulletList", "orderedList"):
        rows = []
        for at, item in enumerate(inside):
            lead = "- " if kind == "bulletList" else "%d. " % (at + 1)
            lines = "\n".join(_block(b) for b in item.get("content") or []).splitlines() or [""]
            rows += [lead + lines[0]] + [" " * len(lead) + l for l in lines[1:]]
        return "\n".join(rows)
    if kind == "table":
        rows = [[" ".join(_blocks(c.get("content") or []).split()).replace("|", "\\|") for c in r.get("content") or []] for r in inside]
        rows[1:1] = [["---"] * len(rows[0])] if rows else []
        return "\n".join("|%s|" % "|".join(row) if row and set(row) == {"---"} else "| %s |" % " | ".join(row) for row in rows)
    if inside and all(i.get("type") in ("text", "hardBreak", "mention", "emoji", "inlineCard", "date", "status") for i in inside):
        return _said(inside)
    return _blocks(inside) if inside else _said([n])


def _blocks(nodes):
    return "\n\n".join(t for t in (_block(n) for n in nodes) if t.strip())


def markdown(found):
    if isinstance(found, dict):
        return _blocks(found.get("content") or [])
    return str(found or "")


def _words(text):
    return re.findall(r"\w+", markdown(document(text)))


def same(a, b):
    return _words(a) == _words(b)
