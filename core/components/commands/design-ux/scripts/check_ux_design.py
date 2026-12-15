#!/usr/bin/env python3
"""Check the UX design that design-ux writes under <ux> against the product model, <product>.

Usage:
    check_ux_design.py begin --issue-dir <I>          run_check.py start runs it: <product>/_index.yaml must be there, and it is
                                                      fingerprinted to <checkpoint>/design-ux.product-hashes.json (S4)
    check_ux_design.py check --issue-dir <I>          the screens are drawn (build_screens.py), then checked on the usual places,
                                                      with the run's fingerprints and depth; the answer is kept as <W>/check.json
    check_ux_design.py approve [--date <YYYY-MM-DD>]  after the person's yes: "Status: approved - <date>" under the title of
                                                      DESIGN-SYSTEM.md, SCREENS.md and the source of each flow, and each open question
                                                      of QUESTIONS.md with a proposed answer settled as proposed, one line under Settled
    check_ux_design.py snapshot [--product <product>] --out <hashes.json>
    check_ux_design.py check [--product <product>] [--ux <ux>] [--hashes <hashes.json>]
                             [--run-record <run-record.md>] [--depth-file <W>/depth.json]

`snapshot` writes the sha256 of every file under <product>, before the run designs anything.
`check` prints one line of JSON and exits 0 when the design passes, 1 when it does not, and 2
on a usage error:
    {"ok": false, "errors": ["..."], "warnings": ["..."], "flows": 3, "live_features": 5}

A flow is a source, <ux>/screens/<flow>.md, with the page a person opens beside it, which
build_screens.py draws. A design of before that holds its flows as pages of words, <ux>/flows/<flow>.md;
such a page still counts for its features until a run writes a source of the same name.

What `check` tests:
  - every live feature in <product>/_index.yaml is named on the Features line of a flow, and
    no flow names a feature that is unknown or not live; in a flow of several, each screen says which it serves (S1);
  - the pages are what their sources give now, every link in them leads somewhere, every input has a label, and no
    page holds a script or an address outside its folder (S15);
  - on `designed`, each colour role, size and text contrast of DESIGN-SYSTEM.md holds for the pages (S16);
  - every refusal of a live feature page is named in an Error or Empty state of a flow that names
    the feature, by its row of the Actions table, "Book a visit > the time is taken", and the row is
    there; no flow copies the message, which stays in that one row (S2);
  - a flow page is at most 400 words, the design-system page 450, an open question 110 and a settled
    one 40: over the limit is a warning, over 1.25 times it an error (S11);
  - <ux>/NO-SURFACE.md, when present, is the only file under <ux> (S3);
  - nothing under <product> changed: against the hash list when given, else against git (S4);
  - every flow page has an Accessibility section that states the keyboard path, the focus
    order, the labels, the contrast and the motion (S5);
  - every question in <ux>/QUESTIONS.md has a proposed answer and what it rests on (S6);
  - every screen of a flow has Empty, Loading, Error and Success states, none of them blank,
    and each Error state names a refusal, gives a message of its own in quotes, says "As the design
    system" or says it does not apply (S7). "As the design system" holds only when
    DESIGN-SYSTEM.md has a Shared states section with that state, its message in quotes;
  - the run record, when given, has Read, Did, Decided and Left open, and the stop setting (S8);
  - with --depth-file, the features whose screen-flows is off or wires share one page, SCREENS.md, with a row for
    each screen; only the features on wireframes or designed need a flow: the screen notes of the others are in their
    feature pages, which must say what the person sees and enters (S12);
  - on wires, each row has its screen drawn in text, at most 60 characters wide and 20 lines, with the main action
    marked [[ like this ]], and under it what is there when it is empty and where each refusal shows (S17);
  - DESIGN-SYSTEM.md has Follows, Layout grid, Type scale, Colour roles, Spacing and
    Components used, none of them blank (S9).

Python 3 with PyYAML.
"""

import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import actions as actions_table  # noqa: E402
import depth as depths  # noqa: E402
import places  # noqa: E402
import word_limits  # noqa: E402
import build_screens  # noqa: E402
from actions import norm, quoted  # noqa: E402

STATES = ("empty", "loading", "error", "success")
FLOOR = ("keyboard path", "focus order", "labels", "contrast", "motion")
SYSTEM_PARTS = ("follows", "layout grid", "type scale", "colour roles", "spacing", "components used")
WIRE = {"wide": 60, "lines": 20}
RECORD_PARTS = ("read", "did", "decided", "left open")
NOT_LIVE = ("superseded", "dropped")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
AS_SYSTEM = re.compile(r"\bas the design system\b", re.I)
FEATURES_LINE = re.compile(r"^\s*(?:\*\*)?Features(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*)$", re.I)


# ---------- reading ----------

def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def headings(text):
    """[(level, title, start_line_index)] outside code fences, and the lines."""
    lines = text.splitlines()
    out, fence = [], False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            continue
        m = None if fence else HEADING.match(line)
        if m:
            out.append((len(m.group(1)), m.group(2).strip(), i))
    return out, lines


def section_body(heads, lines, k):
    """The lines under heading k, up to the next heading of the same or a higher level."""
    level, _title, start = heads[k]
    end = len(lines)
    for lv, _t, i in heads[k + 1:]:
        if lv <= level:
            end = i
            break
    return "\n".join(lines[start + 1:end])


def own_body(heads, lines, k):
    """The lines under heading k, up to the next heading of any level."""
    start = heads[k][2]
    end = heads[k + 1][2] if k + 1 < len(heads) else len(lines)
    return "\n".join(lines[start + 1:end])


def plain(title):
    return re.sub(r"[*_`]", "", title).strip().lower()


# ---------- the product index ----------

def split_top(text, sep=","):
    """Split on sep where no bracket or brace is open."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        if ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        if ch == sep and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


def scalar(value):
    value = value.strip().strip("'\"")
    if value.startswith("[") and value.endswith("]"):
        return [scalar(v) for v in split_top(value[1:-1])]
    return value


def flow_map(text):
    out = {}
    for part in split_top(text.strip().strip("{}")):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().strip("'\"")] = scalar(v)
    return out


def parse_index_fallback(text):
    """Read the features list of _index.yaml with no YAML library: flow or block style."""
    features, key, buf, current = [], None, "", None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if top:
            key, rest = top.group(1), top.group(2).strip()
            buf, current = (rest if key == "features" and rest.startswith("[") else ""), None
            if key == "features" and buf and buf.count("[") == buf.count("]"):
                features.extend(flow_map(m) for m in re.findall(r"\{[^{}]*\}", buf))
                buf = ""
            continue
        if key != "features":
            continue
        if buf:
            buf += " " + line.strip()
            if buf.count("[") == buf.count("]"):
                features.extend(flow_map(m) for m in re.findall(r"\{[^{}]*\}", buf))
                buf = ""
            continue
        item = re.match(r"^\s*-\s+(.*)$", line)
        if item:
            body = item.group(1).strip()
            if body.startswith("{"):
                features.append(flow_map(body))
                current = None
            else:
                current = {}
                features.append(current)
                if ":" in body:
                    k, v = body.split(":", 1)
                    current[k.strip()] = scalar(v)
            continue
        pair = re.match(r"^\s+([\w-]+):\s*(.*)$", line)
        if pair and current is not None:
            current[pair.group(1)] = scalar(pair.group(2))
    return features


def live_capability_pages(product):
    """The Actions tables' pages: those the index names live, else every capability.md."""
    try:
        import yaml  # noqa: WPS433 (optional)
        data = yaml.safe_load(read(os.path.join(product, "_index.yaml"))) or {}
        named = [c.get("page") for c in data.get("capabilities") or []
                 if isinstance(c, dict) and c.get("page") and c.get("stage") not in NOT_LIVE]
    except ImportError:
        named = []
    return named or [os.path.relpath(os.path.join(r, f), product) for r, _d, fs in os.walk(product)
                     for f in fs if f == "capability.md"]


def load_features(product):
    path = os.path.join(product, "_index.yaml")
    if not os.path.isfile(path):
        return None
    text = read(path)
    try:
        import yaml  # noqa: WPS433 (optional)
        data = yaml.safe_load(text) or {}
        return [f for f in (data.get("features") or []) if isinstance(f, dict)]
    except ImportError:
        return parse_index_fallback(text)


# ---------- the flow pages ----------

def flow_features(text):
    for line in text.splitlines():
        m = FEATURES_LINE.match(line)
        if m:
            return [t.strip("`*[]() ") for t in re.split(r"[,\s]+", m.group(1)) if t.strip("`*[]() ")]
    return []


def check_flow(rel, text, errors, shared=()):
    """Check one flow page's screens, states and floor. Returns the text of its Error and Empty
    states, where a refusal shows. `shared` holds
    the states that DESIGN-SYSTEM.md writes once for every screen."""
    heads, lines = headings(text)
    error_text = []
    screens = [k for k, (lv, t, _i) in enumerate(heads) if lv == 3 and plain(t).startswith("screen")]
    if not screens:
        errors.append("%s: no screen (a '### Screen ...' heading under '## Screens')" % rel)
    for k in screens:
        name = heads[k][1]
        level = heads[k][0]
        seen = {}
        for j in range(k + 1, len(heads)):
            lv, t, _i = heads[j]
            if lv <= level:
                break
            if lv == level + 1:
                for state in STATES:
                    if plain(t).startswith(state):
                        seen[state] = section_body(heads, lines, j)
        for state in STATES:
            if state not in seen:
                errors.append("%s: screen '%s' has no %s state (S7)" % (rel, name, state.capitalize()))
            elif not seen[state].strip():
                errors.append("%s: screen '%s' has a blank %s state (S7)" % (rel, name, state.capitalize()))
        for state, words in seen.items():
            if AS_SYSTEM.search(words) and state not in shared:
                errors.append("%s: screen '%s' leaves its %s state to the design system, and DESIGN-SYSTEM.md "
                              "gives none under Shared states (S7)" % (rel, name, state.capitalize()))
        error_text.append(seen.get("empty", ""))
        err = seen.get("error", "")
        if err.strip():
            error_text.append(err)
            if not quoted(err) and "does not apply" not in err.lower() and not AS_SYSTEM.search(err) and \
                    not any(actions_table.REFERENCE.match(line) for line in err.splitlines()):
                errors.append("%s: screen '%s' has an Error state with no refusal of an Actions row and no quoted "
                              "message (S7)" % (rel, name))
    access = [k for k, (lv, t, _i) in enumerate(heads) if lv == 2 and plain(t).startswith("accessibility")]
    if not access:
        errors.append("%s: no '## Accessibility' section (S5)" % rel)
    else:
        body = section_body(heads, lines, access[0])
        for part in FLOOR:
            m = re.search(r"^\s*[-*]\s+(?:\*\*)?%s(?:\*\*)?\s*:(?:\*\*)?\s*(.*)$" % re.escape(part), body, re.I | re.M)
            if not m or not m.group(1).strip():
                errors.append("%s: the accessibility floor does not state the %s (S5)" % (rel, part))
    return "\n".join(error_text)


def floor_lines(body):
    """{a part of the accessibility floor: what is said about it}."""
    out = {}
    for part in FLOOR:
        m = re.search(r"^\s*[-*]\s+(?:\*\*)?%s(?:\*\*)?\s*:(?:\*\*)?[ \t]*(\S.*)$" % re.escape(part), body, re.I | re.M)
        if m:
            out[part] = m.group(1)
    return out


def check_source(rel, flow, errors, shared, system):
    """One flow's source: its features by screen (S1), four states each (S7) and its floor (S5). Returns the lines of its
    Error and Empty states, where a refusal shows."""
    shown, mine = [], build_screens.features_of(flow)
    served = set()
    for screen in flow["screens"]:
        name, states = screen["name"], {s["state"]: s for s in screen["states"]}
        own = build_screens.ids(screen["head"].get("features"))
        if len(mine) > 1 and len(flow["screens"]) > 1 and not own:
            errors.append("%s: screen '%s' does not say which features it serves; write its Features line (S1)" % (rel, name))
        for fid in own:
            if fid not in mine:
                errors.append("%s: screen '%s' serves %s, which the flow's Features line does not name (S1)" % (rel, name, fid))
        served |= set(own or mine)
        if not screen["head"].get("job"):
            errors.append("%s: screen '%s' has no Job line, the one thing it is for (S7)" % (rel, name))
        if not any(p["things"] for p in screen["parts"]):
            errors.append("%s: screen '%s' shows nothing (S7)" % (rel, name))
        for state in STATES:
            found = states.get(state)
            words = " ".join([found["text"]] + [c["text"] for c in found["cases"]] + [t["label"] for t in found["things"]]).strip() if found else ""
            if not found:
                errors.append("%s: screen '%s' has no %s state (S7)" % (rel, name, state.capitalize()))
            elif not words:
                errors.append("%s: screen '%s' has a blank %s state (S7)" % (rel, name, state.capitalize()))
            elif re.match(r"(?i)\s*does not apply\b\W*$", words):
                errors.append("%s: screen '%s' does not say why its %s state does not apply (S7)" % (rel, name, state.capitalize()))
            elif AS_SYSTEM.search(words) and state not in shared:
                errors.append("%s: screen '%s' leaves its %s state to the design system, and DESIGN-SYSTEM.md gives none under "
                              "Shared states (S7)" % (rel, name, state.capitalize()))
            elif state == "error" and not any(quoted(t) or actions_table.REFERENCE.match(t) for t in [found["text"]] + [c["text"] for c in found["cases"]]) \
                    and not AS_SYSTEM.search(words) and not build_screens.NOT_HERE.match(words):
                errors.append("%s: screen '%s' has an Error state with no refusal of an Actions row and no quoted message (S7)" % (rel, name))
        for state in screen["states"]:
            if state["state"] in ("error", "empty"):
                shown += [state["text"]] + [c["text"] for c in state["cases"]]
    for fid in [f for f in mine if f not in served]:
        errors.append("%s: no screen says that it serves %s (S1)" % (rel, fid))
    said, once = floor_lines(flow["floor"]), floor_lines(system)
    for part in FLOOR:
        if part not in said:
            errors.append("%s: the accessibility floor does not state the %s (S5)" % (rel, part))
        elif AS_SYSTEM.search(said[part]) and part not in once:
            errors.append("%s: the %s is left to the design system, and DESIGN-SYSTEM.md has no \"- %s: ...\" line (S5)" % (
                rel, part, part.capitalize()))
    return "\n".join(shown)


def check_pages(ux, built, errors):
    """The pages a person opens are the ones their sources give, and nothing in them reaches out (S15)."""
    for path, why in sorted(build_screens.stale(ux, built).items()) if not built["errors"] else []:
        errors.append("%s: %s; run build_screens.py (S15)" % (path, why))
    for path in sorted(["index.html"] + ["screens/" + n + ".html" for n in build_screens.sources(ux)]):
        full = os.path.join(ux, path)
        if os.path.isfile(full):
            errors += ["%s: %s (S15)" % (path, f) for f in build_screens.faults(read(full), os.path.dirname(full))]


def drawn_words(text):
    """The words of a source: the signs that only place things (|, ->, -) are no words."""
    return " ".join(w for w in text.split() if re.search(r"\w", w))


def check_parts(rel, text, parts, what, scenario, errors):
    heads, lines = headings(text)
    titles = {}
    for k, (lv, t, _i) in enumerate(heads):
        if lv == 2:
            titles[plain(t).replace("color", "colour")] = section_body(heads, lines, k)
    for part in parts:
        found = [b for t, b in titles.items() if t.startswith(part)]
        if not found:
            errors.append("%s: no '## %s' section (%s)" % (rel, part.capitalize(), scenario))
        elif not found[0].strip():
            errors.append("%s: the '%s' section is blank (%s)" % (rel, part.capitalize(), scenario))


def shared_states(text):
    """The states DESIGN-SYSTEM.md writes once, under "## Shared states": {"error", "loading"}. An
    Error state counts only with its message in quotes."""
    heads, lines = headings(text)
    out = set()
    for k, (lv, t, _i) in enumerate(heads):
        if lv == 2 and plain(t).startswith("shared states"):
            body = section_body(heads, lines, k)
            for state in STATES:
                m = re.search(r"^\s*(?:#{3,4}\s+|[-*]\s+(?:\*\*)?)%s\b(.*)" % state, body, re.I | re.M)
                if m and (state != "error" or quoted(body[m.start():])):
                    out.add(state)
    return out


def check_questions(rel, text, errors, warnings):
    heads, lines = headings(text)
    for line in lines:
        m = re.match(r"^\s*[-*]\s+\**(Q\d+)\b", line)
        if m:
            word_limits.judge("settled question", "%s: %s" % (rel, m.group(1)), line, errors, warnings)
    for k, (lv, t, _i) in enumerate(heads):
        if lv == 2 and re.match(r"^q\d+", plain(t)):
            whole = t + "\n" + section_body(heads, lines, k)
            settled = re.search(r"^\s*[-*]\s+\**(?:Decided|Answer \((?!proposed))", whole, re.I | re.M)
            word_limits.judge("settled question" if settled else "open question", "%s: question '%s'" % (rel, t),
                              whole, errors, warnings)
            body = section_body(heads, lines, k).lower()
            if not re.search(r"proposed answer\W*:", body):
                errors.append("%s: question '%s' has no proposed answer (S6)" % (rel, t))
            if not re.search(r"rests on\W*:", body):
                errors.append("%s: question '%s' does not say what its answer rests on (S6)" % (rel, t))


def check_record(path, errors):
    if not os.path.isfile(path):
        errors.append("run record %s does not exist (S8)" % path)
        return
    text = read(path)
    check_parts(os.path.basename(path), text, RECORD_PARTS, "the run record", "S8", errors)
    if not re.search(r"human\.design-ux\W*(on|off)\b", text, re.I):
        errors.append("%s: does not say how the stop human.design-ux was set (S8)" % os.path.basename(path))


# ---------- the product model unchanged ----------

def hashes(product):
    out = {}
    for root, dirs, files in os.walk(product):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(files):
            if name == ".DS_Store":
                continue
            full = os.path.join(root, name)
            with open(full, "rb") as fh:
                out[os.path.relpath(full, product).replace(os.sep, "/")] = hashlib.sha256(fh.read()).hexdigest()
    return out


def check_unchanged(product, hash_file, errors, warnings):
    if hash_file:
        if not os.path.isfile(hash_file):
            errors.append("hash list %s does not exist (S4)" % hash_file)
            return
        before, now = json.loads(read(hash_file)), hashes(product)
        for rel in sorted(set(before) | set(now)):
            if rel not in now:
                errors.append("%s/%s was removed during the run (S4)" % (product.rstrip("/"), rel))
            elif rel not in before:
                errors.append("%s/%s was added during the run (S4)" % (product.rstrip("/"), rel))
            elif before[rel] != now[rel]:
                errors.append("%s/%s was changed during the run (S4)" % (product.rstrip("/"), rel))
        return
    try:
        res = subprocess.run(["git", "status", "--porcelain", "--", product],
                             capture_output=True, text=True, check=False)
    except OSError:
        warnings.append("no hash list and no git: could not tell whether %s changed (S4)" % product)
        return
    if res.returncode != 0:
        warnings.append("no hash list and git could not be read: could not tell whether %s changed (S4)" % product)
        return
    for line in res.stdout.splitlines():
        errors.append("%s has an uncommitted change: %s (S4)" % (product, line.strip()))


# ---------- the whole check ----------

def check_refusals(product, live, errors_by_feature, flow_texts, errors, warnings):
    """Every refusal of a live feature is named by its Actions row in a flow's Error state, every row a
    flow names is there, and no flow copies a message (S2)."""
    table = actions_table.Refusals(actions_table.capability_pages(product, live_capability_pages(product)))
    for rel, (text, err_text) in sorted(flow_texts.items()):
        for line in err_text.splitlines():
            if table.find(line) is False and not AS_SYSTEM.search(line):
                errors.append("%s: \"%s\" names no refusal of an Actions table (S2)" % (rel, line.strip(" -*")[:120]))
        said = {norm(m) for m in quoted(text)}
        for entry in table.cases.values():
            if entry["message"] and not entry["as_in"] and norm(entry["message"]) in said:
                errors.append("%s: copies the message of a refusal; write \"%s > %s\" and leave the words in the "
                              "Actions table (S2)" % (rel, entry["action"], entry["case"]))
    for fid, f in sorted(live.items()):
        page = os.path.join(product, f.get("page") or "")
        if not f.get("page") or not os.path.isfile(page):
            warnings.append("feature %s: page %r not found, its refusals were not checked (S2)" % (fid, f.get("page")))
            continue
        shown = errors_by_feature.get(fid, "")
        named = {table.first(k) for k in (table.find(line) for line in shown.splitlines()) if k}
        for item in actions_table.refusal_items(read(page)):
            key, messages = table.find(item), quoted(item)
            if not key and messages:
                key = table.by_message(messages[0])
            if key:
                if table.first(key) not in named and not table.cases[key]["silent"]:
                    entry = table.cases[key]
                    errors.append("feature %s: the refusal \"%s > %s\" is in no Error or Empty state of a "
                                  "flow that names the feature (S2)" % (fid, entry["action"], entry["case"]))
            elif not messages:
                warnings.append("feature %s: the refusal '%s' names no Actions row and gives no message; ask for it "
                                "in QUESTIONS.md (S2)" % (fid, item))
            else:  # a model written before the messages moved to the Actions table
                for msg in messages:
                    if norm(msg) not in norm(shown):
                        errors.append("feature %s: the refusal message \"%s\" is in no Actions table and in no Error "
                                      "state of a flow that names the feature (S2)" % (fid, msg))


def check_screen_notes(product, no_flow, errors):
    """A feature whose screen-flows is off has no flow, so its own page says what the person sees (S12)."""
    for fid, f in sorted(no_flow.items()):
        page = os.path.join(product, f.get("page") or "")
        notes = depths.bullet(read(page), "what the person sees and enters") if os.path.isfile(page) else ""
        if not re.sub(r"(?i)^what the person sees and enters\W*", "", notes).strip():
            errors.append("feature %s: screen-flows is off for it, and its page does not say what the person sees and "
                          "enters (S12)" % fid)


def wires_of(text):
    """({screen: (its lines drawn in text, the line under them)}, the text without the drawings)."""
    out, rest, name, fence, drawn, under = {}, [], None, False, [], []
    for line in text.splitlines() + ["### "]:
        if re.match(r"^\s*```", line):
            fence = not fence
            continue
        if fence:
            drawn.append(line.rstrip())
            continue
        if re.match(r"^#{2,4}\s", line):
            if name:
                out[build_screens.slug(name)] = (drawn, " ".join(under))
            name, drawn, under = re.sub(r"^#+\s*", "", line).strip(), [], []
        elif drawn:
            under.append(line.strip())
        rest.append(line)
    return out, "\n".join(rest)


def check_wires(product, wired, rows, wires, text, errors, warnings):
    """Each screen of SCREENS.md is drawn, and every refusal of its features has its place (S17)."""
    table = actions_table.Refusals(actions_table.capability_pages(product, live_capability_pages(product)))
    named = set()
    for row in rows:
        name = row[0].strip(" *`")
        drawn, under = wires.get(build_screens.slug(name), ([], ""))
        if not drawn:
            errors.append("SCREENS.md: the screen '%s' is not drawn; put it in a ``` block under \"### %s\" (S17)" % (name, name))
            continue
        wide, long = max(len(ln) for ln in drawn), len(drawn)
        for n, limit, what in ((wide, WIRE["wide"], "characters wide"), (long, WIRE["lines"], "lines long")):
            if n > limit:
                (errors if n > limit * 1.25 else warnings).append("SCREENS.md: the wire of '%s' is %d %s, and at most %d is read at a glance (S17)" % (name, n, what, limit))
        if not re.search(r"\[\[.+?\]\]", "\n".join(drawn)) and "no main action" not in under.lower():
            errors.append("SCREENS.md: the wire of '%s' marks no main action; write it as [[ Book this visit ]], or say \"No main action\" under "
                          "it (S17)" % name)
        said = {m.group(1).lower(): m.group(2).strip(" .") for m in re.finditer(r"\b(Empty|Refused):\s*(.*?)(?=\bEmpty:|\bRefused:|$)", under)}
        for part, what in (("empty", "what is there when it is empty"), ("refused", "where a refusal shows, or that nothing is refused")):
            if not said.get(part):
                errors.append("SCREENS.md: the line under '%s' does not say %s (\"%s: ...\") (S17)" % (name, what, part.capitalize()))
        for item in re.split(r";\s*", said.get("refused", "")):
            key = table.find(item)
            if key:
                named.add(table.first(key))
            elif key is False:
                errors.append("SCREENS.md: \"%s\" names no refusal of an Actions table (S17)" % item[:100])
            else:  # the name of an action alone stands for all its refusals
                low = norm(item)
                named |= {table.first(k) for k in table.cases if re.match(re.escape(k[0]) + r"(?![\w-])", low)}
    said = {norm(m) for m in quoted(text)}
    errors += ["SCREENS.md: copies the message of \"%s > %s\"; name its row and leave the words in the Actions table (S17)" % (e["action"], e["case"])
               for e in table.cases.values() if e["message"] and not e["as_in"] and norm(e["message"]) in said]
    for fid, f in sorted(wired.items()):
        page = os.path.join(product, f.get("page") or "")
        for item in actions_table.refusal_items(read(page)) if os.path.isfile(page) else []:
            key = table.find(item) or (table.by_message(quoted(item)[0]) if quoted(item) else None)
            if key and table.first(key) not in named and not table.cases[key]["silent"]:
                errors.append("feature %s: the refusal \"%s > %s\" has no place on a screen; name it after Refused: under the wire, or its action "
                              "for all of them (S17)" % (fid, table.cases[key]["action"], table.cases[key]["case"]))
            elif not key and quoted(item):  # a model written before the messages moved to the Actions table
                warnings.append("feature %s: the refusal '%s' is in no Actions table, so nothing looked for its place on a screen (S17)" % (fid, item))
            elif not key:
                warnings.append("feature %s: the refusal '%s' names no Actions row and gives no message; ask for it in QUESTIONS.md (S17)" % (fid, item))


def check_screens_page(product, ux, off, wired, errors, warnings):
    """The features with no flow share one page, SCREENS.md: a row for each screen, so that a builder never has
    to make up which screens there are (S12), and on `wires` each one drawn in text (S17)."""
    if not off:
        return
    path = os.path.join(ux, "SCREENS.md")
    if not os.path.isfile(path):
        errors.append("%s does not exist: one row for each screen of the features that have no flow (S12)" % path)
        return
    wires, text = wires_of(read(path))
    rows = [cells for cells in (line.strip().strip("|").split("|") for line in text.splitlines() if line.strip().startswith("|"))
            if len(cells) >= 5 and not set("".join(cells)) <= set("-: ")]
    for fid in sorted(off):
        if not any(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(fid), " ".join(r)) for r in rows):
            errors.append("SCREENS.md: no screen names the live feature %s (S12)" % fid)
    for r in rows[1:]:
        if not all(c.strip() for c in r[:5]):
            errors.append("SCREENS.md: the screen '%s' leaves a cell blank; each says who uses it, what it shows and what "
                          "the person can do (S12)" % r[0].strip())
    if wired:
        check_wires(product, {i: f for i, f in off.items() if i in wired}, rows[1:], wires, text, errors, warnings)
    word_limits.judge("screens page", "SCREENS.md", text, errors, warnings)


def check(product, ux, hash_file=None, run_record=None, decided=None):
    errors, warnings = [], []
    check_unchanged(product, hash_file, errors, warnings)
    if run_record:
        check_record(run_record, errors)
    result = {"errors": errors, "warnings": warnings, "flows": 0, "live_features": 0}
    no_surface = os.path.join(ux, "NO-SURFACE.md")
    if os.path.isfile(no_surface):
        others = [os.path.relpath(os.path.join(r, f), ux) for r, _d, fs in os.walk(ux) for f in fs
                  if os.path.join(r, f) != no_surface and f != ".DS_Store"]
        for o in sorted(others):
            errors.append("NO-SURFACE.md says there is no surface, yet %s exists (S3)" % os.path.join(ux, o))
        if not read(no_surface).strip():
            errors.append("NO-SURFACE.md is blank: say why the product has no human-facing surface (S3)")
        result["no_surface"] = True
        return finish(result)

    features = load_features(product)
    if features is None:
        errors.append("%s has no _index.yaml" % product)
        return finish(result)
    live = {f.get("id"): f for f in features if f.get("id") and f.get("stage") not in NOT_LIVE}
    wanted = {i: depths.value(decided, "screen-flows", i) for i in live}
    need = {i: f for i, f in live.items() if wanted[i] in build_screens.HTML_LOOKS}
    off = {i: f for i, f in live.items() if i not in need}
    check_screen_notes(product, off, errors)
    built = build_screens.build(product, ux, decided)
    # what a flow of an earlier run shows already needs no row: one place is enough
    had = {i for f in built["flows"].values() for i in build_screens.features_of(f)}
    had |= {i for f in build_screens.old_flows(ux) for i in flow_features(read(os.path.join(ux, "flows", f + ".md")))}
    check_screens_page(product, ux, {i: f for i, f in off.items() if i not in had}, {i for i in off if wanted[i] == "wires"}, errors, warnings)
    if live and not need and not build_screens.sources(ux):  # the one page of screens is all there is
        result.update(no_flows=True, live_features=len(live))
        return finish(result)
    if not os.path.isdir(ux):
        errors.append("%s does not exist" % ux)
        return finish(result)
    known = {f.get("id") for f in features if f.get("id")}
    result["live_features"] = len(live)

    system = os.path.join(ux, "DESIGN-SYSTEM.md")
    system_text = read(system) if os.path.isfile(system) else ""
    shared = shared_states(system_text)
    flows_dir = os.path.join(ux, "flows")
    flow_files = [f + ".md" for f in build_screens.old_flows(ux)]
    result.update(flows=len(flow_files) + len(build_screens.sources(ux)), look=built["look"])
    errors += ["%s (%s)" % (e, "S16" if e.startswith("DESIGN-SYSTEM") else "S15") for e in built["errors"]]
    check_pages(ux, built, errors)
    for name in build_screens.sources(ux):
        if name + ".md" in flow_files:
            errors.append("flows/%s.md and screens/%s.md are the same flow; take the old page away (S15)" % (name, name))
    named, errors_by_feature, flow_texts = set(), {}, {}
    for rel in ["flows/" + f for f in flow_files] + ["screens/%s.md" % n for n in built["flows"]]:
        text, flow = read(os.path.join(ux, rel)), built["flows"].get(rel[8:-3]) if rel.startswith("screens/") else None
        ids = flow_features(text)
        if not ids:
            errors.append("%s: no 'Features:' line naming the features it covers (S1)" % rel)
        word_limits.judge("flow page", rel, drawn_words(text) if flow else text, errors, warnings)
        err_text = check_source(rel, flow, errors, shared, system_text) if flow else check_flow(rel, text, errors, shared)
        flow_texts[rel] = (text, err_text)
        for fid in ids:
            if fid not in known:
                errors.append("%s: names %s, which is not in %s/_index.yaml (S1)" % (rel, fid, places.path("product")))
            elif fid not in live:
                errors.append("%s: names %s, which is superseded or dropped (S1)" % (rel, fid))
            else:
                named.add(fid)
                errors_by_feature[fid] = errors_by_feature.get(fid, "") + "\n" + err_text
    for fid in sorted(set(need) - named):
        errors.append("live feature %s has no flow page that names it (S1)" % fid)

    check_refusals(product, {i: f for i, f in live.items() if i in need or i in had}, errors_by_feature, flow_texts, errors, warnings)

    if os.path.isfile(system):
        word_limits.judge("design-system page", "DESIGN-SYSTEM.md", read(system), errors, warnings)
        check_parts("DESIGN-SYSTEM.md", read(system), SYSTEM_PARTS, "the design system", "S9", errors)
    else:
        errors.append("%s does not exist (S9)" % system)
    questions = os.path.join(ux, "QUESTIONS.md")
    if os.path.isfile(questions):
        check_questions("QUESTIONS.md", read(questions), errors, warnings)
    return finish(result)


def finish(result):
    result["ok"] = not result["errors"]
    return result


def arg(argv, name):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return None


def run_places(issue_dir):
    """(the fingerprints of the product model, the run's working folder) of an issue's folder."""
    issue_dir = issue_dir.rstrip("/")
    return (os.path.join(places.path("checkpoint", issue_dir=issue_dir), "design-ux.product-hashes.json"),
            os.path.join(places.path("context", issue_dir=issue_dir), "design-ux"))


def begin(issue_dir):
    """What a run starts from: the product model is there, and its fingerprints prove that the run changes none of it (S4)."""
    product = places.path("product")
    if not os.path.isfile(os.path.join(product, "_index.yaml")):
        return {"ok": False, "plain": "There is no product model yet, so there are no screens to design. /specify-product comes first."}
    out = run_places(issue_dir)[0]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(hashes(product), fh, indent=1, sort_keys=True)
    return {"ok": True}


def checked(issue_dir, run_record=None):
    """Draw the screens, then check everything, on the places of the run; the answer is kept in the run's folder."""
    prints, work = run_places(issue_dir)
    depth_file = os.path.join(work, "depth.json")
    decided = depths.load(depth_file) if os.path.isfile(depth_file) else None
    product, ux = places.path("product"), places.path("ux")
    drawn = build_screens.write(product, ux, decided) if os.path.isdir(ux) and not os.path.isfile(os.path.join(ux, "NO-SURFACE.md")) else None
    result = check(product, ux, prints if os.path.isfile(prints) else None, run_record, decided)
    if drawn and drawn.get("written"):
        result["drawn"] = drawn["written"]
    os.makedirs(work, exist_ok=True)
    with open(os.path.join(work, "check.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    return result


SETTLED = re.compile(r"(?m)^(?=#{2,4}\s+Q\d+\b)")


def approve(today=None):
    """Mark what the person said yes to, and settle each open question that has a proposed answer, as proposed."""
    import datetime
    today = today or datetime.date.today().isoformat()
    ux = places.path("ux")
    line = "Status: approved - %s" % today
    for path in [os.path.join(ux, "DESIGN-SYSTEM.md"), os.path.join(ux, "SCREENS.md")] + [
            os.path.join(ux, "screens", n + ".md") for n in build_screens.sources(ux)]:
        if not os.path.isfile(path):
            continue
        text = read(path)
        text = re.sub(r"(?m)^Status:[^\n]*\n", line + "\n", text, count=1) if re.search(r"(?m)^Status:", text) else \
            re.sub(r"^(#[^\n]*\n)", lambda m: m.group(1) + "\n" + line + "\n", text, count=1)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    settled, questions = [], os.path.join(ux, "QUESTIONS.md")
    if os.path.isfile(questions):
        body, mark, rest = read(questions).partition("\n## Settled")
        keep, lines = [], []
        for block in SETTLED.split(body):
            head = re.match(r"#{2,4}\s+(Q\d+)\b\s*[:\u2014\u2013-]?\s*(.*)", block)
            answer = re.search(r"(?mi)^\s*[-*]\s+(?:\*\*)?proposed answer(?:\*\*)?\s*:(?:\*\*)?[ \t]*(.*)$", block)
            if not head or not answer or not answer[1].strip() or answer[1].strip().lower().startswith("none"):
                keep.append(block)
                continue
            settled.append(head[1])
            lines.append("- %s: %s: %s (person, %s)" % (head[1], head[2].strip().rstrip("?").rstrip("."), answer[1].strip().rstrip("."), today))
        if settled:
            with open(questions, "w", encoding="utf-8") as fh:
                fh.write("".join(keep).rstrip("\n") + "\n\n## Settled\n" + "".join(x + "\n" for x in lines) + (rest.lstrip("\n") if mark else ""))
    return {"ok": True, "settled": settled}


def main(argv):
    if len(argv) < 2 or argv[1] not in ("snapshot", "check", "begin", "approve"):
        sys.stderr.write(__doc__)
        return 2
    if argv[1] == "approve":
        print(json.dumps(approve(arg(argv, "--date"))))
        return 0
    if argv[1] == "begin" or argv[1] == "check" and arg(argv, "--issue-dir"):
        try:
            result = begin(arg(argv, "--issue-dir")) if argv[1] == "begin" else checked(arg(argv, "--issue-dir"), arg(argv, "--run-record"))
        except depths.BadDepth as exc:
            result = {"ok": False, "errors": [str(exc)]}
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    product = arg(argv, "--product") or places.path("product")
    if not os.path.isdir(product):
        sys.stderr.write("the product model %s does not exist\n" % product)
        return 2
    if argv[1] == "snapshot":
        out = arg(argv, "--out")
        if not out:
            sys.stderr.write("snapshot needs --out <file>\n")
            return 2
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        data = hashes(product)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1, sort_keys=True)
        print(json.dumps({"ok": True, "files": len(data), "out": out}))
        return 0
    ux = arg(argv, "--ux")
    if not ux and not os.path.isdir(places.path("ux")):
        sys.stderr.write("check needs --ux <folder>: %s does not exist\n" % places.path("ux"))
        return 2
    ux = ux or places.path("ux")
    try:
        decided = depths.load(arg(argv, "--depth-file"))
    except depths.BadDepth as exc:
        sys.stderr.write("%s\n" % exc)
        return 2
    result = check(product, ux, arg(argv, "--hashes"), arg(argv, "--run-record"), decided)
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
