#!/usr/bin/env python3
"""Check the UX design that design-ux writes under design/ux/ against the product model.

Usage:
    check_ux_design.py snapshot --product product/ --out <hashes.json>
    check_ux_design.py check --product product/ --ux design/ux/ [--hashes <hashes.json>]
                             [--run-record <run-record.md>] [--depth-file <W>/depth.json]

`snapshot` writes the sha256 of every file under product/, before the run designs anything.
`check` prints one line of JSON and exits 0 when the design passes, 1 when it does not, and 2
on a usage error:
    {"ok": false, "errors": ["..."], "warnings": ["..."], "flows": 3, "live_features": 5}

What `check` tests:
  - every live feature in product/_index.yaml is named on the Features line of a flow page, and
    no flow names a feature that is unknown or not live (S1);
  - every refusal of a live feature page is named in an Error or Empty state of a flow that names
    the feature, by its row of the Actions table, "Book a visit > the time is taken", and the row is
    there; no flow copies the message, which stays in that one row (S2);
  - a flow page is at most 400 words, the design-system page 450, an open question 110 and a settled
    one 40: over the limit is a warning, over 1.25 times it an error (S11);
  - design/ux/NO-SURFACE.md, when present, is the only file under design/ux/ (S3);
  - nothing under product/ changed: against the hash list when given, else against git (S4);
  - every flow page has an Accessibility section that states the keyboard path, the focus
    order, the labels, the contrast and the motion (S5);
  - every question in design/ux/QUESTIONS.md has a proposed answer and what it rests on (S6);
  - every screen of a flow has Empty, Loading, Error and Success states, none of them blank,
    and each Error state names a refusal, gives a message of its own in quotes, says "As the design
    system" or says it does not apply (S7). "As the design system" holds only when
    DESIGN-SYSTEM.md has a Shared states section with that state, its message in quotes;
  - the run record, when given, has Read, Did, Decided and Left open, and the stop setting (S8);
  - with --depth-file, the features whose screen-flows is off share one page, SCREENS.md, with a row for each
    screen; only the features whose screen-flows is on need a flow: the screen notes
    of the others are in their feature pages, which must say what the person sees and enters (S12);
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
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import actions as actions_table  # noqa: E402
import depth as depths  # noqa: E402
import word_limits  # noqa: E402
from actions import norm, quoted  # noqa: E402

STATES = ("empty", "loading", "error", "success")
FLOOR = ("keyboard path", "focus order", "labels", "contrast", "motion")
SYSTEM_PARTS = ("follows", "layout grid", "type scale", "colour roles", "spacing", "components used")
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


# ---------- product/ unchanged ----------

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
                errors.append("product/%s was removed during the run (S4)" % rel)
            elif rel not in before:
                errors.append("product/%s was added during the run (S4)" % rel)
            elif before[rel] != now[rel]:
                errors.append("product/%s was changed during the run (S4)" % rel)
        return
    try:
        res = subprocess.run(["git", "status", "--porcelain", "--", product],
                             capture_output=True, text=True, check=False)
    except OSError:
        warnings.append("no hash list and no git: could not tell whether product/ changed (S4)")
        return
    if res.returncode != 0:
        warnings.append("no hash list and git could not be read: could not tell whether product/ changed (S4)")
        return
    for line in res.stdout.splitlines():
        errors.append("product/ has an uncommitted change: %s (S4)" % line.strip())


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


def check_screens_page(ux, off, errors, warnings):
    """The features with no flow page share one page, SCREENS.md: a row for each screen, so that a builder
    never has to make up which screens there are (S12)."""
    if not off:
        return
    path = os.path.join(ux, "SCREENS.md")
    if not os.path.isfile(path):
        errors.append("design/ux/SCREENS.md does not exist: one row for each screen of the features that have no flow (S12)")
        return
    text = read(path)
    rows = [cells for cells in (line.strip().strip("|").split("|") for line in text.splitlines() if line.strip().startswith("|"))
            if len(cells) >= 5 and not set("".join(cells)) <= set("-: ")]
    for fid in sorted(off):
        if not any(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(fid), " ".join(r)) for r in rows):
            errors.append("SCREENS.md: no screen names the live feature %s (S12)" % fid)
    for r in rows[1:]:
        if not all(c.strip() for c in r[:5]):
            errors.append("SCREENS.md: the screen '%s' leaves a cell blank; each says who uses it, what it shows and what "
                          "the person can do (S12)" % r[0].strip())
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
            errors.append("NO-SURFACE.md says there is no surface, yet design/ux/%s exists (S3)" % o)
        if not read(no_surface).strip():
            errors.append("NO-SURFACE.md is blank: say why the product has no human-facing surface (S3)")
        result["no_surface"] = True
        return finish(result)

    features = load_features(product)
    if features is None:
        errors.append("%s has no _index.yaml" % product)
        return finish(result)
    live = {f.get("id"): f for f in features if f.get("id") and f.get("stage") not in NOT_LIVE}
    need = {i: f for i, f in live.items() if depths.value(decided, "screen-flows", i) == "on"}
    off = {i: f for i, f in live.items() if i not in need}
    check_screen_notes(product, off, errors)
    check_screens_page(ux, off, errors, warnings)
    if live and not need:  # screen-flows is off: the one page of screens is all there is
        result.update(no_flows=True, live_features=len(live))
        return finish(result)
    if not os.path.isdir(ux):
        errors.append("%s does not exist" % ux)
        return finish(result)
    known = {f.get("id") for f in features if f.get("id")}
    result["live_features"] = len(live)

    system = os.path.join(ux, "DESIGN-SYSTEM.md")
    shared = shared_states(read(system)) if os.path.isfile(system) else set()
    flows_dir = os.path.join(ux, "flows")
    flow_files = sorted(f for f in os.listdir(flows_dir) if f.endswith(".md")) if os.path.isdir(flows_dir) else []
    result["flows"] = len(flow_files)
    named, errors_by_feature, flow_texts = set(), {}, {}
    for name in flow_files:
        rel = "flows/" + name
        text = read(os.path.join(flows_dir, name))
        ids = flow_features(text)
        if not ids:
            errors.append("%s: no 'Features:' line naming the features it covers (S1)" % rel)
        word_limits.judge("flow page", rel, text, errors, warnings)
        err_text = check_flow(rel, text, errors, shared)
        flow_texts[rel] = (text, err_text)
        for fid in ids:
            if fid not in known:
                errors.append("%s: names %s, which is not in product/_index.yaml (S1)" % (rel, fid))
            elif fid not in live:
                errors.append("%s: names %s, which is superseded or dropped (S1)" % (rel, fid))
            else:
                named.add(fid)
                errors_by_feature[fid] = errors_by_feature.get(fid, "") + "\n" + err_text
    for fid in sorted(set(need) - named):
        errors.append("live feature %s has no flow page that names it (S1)" % fid)

    check_refusals(product, need, errors_by_feature, flow_texts, errors, warnings)

    if os.path.isfile(system):
        word_limits.judge("design-system page", "DESIGN-SYSTEM.md", read(system), errors, warnings)
        check_parts("DESIGN-SYSTEM.md", read(system), SYSTEM_PARTS, "the design system", "S9", errors)
    else:
        errors.append("design/ux/DESIGN-SYSTEM.md does not exist (S9)")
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


def main(argv):
    if len(argv) < 2 or argv[1] not in ("snapshot", "check"):
        sys.stderr.write(__doc__)
        return 2
    product = arg(argv, "--product")
    if not product or not os.path.isdir(product):
        sys.stderr.write("--product <folder> is required and must exist\n")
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
    if not ux:
        sys.stderr.write("check needs --ux <folder>\n")
        return 2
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
