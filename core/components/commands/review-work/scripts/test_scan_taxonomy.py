#!/usr/bin/env python3
"""
test_scan_taxonomy.py — tests for scan_taxonomy.py (#851).

Covers: BE-19 and SEC-18 of the real taxonomy (pr.md, its rows kept below) fire on SQL-shaped and
permission code and not on plain words; SEC-07 fires on an unsafe load and
not on a JSON.parse of a file or a tool's output; a changed ADR gets no finding; a stm-evidence path gets no finding; a
`+++` line inside a hunk is an added line, not a file header; a `--paths` entry
that is not a path is dropped and listed in rejected_paths. It also checks that
scan() keeps its result keys.

    python3 test_scan_taxonomy.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scan_taxonomy as st  # noqa: E402

PASSED = 0
FAILED = 0

TAXONOMY = """
**Classification table — first match wins, top to bottom (pure globs, no judgment):**

| Artifact type | Path globs |
|---|---|
| `stm-evidence` | `.garura/project/**`, `.garura/core/**` |
| `docs-planning` | `docs/**`, `**/*.md` |
| `runtime-code` | everything else (the default) |

## Severity Table

| ID | Sev | Match rule | Evidence |
|---|---|---|---|
| DOC-05 | P4 | `path:.garura/product/arch/adr/**` | file |
| DOC-09 | P4 | `path:**/*.md` | file |
| SEC-01 | P1 | `grep:secret` | line |
"""


def check(name, cond):
    global PASSED, FAILED
    if cond:
        PASSED += 1
        print(f"  [PASS] {name}")
    else:
        FAILED += 1
        print(f"  [FAIL] {name}")


def _diff(path, added):
    body = "".join(f"+{a}\n" for a in added)
    return (f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n"
            f"@@ -0,0 +1,{len(added)} @@\n{body}")


def test_adr_skipped():
    print("A changed ADR gets no finding")
    res = st.scan(TAXONOMY, _diff(".garura/product/arch/adr/053-x.md", ["text"]))
    check("ADR path is in changed", ".garura/product/arch/adr/053-x.md" in res["changed"])
    check("no finding on the ADR", res["findings"] == [])
    res = st.scan(TAXONOMY, _diff("docs/guide.md", ["text"]))
    check("other docs still get a finding",
          [f["standard_id"] for f in res["findings"]] == ["DOC-09"])


def test_stm_skipped():
    print("A stm-evidence path gets no finding")
    res = st.scan(TAXONOMY, _diff(".garura/project/issues/9/run.md", ["text"]) +
                  _diff(".garura/core/context/x.md", ["text"]))
    check("both paths in changed", len(res["changed"]) == 2)
    check("no finding", res["findings"] == [])


def test_plus_line_in_hunk():
    print("A +++ line inside a hunk is an added line")
    diff = ("diff --git a/app.py b/app.py\n--- a/app.py\n+++ b/app.py\n"
            "@@ -0,0 +1,2 @@\n+x = 1\n+++ not a header secret\n")
    changed, added = st.parse_diff(diff)
    check("one changed path", changed == ["app.py"])
    check("two added lines", [a[2] for a in added] == ["x = 1", "++ not a header secret"])
    check("added line keeps its file", all(a[0] == "app.py" for a in added))
    diff2 = ("diff --git a/app.py b/app.py\n--- a/app.py\n+++ b/app.py\n"
             "@@ -1,2 +1,1 @@\n--- removed\n x\n")
    changed2, _ = st.parse_diff(diff2)
    check("a --- line inside a hunk is not a header", changed2 == ["app.py"])
    res = st.scan(TAXONOMY, diff)
    check("grep fires on the ++ line in app.py",
          [(f["standard_id"], f["file"]) for f in res["findings"]] == [("SEC-01", "app.py")])


def test_rejected_paths():
    print("A --paths entry that is not a path is dropped")
    override = ["app.py", "+added line", "-removed", " context", '"key": "value"']
    res = st.scan(TAXONOMY, _diff("app.py", ["ok"]), override)
    check("only the path is kept", res["changed"] == ["app.py"])
    check("rejected_paths lists the rest",
          res["rejected_paths"] == ["+added line", "-removed", " context", '"key": "value"'])
    res = st.scan(TAXONOMY, _diff("app.py", ["ok"]))
    check("rejected_paths is empty without --paths", res["rejected_paths"] == [])


def test_keys():
    print("scan() keeps its result keys")
    res = st.scan(TAXONOMY, _diff("app.py", ["ok"]))
    for key in ("changed", "findings", "counts", "catchall", "errors",
                "scan_coverage", "standards_relevant", "rejected_paths"):
        check(f"key {key}", key in res)


# The real rows of the taxonomy this test checks, copied word for word from pr.md. The page lives in Phoenix context,
# outside this repository, so the test keeps the rows it checks; a change to one of them there is made here too.
REAL_ROWS = r'''# PR Severity Taxonomy (the rows this test checks, as Phoenix context holds them)

**Classification table — first match wins, top to bottom (pure globs, no judgment):**

| Artifact type | Path globs |
|---|---|
| `garura-prose` | `.claude/skills/**`, `.claude/agents/**`, `.agents/skills/**`, `core/components/**`, `core/grounding/**`, `AGENTS.md`, `CLAUDE.md` |
| `wireframe` | `.garura/product/ux/**/*.html`, `**/wireframes*.html`, `**/*.wireframe.*`, `**/mockups/**` |
| `productos-model` | `.garura/product/**`, `**/product-os/**` |
| `stm-evidence` | `.garura/project/**`, `.garura/core/**` |
| `tests` | `**/{test,tests,__tests__,spec,e2e,integration,cypress,playwright}/**` |
| `deployable-config` | `.github/**`, `.gitlab-ci.yml`, `Jenkinsfile`, `.circleci/**`, `Dockerfile*`, `Containerfile*`, `**/{deploy,terraform,helm}/**`, `.env*`, `package.json`, `*-lock.*`, `*.lock`, `go.mod`, `go.sum`, `Gemfile*`, `requirements.txt`, `pom.xml`, `pyproject.toml`, `*.config.{js,ts,mjs,cjs}`, `*.toml`, `*.ini`, `*.properties` |
| `docs-planning` | `docs/**`, `**/*.md`, `**/*.rst`, `**/*.txt` |
| `runtime-code` | everything else (the default) |

## Severity Table

| Standard ID | Severity | Match Rule | Evidence Required |
|---|---|---|---|
| SEC-06 | P1 | `grep:(multer\|upload\|formidable\|FileUpload)` | file, line, validation-snippet |
| SEC-07 | P1 | `grep:(pickle\.loads?\s*\(\|marshal\.loads?\s*\(\|yaml\.unsafe_load\s*\(\|yaml\.load\s*\((?!.*SafeLoader)\|JSON\.parse\s*\(\s*(?:await\s+)?(?:\w+\.)*(?:req\|request\|body\|event\|payload\|params\|query\|input)\b)` | file, line, snippet (unsafe loads only: pickle.load(s), marshal.load(s), yaml.load without a safe loader on the line, yaml.unsafe_load, and JSON.parse of request input; not JSON.parse of a file or of a tool's own output, #860) |
| SEC-18 | P2 | `grep:(\bisAdmin\b\|\bhasRole\s*\(\|\bhasPermission\s*\(\|\.can\s*\(\|\brole\s*==)` | file, line, snippet (permission code only: isAdmin, hasRole(, hasPermission(, .can(, a role == test; not the plain word role) |
| BE-19 | P2 | `grep:(?-i:["'\x60]\s*(?:SELECT\|select)\b[^"'\x60]*?\b(?:FROM\|from)\b\|\bJOIN\s+[\w."\x60]+(?:\s+(?:AS\s+)?\w+)?\s+ON\b)` | file, line, query (SQL-shaped code only: a SELECT ... FROM in one string, or a JOIN ... ON; not the words from or join, or path.join) |
'''


def _real_hits(rule_id, lines, path="app/service.py"):
    res = st.scan(REAL_ROWS, _diff(path, lines))
    return [f["line"] for f in res["findings"] if f["standard_id"] == rule_id]


def test_be19_sql_only():
    print("BE-19 fires on SQL-shaped code only")
    sql = ['rows = db.query("SELECT id, name FROM users WHERE id = ?")',
           "q = 'select * from orders'",
           "sql = `SELECT total FROM invoices`",
           "    LEFT JOIN accounts a ON a.id = o.account_id"]
    check("each SQL line is a finding", _real_hits("BE-19", sql) == [1, 2, 3, 4])
    words = ["# take the value from the config",
             "full = path.join(base, name)",
             "items = ', '.join(names)",
             "msg = 'join the team from today'",
             "Select the item you want from the list"]
    check("plain from / join / path.join give no finding", _real_hits("BE-19", words) == [])


def test_sec18_permission_only():
    print("SEC-18 fires on permission code only")
    code = ["if user.isAdmin:",
            "if hasRole(user, 'editor'):",
            "allowed = hasPermission(user, 'write')",
            "if (ability.can('delete', post)) {",
            "if (user.role === 'admin') {",
            "if role == 'owner':"]
    check("each permission line is a finding", _real_hits("SEC-18", code) == [1, 2, 3, 4, 5, 6])
    words = ["# the role of this module is to parse input",
             "class Role:",
             "role_name = form['name']",
             "title = 'Role and duties'"]
    check("the plain word role or Role gives no finding", _real_hits("SEC-18", words) == [])


def test_sec07_unsafe_load_only():
    print("SEC-07 fires on an unsafe load only")
    code = ["obj = pickle.loads(blob)",
            "obj = pickle.load(fh)",
            "code = marshal.loads(raw)",
            "cfg = yaml.load(text)",
            "cfg = yaml.load(fh, Loader=yaml.FullLoader)",
            "cfg = yaml.unsafe_load(text)",
            "const data = JSON.parse(req.body);",
            "const data = JSON.parse(event.body)",
            "const p = JSON.parse(payload)",
            "const q = JSON.parse(ctx.request.query.filter)"]
    check("each unsafe load is a finding",
          _real_hits("SEC-07", code) == list(range(1, len(code) + 1)))
    safe = ["const cfg = JSON.parse(fs.readFileSync(configPath, 'utf8'));",
            "const out = JSON.parse(execSync('git status --porcelain').toString());",
            "const res = JSON.parse(child.stdout)",
            "const meta = JSON.parse(inputFile)",
            "cfg = yaml.safe_load(text)",
            "cfg = yaml.load(fh, Loader=yaml.SafeLoader)",
            "cfg = yaml.load(fh, Loader=CSafeLoader)",
            "rows = json.loads(raw)"]
    check("a file read, a tool's output and a safe load give no finding",
          _real_hits("SEC-07", safe) == [])


def test_files_no_one_here_writes():
    print("Generated, lock, minified and vendored files get no finding, and each is named with why")
    sdist = 'sdist = { url = "https://x/a.tar.gz", size = 23, upload-time = "2025-10-18T21:55:43.2Z" }'
    check("SEC-06 does not fire on upload-time in uv.lock", _real_hits("SEC-06", [sdist], "uv.lock") == [])
    check("SEC-06 still fires on an upload in the project's own code",
          _real_hits("SEC-06", ["def upload_file(request):", "upload-time = 1"]) != [])
    names = ["uv.lock", "web/package-lock.json", "poetry.lock", "yarn.lock", "pnpm-lock.yaml", "go.sum", "Cargo.lock",
             "static/app.min.js", "vendor/lib/a.go", "web/node_modules/x/i.js", "third_party/z.py"]
    res = st.scan(TAXONOMY, "".join(_diff(n, ["secret"]) for n in names))
    check("no finding on any of them", res["findings"] == [])
    check("each is named with its reason", [r["path"] for r in res["not_written_here"]] == names)
    for head in (["// Code generated by protoc. DO NOT EDIT."],
                 ["# This file is automatically @generated by Cargo.", "# It is not intended for manual editing."],
                 ["/* Generated from api.yaml;", " * do not modify by hand. */"]):
        res = st.scan(TAXONOMY, _diff("src/api.py", head + ["secret"]))
        check("a generated header skips the file: %s" % head[0], res["findings"] == [])
    for own in (["# The report is generated at night."], ["x = 'generated, do not edit'"], ["", "", "", "", "", "# generated, do not edit"]):
        res = st.scan(TAXONOMY, _diff("src/api.py", own + ["secret"]))
        check("the project's own file is still read: %s" % own[-1], len(res["findings"]) == 1)


def test_gitattributes():
    print("A file .gitattributes marks generated gets no finding")
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as repo:
        subprocess.run(["git", "init", "-q", repo], check=True)
        with open(os.path.join(repo, ".gitattributes"), "w") as fh:
            fh.write("gen/** linguist-generated\ngen/own.py -linguist-generated\n")
        with open(os.path.join(repo, "late.py"), "w") as fh:
            fh.write("# generated by a tool, do not edit\nx = 1\nsecret\n")
        diff = _diff("gen/a.py", ["secret"]) + _diff("gen/own.py", ["secret"])
        res = st.scan(TAXONOMY, diff, repo=repo)
        check("only the file that is not marked is scanned", [f["file"] for f in res["findings"]] == ["gen/own.py"])
        later = "--- a/late.py\n+++ b/late.py\n@@ -2,0 +3,1 @@\n+secret\n"
        check("a header the diff does not show is read from the checkout",
              st.scan(TAXONOMY, later, repo=repo)["findings"] == [])


def test_garura_install():
    print("a file Garura's own install laid gets no finding, and the answer counts them in one line")
    import json as _json
    import tempfile
    with tempfile.TemporaryDirectory() as repo:
        os.makedirs(os.path.join(repo, ".garura"))
        with open(os.path.join(repo, ".garura", "install-manifest.json"), "w") as fh:
            _json.dump({"record": {"components": [".claude/skills/fix-work"]}}, fh)
        diff = _diff(".claude/skills/fix-work/a.py", ["secret"]) + _diff("CLAUDE.md.new", ["secret"]) + _diff("src/a.py", ["secret"])
        res = st.scan(TAXONOMY, diff, repo=repo)
        check("only the project's file is scanned", {f["file"] for f in res["findings"]} == {"src/a.py"})
        check("the line counts them", res["not_reviewed"] == "2 files of the Garura install are not reviewed")


def test_taxonomy_from_context_tool():
    print("the taxonomy is read from the context tool's answer as well as from a plain file")
    import json as _json
    plain = st.taxonomy_text_of(TAXONOMY)
    answer = st.taxonomy_text_of(_json.dumps({"ok": True, "tier": "project", "text": TAXONOMY}))
    check("plain text is kept as it is", plain == TAXONOMY)
    check("the context answer gives its text", answer == TAXONOMY)
    try:
        st.taxonomy_text_of(_json.dumps({"ok": False, "message": "not_found"}))
        check("a refused lookup stops the scan", False)
    except ValueError:
        check("a refused lookup stops the scan", True)


def test_json_out():
    print("--json-out writes the same findings as JSON")
    import json as _json
    import tempfile
    d = tempfile.mkdtemp()
    tax, dif = os.path.join(d, "pr.json"), os.path.join(d, "c.diff")
    with open(tax, "w") as fh:
        fh.write(_json.dumps({"ok": True, "text": TAXONOMY}))
    with open(dif, "w") as fh:
        fh.write(_diff("src/app.py", ["secret = 1"]))
    st.main(["--taxonomy", tax, "--diff", dif, "--out", os.path.join(d, "f.yaml"),
             "--json-out", os.path.join(d, "f.json")])
    with open(os.path.join(d, "f.json")) as fh:
        data = _json.load(fh)
    check("the JSON holds the finding", [f["standard_id"] for f in data["findings"]] == ["SEC-01"])
    check("the JSON holds the counts", data["counts"]["P1"] == 1 and data["errors"] == [])


if __name__ == "__main__":
    test_taxonomy_from_context_tool()
    test_json_out()
    test_adr_skipped()
    test_stm_skipped()
    test_plus_line_in_hunk()
    test_rejected_paths()
    test_keys()
    test_be19_sql_only()
    test_sec18_permission_only()
    test_sec07_unsafe_load_only()
    test_files_no_one_here_writes()
    test_gitattributes()
    test_garura_install()
    print(f"\n{PASSED} passed, {FAILED} failed")
    sys.exit(1 if FAILED else 0)
