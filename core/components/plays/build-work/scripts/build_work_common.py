#!/usr/bin/env python3
"""
build_work_common.py — the small pieces the /build-work scripts share. Not run on its own.

It holds: loading the plan tool by its path, finding a node in the plan files, splitting an
issue's body into its sections (Goals, Limits, Expectations, Context guidance), reading one
issue from the work tracker (through platform_adapter.py, or from an --issues-json file in
tests), the names no builder may see, and writing a check's JSON file.

No judgment is made here. Python 3 standard library only; the plan tool itself needs PyYAML.
"""

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

DEFAULT_PLAN_TOOL = os.path.join(".garura", "core", "tools", "plan", "plan.py")

# The statuses the plan tool knows, used when no --template is given (the plan-view template's
# settings; only what load_plans reads).
DEFAULT_TEMPLATE = {
    "statuses": [{"name": n} for n in
                 ("Not Started", "In Progress", "Now", "Blocked", "Done", "Dropped")],
    "list": {"plan_statuses": ["Not Started", "In Progress", "Paused", "Done", "Dropped"],
             "directions": {1: "", 2: "", 3: ""}},
}
DEFAULT_TEMPLATE["by_name"] = {s["name"]: s for s in DEFAULT_TEMPLATE["statuses"]}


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


def sha256_text(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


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


# --- the plan tool ----------------------------------------------------------------------------

def load_plan_tool(path):
    if not os.path.isfile(path):
        raise BadInput(f"the plan tool is not installed at {path}; run the install, "
                       f"or pass --plan-tool")
    spec = importlib.util.spec_from_file_location("build_work_plan_tool", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as exc:  # e.g. PyYAML missing
        raise BadInput(f"the plan tool at {path} cannot be loaded: {exc}")
    return module


def load_plans(plan_tool_path, plans_dir, template_path=None):
    tool = load_plan_tool(plan_tool_path)
    if not os.path.isdir(plans_dir):
        raise BadInput(f"the plans folder {plans_dir} does not exist")
    try:
        template = tool.load_template(template_path) if template_path else DEFAULT_TEMPLATE
        return tool, tool.load_plans(plans_dir, template)
    except tool.BadInput as exc:
        raise BadInput(str(exc))


def plan_file_of(plans_dir, plan_id):
    return os.path.join(plans_dir, f"{plan_id}.yaml")


def find_nodes(tool, plans, item_id):
    """Every (plan, node, parent_id) whose node's issue is item_id."""
    hits = []
    for plan in plans:
        def visit(nodes, parent):
            for node in nodes or []:
                if str(node.get("issue")) == str(item_id):
                    hits.append((plan, node, parent))
                visit(node.get("children"), str(node.get("issue")))
        visit(plan.get("tree"), None)
    return hits


def pick_node(hits):
    """The one node the ID names; a node only held by another plan's epic gives way."""
    if not hits:
        return None, None
    own = [h for h in hits if not h[1].get("held_by")]
    pool = own or hits
    if len(pool) > 1:
        names = ", ".join(f"plan {h[0].get('id')}" for h in pool)
        return None, f"#{hits[0][1].get('issue')} is in more than one plan ({names})"
    return pool[0], None


def ancestors(plan, item_id):
    """The nodes above item_id in the plan's tree, the top one first."""
    def visit(nodes, above):
        for node in nodes or []:
            if str(node.get("issue")) == str(item_id):
                return above
            found = visit(node.get("children"), above + [node])
            if found is not None:
                return found
        return None
    return visit(plan.get("tree"), []) or []


def subtree(node, parent):
    """The node and every node under it, each as (node, parent_id), in plan order."""
    out = [(node, parent)]
    for child in node.get("children") or []:
        out += subtree(child, str(node.get("issue")))
    return out


# --- an issue's body, split into its sections ----------------------------------------------------

KNOWN = ("goals", "limits", "expectations", "context guidance", "scope of work")
MD_HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
LABEL = re.compile(r"^\s*(?:\*\*)?([A-Za-z][A-Za-z ]*?)(?:\*\*)?\s*:\s*(?:\*\*)?\s*$")


def _known(name):
    n = (name or "").strip().rstrip(":").strip().strip("*").strip().lower()
    return n if n in KNOWN else None


def split_sections(body):
    """The body as a list of sections: {name (a KNOWN name or None), level, lines}.

    A section starts at a Markdown heading (any level) or at a line that is only a known name
    and a colon ("Goals:"), read without regard to case. A heading's section ends at the next
    heading of the same or a higher level, or at a known label; a label's section ends at the
    next heading or known label.
    """
    sections = [{"name": None, "level": 0, "lines": []}]
    for line in (body or "").splitlines():
        md = MD_HEADING.match(line)
        lab = LABEL.match(line) if not md else None
        cur = sections[-1]
        if md:
            level = len(md.group(1))
            name = _known(md.group(2))
            inside = cur["name"] is not None and cur["level"] > 0 and level > cur["level"]
            if inside and name is None:
                cur["lines"].append(line)
                continue
            sections.append({"name": name, "level": level, "lines": [line]})
        elif lab and _known(lab.group(1)):
            sections.append({"name": _known(lab.group(1)), "level": -1, "lines": [line]})
        else:
            cur["lines"].append(line)
    return sections


def section_text(sections, name):
    return "\n".join("\n".join(s["lines"]) for s in sections if s["name"] == name).strip("\n")


def has_section(body, name):
    return any(s["name"] == name for s in split_sections(body))


def without_section(body, name):
    return "\n".join("\n".join(s["lines"]) for s in split_sections(body)
                     if s["name"] != name).strip("\n")


def bullets(text):
    return [re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", ln).strip()
            for ln in (text or "").splitlines()
            if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+\S", ln)]


def guidance_line(text, label):
    """The text after '<label>:' in a Context guidance section ('- Never read: x' → 'x')."""
    for ln in (text or "").splitlines():
        m = re.match(r"^\s*(?:[-*+]\s*)?(?:\*\*)?" + re.escape(label) + r"(?:\*\*)?\s*:\s*(.*)$",
                     ln, re.I)
        if m:
            return m.group(1).strip()
    return None


GHERKIN = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+)?(?:Given |When |Then |And |Scenario:|Feature:)")


def gherkin_lines(text):
    """The lines written as Gherkin steps; the same words inside a sentence do not count."""
    return [ln for ln in (text or "").splitlines() if GHERKIN.match(ln)]


# --- what no builder may see -----------------------------------------------------------------------

FORBIDDEN = [
    (re.compile(r"(^|[^A-Za-z0-9_-])evals/"), "the evals folder (evals/)"),
    (re.compile(r"failure-and-recovery", re.I), "the hidden file (failure-and-recovery)"),
    (re.compile(r"hidden file", re.I), "the hidden file"),
    (re.compile(r"(^|[^A-Za-z0-9_-])ice\.md\b", re.I), "an ICE page (ice.md)"),
    (re.compile(r"\beval\.[A-Za-z0-9_.-]+\.(?:feature\.)?md\b"), "an eval file"),
]


def forbidden_names(text):
    """The plain names of each forbidden thing the text names."""
    return [what for rx, what in FORBIDDEN if rx.search(text or "")]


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

def git(repo, *args, strip=True):
    try:
        proc = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                              timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() if strip else proc.stdout


def head_of(repo):
    return git(repo, "rev-parse", "HEAD")
