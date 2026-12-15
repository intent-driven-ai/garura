#!/usr/bin/env python3
"""
scan_taxonomy.py — deterministic PR severity scan for check-pr-quality.

Replaces the LLM-run match loop with a real glob/regex engine (#454). Given the PR
severity taxonomy (standards/rules/pr.md) and a unified diff, it:

  1. derives changed paths + added lines from the diff,
  2. classifies every path by ARTIFACT TYPE (first-match glob, from the taxonomy's
     Artifact-Type Scoping table),
  3. evaluates every severity row's match rule against the diff:
       - grep / grep+path grep-half: eligible only on CODE artifact types,
       - path / grep+path path-half: on a PROSE artifact type it fires only when the
         matched glob is docs-targeting (the #454 prose guard) — otherwise dropped,
  4. rolls the CODE-20 `**/*` catch-all into a single count, never per-file findings,
  5. gives no finding on a path under the decision records (<arch>/adr/) or of artifact type stm-evidence (#851), nor on a
     file no one on the project writes: a lock file, a minified file, a vendored folder, a file
     .gitattributes marks linguist-generated or linguist-vendored, one whose first lines say it
     is generated and not to be edited, or one Garura's own install laid (listed in `not_written_here`,
     and the last kind counted in the line `not_reviewed`),
  6. emits findings.yaml (stable-sorted, byte-identical across runs bar generated_at).

Pure regex/glob. No inference, no loose substring matching. Two runs on the same
(diff, taxonomy) produce identical findings.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))                  # installed
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "commands", "_shared"))  # source
import garura_install  # noqa: E402
import places  # noqa: E402

PROSE_TYPES = {"garura-prose", "productos-model", "stm-evidence", "wireframe", "docs-planning"}
CODE_TYPES = {"runtime-code", "deployable-config", "tests"}
DEFAULT_ARTIFACT = "runtime-code"

DOCS_GLOB_TOKENS = (
    "docs/", "readme", "changelog", "security", "contributing", "license",
    ".env.example", ".env.sample", "openapi", "swagger", "api-spec",
)
DOCS_GLOB_SUFFIXES = (".md", ".rst", ".txt")

# Paths that get no finding (#851): decision records and run records.
SKIP_PREFIXES = (places.path("adr") + "/",)
SKIP_TYPES = {"stm-evidence"}

# Files a tool or another project wrote. A match in one says nothing about the change.
LOCK_FILES = {"package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "uv.lock",
              "poetry.lock", "pdm.lock", "pipfile.lock", "go.sum", "cargo.lock", "gemfile.lock", "composer.lock"}
VENDORED = {"vendor", "vendored", "node_modules", "third_party", "third-party", "bower_components"}
MINIFIED = re.compile(r"\.min\.[A-Za-z0-9]+$")
GENERATED = re.compile(r"@generated\b|\bgenerated\b.*\b(?:do not|don't|not intended for) "
                       r"(?:be )?(?:edit|modif|change|touch|manual)", re.I | re.S)
COMMENT = re.compile(r"^\s*(?:#|//|/\*|\*|<!--|--|;|%|\"\"\")")
HEADER_LINES = 5
INSTALLED = "laid by the Garura install"


# --------------------------------------------------------------------------- globs
def split_globs(s):
    """Split a comma-separated glob list, respecting {a,b} brace groups."""
    parts, depth, cur = [], 0, []
    for ch in s:
        if ch == "{":
            depth += 1
            cur.append(ch)
        elif ch == "}":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur:
        parts.append("".join(cur).strip())
    return [p for p in parts if p]


def glob_to_regex(glob):
    """Translate a path glob to an anchored regex.

    `**` spans path segments, `*`/`?` stay within one segment, `{a,b}` is
    alternation, `schema*` matches a final segment starting with 'schema'.
    """
    i, n, out = 0, len(glob), []
    while i < n:
        c = glob[i]
        if c == "*":
            if i + 1 < n and glob[i + 1] == "*":
                # `**` — consume, and swallow a following '/' so `**/x` also matches `x`
                i += 2
                if i < n and glob[i] == "/":
                    out.append("(?:.*/)?")
                    i += 1
                else:
                    out.append(".*")
            else:
                out.append("[^/]*")
                i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "{":
            out.append("(?:")
            i += 1
        elif c == "}":
            out.append(")")
            i += 1
        elif c == "," :
            out.append("|")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    return "".join(out)


def glob_matches(glob, path):
    """True if `path` matches `glob`. Globs with no '/' match the basename."""
    pattern = glob_to_regex(glob)
    if "/" not in glob:
        base = path.rsplit("/", 1)[-1]
        return re.fullmatch(pattern, base) is not None
    return re.fullmatch(pattern, path) is not None


def is_docs_glob(glob):
    g = glob.lower()
    if g.endswith(DOCS_GLOB_SUFFIXES):
        return True
    return any(tok in g for tok in DOCS_GLOB_TOKENS)


# --------------------------------------------------------------------------- taxonomy
def _backtick_tokens(cell):
    return re.findall(r"`([^`]*)`", cell)


def parse_taxonomy(text):
    """Return (artifact_rows, severity_rows).

    artifact_rows: list of (artifact_type, [globs]) in table order (runtime-code omitted).
    severity_rows: list of dicts {id, severity, kind, ...} parsed from the Severity Table.
    """
    lines = text.splitlines()

    # --- artifact-type classification table ---
    artifact_rows = []
    in_class = False
    for ln in lines:
        if "Classification table" in ln:
            in_class = True
            continue
        if in_class:
            if not ln.strip().startswith("|"):
                if artifact_rows:  # table ended
                    break
                continue
            cells = ln.split("|")
            if len(cells) < 3:
                continue
            type_tokens = _backtick_tokens(cells[1])
            if not type_tokens:
                continue  # header / separator row
            atype = type_tokens[0]
            if atype == "runtime-code":
                break  # default fallback — no globs
            globs = _backtick_tokens(cells[2])
            artifact_rows.append((atype, globs))

    # --- severity table ---
    severity_rows = []
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        inner = s.strip("|")
        if "|" not in inner:
            continue
        first = inner.index("|")
        std = inner[:first].strip()
        if not re.fullmatch(r"[A-Z]+-\d+", std):
            continue
        rest = inner[first + 1:]
        second = rest.index("|")
        sev = rest[:second].strip()
        if not re.fullmatch(r"P\d", sev):
            continue
        rest2 = rest[second + 1:]
        last = rest2.rindex("|")  # evidence column has no pipe/backtick
        rule = rest2[:last].strip().strip("`").strip()
        row = {"id": std, "severity": sev}
        row.update(parse_match_rule(rule))
        severity_rows.append(row)
    return artifact_rows, severity_rows


def _split_unescaped_pipe(s):
    """Split at the LAST unescaped '|' — the grep+path separator (regex uses '\\|')."""
    idx = None
    i = 0
    while i < len(s):
        if s[i] == "|" and (i == 0 or s[i - 1] != "\\"):
            idx = i
        i += 1
    if idx is None:
        return s, ""
    return s[:idx], s[idx + 1:]


def grep_to_regex(pattern):
    return pattern.replace("\\x60", "`").replace("\\|", "|")


def parse_match_rule(rule):
    if rule.startswith("grep+path:"):
        payload = rule[len("grep+path:"):]
        regex_part, glob_part = _split_unescaped_pipe(payload)
        return {"kind": "grep+path", "regex": grep_to_regex(regex_part),
                "globs": split_globs(glob_part)}
    if rule.startswith("grep:"):
        return {"kind": "grep", "regex": grep_to_regex(rule[len("grep:"):])}
    if rule.startswith("path:"):
        return {"kind": "path", "globs": split_globs(rule[len("path:"):])}
    return {"kind": "unknown", "raw": rule}


def path_part(globs):
    """Split a glob list into (includes, excludes)."""
    inc = [g for g in globs if not g.startswith("!")]
    exc = [g[1:] for g in globs if g.startswith("!")]
    return inc, exc


def path_hits(globs, path):
    """Return the matched include glob for `path`, or None (honours ! excludes)."""
    inc, exc = path_part(globs)
    if any(glob_matches(g, path) for g in exc):
        return None
    for g in inc:
        if glob_matches(g, path):
            return g
    return None


# --------------------------------------------------------------------------- diff
def parse_diff(text):
    """Return (changed_paths, added_lines).

    added_lines: list of (path, new_lineno, text) for every added ('+') line.
    A `+++ ` line is a file header only when the line before it starts with `--- `;
    a `--- ` line is a header only when the line after it starts with `+++ `. Any
    other `+` or `-` line is an added or removed line, even when it starts `++`/`--`.
    """
    changed, added = [], []
    cur = None
    new_no = 0
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        prev_is_old = i > 0 and lines[i - 1].startswith("--- ")
        next_is_new = i + 1 < len(lines) and lines[i + 1].startswith("+++ ")
        if ln.startswith("+++ ") and prev_is_old:
            p = ln[4:].strip()
            if p == "/dev/null":
                cur = None
                continue
            if p.startswith("b/"):
                p = p[2:]
            cur = p
            if p not in changed:
                changed.append(p)
        elif ln.startswith("--- ") and next_is_new:
            p = ln[4:].strip()
            if p.startswith("a/") and p != "a/dev/null":
                p = p[2:]
                if p not in changed:
                    changed.append(p)
        elif ln.startswith("@@"):
            m = re.search(r"\+(\d+)", ln)
            new_no = int(m.group(1)) if m else 0
        elif ln.startswith("+"):
            if cur is not None:
                added.append((cur, new_no, ln[1:]))
            new_no += 1
        elif ln.startswith("-"):
            pass  # removed line — no new-file line number
        else:
            new_no += 1  # context line
    return changed, added


# --------------------------------------------------------------------------- classify
def classify(path, artifact_rows):
    for atype, globs in artifact_rows:
        if any(glob_matches(g, path) for g in globs):
            return atype
    return DEFAULT_ARTIFACT


def looks_like_path(entry):
    """False for an entry that is diff text or a message, not a path."""
    if not entry or entry[0] in "+- ":
        return False
    return '": ' not in entry


def is_skipped(path, artifact_type):
    """True for a path that gets no finding (#851)."""
    return path.startswith(SKIP_PREFIXES) or artifact_type in SKIP_TYPES


def marked_generated(paths, repo):
    """The paths .gitattributes marks linguist-generated or linguist-vendored, read by git itself."""
    if not repo or not paths:
        return set()
    try:
        done = subprocess.run(["git", "-C", repo, "check-attr", "-z", "--stdin", "linguist-generated", "linguist-vendored"],
                              input="\0".join(paths) + "\0", capture_output=True, text=True)
    except OSError:
        return set()
    parts = done.stdout.split("\0") if done.returncode == 0 else []
    return {p for p, value in zip(parts[0::3], parts[2::3]) if value in ("set", "true")}


def says_generated(lines):
    """True when the comments in a file's first lines say it is generated and not to be edited."""
    return bool(GENERATED.search("\n".join(ln for ln in lines[:HEADER_LINES] if COMMENT.match(ln))))


def first_lines(path, added, repo):
    """The file's first lines: from the diff when it adds them, else from the checkout."""
    new = [txt for no, txt in added if no <= HEADER_LINES]
    if len(new) >= HEADER_LINES or not repo:
        return new
    try:
        with open(os.path.join(repo, path), encoding="utf-8", errors="replace") as fh:
            return [fh.readline(400) for _ in range(HEADER_LINES)]
    except OSError:
        return new


def why_not_written_here(path, added, marked, repo, laid=()):
    """Why a match in this file says nothing about the change, in plain words, or None."""
    name = path.rsplit("/", 1)[-1]
    if garura_install.ours(path, laid):
        return INSTALLED
    if name.lower() in LOCK_FILES:
        return "a lock file"
    if MINIFIED.search(name):
        return "a minified file"
    if VENDORED & set(path.lower().split("/")[:-1]):
        return "a vendored folder"
    if path in marked:
        return "marked generated or vendored in .gitattributes"
    if says_generated(first_lines(path, added, repo)):
        return "its first lines say it is generated"
    return None


# --------------------------------------------------------------------------- scan
def scan(taxonomy_text, diff_text, changed_override=None, repo=None):
    artifact_rows, severity_rows = parse_taxonomy(taxonomy_text)
    changed, added = parse_diff(diff_text)
    rejected = []
    if changed_override:
        rejected = [p for p in changed_override if not looks_like_path(p)]
        changed = [p for p in changed_override if looks_like_path(p)]
    atype = {p: classify(p, artifact_rows) for p in changed}

    # added lines grouped by file (only for grep-eligible files)
    added_by_file = {}
    for p, no, txt in added:
        added_by_file.setdefault(p, []).append((no, txt))

    marked = marked_generated(changed, repo)
    laid = garura_install.read(repo)
    others = {p: why_not_written_here(p, added_by_file.get(p, []), marked, repo, laid) for p in changed}
    scanned = [p for p in changed if not is_skipped(p, atype[p]) and not others[p]]

    findings, errors = [], []
    catchall = {}

    for row in severity_rows:
        rid, sev, kind = row["id"], row["severity"], row["kind"]

        # CODE-20 style catch-all: count, never per-file findings (#454)
        if rid == "CODE-20":
            catchall[rid] = sum(1 for p in scanned if path_hits(row.get("globs", []), p))
            continue

        rx = None
        if kind in ("grep", "grep+path"):
            try:
                rx = re.compile(row["regex"], re.IGNORECASE)
            except re.error as e:
                errors.append({"standard_id": rid, "error": "invalid regex: %s" % e})
                continue

        if kind == "path":
            for p in scanned:
                g = path_hits(row["globs"], p)
                if g is None:
                    continue
                t = atype.get(p, DEFAULT_ARTIFACT)
                if t in PROSE_TYPES and not is_docs_glob(g):
                    continue  # #454 prose guard
                findings.append(_finding(rid, sev, p, 1, p, t))

        elif kind == "grep":
            for p in scanned:
                t = atype.get(p, DEFAULT_ARTIFACT)
                if t not in CODE_TYPES:
                    continue  # grep ineligible on prose (#438)
                for no, txt in added_by_file.get(p, []):
                    m = rx.search(txt)
                    if m:
                        findings.append(_finding(rid, sev, p, no, m.group(0), t))

        elif kind == "grep+path":
            for p in scanned:
                if path_hits(row["globs"], p) is None:
                    continue
                t = atype.get(p, DEFAULT_ARTIFACT)
                if t not in CODE_TYPES:
                    continue  # grep half ineligible on prose
                for no, txt in added_by_file.get(p, []):
                    m = rx.search(txt)
                    if m:
                        findings.append(_finding(rid, sev, p, no, m.group(0), t))

    findings.sort(key=lambda f: (f["severity"], f["file"], f["line"], f["standard_id"]))
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in ("P1", "P2", "P3", "P4")}
    coverage = 1.0 if changed else 0.0  # every changed path is classified
    return {
        "changed": changed,
        "rejected_paths": rejected,
        "not_written_here": [{"path": p, "why": why} for p, why in others.items() if why],
        "not_reviewed": garura_install.line(sum(1 for why in others.values() if why == INSTALLED)),
        "findings": findings,
        "counts": counts,
        "catchall": catchall,
        "errors": errors,
        "scan_coverage": coverage,
        "standards_relevant": len({f["standard_id"] for f in findings}),
    }


def _finding(rid, sev, path, line, evidence, atype):
    return {
        "standard_id": rid,
        "severity": sev,
        "file": path,
        "line": line,
        "evidence": evidence,
        "artifact_type": atype,
        "taxonomy_rule_id": rid,
    }


# --------------------------------------------------------------------------- yaml out
def _q(s):
    s = str(s)
    return "'" + s.replace("'", "''") + "'"


def to_yaml(result, diff_path, taxonomy_path):
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = []
    out.append("meta:")
    out.append("  generated_at: %s" % _q(ts))
    out.append("  diff_path: %s" % _q(diff_path))
    out.append("  taxonomy_path: %s" % _q(taxonomy_path))
    out.append("  changed_paths_count: %d" % len(result["changed"]))
    out.append("  scan_coverage: %.4f" % result["scan_coverage"])
    out.append("  standards_relevant: %d" % result["standards_relevant"])
    if result.get("rejected_paths"):
        out.append("  rejected_paths:")
        for r in result["rejected_paths"]:
            out.append("    - %s" % _q(r))
    if result.get("not_reviewed"):
        out.append("  not_reviewed: %s" % _q(result["not_reviewed"]))
    if result.get("not_written_here"):
        out.append("  not_written_here:")
        for r in result["not_written_here"]:
            out.append("    - path: %s" % _q(r["path"]))
            out.append("      why: %s" % _q(r["why"]))
    out.append("  catchall:")
    if result["catchall"]:
        for k in sorted(result["catchall"]):
            out.append("    %s: %d" % (k, result["catchall"][k]))
    else:
        out.append("    {}")
    if result["errors"]:
        out.append("  errors:")
        for e in result["errors"]:
            out.append("    - standard_id: %s" % _q(e["standard_id"]))
            out.append("      error: %s" % _q(e["error"]))
    out.append("findings:")
    if result["findings"]:
        for f in result["findings"]:
            out.append("  - standard_id: %s" % _q(f["standard_id"]))
            out.append("    severity: %s" % f["severity"])
            out.append("    file: %s" % _q(f["file"]))
            out.append("    line: %d" % f["line"])
            out.append("    evidence: %s" % _q(f["evidence"]))
            out.append("    artifact_type: %s" % _q(f["artifact_type"]))
            out.append("    taxonomy_rule_id: %s" % _q(f["taxonomy_rule_id"]))
    else:
        out.append("  []")
    out.append("counts:")
    for s in ("P1", "P2", "P3", "P4"):
        out.append("  %s: %d" % (s, result["counts"][s]))
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- cli
def taxonomy_text_of(raw):
    """The taxonomy's text: the file as it is, or the `text` of the context tool's read answer
    (one line of JSON: {"ok": true, "text": ...}), so the caller can save that answer as it came."""
    stripped = raw.lstrip()
    if stripped.startswith("{"):
        try:
            answer = json.loads(stripped)
        except ValueError:
            return raw
        if not answer.get("ok", True) or "text" not in answer:
            raise ValueError("the context tool did not return the taxonomy: %s" % answer.get("message", answer))
        return answer["text"]
    return raw


def to_json(result, diff_path, taxonomy_path):
    return json.dumps({"diff_path": diff_path, "taxonomy_path": taxonomy_path,
                       "changed_paths_count": len(result["changed"]),
                       "findings": result["findings"], "counts": result["counts"],
                       "not_written_here": result["not_written_here"], "not_reviewed": result["not_reviewed"],
                       "errors": result["errors"], "catchall": result["catchall"]}, indent=2) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Deterministic PR severity scan (#454).")
    ap.add_argument("--taxonomy", required=True,
                    help="the PR severity taxonomy: pr.md's text, or the context tool's read answer for it")
    ap.add_argument("--diff", required=True, help="path to unified diff")
    ap.add_argument("--out", required=True, help="path to write findings.yaml")
    ap.add_argument("--json-out", help="optional path to write the same findings as JSON")
    ap.add_argument("--paths", help="optional newline-delimited changed-paths override")
    ap.add_argument("--repo", default=".", help="the checkout the diff was taken from, for .gitattributes "
                    "and the first lines of a changed file")
    args = ap.parse_args(argv)

    with open(args.taxonomy, encoding="utf-8") as fh:
        taxonomy_text = taxonomy_text_of(fh.read())
    with open(args.diff, encoding="utf-8") as fh:
        diff_text = fh.read()
    override = None
    if args.paths:
        with open(args.paths, encoding="utf-8") as fh:
            override = [ln.strip() for ln in fh if ln.strip()]

    result = scan(taxonomy_text, diff_text, override, args.repo)
    yaml_text = to_yaml(result, args.diff, args.taxonomy)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(yaml_text)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            fh.write(to_json(result, args.diff, args.taxonomy))

    c = result["counts"]
    print("scan complete: P1=%d P2=%d P3=%d P4=%d  (CODE-20 catch-all=%s)  errors=%d"
          % (c["P1"], c["P2"], c["P3"], c["P4"],
             result["catchall"].get("CODE-20", 0), len(result["errors"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
