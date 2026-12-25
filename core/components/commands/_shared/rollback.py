#!/usr/bin/env python3
"""The rollback plan of a change: when to take it back, how, and what `git revert` does not undo.

merge-work shows it on the page the person approves, keeps it after the merge as <evidence>/rollback.md with
the real merge commit in it, and puts it on the pull request. build-work and fix-work use `flags_in` alone,
to say before any code what a revert of the task would leave behind.

    facts(git, span, base, root)             everything the plan says, read before the merge
    render(facts, how, title, ...)           the whole plan, one file
    page(facts, how)                         the part on the page a person approves, about 120 words
    command(style, merge_id, before)         the one git command that undoes the merge
    flags_in(paths)                          what a revert would not undo, judged by file names alone

Where each part comes from; it invents none of it:
  when   two to four signs. The rows of "## Watching it run" in <arch>/DESIGN.md (the question, and the log,
         measure or alert that answers it), the ones the change names first; with none, the "Must never"
         lines of the features this change covers (<specs>/plan.md); then a failing test or build on the base.
  flags  the files of the change, and the lines it adds: a data migration, data that is deleted or rewritten,
         a published interface or schema, the packages the product uses, its settings, and the files that
         hold infrastructure or deployment. For each, what else has to be done, or plainly "not known:
         decide before you merge". Tests, documents and Garura's own files are left out.
  time   a line of the repository that says how long a rollback takes, with its place; else "not measured".

Garura deploys nothing, so the plan covers the code and what the flags name, not a release.

Python 3 with PyYAML. Not run on its own.
"""
import glob
import issue_id
import os
import re

import yaml

import git_plain
import places
import tasks as tasklist

FILE = os.path.join(places.in_issue("evidence"), "rollback.md")
MARK = "<!-- merge-work:rollback %s -->"
WORDS = 130          # the part on the page
ASK = "not known: decide before you merge"
ASKED = "not known at the merge (what you said at your yes is in approvals.md): decide"  # the same, once it has landed
SKIP = (".garura/", ".claude/", "docs/", ".git/")
TEST = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures)/|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$|Tests?\.(java|cs)$")
WORDS_ONLY = re.compile(r"\.(md|mdx|rst|png|jpe?g|gif|svg)$", re.I)

# each kind of thing a revert leaves behind: its name, how its files are known, and what else has to be done
KINDS = (
    ("migration", "a data migration",
     r"(^|/)(migrations?|migrate|alembic/versions|flyway)/.+\.\w+$|(^|/)V\d[\w.]*__[^/]+\.sql$",
     ASK + " how the stored data goes back; a revert takes the file away and leaves the data as the migration made it"),
    ("infrastructure", "infrastructure or deployment",
     r"(^|/)(Dockerfile[^/]*|docker-compose[^/]*|compose\.ya?ml|Procfile|Jenkinsfile|vercel\.json|netlify\.toml|fly\.toml|render\.yaml|"
     r"serverless\.ya?ml|cloudbuild\.ya?ml|app\.yaml|\.gitlab-ci\.yml)$|\.tf(vars)?$|^\.github/workflows/|"
     r"(^|/)(k8s|kubernetes|helm|charts|terraform|infra|infrastructure|ansible|deploy|deployment)/",
     ASK + " how what was already set up or put live goes back"),
    ("interface", "a published interface or schema",
     r"(^|/)(openapi|swagger|asyncapi)[^/]*\.(ya?ml|json)$|\.(proto|graphql|gql|avsc|thrift|wsdl|xsd)$|\.schema\.json$|"
     r"(^|/)schema\.(prisma|rb|sql|json|ya?ml)$|(^|/)schemas/",
     ASK + " who already uses the new form, and what they do when it goes"),
    ("dependency", "the packages the product uses",
     r"(^|/)(package(-lock)?\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?|requirements[^/]*\.txt|pyproject\.toml|"
     r"poetry\.lock|uv\.lock|Pipfile(\.lock)?|setup\.(py|cfg)|go\.(mod|sum)|Cargo\.(toml|lock)|Gemfile(\.lock)?|composer\.(json|lock)|"
     r"pom\.xml|build\.gradle(\.kts)?|[^/]+\.csproj)$",
     "install the packages again after the revert, so that the old versions run"),
    ("settings", "settings",
     r"(^|/)\.env[^/]*$|(^|/)(config|settings|conf)/[^/]+\.(ya?ml|json|toml|ini|py|js|ts|properties)$|"
     r"(^|/)(settings|config|appsettings[^/]*|application[^/]*)\.(py|js|ts|ya?ml|json|toml|ini|properties)$",
     "put the old value back, or take the new name out, wherever the product runs"),
)
DATA = "data"
NAMES = dict({k: s for k, s, _, _ in KINDS}, data="data that is deleted or rewritten")
NEEDS = dict({k: n for k, _, _, n in KINDS}, data=ASK + " where that data comes back from; a revert brings none of it back")
ORDER = ("migration", DATA, "interface", "infrastructure", "dependency", "settings")
DATA_FILE = re.compile(r"\.(csv|tsv|sqlite3?|db|parquet)$", re.I)
DELETES = re.compile(r"\b(?:DELETE\s+FROM\s+\w|TRUNCATE\s+(?:TABLE\s+)?[\w\"`]|DROP\s+(?:TABLE|COLUMN|DATABASE)\b|"
                     r"UPDATE\s+[\w\"`.]+\s+SET\s+\w)"
                     r"|\b(?:drop_(?:table|column)|remove_column|delete_?many|update_?many|delete_all|destroy_all|update_all|"
                     r"dropTable|dropColumn)\(", re.I)
ENV = re.compile(r"process\.env\.([A-Z_][A-Z0-9_]*)|process\.env\[[\"'](\w+)|import\.meta\.env\.([A-Z]\w*)|"
                 r"os\.environ(?:\.get\(|\[)\s*[\"'](\w+)|(?:getenv|Getenv|ENV\.fetch)\(\s*[\"'](\w+)|\bENV\[[\"'](\w+)")
VERSION = re.compile(r"[\"']?(?!version\b)\b[\w@/.-]+[\"']?\s*[:=<>~!]+\s*[\"'{^~<>=v ]*\d")
MANIFEST = re.compile(r"(^|/)(package\.json|pyproject\.toml|Cargo\.toml|setup\.(py|cfg)|composer\.json|pom\.xml|build\.gradle(\.kts)?)$")
WAY_BACK = re.compile(r"def (?:downgrade|down)\b[^\n]*\n(?!\s*(?:pass|raise|\.\.\.))|exports\.down\b|"
                      r"\b(?:async\s+)?(?:function\s+)?down\s*\(|reverse_sql|reverse_code")
TIME = re.compile(r"(?i)(?=.*\b(?:roll(?:ed|ing|s)?[ -]?backs?|reverts?|reverting)\b)"
                  r"(?=.*\b\d+(?:\.\d+)?\s*(?:seconds?|secs?|minutes?|mins?|hours?)\b).+")
NEVER = re.compile(r"^\s*[-*]\s+\**Must never\**:?\**\s*(.*)$", re.I)


def read(root, path):
    try:
        with open(os.path.join(root, path), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def counts(path):
    """Is it a file of the product? Tests, documents and Garura's own files never run in it."""
    return bool(path) and not path.startswith(SKIP) and not TEST.search(path) and not WORDS_ONLY.search(path)


# --- what a revert does not undo ----------------------------------------------------------------

def kind_of(path):
    return next((kind for kind, _, pattern, _ in KINDS if re.search(pattern, path)), None)


def flag(kind, files, needs=None, names=()):
    needs = needs or NEEDS[kind]
    return {"kind": kind, "says": NAMES[kind], "files": list(files), "names": list(names), "needs": needs, "known": not needs.startswith(ASK)}


def flags_in(paths):
    """The flags file names alone give: for a task whose code is not written yet."""
    found = {}
    for path in paths or []:
        kind = kind_of(path) or (DATA if DATA_FILE.search(path) else None) if counts(path) else None
        if kind:
            found.setdefault(kind, []).append(path)
    return [flag(k, found[k]) for k in ORDER if k in found]


def flag_lines(found):
    """Flags in one line each, for a brief or a page."""
    return ["%s (%s): %s" % (f["says"], ", ".join(f["files"]), f["needs"]) for f in found]


def changed(git, span):
    """{path: {"state", "added", "removed"}} of a span of commits, such as main...feature/12-x; None when git
    cannot read it."""
    code, listed = git("diff", "--no-renames", "--name-status", "-z", span)[:2]
    code2, text = git(*git_plain.PLAIN, "diff", "--no-renames", "--unified=0", span)[:2]
    if code or code2:
        return None
    out, here, head = {}, None, True
    for state, path in git_plain.pairs(listed):
        out[path] = {"state": state[:1], "added": [], "removed": []}
    for line in text.splitlines():
        m = re.match(r"^diff --git a/(.*) b/\1$", line)
        if m:
            here, head = out.get(m.group(1)), True
        elif line.startswith("@@"):
            head = False
        elif here is not None and not head and line[:1] in ("+", "-"):
            here["added" if line[0] == "+" else "removed"].append(line[1:])
    return out


def way_back(git, files, tip):
    """Does every migration of the change hold the step that takes it back?"""
    for path in files:
        if re.search(r"[._]down\.\w+$", path):
            continue
        if re.search(r"[._]up\.\w+$", path) and re.sub(r"([._])up(\.\w+)$", r"\1down\2", path) in files:
            continue
        code, text = git("show", "%s:%s" % (tip, path))[:2]
        if code or not WAY_BACK.search(text or ""):
            return False
    return True


def flags(git, span, files):
    """Every flag of a change, from its files and the lines it adds."""
    found, data, names, dropped = {}, [], [], set()
    for path, c in files.items():
        if not counts(path):
            continue
        kind = kind_of(path)
        if kind == "dependency" and MANIFEST.search(path) and not any(VERSION.search(x) for x in c["added"] + c["removed"]):
            kind = None  # a script or a title of the manifest, not a package
        if kind:
            found.setdefault(kind, []).append(path)
        if (DATA_FILE.search(path) and c["state"] in "MD") or any(DELETES.search(x) for x in c["added"]):
            data.append(path)
        dropped |= {n for x in c["removed"] for m in ENV.findall(x) for n in m if n}
        names += [(n, path) for x in c["added"] for m in ENV.findall(x) for n in m if n]
    names = [(n, p) for n, p in names if n not in dropped]
    if data:
        found[DATA] = data
    if names:
        found["settings"] = list(dict.fromkeys(found.get("settings", []) + [p for _, p in names]))
    out = []
    for kind in (k for k in ORDER if k in found):
        needs = None
        if kind == "migration" and way_back(git, found[kind], re.split(r"\.{2,3}", span)[-1]):
            needs = "run its own step back before the old code runs, then check what was stored since the merge"
        out.append(flag(kind, found[kind], needs, dict.fromkeys(n for n, _ in names) if kind == "settings" else ()))
    return out


# --- the signs that say it is time ----------------------------------------------------------------

def watched(design, added):
    """One sign for each row of "## Watching it run", the ones whose names the change holds first."""
    m = re.search(r"(?ms)^##\s+Watching it run\s*$(.*?)(?=^##\s|\Z)", design or "")
    rows = []
    for line in (m.group(1) if m else "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if len(cells) >= 2 and cells[0] and cells[1] and not re.match(r"^[:\s-]+$", cells[0]):
            rows.append(cells)

    def other(row):
        return not any(t in added for t in re.findall(r"`([^`]+)`", row[1]))
    return ["%s Watch the %s." % (q if q.endswith("?") else q + "?", a.rstrip(". ")) for q, a, *_ in sorted(rows[1:], key=other)]


def never_of(page):
    """The "Must never" lines of a feature page, in order."""
    out, going = [], False
    for line in (page or "").splitlines():
        m = NEVER.match(line)
        if m:
            out.append(m.group(1).strip())
        elif going and line.startswith("  ") and line.strip() and not re.match(r"^\s*[-*]\s", line):
            out[-1] += " " + line.strip()
            continue
        going = bool(m)
    return out


def never_lines(root):
    """[(id, text)] of the "Must never" lines this change covers: first the ones its tasks name."""
    plan = tasklist.parse_plan(read(root, tasklist.plan_of(root)) or "")
    covers = list(dict.fromkeys(i for b in plan["blocks"] for i in b["covers"]))
    try:
        index = yaml.safe_load(read(root, places.path("product", root) + "/_index.yaml") or "")
    except yaml.YAMLError:
        index = None
    features = (index.get("features") if isinstance(index, dict) else None) or []
    pages = {f.get("id"): f.get("page") for f in features if isinstance(f, dict)}
    out = []
    for fid in dict.fromkeys(i.split("/")[0] for i in covers):
        lines = never_of(read(root, os.path.join(places.path("product", root), pages[fid]))) if pages.get(fid) else []
        out += [("%s/never-%d" % (fid, n), text) for n, text in enumerate(lines, 1) if text]
    return sorted(out, key=lambda x: x[0] not in covers)


def signs(root, base, added):
    found = watched(read(root, places.path("design", root)), added)[:4]
    if not found:
        # quoted with its own first words, so it reads right whether the line says "leaves" or "leave"
        found = ['Someone sees what this line of the product rules out: "Must never: %s" (%s).' % (text.rstrip(". "), fid)
                 for fid, text in never_lines(root)[:3]]
    if len(found) < 4:
        found.append("A test or the build fails on `%s` after this merge." % base)
    if len(found) < 2:
        found.append("A person reports a fault that this change brought.")
    return found


def how_long(root):
    """A line of the repository that says how long a rollback takes, with its place, or None."""
    files = [places.path("design", root), "README.md", "RUNBOOK.md"]
    files += sorted(os.path.relpath(f, root) for f in glob.glob(os.path.join(root, "docs", "**", "*.md"), recursive=True))
    for path in files:
        for n, line in enumerate((read(root, path) or "").splitlines(), 1):
            if TIME.match(line):
                return {"line": re.sub(r"^[\s>*#|-]+|[\s|]+$", "", line), "place": "%s:%d" % (path, n)}
    return None


# --- the plan -------------------------------------------------------------------------------------

def facts(git, span, base, root=".", code=None):
    """`code` is the folder of the code when it is not `root`, the folder that holds the design."""
    files = changed(git, span)
    added = "\n".join(x for path, c in (files or {}).items() if counts(path) for x in c["added"])
    test = re.search(r"(?i)test command\W*:?\W*`([^`]+)`", read(root, places.path("design", root)) or "")
    return {"base": base, "signs": signs(root, base, added), "flags": flags(git, span, files) if files is not None else None,
            "time": how_long(root) or (how_long(code) if code and code != root else None), "test": test.group(1).strip() if test else None}


def command(style, merge_id, before=None):
    """The one command that undoes the merge on the base."""
    mid = merge_id or "<merge commit>"
    if style == "merge":
        return "git revert -m 1 %s" % mid
    if style == "rebase":
        return "git revert --no-edit %s..%s" % (before or "<the commit before the merge>", mid)
    return "git revert %s" % mid


def steps(f, how):
    """The exact steps. `how` is {"command", "issue", "hosted": it lands through a host's pull requests,
    "remote": there is a git remote}."""
    base, branch = f["base"], "revert-%s" % (how.get("issue") or "merge")
    out = ["%so to the newest base: `git switch %s`%s." % ("In your clone of %s, g" % how["repository"] if how.get("repository") else "G", base, ", then `git pull --ff-only`" if how["remote"] else "")]
    if how["hosted"]:
        out.append("Make a branch for it: `git switch -c %s`." % branch)
    out.append("Take the change back: `%s`. When git reports a conflict, later work touched the same lines: settle it there."
               % how["command"])
    if f["test"]:
        out.append("Run the tests: `%s`." % f["test"])
    if f["flags"]:
        out.append("Do what is listed under \"What the revert does not undo\".")
    if how["hosted"]:
        out.append("Push it, `git push -u origin %s`, open it as its own pull request into `%s`, and merge that." % (branch, base))
    elif how["remote"]:
        out.append("Push the base: `git push origin %s`." % base)
    return out


UNREAD = "Not known: the change could not be read, so nothing looked for migrations, data, interfaces, packages, settings or deployment."


def took(f):
    return "\"%s\" (%s)" % (f["time"]["line"], f["time"]["place"]) if f["time"] else None


def render(f, how, title, pr=None, merged=None):
    """The whole plan. `merged` is the day the change landed, None before the merge."""
    landed = ", merged into `%s` on %s as `%s`." % (f["base"], merged, how["merge_id"]) if merged and how.get("merge_id") else \
        ". The merge commit is filled in after the merge."
    out = ["# Rollback plan: %s" % title, "",
           "%s%s%s" % ("Pull request #%s" % pr if pr else "This change", ", issue %s" % issue_id.shown(how["issue"]) if how.get("issue") else "", landed), "",
           "It covers the code and what is named below. It does not cover a release: Garura deploys nothing.", "",
           "## When to roll back", "", "Roll back when you see one of these after the merge:", ""]
    out += ["- %s" % s for s in f["signs"]]
    out += ["", "## How", ""] + ["%d. %s" % (i, s) for i, s in enumerate(steps(f, how), 1)]
    out += ["", "## What the revert does not undo", ""]
    if f["flags"] is None:
        out.append(UNREAD)
    elif not f["flags"]:
        out.append("Nothing was found. The change holds no data migration, no line that deletes or rewrites stored data, no published "
                   "interface or schema, no change of packages or settings, and no infrastructure or deployment file.")
    for x in f["flags"] or []:
        out.append("- **%s**: %s%s. What else to do: %s." % (
            x["says"][0].upper() + x["says"][1:], ", ".join("`%s`" % p for p in x["files"]),
            " (new: %s)" % ", ".join("`%s`" % n for n in x["names"]) if x["names"] else "",
            x["needs"].replace(ASK, ASKED) if merged else x["needs"]))
    return "\n".join(out + ["", "## How long it takes", "", took(f) or "Not measured."]) + "\n"


def page(f, how):
    """The part of the page the person approves. What is not known is always on it; the signs give way first."""
    def build(shown, short=False):
        out = ["## How to roll it back", "", "Roll back when:"] + ["- %s" % s for s in f["signs"][:shown]]
        if shown < len(f["signs"]):
            out.append("- %d more in the whole plan" % (len(f["signs"]) - shown))
        out += ["", "How: `%s` on `%s`%s." % (how["command"], f["base"], ", as its own pull request" if how["hosted"] else ""), ""]
        if f["flags"] is None:
            out.append(UNREAD)
        elif not f["flags"]:
            out.append("The revert undoes all of it: no migration, deleted data, interface, package, setting or deployment file was found.")
        else:
            out += ["The revert does not undo:"]
            for x in f["flags"]:
                held = x["names"] or x["files"]
                out.append("- %s (`%s`%s): %s" % (x["says"], held[0], " and %d more" % (len(held) - 1) if len(held) > 1 else "",
                                                  ASK if short and not x["known"] else x["needs"].split(";")[0]))
        return "\n".join(out + ["", "How long it takes: %s. This covers the code and what is named here, not a release."
                                % (took(f) or "not measured")]) + "\n"
    shown = len(f["signs"])
    while shown > 2 and len(build(shown).split()) > WORDS:
        shown -= 1
    return build(shown, len(build(shown).split()) > WORDS)
