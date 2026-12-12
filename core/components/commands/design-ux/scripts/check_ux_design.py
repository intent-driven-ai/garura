#!/usr/bin/env python3
"""Check the UX design that design-ux writes under design/ux/ against the product model.

Usage:
    check_ux_design.py snapshot --product product/ --out <hashes.json>
    check_ux_design.py check --product product/ --ux design/ux/ [--hashes <hashes.json>]
                             [--run-record <run-record.md>]

`snapshot` writes the sha256 of every file under product/, before the run designs anything.
`check` prints one line of JSON and exits 0 when the design passes, 1 when it does not, and 2
on a usage error:
    {"ok": false, "errors": ["..."], "warnings": ["..."], "flows": 3, "live_features": 5}

What `check` tests:
  - every live feature in product/_index.yaml is named on the Features line of a flow page, and
    no flow names a feature that is unknown or not live (S1);
  - every quoted message under "When it is refused" on a live feature page appears, word for
    word, in an Error state of a flow that names the feature (S2);
  - design/ux/NO-SURFACE.md, when present, is the only file under design/ux/ (S3);
  - nothing under product/ changed: against the hash list when given, else against git (S4);
  - every flow page has an Accessibility section that states the keyboard path, the focus
    order, the labels, the contrast and the motion (S5);
  - every question in design/ux/QUESTIONS.md has a proposed answer and what it rests on (S6);
  - every screen of a flow has Empty, Loading, Error and Success states, none of them blank,
    and each Error state gives a quoted message or says it does not apply (S7);
  - the run record, when given, has Read, Did, Decided and Left open, and the stop setting (S8);
  - DESIGN-SYSTEM.md has Follows, Layout grid, Type scale, Colour roles, Spacing and
    Components used, none of them blank (S9).

Python 3, standard library only (PyYAML is used when it is there).
"""

import hashlib
import json
import os
import re
import subprocess
import sys

STATES = ("empty", "loading", "error", "success")
FLOOR = ("keyboard path", "focus order", "labels", "contrast", "motion")
SYSTEM_PARTS = ("follows", "layout grid", "type scale", "colour roles", "spacing", "components used")
RECORD_PARTS = ("read", "did", "decided", "left open")
NOT_LIVE = ("superseded", "dropped")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
QUOTED = re.compile(r"\"([^\"\n]+)\"|“([^”\n]+)”")
REFUSED = re.compile(r"^(\s*)[-*]\s+(?:\*\*)?When it is refused(?:\*\*)?\s*:?(?:\*\*)?\s*(.*)$", re.I)
FEATURES_LINE = re.compile(r"^\s*(?:\*\*)?Features(?:\*\*)?\s*:\s*(?:\*\*)?\s*(.*)$", re.I)


# ---------- reading ----------

def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def norm(text):
    """Lower case, straight quotes, one kind of dash, single spaces, no closing stop."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[–—-]+", "-", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text.rstrip(".!")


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


# ---------- the feature pages: refusals ----------

def refusals(page_text):
    """Each item under "When it is refused": (its text, its quoted messages)."""
    lines = page_text.splitlines()
    items = []
    for i, line in enumerate(lines):
        m = REFUSED.match(line)
        if not m:
            continue
        base = len(m.group(1))
        inline = m.group(2).strip()
        nested = []
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            if len(nxt) - len(nxt.lstrip()) <= base:
                break
            if re.match(r"^\s*[-*]\s", nxt) or not nested:
                nested.append(nxt.strip().lstrip("-* ").strip())
            else:
                nested[-1] += " " + nxt.strip()
        texts = nested or ([inline] if inline else [])
        for t in texts:
            if norm(t) in ("none", "nothing", "nothing is refused", "never refused"):
                continue
            items.append((t, [a or b for a, b in QUOTED.findall(t)]))
    return items


# ---------- the flow pages ----------

def flow_features(text):
    for line in text.splitlines():
        m = FEATURES_LINE.match(line)
        if m:
            return [t.strip("`*[]() ") for t in re.split(r"[,\s]+", m.group(1)) if t.strip("`*[]() ")]
    return []


def check_flow(rel, text, errors):
    """Check one flow page's screens, states and floor. Returns its error-state text."""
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
        err = seen.get("error", "")
        if err.strip():
            error_text.append(err)
            if not QUOTED.search(err) and "does not apply" not in err.lower():
                errors.append("%s: screen '%s' has an Error state with no quoted message (S7)" % (rel, name))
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


def check_questions(rel, text, errors):
    heads, lines = headings(text)
    for k, (lv, t, _i) in enumerate(heads):
        if lv == 2 and re.match(r"^q\d+", plain(t)):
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

def check(product, ux, hash_file=None, run_record=None):
    errors, warnings = [], []
    check_unchanged(product, hash_file, errors, warnings)
    if run_record:
        check_record(run_record, errors)
    result = {"errors": errors, "warnings": warnings, "flows": 0, "live_features": 0}
    if not os.path.isdir(ux):
        errors.append("%s does not exist" % ux)
        return finish(result)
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
    known = {f.get("id") for f in features if f.get("id")}
    result["live_features"] = len(live)

    flows_dir = os.path.join(ux, "flows")
    flow_files = sorted(f for f in os.listdir(flows_dir) if f.endswith(".md")) if os.path.isdir(flows_dir) else []
    result["flows"] = len(flow_files)
    named, errors_by_feature = set(), {}
    for name in flow_files:
        rel = "flows/" + name
        text = read(os.path.join(flows_dir, name))
        ids = flow_features(text)
        if not ids:
            errors.append("%s: no 'Features:' line naming the features it covers (S1)" % rel)
        err_text = check_flow(rel, text, errors)
        for fid in ids:
            if fid not in known:
                errors.append("%s: names %s, which is not in product/_index.yaml (S1)" % (rel, fid))
            elif fid not in live:
                errors.append("%s: names %s, which is superseded or dropped (S1)" % (rel, fid))
            else:
                named.add(fid)
                errors_by_feature.setdefault(fid, []).append(err_text)
    for fid in sorted(set(live) - named):
        errors.append("live feature %s has no flow page that names it (S1)" % fid)

    for fid, f in sorted(live.items()):
        page = os.path.join(product, f.get("page") or "")
        if not f.get("page") or not os.path.isfile(page):
            warnings.append("feature %s: page %r not found, its refusals were not checked (S2)" % (fid, f.get("page")))
            continue
        flow_errors = norm("\n".join(errors_by_feature.get(fid, [])))
        for item, messages in refusals(read(page)):
            if not messages:
                warnings.append("feature %s: the refusal '%s' gives no quoted message; ask for it in QUESTIONS.md (S2)"
                                % (fid, item))
            for msg in messages:
                if norm(msg) not in flow_errors:
                    errors.append("feature %s: the refusal message \"%s\" is in no Error state of a flow "
                                  "that names the feature (S2)" % (fid, msg))

    system = os.path.join(ux, "DESIGN-SYSTEM.md")
    if os.path.isfile(system):
        check_parts("DESIGN-SYSTEM.md", read(system), SYSTEM_PARTS, "the design system", "S9", errors)
    else:
        errors.append("design/ux/DESIGN-SYSTEM.md does not exist (S9)")
    questions = os.path.join(ux, "QUESTIONS.md")
    if os.path.isfile(questions):
        check_questions("QUESTIONS.md", read(questions), errors)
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
    result = check(product, ux, arg(argv, "--hashes"), arg(argv, "--run-record"))
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
