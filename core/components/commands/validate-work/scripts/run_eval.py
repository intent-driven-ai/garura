#!/usr/bin/env python3
"""Run the hidden eval of an issue with no agent and no score (validate-work, the functional lens).

Usage:
    run_eval.py names --eval <evidence>/eval [--out <W>/names-asked.json]
    run_eval.py run   --eval <evidence>/eval [--steps steps-command-line.yaml ...] [--issue-dir <I>]
                      --project . [--names names.yaml] [--timeout 120] [--in-place] [--out result.json]
                      [--depth-file <W>/depth.json]

`names` lists every [name] the eval files use, with the line under `## Names` that says what it
stands for, so the test engineer can write the names map (a name -> a literal value, or, for a
`{name} is set up` step, the shell command that sets it up). With --out it writes them to that file too: the
names and what each stands for, never a step or an expected value.

The step library: each --steps named; with none, the copies shape-work kept beside the eval
(<eval>/steps-<kind>.yaml); with none there either, the script asks the context tool for the command-line library
(--issue-dir), as a script may. No part of the command names it.

`run` parses each `<feature-id>.feature` file of the eval folder (the shape is the eval feature
template: a tag line in backticks above each `## Scenario:`, steps that start with `* `, and the
sections Names, Untestable and Lines covered). For each scenario it:
  - lists it as untestable, and never runs it, when its tags hold `@untestable`            (S3)
  - else runs the Background steps and then its own, in a fresh copy of the project       (S13)
  - matches each step to exactly one sentence of the step library of the file's surface kind;
    a step that matches none, or more than one, fails the scenario and is never run       (S2)
  - does the step through the runner's action for that library step; a kind or a step with no
    action fails the scenario; a [name] with no value in the names map fails it
The lens passes only when every scenario passes and none is untestable (S1). A failing scenario
records its criterion ids, the page line it covers, and the failed step in plain words: the
library's description of the step and what was seen, never the expected value (S8).

With --depth-file, a feature whose checks.hidden-tests is must-never runs the scenarios of its "Must never"
lines only (S16). The others are listed under "left_out", and the reason of the verdict says how many,
so a light pass never reads as a full one.

It prints one JSON object (and writes it to --out): verdict pass | fail | incomplete | skipped.
Exit 0 on pass, 1 on fail or incomplete, 2 when the eval cannot be read at all.
Python 3 and PyYAML, like the rest of Garura's scripts.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import yaml
except ImportError:  # pragma: no cover - reported, not a crash
    print(json.dumps({"ok": False, "verdict": "skipped", "reason": "PyYAML is not installed: pip install pyyaml"}))
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import depth as depths  # noqa: E402
import gather  # noqa: E402  (the context tool, which a command's script may ask)
import issue_id  # noqa: E402
import tasks as tasklist  # noqa: E402
import where  # noqa: E402

TAG_LINE = re.compile(r"^`(@[\w-]+(?:\s+@[\w-]+)*)`\s*$")
SCENARIO_HEAD = re.compile(r"^##\s+Scenario\s*:\s*(.*)$", re.I)
FEATURE_HEAD = re.compile(r"^#\s+Feature\s*:\s*(.*)$", re.I)
KIND_LINE = re.compile(r"Surface kind:\s*([\w -]+?)\s*\.?\s*$", re.I)
STEP = re.compile(r"^\*\s+(Given|When|Then|And|But)\s+(.*)$")
VALUE = r'(?:"[^"]*"|\[[^\]]+\])'
OUTPUT_TAIL = 300


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


# --- the eval file -----------------------------------------------------------------------------

def parse_eval(text):
    """The feature, its kind, Background, scenarios, Names, Untestable and Lines covered."""
    out = {"feature": "", "kind": "", "background": [], "scenarios": [], "names": {},
           "untestable": {}, "covered": {}}
    pending, current, part = [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        fm = FEATURE_HEAD.match(line)
        if fm:
            out["feature"] = fm.group(1).strip()
            continue
        km = KIND_LINE.search(line)
        if km and not out["kind"]:
            out["kind"] = km.group(1).strip().lower()
        tag = TAG_LINE.match(line)
        if tag:
            pending = tag.group(1).split()
            continue
        sm = SCENARIO_HEAD.match(line)
        if sm:
            current = {"title": sm.group(1).strip(), "tags": pending, "steps": []}
            out["scenarios"].append(current)
            pending, part = [], "scenario"
            continue
        if line.startswith("## "):
            title = line[3:].strip().lower().rstrip(":")
            current = None
            part = title if title in ("background", "names", "untestable", "lines covered") else "other"
            continue
        if line.startswith("* ") and part == "background":
            out["background"].append(line)
        elif line.startswith("* ") and part == "scenario" and current is not None:
            current["steps"].append(line)
        elif part == "names":
            m = re.match(r"^[-*]\s+`\[([^\]]+)\]`\s*:?\s*(.*)$", line)
            if m:
                out["names"][m.group(1)] = m.group(2).strip()
        elif part in ("untestable", "lines covered"):
            m = re.match(r"^[-*]\s+`(@[\w-]+)`\s*:?\s*(.*)$", line)
            if m:
                out["untestable" if part == "untestable" else "covered"][m.group(1)] = m.group(2).strip()
    return out


def feature_id(path, parsed):
    head = parsed["feature"].split(" — ")[0].split(" - ")[0].strip()
    return head or os.path.basename(path).split(".feature")[0]


def criterion_ids(fid, tags):
    return ["%s/%s" % (fid, t[1:]) for t in tags if re.match(r"^@(criterion|never)-\d+$", t)]


# --- the step library --------------------------------------------------------------------------

def load_libraries(paths):
    libs = {}
    for path in paths or []:
        lib = yaml.safe_load(read(path)) or {}
        steps = []
        for s in lib.get("steps") or []:
            pat = re.escape(s["text"])
            pat = pat.replace(re.escape("{value}"), "(%s)" % VALUE)
            pat = pat.replace(re.escape("{name}"), r"(\[[^\]]+\])").replace(re.escape("{n}"), r"(\d+)")
            steps.append({"id": s["id"], "keyword": s["keyword"], "does": s.get("does", ""),
                          "re": re.compile("^%s$" % pat)})
        libs[str(lib.get("kind", "")).lower()] = steps
    return libs


def match_step(library, keyword, sentence):
    """The one library step this sentence is, with its arguments; None and why when it is not one."""
    hits = [(s, s["re"].match(sentence)) for s in library if s["keyword"] == keyword]
    hits = [(s, m) for s, m in hits if m]
    if len(hits) != 1:
        return None, ("matches no sentence of the step library" if not hits
                      else "matches more than one sentence of the step library")
    return hits[0], None


# --- the command-line runner -------------------------------------------------------------------

class Failure(Exception):
    """A step that did not pass; the message is what was seen, never the expected value."""


class CommandLine:
    """Does each step of the command-line library in one project folder."""

    def __init__(self, root, names, timeout):
        self.root, self.names, self.timeout = root, names, timeout
        self.last = None

    def value(self, token):
        if token.startswith('"'):
            return token[1:-1]
        name = token[1:-1]
        if name not in self.names:
            raise Failure("the name [%s] has no value in the names map" % name)
        return str(self.names[name])

    def path(self, token):
        return os.path.join(self.root, self.value(token))

    def shell(self, command, answers=None):
        try:
            done = subprocess.run(command, shell=True, cwd=self.root, capture_output=True, text=True,
                                  input=("\n".join(answers) + "\n") if answers else None,
                                  timeout=self.timeout)
        except subprocess.TimeoutExpired:
            raise Failure("the command did not end within %s seconds" % self.timeout)
        return done.returncode, (done.stdout or "") + (done.stderr or "")

    def need_last(self):
        if self.last is None:
            raise Failure("no command had run before this check")
        return self.last

    def field(self, token, dotted):
        path = self.path(token)
        if not os.path.isfile(path):
            raise Failure("the file is not there")
        try:
            data = yaml.safe_load(read(path))
        except yaml.YAMLError:
            raise Failure("the file is not JSON or YAML")
        for part in self.value(dotted).split("."):
            if isinstance(data, list) and part.isdigit() and int(part) < len(data):
                data = data[int(part)]
            elif isinstance(data, dict) and part in data:
                data = data[part]
            else:
                raise Failure("the field is not in the file")
        return data

    def do(self, step_id, args):
        a = list(args)
        if step_id == "setup":
            code, out = self.shell(self.value(a[0]))
            if code != 0:
                raise Failure("the setup ended with exit code %d: %s" % (code, tail(out)))
        elif step_id == "file-holds":
            path = self.path(a[0])
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.value(a[1]))
        elif step_id == "run":
            self.last = self.shell(self.value(a[0]))
        elif step_id == "run-answer":
            self.last = self.shell(self.value(a[0]), self.value(a[1]).split(" | "))
        elif step_id == "exit-code":
            code = self.need_last()[0]
            if code != int(a[0]):
                raise Failure("the exit code was %d" % code)
        elif step_id in ("output-has", "output-lacks"):
            out = self.need_last()[1]
            if (self.value(a[0]) in out) != (step_id == "output-has"):
                raise Failure("the output was: %s" % tail(out))
        elif step_id in ("file-exists", "file-missing"):
            if os.path.exists(self.path(a[0])) != (step_id == "file-exists"):
                raise Failure("the file %s" % ("is not there" if step_id == "file-exists" else "is there"))
        elif step_id in ("file-has", "file-lacks"):
            path = self.path(a[0])
            if not os.path.isfile(path):
                raise Failure("the file is not there")
            if (self.value(a[1]) in read(path)) != (step_id == "file-has"):
                raise Failure("the file's text did not meet the check")
        elif step_id == "field-equals":
            got = self.field(a[0], a[1])
            text = got if isinstance(got, str) else json.dumps(got)
            if text != self.value(a[2]):
                raise Failure("the field holds %s" % text[:OUTPUT_TAIL])
        elif step_id == "field-count":
            got = self.field(a[0], a[1])
            if not isinstance(got, list):
                raise Failure("the field is not a list")
            if len(got) != int(a[2]):
                raise Failure("the field holds %d items" % len(got))
        elif step_id == "folder-count":
            folder = self.path(a[0])
            if not os.path.isdir(folder):
                raise Failure("the folder is not there")
            count = len([f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))])
            if count != int(a[1]):
                raise Failure("the folder holds %d files" % count)
        else:
            raise Failure("the runner has no action for the library step %s" % step_id)


RUNNERS = {"command-line": CommandLine}


def tail(text):
    text = " ".join((text or "").split())
    return text if len(text) <= OUTPUT_TAIL else "..." + text[-OUTPUT_TAIL:]


# --- running -----------------------------------------------------------------------------------

def run_scenario(steps, library, runner):
    """None when every step passes, else the failed step: its number, plain words and what was seen."""
    keyword = None
    for n, raw in enumerate(steps, 1):
        m = STEP.match(raw)
        base = {"n": n, "of": len(steps), "text": raw[2:]}
        if not m:
            return dict(base, kind="not-in-library", plain="the step does not start with Given, When, Then, And or But",
                        seen="it was not run")
        keyword = keyword if m.group(1) in ("And", "But") else m.group(1)
        if keyword is None:
            return dict(base, kind="not-in-library", plain="the step starts with And or But and has no step before it",
                        seen="it was not run")
        hit, why = match_step(library, keyword, m.group(2))
        if not hit:
            return dict(base, kind="not-in-library", plain="the step %s" % why, seen="it was not run")
        step, found = hit
        try:
            runner.do(step["id"], found.groups())
        except Failure as exc:
            return dict(base, kind="failed", step_id=step["id"], plain=step["does"], seen=str(exc))
    return None


def fresh_copy(project):
    """A copy of the project for one scenario, without git's folder and the issues' folders."""
    root = os.path.abspath(project)

    def ignore(folder, names):
        here = os.path.abspath(folder)
        if here == root:
            return [n for n in names if n == ".git"]
        if here == os.path.join(root, ".garura", "project"):
            return [n for n in names if n == "issues"]
        return []
    target = tempfile.mkdtemp(prefix="validate-work-")
    shutil.rmtree(target)
    shutil.copytree(root, target, symlinks=True, ignore=ignore)
    return target


def project_of(args):
    """The folder that is run: --project in one folder; with the code in a repository of its own its copy, or what landed."""
    if where.setting(args.home or "."):
        where.folders(args, landed=True)
        return args.repo
    return args.project


def of_repository(args, files):
    """The eval files of the features the plan gives this repository; all of them where there is one repository."""
    place = getattr(args, "place", None)
    if not place or not place.apart or len(where.parts(place.home, place.issue_dir)) < 2:
        return files
    plan, _ = tasklist.of_place(place)
    ours = {i.split("/")[0] for b in tasklist.parse_plan(plan)["blocks"] for i in b["covers"]} if plan else set()
    return [f for f in files if f[:-len(".feature")] in ours]


LIBRARY = "standards/schemas/eval/steps-command-line.yaml"  # the data the runner matches steps against


def libraries(args):
    """The step libraries of this run: those named, else those kept beside the eval, else the one the context holds."""
    if args.steps:
        return args.steps
    kept = sorted(os.path.join(args.eval, n) for n in os.listdir(args.eval) if re.match(r"steps-[\w-]+\.ya?ml$", n)) if os.path.isdir(args.eval) else []
    if kept or not getattr(args, "issue_dir", None):
        return kept
    name = os.path.basename(os.path.normpath(args.issue_dir))
    got = gather.ask(args.home or args.project, "gather", dict({"for_command": "validate-work", "pages": [
        {"page": LIBRARY, "for": ["validate-work"], "why": "the sentences an eval step may use", "must": True}]},
        **({"issue": issue_id.of_folder(name)} if issue_id.of_folder(name) else {})))
    if got.get("missing"):
        return []
    home = args.home or args.project
    return [os.path.join(home, gather.copy_of(where.mine(os.path.join(args.issue_dir, "context", "validate-work"), home), LIBRARY))]


def run(args):
    eval_dir = args.eval
    files = sorted(f for f in os.listdir(eval_dir) if f.endswith(".feature")) if os.path.isdir(eval_dir) else []
    if not files:
        return {"ok": False, "verdict": "skipped", "reason": "this issue has no hidden eval; /shape-work writes it",
                "scenarios": [], "untestable": [], "counts": {}}, 1
    planned, files = files, of_repository(args, files)
    if not files:
        return {"ok": False, "verdict": "skipped", "reason": "the plan gives %s none of the %d features with a hidden eval" % (args.place.repository, len(planned)),
                "scenarios": [], "untestable": [], "counts": {}}, 1
    libs = load_libraries(libraries(args))
    names = {}
    if args.names and os.path.isfile(args.names):
        names = yaml.safe_load(read(args.names)) or {}
    scenarios, untestable, left_out = [], [], []
    decided = depths.load(args.depth_file)
    for name in files:
        path = os.path.join(eval_dir, name)
        parsed = parse_eval(read(path))
        fid = feature_id(path, parsed)
        listed = set()
        only_never = depths.value(decided, "checks.hidden-tests", fid) == "must-never"
        for sc in parsed["scenarios"]:
            ids = criterion_ids(fid, sc["tags"])
            if only_never and ids and not any("/never-" in i for i in ids):
                left_out += ids
                listed.update(sc["tags"])
                continue
            rec = {"feature": fid, "title": sc["title"], "criteria": ids,
                   "lines": [parsed["covered"].get(t, "") for t in sc["tags"] if t in parsed["covered"]]}
            if "@untestable" in sc["tags"]:
                reasons = [parsed["untestable"].get(t, "") for t in sc["tags"] if parsed["untestable"].get(t)]
                rec.update(status="untestable", reason="; ".join(reasons) or "marked @untestable with no reason")
                scenarios.append(rec)
                untestable.extend({"id": i, "reason": rec["reason"]} for i in ids)
                listed.update(sc["tags"])
                continue
            listed.update(sc["tags"])
            library = libs.get(parsed["kind"])
            runner_cls = RUNNERS.get(parsed["kind"])
            if library is None or runner_cls is None:
                what = "no step library" if library is None else "no runner"
                rec.update(status="failed", failed_step={
                    "n": 0, "of": len(sc["steps"]), "kind": "no-runner", "text": "",
                    "plain": "there is %s for the surface kind %r" % (what, parsed["kind"] or "unnamed"),
                    "seen": "the scenario was not run"})
                scenarios.append(rec)
                continue
            root = args.project if args.in_place else fresh_copy(args.project)
            try:
                failed = run_scenario(parsed["background"] + sc["steps"], library,
                                      runner_cls(root, names, args.timeout))
            finally:
                if not args.in_place:
                    shutil.rmtree(root, ignore_errors=True)
            rec.update(status="failed" if failed else "passed")
            if failed:
                rec["failed_step"] = failed
            scenarios.append(rec)
        for tag, reason in parsed["untestable"].items():
            if only_never and tag.startswith("@criterion"):
                left_out.append("%s/%s" % (fid, tag[1:]))
            elif tag not in listed:
                untestable.append({"id": "%s/%s" % (fid, tag[1:]), "reason": reason or "no reason given"})
                scenarios.append({"feature": fid, "title": "(no scenario)", "criteria": ["%s/%s" % (fid, tag[1:])],
                                  "lines": [parsed["covered"].get(tag, "")], "status": "untestable",
                                  "reason": reason or "no reason given"})
    counts = {s: sum(1 for x in scenarios if x["status"] == s) for s in ("passed", "failed", "untestable")}
    if counts["failed"]:
        verdict, reason = "fail", "%d of %d scenarios failed" % (counts["failed"], len(scenarios))
    elif counts["untestable"]:
        verdict, reason = "incomplete", "every scenario that ran passed, and %d could not be run" % counts["untestable"]
    else:
        verdict, reason = "pass", "all %d scenarios passed" % counts["passed"]
    short = [f[:-8] for f in files if depths.value(decided, "checks.hidden-tests", f[:-8]) == "must-never"]
    if short:
        reason += "; only the \"Must never\" lines of %d of %d features were checked (checks.hidden-tests is must-never for them)" % (
            len(short), len(files))
    return {"ok": verdict == "pass", "verdict": verdict, "reason": reason, "files": len(files),
            "scenarios": scenarios, "untestable": untestable, "left_out": left_out, "counts": counts}, 0 if verdict == "pass" else 1


def names_used(eval_dir):
    out = {}
    for name in sorted(os.listdir(eval_dir)) if os.path.isdir(eval_dir) else []:
        if not name.endswith(".feature"):
            continue
        parsed = parse_eval(read(os.path.join(eval_dir, name)))
        steps = parsed["background"] + [s for sc in parsed["scenarios"] for s in sc["steps"]]
        for st in steps:
            for n in re.findall(r"\[([^\]]+)\]", st):
                out.setdefault(n, parsed["names"].get(n, ""))
    return out


def main(argv):
    p = argparse.ArgumentParser(description="Run the hidden eval with no agent and no score.")
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("names")
    n.add_argument("--eval", required=True)
    n.add_argument("--out")
    r = sub.add_parser("run")
    r.add_argument("--eval", required=True)
    r.add_argument("--steps", action="append", default=[])
    r.add_argument("--project", default=".")
    r.add_argument("--names")
    r.add_argument("--timeout", type=int, default=120)
    r.add_argument("--in-place", action="store_true")
    r.add_argument("--out")
    r.add_argument("--depth-file")
    where.arguments(r)
    args = p.parse_args(argv)
    if args.cmd == "names":
        said = {"ok": True, "names": names_used(args.eval)}
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(said, fh, indent=1)
        print(json.dumps(said))
        return 0
    try:
        args.project = project_of(args)
        result, code = run(args)
    except (where.Stop, where.settings.BadSetting) as exc:
        result, code = {"ok": False, "verdict": "skipped", "reason": str(exc)}, 2
    except (OSError, yaml.YAMLError, KeyError, depths.BadDepth, gather.BadGather) as exc:
        result, code = {"ok": False, "verdict": "skipped", "reason": "the eval could not be read: %s" % exc}, 2
    text = json.dumps(result, indent=1)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
