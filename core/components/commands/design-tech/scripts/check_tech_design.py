#!/usr/bin/env python3
"""check_tech_design.py — the mechanical checks of design-tech.

    check_tech_design.py begin    --issue-dir <I>                run_check.py start runs it: <product> must be there; it
                                  fingerprints it and keeps what the repository already uses for the tech lead's brief
    check_tech_design.py check    --issue-dir <I>                the check below on the usual places; the result is kept in the
                                  run's folder as check.json
    check_tech_design.py approve                                 after the last yes: the design says approved and when, the
                                  quality bar when it was read, and <notes> names the bar; the project's
                                  own CLAUDE.md is never changed
    check_tech_design.py detect   --repo .                       what the repository already uses
    check_tech_design.py snapshot [--product <product>] --out <file>   fingerprint every file under <product>
    check_tech_design.py check    [--product <product>] [--design <arch>] [--constraints <arch>/CONSTRAINTS.md]
                                  [--snapshot <file>] [--repo .]

`detect` prints the stack the repository already has (dependency files with their versions, the
test command, linters, CI, an existing quality bar and ADR folder), so the design follows it
and the quality bar never asks what can be read (S3, S7).

`check` prints one JSON object, and exits 0 when there is no error, 1 when there is one, and 2
when it cannot run (no product folder or no DESIGN.md). Each problem names its scenario:

  S1  every live Actions row of <product> has an interface in DESIGN.md; every refusal of the row
      maps to exactly one error code, and every code is in the one error list (## Errors). The
      design names a refusal by its row, "Book a visit > the time is taken", or by its message
  S2  every line of ## Stack cites a web address or says UNVERIFIED
  S3  (warning) a runtime dependency the repository already uses is not named in DESIGN.md
  S4  CONSTRAINTS.md has the Floor, Enforced, Measured and Exceptions sections; every Enforced
      row names its command; every exception has an owner and an expiry date
  S5  every ADR that ## Decisions links to exists and is Proposed or Accepted
  S6  nothing under <product> changed since the snapshot
  S8  every thing in <product>/DATA.md has its own storage entry under ## Data
  S9  every interface has a Retry: line (how a repeat is recognised, or why it is safe or unsafe)
  S12 an Enforced row whose command scans the whole repository history (for example `gitleaks git .`
      with no range): an outside check runs on the change since the base branch, never on the
      history, for example `gitleaks git --log-opts="<base>..HEAD" --redact`
  S11 size budget: DESIGN.md is at most 350 lines, ## Decisions links at most four ADRs, and an ADR
      that is still Proposed is at most 350 words (a warning over it, an error over 1.25 times it)
  S20 no file a person or a builder reads (DESIGN.md, CONSTRAINTS.md, the ADRs ## Decisions links) names an id of the context
      tool, such as c0-482cfd33edc5: it cites the subject and section, a product page and line, an official address, or UNVERIFIED
  S17 ## Watching it run holds two to four questions someone running the product will ask, one a
      table row with the log, measure or alert that answers it, or the one line
      "Nothing to watch: <why>" when nothing of the product runs

Python 3 (PyYAML and tomllib are used when present).
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys

try:
    import yaml
except ImportError:  # the index is optional; the pages say the same
    yaml = None
try:
    import tomllib
except ImportError:
    tomllib = None

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import actions as actions_table  # noqa: E402
import issue_id  # noqa: E402
import places  # noqa: E402
import where as code_folders  # noqa: E402  (`where` names a place in the checks below)
import word_limits  # noqa: E402
from actions import cells, split_refusals as refusals  # noqa: E402

SKIP_DIRS = {"sources", "__pycache__", ".git", "node_modules"}
DEAD = re.compile(r"(?im)^\W*(?:stage:?\**\s*)?(superseded|dropped)\b|stage:\**\s*(superseded|dropped)")
QUOTE = re.compile(r"[\"“]([^\"”]+)[\"”]")
CODE = re.compile(r"^[A-Z][A-Z0-9_]+$")
URL = re.compile(r"https?://\S+")
CONTEXT_ID = re.compile(r"\bc(?:\d+|%s)-[0-9a-f]{12}\b" % issue_id.KEY)  # the id of a part the context tool gave (handoff.py PART)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_DESIGN_LINES = 350
MAX_ADRS = 4

HISTORY_SCANNERS = (
    (re.compile(r"\bgitleaks\s+(?:git|detect)\b"), re.compile(r"--log-opts[= ]\s*[\"']?[^\s\"']*\.\.")),
    (re.compile(r"\btrufflehog\s+(?:git|github|filesystem\s+--git)\b"), re.compile(r"--since-commit\b")),
    (re.compile(r"\bgit\s+log\b[^|;&]*--(?:all|full-history)\b"), re.compile(r"\S+\.\.\S+")),
)


def scans_whole_history(command):
    """True when a command reads the whole git history, with no range such as <base>..HEAD."""
    return any(tool.search(command) and not scoped.search(command) for tool, scoped in HISTORY_SCANNERS)


# ---- text helpers ------------------------------------------------------------------------------

def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def words(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).split()


def holds(haystack, needle):
    """True when the words of needle appear, in order and together, in haystack."""
    n = words(needle)
    return bool(n) and (" %s " % " ".join(n)) in (" %s " % " ".join(words(haystack)))


def sections(text, level=2):
    """[(title, body)] for each heading of the level, ignoring headings inside code fences."""
    out, fence, mark = [], False, "#" * level + " "
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and line.startswith(mark):
            out.append([line[len(mark):].strip(), []])
        elif out:
            out[-1][1].append(line)
    return [(t, "\n".join(b)) for t, b in out]


def section(text, name, level=2):
    for title, body in sections(text, level):
        if title.lower().startswith(name.lower()):
            return body
    return None


def tables(text):
    """Each Markdown table as {"header": [...], "rows": [[...]]}."""
    out, block = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2 and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", block[1]):
            out.append({"header": [c.lower() for c in cells(block[0])],
                        "rows": [cells(b) for b in block[2:]]})
        block = []
    return out


def watching_problems(text):
    """What is wrong with ## Watching it run, in plain words."""
    if text is None or not text.strip():
        return ["DESIGN.md does not say how the product is watched: ## Watching it run is %s. Write two to four questions "
                "someone running it will ask, each with the log, measure or alert that answers it, or \"Nothing to watch: "
                "<why>\"" % ("missing" if text is None else "empty")]
    nothing = re.search(r"(?im)^\W*nothing to watch\W*(.*)$", text)
    if nothing:
        return [] if len(nothing.group(1).split()) >= 2 else ["## Watching it run says \"Nothing to watch\" and not why"]
    rows = [row for t in tables(text) for row in t["rows"]]
    out = ["## Watching it run has a question with nothing that answers it: %s" % (cell(row, 0) or "(an empty row)")
           for row in rows if len([c for c in row if c.strip()]) < 2]
    if not 2 <= len(rows) <= 4:
        out.append("## Watching it run holds %d questions in its table; it needs two to four" % len(rows))
    return out


def column(header, *starts):
    for i, h in enumerate(header):
        if any(h.startswith(s) for s in starts):
            return i
    return None


def cell(row, i):
    return row[i].strip("` ") if i is not None and i < len(row) else ""


def bullets(text):
    return [l.strip()[2:].strip() for l in text.splitlines() if l.strip().startswith(("- ", "* "))]


# ---- the product model -------------------------------------------------------------------------

def walk(base):
    for root, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for f in sorted(files):
            yield os.path.join(root, f)


def dead_pages(product):
    """Pages _index.yaml marks superseded or dropped."""
    path = os.path.join(product, "_index.yaml")
    if yaml is None or not os.path.isfile(path):
        return set()
    try:
        idx = yaml.safe_load(read(path)) or {}
    except yaml.YAMLError:
        return set()
    out = set()
    for kind in ("capabilities", "features"):
        for e in idx.get(kind) or []:
            if isinstance(e, dict) and e.get("stage") in ("superseded", "dropped") and e.get("page"):
                out.add(os.path.normpath(e["page"]))
    return out


def refusal_key(text):
    m = QUOTE.search(text)
    return m.group(1) if m else text.rstrip(":. ")


def actions(product):
    """Every row of every live capability's Actions table."""
    dead, pages = dead_pages(product), {}
    for path in walk(product):
        if os.path.basename(path) != "capability.md":
            continue
        rel = os.path.relpath(path, product)
        text = read(path)
        if os.path.normpath(rel) in dead or DEAD.search(text[:600]):
            continue
        pages[rel] = text
    table, out = actions_table.Refusals(pages), []
    for rel, text in pages.items():
        for row in actions_table.rows(text):
            out.append({"capability": rel, "action": row["action"],
                        "refusals": [refusal_names(table, row["action"], r) for r in row["refusals"]]})
    for act in out:  # a refusal no person sees needs no error code
        act["refusals"] = [r for r in act["refusals"] if r]
    return out


def refusal_names(table, action, refusal):
    """(the refusal as written, every way a design may name it), or None when no person sees it."""
    key = (actions_table.norm(action), actions_table.norm(actions_table.case_of(refusal)))
    entry = table.cases.get(key)
    if entry and entry["silent"]:
        return None
    names = [refusal_key(refusal)]
    for k in {key, table.first(key)} if entry else ():
        names += ["%s %s" % k] + ([table.cases[k]["message"]] if table.cases[k]["message"] else [])
    return refusal, names


def data_things(product):
    path = os.path.join(product, "DATA.md")
    if not os.path.isfile(path):
        return []
    text = read(path)
    level = 3 if sections(text, 3) else 2
    return [t.split("(")[0].strip() for t, _ in sections(text, level)]


# ---- detect ------------------------------------------------------------------------------------

def detect(repo):
    found, runtime = [], []

    def add(name, version, file, dev=False):
        found.append({"name": name, "version": version or "", "file": file, "dev": dev})
        if not dev:
            runtime.append(name)

    pj = os.path.join(repo, "package.json")
    test_command = None
    if os.path.isfile(pj):
        try:
            data = json.loads(read(pj))
        except ValueError:
            data = {}
        for key, dev in (("dependencies", False), ("devDependencies", True)):
            for n, v in (data.get(key) or {}).items():
                add(n, v, "package.json", dev)
        if (data.get("engines") or {}).get("node"):
            add("node", data["engines"]["node"], "package.json")
        test_command = (data.get("scripts") or {}).get("test")
    req = os.path.join(repo, "requirements.txt")
    if os.path.isfile(req):
        for line in read(req).splitlines():
            m = re.match(r"^\s*([A-Za-z0-9_.-]+)\s*([=<>~!].*)?$", line)
            if m and not line.strip().startswith("#"):
                add(m.group(1), (m.group(2) or "").strip(), "requirements.txt")
    pp = os.path.join(repo, "pyproject.toml")
    if os.path.isfile(pp) and tomllib:
        try:
            data = tomllib.loads(read(pp))
        except tomllib.TOMLDecodeError:
            data = {}
        proj = data.get("project") or {}
        if proj.get("requires-python"):
            add("python", proj["requires-python"], "pyproject.toml")
        for dep in proj.get("dependencies") or []:
            m = re.match(r"^\s*([A-Za-z0-9_.-]+)\s*(.*)$", dep)
            if m:
                add(m.group(1), m.group(2).strip(), "pyproject.toml")
    gm = os.path.join(repo, "go.mod")
    if os.path.isfile(gm):
        text = read(gm)
        m = re.search(r"(?m)^go\s+(\S+)", text)
        if m:
            add("go", m.group(1), "go.mod")
        for n, v in re.findall(r"(?m)^\s*(?:require\s+)?([a-z0-9.-]+\.[a-z]+/\S+)\s+(v\S+)", text):
            add(n, v, "go.mod")
    for name, file in (("Cargo.toml", "Cargo.toml"),):
        path = os.path.join(repo, name)
        if os.path.isfile(path) and tomllib:
            try:
                data = tomllib.loads(read(path))
            except tomllib.TOMLDecodeError:
                data = {}
            for n, v in (data.get("dependencies") or {}).items():
                add(n, v if isinstance(v, str) else (v or {}).get("version", ""), file)
    gf = os.path.join(repo, "Gemfile")
    if os.path.isfile(gf):
        for n in re.findall(r"""(?m)^\s*gem\s+['"]([^'"]+)['"]""", read(gf)):
            add(n, "", "Gemfile")

    def present(*names):
        return [n for n in names if os.path.exists(os.path.join(repo, n))]

    return {
        "stack": found,
        "runtime": runtime,
        "test_command": test_command,
        "lockfiles": present("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock",
                             "uv.lock", "go.sum", "Cargo.lock", "Gemfile.lock"),
        "linters": [f for f in sorted(os.listdir(repo)) if re.match(
            r"^(\.?eslint|biome|\.ruff|ruff\.toml|\.flake8|\.golangci|\.rubocop|tsconfig|mypy)", f)]
        if os.path.isdir(repo) else [],
        "ci": present(".github/workflows", ".gitlab-ci.yml", ".circleci", "azure-pipelines.yml"),
        "constraints": present(places.path("constraints", repo), "CONSTRAINTS.md"),
        # the repository's own folders of decision records (not Garura's), beside Garura's
        "adr_dirs": present(places.path("adr", repo), *("docs/adr", "docs/decisions", "doc/adr")),  # (not Garura's)
        "harness": present(".claude", "AGENTS.md", "CLAUDE.md"),
    }


# ---- snapshot ----------------------------------------------------------------------------------

def fingerprints(product):
    out = {}
    for root, dirs, files in os.walk(product):
        dirs[:] = sorted(d for d in dirs if d not in {"__pycache__", ".git"})
        for f in sorted(files):
            path = os.path.join(root, f)
            with open(path, "rb") as fh:
                out[os.path.relpath(path, product)] = hashlib.sha256(fh.read()).hexdigest()
    return out


# ---- check -------------------------------------------------------------------------------------

def check(product, design_dir, constraints=None, snapshot=None, repo=None):
    errors, warnings = [], []

    def err(s, msg):
        errors.append({"scenario": s, "problem": msg})

    design_path = os.path.join(design_dir, "DESIGN.md")
    design = read(design_path)

    # S11: a design a product owner can review in about 20 minutes
    n_lines = len(design.splitlines())
    if n_lines > MAX_DESIGN_LINES:
        err("S11", "DESIGN.md is %d lines; the most is %d. Use one table for each capability's "
            "interfaces, one table for the refusal codes, and one line in the Decisions table for "
            "each choice that is easy to undo" % (n_lines, MAX_DESIGN_LINES))

    # S1, S9: an interface for every action, one code per refusal, one error list
    iface = section(design, "Interfaces")
    subs = sections(iface, 3) if iface is not None else []
    if iface is None:
        err("S1", "DESIGN.md has no ## Interfaces section")
    catalogue = set()
    errs = section(design, "Errors")
    if errs is None:
        err("S1", "DESIGN.md has no ## Errors section: the one error format and its code list")
    else:
        for t in tables(errs):
            c = column(t["header"], "code")
            catalogue |= {cell(r, c if c is not None else 0) for r in t["rows"]}
    acts = actions(product)
    # the compact form: one table for each capability under ## Interfaces, one row for each action
    iface_rows = []
    for t in tables(iface or ""):
        a = column(t["header"], "action")
        if a is None:
            continue
        rt, ec = column(t["header"], "retry"), column(t["header"], "error", "refus")
        iface_rows += [(cell(r, a), cell(r, rt), cell(r, ec)) for r in t["rows"] if cell(r, a)]
    # the one refusal-to-code table under ## Errors
    mapped = []
    for t in tables(errs or ""):
        c, r = column(t["header"], "code"), column(t["header"], "refused", "refusal", "when")
        if c is not None and r is not None:
            mapped += [(cell(x, r), cell(x, c)) for x in t["rows"]]
    for act in acts:
        where = "%s: %s" % (act["capability"], act["action"])
        aw = words(act["action"])
        hits = [b for t, b in subs if words(t)[:len(aw)] == aw]
        trow = [x for x in iface_rows if words(x[0])[:len(aw)] == aw]
        if not hits and not trow:
            err("S1", "%s has no interface (a row in a table under ## Interfaces)" % where)
            continue
        body = "\n".join(hits)
        has_retry = bool(re.search(r"(?im)^\W*retry\W*:", body)) or any(x[1] for x in trow)
        if not has_retry:
            err("S9", "%s: the interface has no Retry: line (or Retry cell)" % where)
        rows = list(mapped)
        for t in tables(body):
            c, r = column(t["header"], "code"), column(t["header"], "refused", "refusal", "when")
            if c is not None:
                rows += [(cell(x, r if r is not None else 0), cell(x, c)) for x in t["rows"]]
        for ref, names in act["refusals"]:
            codes = {code for text, code in rows if any(holds(text, key) for key in names)}
            if not codes:
                err("S1", "%s: the refusal %r has no error code" % (where, ref))
            elif len(codes) > 1:
                err("S1", "%s: the refusal %r has %d codes (%s); it needs exactly one"
                    % (where, ref, len(codes), ", ".join(sorted(codes))))
            else:
                code = codes.pop()
                if not CODE.match(code):
                    err("S1", "%s: %r is not an error code (UPPER_SNAKE_CASE)" % (where, code))
                elif errs is not None and code not in catalogue:
                    err("S1", "%s: the code %s is not in the one error list (## Errors)" % (where, code))

    # S2: a source or UNVERIFIED for every stack line
    stack = section(design, "Stack")
    if stack is None:
        err("S2", "DESIGN.md has no ## Stack section")
    else:
        lines = [" | ".join(r) for t in tables(stack) for r in t["rows"]] + bullets(stack)
        if not lines:
            err("S2", "## Stack names no technology")
        for line in lines:
            if not URL.search(line) and "UNVERIFIED" not in line:
                err("S2", "stack line with neither a source nor UNVERIFIED: %s" % line[:120])

    # S3: what the repository already uses is named
    for at, called in ([(p, n) for n, p in code_folders.clones(repo).items()] or [(".", "the repository")]) if repo else []:
        for name in detect(os.path.join(repo, at))["runtime"]:
            if not holds(design, name) and not holds(design, name.split("/")[-1]):
                warnings.append({"scenario": "S3", "problem": "%s already uses %s; "
                                 "DESIGN.md does not name it or say why it goes" % (called, name)})

    # S8: every thing in DATA.md is stored
    data = section(design, "Data")
    titles = [t for t, _ in sections(data, 3)] if data is not None else []
    things = data_things(product)
    if things and data is None:
        err("S8", "DESIGN.md has no ## Data section")
    for thing in things:
        if data is not None and not any(holds(t, thing) for t in titles):
            err("S8", "the thing %r in DATA.md has no storage entry (a ### heading under ## Data)" % thing)

    tests = section(design, "Test")
    if tests is None or not re.search(r"(?i)test command(?:\s*\([a-z0-9-]+\))?\W*:?\W*`[^`]+`", tests):
        err("DESIGN", "## Tests does not name the project's test command (Test command: `...`)")
    elif not re.search(r"(?im)^\W*build command(?:\s*\([a-z0-9-]+\))?\W*:?\W*(?:`[^`]+`|none\s*[-\u2014\u2013:]+\s*\S+)", tests):
        err("DESIGN", "## Tests does not name the build command (Build command: `...`, or "
                    "Build command: none - <why>)")
    # S24: whether the test files can run apart, and why not when they cannot (#1187)
    if tests is not None and not re.search(r"(?im)^\W*test files run apart(?:\s*\([a-z0-9-]+\))?\W*:?\W*(?:yes\b|no[ \t]*[-\u2014\u2013:]+[ \t]*\S+)", tests):
        err("S24", "## Tests does not say whether the test files can run apart (Test files run apart: yes, or "
                   "Test files run apart: no - <why>)")

    # S17: what someone running the product will ask, and what answers it
    for problem in watching_problems(section(design, "Watching it run")):
        err("S17", problem)

    # S5: the ADRs the design rests on
    decisions = section(design, "Decisions")
    if decisions is None:
        err("S5", "DESIGN.md has no ## Decisions section listing its ADRs")
    else:
        links = re.findall(r"\]\(([^)\s]+\.md)\)", decisions)
        if len(links) > MAX_ADRS:
            err("S11", "## Decisions links %d ADRs; the most is %d. An ADR is only for a choice that "
                "is truly hard to undo (the platform or language, the primary data store, where it "
                "runs, sign-in); every other choice is one line in the Decisions table"
                % (len(links), MAX_ADRS))
        for link in links:
            path = os.path.normpath(os.path.join(design_dir, link))
            if not os.path.isfile(path):
                err("S5", "## Decisions links to %s, which does not exist" % link)
                continue
            m = re.search(r"(?m)^\*\*Status:\*\*\s*(\w+)", read(path))
            if not m or m.group(1).lower() not in ("proposed", "accepted"):
                err("S5", "%s is not Proposed or Accepted" % link)
            elif m.group(1).lower() == "proposed":
                long, near = [], []
                word_limits.judge("ADR", link, read(path), long, near)
                for msg in long:
                    err("S11", msg)
                warnings += [{"scenario": "S11", "problem": w} for w in near]

    long, near = [], []
    word_limits.judge("DESIGN.md", design_path, design, long, near)
    for msg in long:
        err("S11", msg)
    warnings += [{"scenario": "S11", "problem": w} for w in near]

    # S4: the quality bar
    if constraints is not None:
        if not os.path.isfile(constraints):
            err("S4", "%s does not exist" % constraints)
        else:
            ctext = read(constraints)
            for name in ("Floor", "Enforced", "Measured", "Exceptions"):
                if section(ctext, name) is None:
                    err("S4", "CONSTRAINTS.md has no ## %s section" % name)
            for t in tables(section(ctext, "Enforced") or ""):
                c = column(t["header"], "checked", "command")
                for row in t["rows"]:
                    raw = row[c] if c is not None and c < len(row) else ""
                    if "`" not in raw or not raw.strip("` "):
                        err("S4", "Enforced row %r names no command (Checked by: `...`)" % " | ".join(row)[:80])
                    elif scans_whole_history(raw):
                        err("S12", "Enforced row %r scans the whole repository history; scope it to the "
                            "change since the base branch, for example gitleaks git "
                            "--log-opts=\"<base>..HEAD\" --redact" % " | ".join(row)[:80])
            for t in tables(section(ctext, "Exceptions") or ""):
                o, e = column(t["header"], "owner"), column(t["header"], "expires", "expiry")
                for row in t["rows"]:
                    if not any(x.strip() for x in row):
                        continue
                    if not cell(row, o):
                        err("S4", "exception %r has no owner" % cell(row, 0))
                    if not DATE.match(cell(row, e)):
                        err("S4", "exception %r has no expiry date (YYYY-MM-DD)" % cell(row, 0))

    # S20: a reader can follow every citation
    readers = [(design_path, design)] + ([("CONSTRAINTS.md", read(constraints))] if constraints and os.path.isfile(constraints) else [])
    readers += [(link, read(os.path.normpath(os.path.join(design_dir, link)))) for link in re.findall(r"\]\(([^)\s]+\.md)\)", decisions or "")
                if os.path.isfile(os.path.normpath(os.path.join(design_dir, link)))]
    for name, text in readers:
        for n, line in enumerate(text.splitlines(), 1):
            for found in CONTEXT_ID.findall(line):
                err("S20", "%s:%d names %s, an id of the context tool nobody can follow: cite the subject and section it came from, a product "
                    "page and line, an official address, or UNVERIFIED" % (os.path.basename(name) if name != design_path else name, n, found))

    # S6: the product model is never changed
    if snapshot:
        before, now = json.loads(read(snapshot)), fingerprints(product)
        for rel in sorted(set(before) | set(now)):
            if before.get(rel) != now.get(rel):
                state = "added" if rel not in before else "removed" if rel not in now else "changed"
                err("S6", "%s/%s was %s; design-tech never changes %s" % (product.rstrip("/"), rel, state, product.rstrip("/")))

    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "checked": {"actions": len(acts), "refusals": sum(len(a["refusals"]) for a in acts),
                        "things": len(things), "snapshot": bool(snapshot),
                        "constraints": constraints is not None}}


def run_places(issue_dir):
    """(the fingerprints of the product model, the run's working folder) of an issue's folder."""
    return (os.path.join(places.path("checkpoint", issue_dir=issue_dir), "design-tech-product.json"),
            os.path.join(places.path("context", issue_dir=issue_dir), "design-tech"))


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def begin(issue_dir):
    """What a run starts from. The design never changes the product model, and this is what proves it."""
    product = places.path("product")
    if not os.path.isfile(os.path.join(product, "README.md")):
        return {"ok": False, "plain": "There is no product model yet, so there is nothing to design. /specify-product comes first."}
    prints, work = run_places(issue_dir)
    write(prints, json.dumps(fingerprints(product), indent=1, sort_keys=True))
    write(os.path.join(work, "detected.json"), json.dumps({n: detect(at) for n, at in code_folders.clones().items()} or detect("."), indent=1))
    return {"ok": True}


def bar_line():
    """The line <notes> holds, naming the quality bar by its real path."""
    return "Read %s before writing code. Do not weaken it to make a change pass." % places.path("constraints")


def approve(today=None):
    """Mark the files a person said yes to, and name the quality bar in <notes>. The project's own CLAUDE.md is never changed."""
    today = today or datetime.date.today().isoformat()
    for path, line in ((places.path("design"), "Status: approved - %s" % today), (places.path("constraints"), "Last reviewed: %s" % today)):
        if os.path.isfile(path):
            name = line.split(":")[0]
            write(path, re.sub(r"(?m)^%s:[^\n]*?(?=( by .*)?$)" % name, lambda m: line, read(path), count=1))
    notes, bar = places.path("notes"), bar_line()
    text = read(notes) if os.path.isfile(notes) else ""
    if bar not in text:
        write(notes, (text.rstrip("\n") + "\n\n" if text.strip() else "") + bar + "\n")
    return {"ok": True}


def main(argv=None):
    ap = argparse.ArgumentParser(description="The mechanical checks of design-tech.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("begin")
    s.add_argument("--issue-dir", required=True)
    sub.add_parser("approve")
    s = sub.add_parser("detect")
    s.add_argument("--repo", default=".")
    s = sub.add_parser("snapshot")
    s.add_argument("--product")
    s.add_argument("--out", required=True)
    s = sub.add_parser("check")
    s.add_argument("--product")
    s.add_argument("--design")
    s.add_argument("--constraints")
    s.add_argument("--snapshot")
    s.add_argument("--repo")
    s.add_argument("--issue-dir")
    args = ap.parse_args(argv)
    if args.cmd in ("begin", "approve"):
        result = begin(args.issue_dir) if args.cmd == "begin" else approve()
        print(json.dumps(result))
        return 0 if result["ok"] else 1
    if args.cmd == "check" and args.issue_dir:
        args.constraints, args.repo, args.snapshot = args.constraints or places.path("constraints"), args.repo or ".", run_places(args.issue_dir)[0]
    if args.cmd in ("snapshot", "check"):
        args.product = args.product or places.path("product")
    if args.cmd == "check":
        args.design = args.design or places.path("arch")
    if args.cmd == "detect":
        print(json.dumps(detect(args.repo), indent=2))
        return 0
    if not os.path.isdir(args.product):
        print(json.dumps({"ok": False, "error": "no product folder at %s: run specify-product first" % args.product}))
        return 2
    if args.cmd == "snapshot":
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        prints = fingerprints(args.product)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(prints, fh, indent=1, sort_keys=True)
        print(json.dumps({"ok": True, "files": len(prints), "out": args.out}))
        return 0
    if not os.path.isfile(os.path.join(args.design, "DESIGN.md")):
        print(json.dumps({"ok": False, "error": "no DESIGN.md in %s" % args.design}))
        return 2
    result = check(args.product, args.design, args.constraints, args.snapshot, args.repo)
    if args.issue_dir:
        write(os.path.join(run_places(args.issue_dir)[1], "check.json"), json.dumps(result, indent=1))
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
