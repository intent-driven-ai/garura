#!/usr/bin/env python3
"""
design_common.py — the pieces the /design-architecture and /design-surface scripts share. Not run
on its own.

Both plays keep a project-wide position (the architecture, or the surfaces) as numbered version
files in one folder, with _current.yaml naming the version in force. This module holds what every
script of the two plays needs to agree on:

  - the two kinds, their folders and file names, and the surface kinds the surface rule allows;
  - the source rule: a source is project:<path>:<start>-<end>, memory:<tier>:<path>:<start>-<end>
    or update:<mu-id>, and nothing else;
  - the item keys a person answers by (style, part:<id>, seam:<from>-><to>, surface:<id>,
    property:<surface>/<id>, guideline:<surface>/<id>) and the walk over a document's items;
  - the structure rules both the proposal check and the version-file check apply;
  - the comparison of two versions, and the rule that every changed item is named in `changes`;
  - loading and writing YAML and JSON, and writing a check file.

No judgment is made here. Python 3 standard library plus PyYAML.
"""

import hashlib
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

KINDS = {
    "architecture": {"folder": os.path.join(".garura", "product", "arch"), "prefix": "architecture",
                     "title": "Architecture"},
    "surfaces": {"folder": os.path.join(".garura", "product", "ux"), "prefix": "surfaces",
                 "title": "Surfaces"},
}

# The surface rule's list: browser dashboard, API, command line, library, internal service.
SURFACE_KINDS = ("web_dashboard", "server_api", "cli", "library", "service_read_model")

CURRENT_FILE = "_current.yaml"
ISSUES_DIR = ".garura/project/issues/"

SOURCE_RE = re.compile(
    r"^(?:project:(?P<ppath>[^:\s][^:]*):(?P<pstart>\d+)-(?P<pend>\d+)"
    r"|memory:(?P<tier>[a-z-]+):(?P<mpath>[^:\s][^:]*):(?P<mstart>\d+)-(?P<mend>\d+)"
    r"|update:(?P<mu>mu-[A-Za-z0-9._-]+))$")

SLICE_RE = re.compile(r"\bsl-\w|\bslice\s", re.IGNORECASE)
GAP_KEYS = ("need", "memory_update")
ANSWERS = ("confirm", "send_back", "drop")

# The fields that make an item what it is; two items with the same key that differ in one of these
# are a change that `changes` must name.
CONTENT = {
    "style": ("value",),
    "part": ("job", "technology"),
    "seam": ("crosses",),
    "surface": ("kind", "opened_by", "does_there"),
    "property": ("text",),
    "guideline": ("text", "serves"),
}


class BadInput(Exception):
    """A missing file, a file that cannot be read, or a request that cannot be carried out (exit 2)."""


# --- files ---------------------------------------------------------------------------------

def read_text(path, what="file"):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        raise BadInput(f"the {what} {path} does not exist")
    except OSError as exc:
        raise BadInput(f"the {what} {path} cannot be read: {exc}")


def read_yaml(path, what="file"):
    try:
        data = yaml.safe_load(read_text(path, what))
    except yaml.YAMLError as exc:
        raise BadInput(f"the {what} {path} is not valid YAML: {exc}")
    if not isinstance(data, dict):
        raise BadInput(f"the {what} {path} does not hold a mapping")
    return data


def read_json(path, what="file"):
    try:
        data = json.loads(read_text(path, what))
    except ValueError as exc:
        raise BadInput(f"the {what} {path} is not valid JSON: {exc}")
    return data


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def dump_yaml(data):
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, default_flow_style=False, width=100)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def finish(out, report, script):
    """Write the check file, print one JSON line, and return the exit code (0 ok, 1 not ok)."""
    report.setdefault("problems", [])
    report["ok"] = bool(report.get("ok", not report["problems"]))
    if out:
        write_json(out, report)
    print(json.dumps({"script": script, "ok": report["ok"], "problems": len(report["problems"]),
                      "out": out}))
    return 0 if report["ok"] else 1


def bad_input(script, exc):
    print(json.dumps({"script": script, "ok": False, "error": str(exc)}))
    sys.stderr.write(f"{script}: {exc}\n")
    return 2


def add_kind_arg(ap):
    ap.add_argument("--kind", required=True, choices=sorted(KINDS))


# --- versions in a folder ------------------------------------------------------------------

VERSION_RE_TEMPLATE = r"^{prefix}-v(\d{{3}})\.(yaml|md)$"


def version_name(kind, number, ext="yaml"):
    return f"{KINDS[kind]['prefix']}-v{int(number):03d}.{ext}"


def list_versions(kind, folder):
    """The version numbers that have a .yaml file in the folder, sorted."""
    if not os.path.isdir(folder):
        return []
    pattern = re.compile(VERSION_RE_TEMPLATE.format(prefix=re.escape(KINDS[kind]["prefix"])))
    found = []
    for name in os.listdir(folder):
        m = pattern.match(name)
        if m and m.group(2) == "yaml":
            found.append(int(m.group(1)))
    return sorted(found)


def current_version(folder):
    """The number _current.yaml names, or None when the folder has no _current.yaml."""
    path = os.path.join(folder, CURRENT_FILE)
    if not os.path.isfile(path):
        return None
    data = read_yaml(path, "in-force file")
    number = data.get("version")
    if not isinstance(number, int) or isinstance(number, bool):
        raise BadInput(f"{path} does not name a version number")
    return number


def load_current(kind, folder):
    """(number, document) of the version in force, or (None, None) when there is none yet."""
    number = current_version(folder)
    if number is None:
        return None, None
    path = os.path.join(folder, version_name(kind, number))
    return number, read_yaml(path, "version file in force")


# --- items ---------------------------------------------------------------------------------

def as_list(value):
    return value if isinstance(value, list) else []


def items(doc, kind):
    """Yield (key, type, label, item) for every item a person confirms, in document order.

    The label is how a `changes` entry may name the item in plain text."""
    if kind == "architecture":
        style = doc.get("style")
        if isinstance(style, dict):
            yield "style", "style", "style", style
        for part in as_list(doc.get("parts")):
            if isinstance(part, dict):
                pid = str(part.get("id", ""))
                yield f"part:{pid}", "part", pid, part
        for seam in as_list(doc.get("seams")):
            if isinstance(seam, dict):
                label = f"{seam.get('from', '')}->{seam.get('to', '')}"
                yield f"seam:{label}", "seam", label, seam
    else:
        for surface in as_list(doc.get("surfaces")):
            if not isinstance(surface, dict):
                continue
            sid = str(surface.get("id", ""))
            yield f"surface:{sid}", "surface", sid, surface
            for prop in as_list(surface.get("properties")):
                if isinstance(prop, dict):
                    label = f"{sid}/{prop.get('id', '')}"
                    yield f"property:{label}", "property", label, prop
            for guide in as_list(surface.get("guidelines")):
                if isinstance(guide, dict):
                    label = f"{sid}/{guide.get('id', '')}"
                    yield f"guideline:{label}", "guideline", label, guide


def item_keys(doc, kind):
    return [key for key, _, _, _ in items(doc, kind)]


def parent_keys(key, item, kind):
    """The keys an item cannot stand without: a seam's two parts, a property's or guideline's
    surface, and the property a guideline serves."""
    kind_of, _, rest = key.partition(":")
    if kind_of == "seam":
        return [f"part:{item.get('from')}", f"part:{item.get('to')}"]
    if kind_of in ("property", "guideline"):
        surface = rest.split("/", 1)[0]
        parents = [f"surface:{surface}"]
        serves = str(item.get("serves", ""))
        if kind_of == "guideline" and serves and not serves.startswith("profile:"):
            parents.append(f"property:{surface}/{serves}")
        return parents
    return []


def blank(value):
    return value is None or (isinstance(value, str) and not value.strip())


def strings_in(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings_in(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings_in(v)


# --- sources -------------------------------------------------------------------------------

def check_source(source, where, repo=None, gathered=None):
    """Problems with one item's source. repo: check a project: file exists and holds the lines.
    gathered: check a memory: source is one of its learnings and an update: id was raised."""
    if blank(source) or not isinstance(source, str):
        return [f"{where} has no source."]
    m = SOURCE_RE.match(source.strip())
    if not m:
        return [f"{where} has a source in no allowed form ({source!r}); use project:<path>:<start>-<end>, "
                "memory:<tier>:<path>:<start>-<end> or update:<mu-id>."]
    problems = []
    if m.group("ppath") is not None:
        start, end = int(m.group("pstart")), int(m.group("pend"))
        if start < 1 or end < start:
            problems.append(f"{where} names lines {start}-{end}, which is not a range.")
        if repo is not None:
            path = os.path.join(repo, m.group("ppath"))
            if not os.path.isfile(path):
                problems.append(f"{where} names the project file {m.group('ppath')}, which does not exist.")
            else:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    count = len(fh.read().splitlines())
                if end > count:
                    problems.append(f"{where} names lines {start}-{end} of {m.group('ppath')}, "
                                    f"which has {count} lines.")
    elif m.group("mpath") is not None:
        start, end = int(m.group("mstart")), int(m.group("mend"))
        if start < 1 or end < start:
            problems.append(f"{where} names lines {start}-{end}, which is not a range.")
        if gathered is not None:
            fits = False
            for learning in as_list(gathered.get("learnings")):
                if not isinstance(learning, dict):
                    continue
                if (str(learning.get("tier")) == m.group("tier") and str(learning.get("path")) == m.group("mpath")
                        and int(learning.get("start", 0)) <= start and end <= int(learning.get("end", 0))):
                    fits = True
                    break
            if not fits:
                problems.append(f"{where} names memory {m.group('tier')}:{m.group('mpath')} lines {start}-{end}, "
                                "which is not one of the learnings gathered for this run.")
    else:
        mu = m.group("mu")
        if gathered is not None:
            if mu not in raised_updates(gathered):
                problems.append(f"{where} names the memory update {mu}, which this run did not raise.")
            elif mu not in raised_updates(gathered, approved_only=True):
                problems.append(f"{where} rests on the memory update {mu}, which a person has not approved; "
                                "until then the choice is a gap.")
    return problems


def raised_updates(gathered, approved_only=False):
    """The ids of the memory updates this run raised; with approved_only, only those whose status
    is approved."""
    return {str(u.get("id")) for u in as_list(gathered.get("memory_updates_raised"))
            if isinstance(u, dict) and (not approved_only or u.get("status") == "approved")}


def is_kept(item):
    """An item copied unchanged from the version in force: it carries confirmed_by and
    confirmed_at, and no status."""
    return "status" not in item and not blank(item.get("confirmed_by")) and not blank(item.get("confirmed_at"))


def proposed_keys(doc, kind):
    """The keys of the items a person is asked about: those marked status: proposed."""
    return [k for k, _, _, i in items(doc, kind) if i.get("status") == "proposed"]


def surface_gap(gap, surface_id):
    """A gap belongs to a surface when its need starts with '<surface id>: '."""
    return isinstance(gap, dict) and str(gap.get("need", "")).startswith(f"{surface_id}: ")


# --- structure rules -----------------------------------------------------------------------

def structure_problems(doc, kind, stage, repo=None, gathered=None):
    """The rules a proposal (stage "proposal") and a version file (stage "version") share.

    A proposal's items carry `status: proposed`; a version file's items in force carry
    `confirmed_by` and `confirmed_at`."""
    problems = []
    if doc.get("kind") != kind:
        problems.append(f"The file says kind {doc.get('kind')!r}, not {kind!r}.")
    gaps = as_list(doc.get("gaps"))
    gap_text = " ".join(str(g.get("need", "")) for g in gaps if isinstance(g, dict))

    if kind == "architecture":
        problems += architecture_rules(doc, gap_text)
    else:
        problems += surface_rules(doc, gaps)
    if stage == "proposal" and "to_raise" in doc:
        problems.append("The proposal still holds to_raise; the agent raises each memory update, writes its id "
                        "on the gap and removes the list before the check.")

    for key, _, _, item in items(doc, kind):
        if blank(item.get("reasons")):
            problems.append(f"{key} gives no reasons.")
        problems += check_source(item.get("source"), key, repo=repo, gathered=gathered)
        content = {k: v for k, v in item.items()
                   if k not in ("source", "confirmed_by", "confirmed_at", "status")}
        for text in strings_in(content):
            if SLICE_RE.search(text):
                problems.append(f"{key} speaks of one slice ({text!r}); the {kind} covers the whole project.")
                break
        if stage == "proposal":
            if item.get("status") == "proposed":
                if not blank(item.get("confirmed_by")) or not blank(item.get("confirmed_at")):
                    problems.append(f"{key} is proposed but already says who confirmed it.")
            elif not is_kept(item):
                problems.append(f"{key} is neither marked status: proposed nor kept from the version in force "
                                "(confirmed_by and confirmed_at, no status).")
        else:
            if blank(item.get("confirmed_by")) or blank(item.get("confirmed_at")):
                problems.append(f"{key} is in force with no person's confirmation (confirmed_by, confirmed_at).")
            if "status" in item:
                problems.append(f"{key} is in force but still carries a status ({item.get('status')!r}).")

    for i, gap in enumerate(gaps, 1):
        if not isinstance(gap, dict):
            problems.append(f"Gap {i} is not a mapping.")
            continue
        if blank(gap.get("need")):
            problems.append(f"Gap {i} does not say what is needed.")
        mu = gap.get("memory_update")
        if blank(mu):
            problems.append(f"Gap {i} ({gap.get('need')}) names no memory update.")
        elif gathered is not None and str(mu) not in raised_updates(gathered):
            problems.append(f"Gap {i} ({gap.get('need')}) names the memory update {mu}, which this run did not raise.")
        extra = [k for k in gap if k not in GAP_KEYS]
        if extra:
            problems.append(f"Gap {i} ({gap.get('need')}) holds an answer ({', '.join(map(str, extra))}); "
                            "a gap holds only what is needed and its memory update.")
    for i, change in enumerate(as_list(doc.get("changes")), 1):
        if not isinstance(change, dict) or blank(change.get("what")) or blank(change.get("why")):
            problems.append(f"Change {i} does not say what changed and why.")
    return problems


def architecture_rules(doc, gap_text):
    problems = []
    style = doc.get("style")
    if not isinstance(style, dict) or blank(style.get("value")):
        if "style" not in gap_text.lower():
            problems.append("The architecture names no style, and no gap names it.")
    parts = [p for p in as_list(doc.get("parts")) if isinstance(p, dict)]
    if not parts:
        problems.append("The architecture has no parts.")
    ids, jobs = [], {}
    for part in parts:
        pid = part.get("id")
        if blank(pid):
            problems.append("A part has no id.")
            continue
        ids.append(str(pid))
        job = part.get("job")
        if blank(job):
            problems.append(f"part:{pid} has no job.")
        else:
            jobs.setdefault(str(job).strip().lower(), []).append(str(pid))
        tech = part.get("technology")
        if not isinstance(tech, dict) or blank(tech.get("product")):
            problems.append(f"part:{pid} names no technology product.")
        if not isinstance(tech, dict) or blank(tech.get("version")) or not re.search(r"\d", str(tech.get("version"))):
            problems.append(f"part:{pid} names no technology version with a number in it.")
    for pid in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"Two parts have the id {pid}.")
    for job, owners in jobs.items():
        if len(owners) > 1:
            problems.append(f"Parts {', '.join(owners)} hold the same job ({job!r}); each job belongs to one part.")
    for seam in as_list(doc.get("seams")):
        if not isinstance(seam, dict):
            problems.append("A seam is not a mapping.")
            continue
        label = f"{seam.get('from')}->{seam.get('to')}"
        for end in ("from", "to"):
            if str(seam.get(end)) not in ids:
                problems.append(f"seam:{label} names the part {seam.get(end)!r}, which is not a part.")
        if blank(seam.get("crosses")):
            problems.append(f"seam:{label} does not say what crosses it.")
    return problems


def surface_rules(doc, gaps):
    problems = []
    surfaces = [s for s in as_list(doc.get("surfaces")) if isinstance(s, dict)]
    ids = []
    for surface in surfaces:
        sid = surface.get("id")
        if blank(sid):
            problems.append("A surface has no id.")
            continue
        sid = str(sid)
        ids.append(sid)
        if surface.get("kind") not in SURFACE_KINDS:
            problems.append(f"surface:{sid} has the kind {surface.get('kind')!r}, which is not in the surface rule's "
                            f"list ({', '.join(SURFACE_KINDS)}); a kind the list lacks is written as a gap.")
        if blank(surface.get("opened_by")):
            problems.append(f"surface:{sid} does not say who opens it.")
        if blank(surface.get("does_there")):
            problems.append(f"surface:{sid} does not say what they do there.")
        named_in_gap = any(surface_gap(g, sid) for g in gaps)
        props = [p for p in as_list(surface.get("properties")) if isinstance(p, dict)]
        guides = [g for g in as_list(surface.get("guidelines")) if isinstance(g, dict)]
        if not props and not named_in_gap:
            problems.append(f"surface:{sid} has no properties, and no gap '{sid}: ...' names the missing one.")
        if not guides and not named_in_gap:
            problems.append(f"surface:{sid} has no guidelines, and no gap '{sid}: ...' names the missing one.")
        pids = [str(p.get("id")) for p in props]
        gids = [str(g.get("id")) for g in guides]
        for what, seen in (("property", pids), ("guideline", gids)):
            for dup in sorted({i for i in seen if seen.count(i) > 1}):
                problems.append(f"surface:{sid} has two {what} entries with the id {dup}.")
        for p in props:
            if blank(p.get("id")) or blank(p.get("text")):
                problems.append(f"surface:{sid} has a property with no id or no text.")
        for g in guides:
            if blank(g.get("id")) or blank(g.get("text")):
                problems.append(f"surface:{sid} has a guideline with no id or no text.")
            serves = str(g.get("serves") or "")
            if not (serves in pids or (serves.startswith("profile:") and len(serves) > len("profile:"))):
                problems.append(f"guideline:{sid}/{g.get('id')} serves {serves!r}, which is neither a property of "
                                "its surface nor profile:<quality level>.")
    for sid in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"Two surfaces have the id {sid}.")
    return problems


# --- comparing two versions ----------------------------------------------------------------

def content_of(item_type, item):
    return {f: item.get(f) for f in CONTENT[item_type]}


def differing_keys(old, new, kind):
    """(key, label, how) for every item added, changed or removed between two documents."""
    old_items = {k: (t, l, i) for k, t, l, i in items(old, kind)}
    new_items = {k: (t, l, i) for k, t, l, i in items(new, kind)}
    out = []
    for key, (t, label, item) in new_items.items():
        if key not in old_items:
            out.append((key, label, "added"))
        elif content_of(t, item) != content_of(t, old_items[key][2]):
            out.append((key, label, "changed"))
    for key, (_, label, _) in old_items.items():
        if key not in new_items:
            out.append((key, label, "removed"))
    return out


def change_covers(change, key, label):
    """A `changes` entry covers an item when its optional `item` field is the item's key, or its
    `what` or `replaced` text names the key or the item's label as a whole word."""
    if not isinstance(change, dict):
        return False
    if str(change.get("item", "")) == key:
        return True
    pattern = re.compile(rf"(?<![\w/>-]){re.escape(label)}(?![\w/-])")
    for field in ("what", "replaced"):
        text = str(change.get(field) or "")
        if key in text or pattern.search(text):
            return True
    return False


def kept_problems(old, new, kind):
    """A kept item must be the version in force's item for the same key, unchanged."""
    old_items = {k: i for k, _, _, i in items(old, kind)} if old else {}
    problems = []
    for key, _, _, item in items(new, kind):
        if item.get("status") == "proposed" or not is_kept(item):
            continue
        before = old_items.get(key)
        mine = {k: v for k, v in item.items() if k not in ("properties", "guidelines")}
        theirs = {k: v for k, v in (before or {}).items() if k not in ("properties", "guidelines")}
        if before is None:
            problems.append(f"{key} carries a confirmation, but the version in force has no such item; "
                            "a new item is status: proposed.")
        elif mine != theirs:
            problems.append(f"{key} carries the confirmation of the version in force but differs from it; "
                            "a changed item is status: proposed.")
    return problems


def change_problems(old, new, kind, old_number):
    """`replaces` must name the version in force, and every differing item must be in `changes`."""
    problems = []
    if old is None:
        if new.get("replaces") is not None:
            problems.append(f"replaces is {new.get('replaces')!r}, but no version is in force yet; it must be null.")
        return problems
    if new.get("replaces") != old_number:
        problems.append(f"replaces is {new.get('replaces')!r}, but version {old_number} is in force.")
    changes = as_list(new.get("changes"))
    for key, label, how in differing_keys(old, new, kind):
        if not any(change_covers(c, key, label) for c in changes):
            problems.append(f"{key} is {how} since version {old_number}, and no entry in changes names it.")
    return problems
