#!/usr/bin/env python3
"""
fix_work_common.py — the small pieces the /fix-work scripts share. Not run on its own.

It is /build-work's build_work_common.py cut down to what a fix needs: writing and reading a
check's JSON file, the project's config, splitting a Markdown text into its sections, reading one
issue from the work tracker (through platform_adapter.py, or from an --issues-json file in tests),
git, and the one rule every check of a new need follows.

A new need: when the understanding reads "outcome": "new_need", nothing is fixed, so the test,
builder-input and scope checks have nothing to check. They write ok with the note
"new need: nothing fixed", but only after git shows that no test or code file changed since the
start head (anything outside .garura/ and .claude/ counts).

No judgment is made here. Python 3 standard library only.
"""

import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

NEW_NEED_NOTE = "new need: nothing fixed"
STM_PREFIX = ".garura/project/issues/"


class BadInput(Exception):
    """A missing file, a file that cannot be read, or a tool that is not installed (exit 2)."""


# --- output --------------------------------------------------------------------------------

def write_json(path, data):
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def read_json(path, what="file"):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise BadInput(f"the {what} {path} does not exist")
    except (OSError, ValueError) as exc:
        raise BadInput(f"the {what} {path} cannot be read: {exc}")


def read_text(path, what="file"):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        raise BadInput(f"the {what} {path} does not exist")
    except OSError as exc:
        raise BadInput(f"the {what} {path} cannot be read: {exc}")


def finish(out, report, script):
    """Write the check file, print one JSON line, and return the exit code (0 ok, 1 not ok)."""
    report.setdefault("problems", [])
    report["ok"] = bool(report.get("ok", not report["problems"])) and not report["problems"]
    if out:
        write_json(out, report)
    print(json.dumps({"script": script, "ok": report["ok"], "problems": len(report["problems"]),
                      "out": out}))
    return 0 if report["ok"] else 1


def bad_input(script, exc):
    print(json.dumps({"script": script, "ok": False, "error": str(exc)}))
    sys.stderr.write(f"{script}: {exc}\n")
    return 2


def sha256_text(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def sha256_bytes(data):
    return hashlib.sha256(data or b"").hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# --- config ---------------------------------------------------------------------------------

def load_config(path):
    """The project's config, read the way preflight.py reads it (no PyYAML)."""
    import preflight  # copied beside this file
    return preflight.parse_config(read_text(path, "config"))


def cfg_get(cfg, *keys, default=None):
    cur = cfg
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


def is_on(value, default=False):
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("on", "true", "yes", "1")


# --- Markdown sections ------------------------------------------------------------------------

KNOWN = ("goals", "limits", "expectations", "context guidance", "scope of work")
MD_HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
LABEL = re.compile(r"^\s*(?:\*\*)?([A-Za-z][A-Za-z ]*?)(?:\*\*)?\s*:\s*(?:\*\*)?\s*$")


def _known(name):
    n = (name or "").strip().rstrip(":").strip().strip("*").strip().lower()
    return n if n in KNOWN else None


def has_section(text, name):
    """Does the text hold a heading or a lone label ("Expectations:") with this known name?"""
    for line in (text or "").splitlines():
        md = MD_HEADING.match(line)
        if md and _known(md.group(2)) == name:
            return True
        lab = LABEL.match(line) if not md else None
        if lab and _known(lab.group(1)) == name:
            return True
    return False


WRONG_RESULT = re.compile(r"^\s{0,3}#{2}\s+Wrong result\s+(\d+)\b", re.I | re.M)


def wrong_results(text):
    """The numbers of the '## Wrong result <n>' headings of parts/tests.md, in order."""
    return [int(m.group(1)) for m in WRONG_RESULT.finditer(text or "")]


# --- the work tracker ----------------------------------------------------------------------------

def load_issues_json(path):
    """An offline stand-in for the tracker: {"issues": [{number, title, state, body}]} or
    {"<number>": {title, state, body}}."""
    data = read_json(path, "issues file")
    out = {}
    items = data.get("issues") if isinstance(data, dict) and "issues" in data else None
    if isinstance(items, list):
        for it in items:
            out[str(it.get("number"))] = it
    elif isinstance(data, dict):
        for k, v in data.items():
            out[str(k)] = dict(v, number=k)
    else:
        raise BadInput(f"the issues file {path} is not a list or a mapping of issues")
    return out


class Tracker:
    """Reads one issue at a time: from --issues-json, or from the tracker that config
    `trackers.work` names, through platform_adapter.py's view-issue verb."""

    def __init__(self, config_path, issues_json=None):
        self.config_path = config_path
        self.offline = load_issues_json(issues_json) if issues_json else None
        self.platform = self.owner = self.name = None
        if self.offline is None:
            cfg = load_config(config_path)
            work = cfg_get(cfg, "trackers", "work", default={}) or {}
            self.platform = work.get("platform") or cfg_get(cfg, "platform") or "github"
            self.owner, self.name = work.get("owner"), work.get("name")

    def _ref(self, number):
        # gh takes an issue's address in place of its number, so the issue is read from the
        # trackers.work repository whatever repository the folder is in.
        if self.platform == "github" and self.owner and self.name:
            return f"https://github.com/{self.owner}/{self.name}/issues/{number}"
        return str(number)

    def get(self, number):
        """{number, title, state: open|closed, body}; raises BadInput when it cannot be read."""
        if self.offline is not None:
            it = self.offline.get(str(number))
            if it is None:
                raise BadInput(f"the tracker has no issue #{number}")
            return {"number": str(number), "title": it.get("title") or "",
                    "state": str(it.get("state") or "open").lower(),
                    "body": it.get("body") or ""}
        import platform_adapter as pa  # copied beside this file
        res = pa.dispatch("view-issue", {"issue_number": self._ref(number), "_tree": False},
                          config_path=self.config_path, platform=self.platform)
        if res["exit_code"] != 0:
            raise BadInput(f"the tracker could not read #{number}: "
                           f"{(res['stderr'] or res['stdout']).strip()}")
        try:
            raw = json.loads(res["stdout"])
        except ValueError:
            raise BadInput(f"the tracker's answer for #{number} is not JSON")
        state = str(raw.get("state") or "").lower()
        state = "closed" if state.startswith("close") else "open"
        return {"number": str(number), "title": raw.get("title") or "", "state": state,
                "body": raw.get("body") if raw.get("body") is not None
                else (raw.get("description") or "")}


# --- git -----------------------------------------------------------------------------------------

def git(repo, *args, strip=True, raw=False):
    try:
        proc = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=not raw,
                              timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    if raw:
        return proc.stdout
    return proc.stdout.strip() if strip else proc.stdout


def head_of(repo):
    return git(repo, "rev-parse", "HEAD")


def changed_since(repo, start_head=None, skip_prefixes=(STM_PREFIX,)):
    """{repo path: A|M|D} changed in the working tree since start_head (HEAD when none is
    given), untracked files included, leaving out every path under skip_prefixes."""
    base = start_head or "HEAD"
    diff = git(repo, "diff", "--name-status", "--no-renames", base)
    others = git(repo, "ls-files", "--others", "--exclude-standard")
    if diff is None or others is None:
        raise BadInput(f"git cannot compare {repo} with {base}")
    out = {}
    for line in diff.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            code = parts[0].strip()[:1]
            out[parts[-1].strip()] = code if code in ("A", "D") else "M"
    for line in others.splitlines():
        if line.strip():
            out[line.strip()] = "A"
    return {p: s for p, s in out.items()
            if not any(p.startswith(pre) for pre in skip_prefixes)}


# --- a new need ----------------------------------------------------------------------------------

def outcome_of(understanding_path):
    """The understanding's outcome: fix or new_need. Raises BadInput on anything else."""
    u = read_json(understanding_path, "understanding")
    outcome = u.get("outcome")
    if outcome not in ("fix", "new_need"):
        raise BadInput(f"the understanding {understanding_path} has outcome {outcome!r}; "
                       f"it must be fix or new_need")
    return outcome


def new_need_report(repo, start_head):
    """The report of a check that has nothing to check: ok only when no test or code file
    changed since the start head."""
    changed = changed_since(repo, start_head, skip_prefixes=(".garura/", ".claude/"))
    problems = [f"The understanding names a new need, yet {p} changed since the start head; "
                f"a new need fixes nothing." for p in sorted(changed)]
    return {"outcome": "new_need", "note": NEW_NEED_NOTE, "start_head": start_head or "HEAD",
            "changed": sorted(changed), "problems": problems}
