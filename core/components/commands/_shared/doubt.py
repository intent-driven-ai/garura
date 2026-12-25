#!/usr/bin/env python3
"""The doubt check on risky work: fresh eyes look for what is wrong with an approach before its code is written.

Usage (from the project's root; <I> is the issue's folder):
    python3 doubt.py brief --command build-work --issue-dir <I> --task <id> [--plan <specs>/plan.md]
    python3 doubt.py brief --command fix-work   --issue-dir <I>
    python3 doubt.py keep  --command build-work --issue-dir <I> --task <id>     (or fix-work, with no task)

Risky is a task, or the fix of a defect, that touches sign-in, permissions, secrets, payments, a deletion, a data
migration, a deploy, or anything git revert cannot undo. depth.py's words find it, and the command judges whether
the work really touches it. `checks.doubt-check` says how many times it is doubted: off (light), once (standard) or
twice (deep), each time by a new agent. How a command does it is in doubt-check.md beside this file.

brief   reads <T>/approach.md, which the role that does the work wrote (the builder of a task, the analyst of a defect), and writes the brief of the fresh-eyes-reviewer
        (agent_brief.py, job `doubt`): the approach, the contract, the pages of the features it covers and the
        request of doubt-request.md. <T> is <W>/task-<id> for a task and <W> for a defect. It refuses
          - an approach that is not three to five sentences, or a file that holds more than the two parts;
          - a contract that leaves out a criterion or a "Must never" line the task covers;
          - words that claim the approach is right: handing over the claim buys agreement;
          - words that tell of an earlier look: the second reviewer must not know what the first one found;
          - a second look before the answer of the first one is in <T>/doubt.md, and a look more than the setting gives.
        It prints the one sentence to start the agent with, and the effort.
keep    writes what the reviewer handed in (handoff.py) to <T>/doubt.md, or <T>/doubt-2.md after the second look: each
        finding in a line, worst first, or "I found no fault." The author reads it there, and nobody copies it by hand.

Other scripts ask `unanswered`: is this work risky, with no yes on record and no reason why its words do not mean it?
task_step.py (build-work) and check_scope.py (fix-work) stop there, at every value of `evidence`.

It prints one line of JSON. Exit 0 written, 1 refused, 2 when something cannot be read.

Python 3 with PyYAML.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agent_brief  # noqa: E402
import depth as depths  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import tasks as tasklist  # noqa: E402
import where as places_of  # noqa: E402

AGENT, JOB = "fresh-eyes-reviewer", "doubt"
LOOKS = {"off": 0, "once": 1, "twice": 2}
REQUEST = os.path.join(HERE, "doubt-request.md")
PARTS = ["approach", "contract"]
CLAIM = re.compile(r"(?i)\b(?:i|we) (?:think|believe|am sure|are sure|checked|know)\b|\bthis is (?:safe|right|correct|fine|the best)\b|"
                   r"\b(?:obviously|of course|trust me|no risk|risk-free|already (?:checked|approved|reviewed))\b")

EARLIER = re.compile(r"(?i)\b(?:first|last|earlier|previous|second) (?:look|doubt)\b|"
                     r"\bdoubt check\b|\breviewers? found\b")


def folder(work, task=None):
    return os.path.join(work, "task-%s" % task) if task else work


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def parts_of(text):
    """{heading: its body} of approach.md, in order."""
    out = {}
    for m in re.finditer(r"(?ms)^##\s+(.+?)\s*$\n(.*?)(?=^##\s|\Z)", text):
        out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def problems(text, covers=()):
    """What is wrong with approach.md, in plain words."""
    found = parts_of(text)
    if list(found) != PARTS:
        return ["it holds two parts and nothing else: ## Approach and ## Contract"]
    out = []
    sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`\"'(])", found["approach"]) if s.strip()]
    if not 3 <= len(sentences) <= 5:
        out.append("the approach is three to five sentences, and it has %d" % len(sentences))
    claim = CLAIM.search(found["approach"] + "\n" + found["contract"])
    if claim:
        out.append("\"%s\" says the approach is right; say what will be done and leave that to the reviewer" % claim.group(0))
    told = EARLIER.search(found["approach"] + "\n" + found["contract"])
    if told:
        out.append("\"%s\" tells of an earlier look; write the approach as it is now, and nothing of how it came to be" % told.group(0))
    if not re.search(r"(?m)^\s*[-*]\s+\S", found["contract"]):
        out.append("the contract has no line that the approach must meet")
    out += ["the contract leaves out %s, which the task covers" % i for i in covers if i not in found["contract"]]
    return out


def block_of(plan, task):
    block = next((b for b in tasklist.parse_plan(tasklist.read(plan))["blocks"] if b["id"] == str(task)), None)
    if block is None:
        raise agent_brief.BadLimits("%s holds no block for task %s" % (plan, task))
    return block


def pages_of(root, ids):
    """The pages of the features some criteria belong to."""
    product = places.path("product", root)
    text = rollback.read(root, product + "/_index.yaml") or ""
    index = agent_brief.yaml.safe_load(text)
    features = (index.get("features") if isinstance(index, dict) else None) or []
    wanted = {i.split("/")[0] for i in ids}
    return [os.path.join(product, f["page"]) for f in features
            if isinstance(f, dict) and f.get("id") in wanted and f.get("page") and os.path.exists(os.path.join(root, product, f["page"]))]


def rounds(work, task):
    """The briefs of this run's doubt on this work, oldest first."""
    started = (read_json(os.path.join(work, "run.json")) or {}).get("started") or 0
    out, where = [], agent_brief.folder_of(work)
    for name in sorted(os.listdir(where)) if os.path.isdir(where) else []:
        path = os.path.join(where, name)
        label = read_json(path) if name.endswith(".json") and os.path.getmtime(path) >= started else None
        if label and (label.get("job"), label.get("task")) == (JOB, str(task) if task else None):
            out.append(label)
    return sorted(out, key=lambda b: b["round"])


def brief(command, issue_dir, task=None, plan=None, root="."):
    work = places_of.mine(os.path.join(places.path("context", root, issue_dir=issue_dir.rstrip("/")), command), root)
    plan = plan or os.path.join(root, tasklist.plan_of(root, issue_dir=issue_dir.rstrip("/")))
    path = os.path.join(folder(work, task), "approach.md")
    text = tasklist.read(path)
    covers = block_of(plan, task)["covers"] if task else []
    if not task:  # a defect breaks one line of one feature, which the analysis names
        feature = (read_json(os.path.join(work, "analysis.json")) or {}).get("feature") or {}
        covers_pages = pages_of(root, [str(feature.get("id"))])
    else:
        covers_pages = pages_of(root, covers)
    wrong = problems(text, covers)
    before = rounds(work, task)
    most = looks(agent_brief.decision_of(work), task)
    if most and len(before) >= most:
        wrong.append("the approach was doubted %s, and that is the most: show the person what is left" % ("once" if most == 1 else "twice"))
    elif before and not os.path.isfile(os.path.join(folder(work, task), "doubt.md")):
        wrong.append("what the first look found is not in %s: save its answer and class each finding first" % os.path.join(folder(work, task), "doubt.md"))
    if wrong:
        return {"ok": False, "problems": wrong, "plain": "No doubt was asked for: %s." % "; ".join(wrong)}
    args = argparse.Namespace(agent=AGENT, job=JOB, run=work, input=["a feature it touches=%s" % p for p in covers_pages],
                              text=[path, REQUEST], say=None, plain=None, task=task, plan=plan, base=None, limits=agent_brief.LIMITS,
                              manifest=None)
    out = agent_brief.write_brief(args, root)
    return dict(out, round=len(before) + 1) if out["ok"] else out


# --- what the other scripts ask -------------------------------------------------------------------

def looks(decided, task=None):
    """How many times the approach to this work is doubted."""
    return LOOKS[depths.value(decided, depths.DOUBT, task) if task else depths.now(decided, depths.DOUBT)]


def answers(work, decided, task=None):
    """The files the answers of the doubt are in."""
    return ["doubt.md", "doubt-2.md"][:looks(decided, task)]


def unanswered(work, words, decided, task=None, why=None):
    """Why risky work cannot end yet, in plain words, or None. `words` are the ones of depth.py that mark it;
    `why` says why they do not mean it here, and is kept beside the work."""
    if not looks(decided, task) or not words:
        return None
    where = folder(work, task)
    if (read_json(os.path.join(where, "answer.json")) or {}).get("words"):
        return None
    if why and why.strip():
        os.makedirs(where, exist_ok=True)
        with open(os.path.join(where, "risk.json"), "w", encoding="utf-8") as fh:
            json.dump({"touches": False, "words": words, "why": why.strip()}, fh)
            fh.write("\n")
        return None
    return ("%s names %s, and no one said yes to its approach. Do the doubt check and ask the person, or, when it does not really "
            "touch such a thing, say why with --not-risky \"<why>\"" % (
                "task %s" % task if task else "the fix", ", ".join("\"%s\"" % w for w in words)))


def keep(command, issue_dir, task=None, root="."):
    """Write the last look's answer, as the reviewer handed it in, where the author and the scripts read it."""
    work = places_of.mine(os.path.join(places.path("context", root, issue_dir=issue_dir.rstrip("/")), command), root)
    looked = rounds(work, task)
    handed = [read_json(p) for p in glob.glob(os.path.join(work, "handed-in", AGENT + "-*.json"))]
    handed = sorted([h for h in handed if h and h.get("job") == JOB], key=lambda h: h.get("at") or 0)
    if not looked or not handed:
        return {"ok": False, "plain": "No look was handed in yet: start the reviewer with its brief, and run this when it ended."}
    name = "doubt.md" if len(looked) == 1 else "doubt-2.md"
    lines = ["- %s: %s (%s)" % (f["where"], f["what"], f["breaks"]) for f in handed[-1].get("findings") or []]
    path = os.path.join(folder(work, task), name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines or ["I found no fault."]) + "\n")
    return {"ok": True, "kept": path, "findings": len(lines)}


def main(argv=None):
    p = argparse.ArgumentParser(description="Ask fresh eyes to doubt the approach to risky work.")
    p.add_argument("do", choices=("brief", "keep"))
    p.add_argument("--command", required=True, choices=("build-work", "fix-work"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--task")
    p.add_argument("--plan")
    a = p.parse_args(argv)
    try:
        if a.command == "build-work" and not a.task:
            raise agent_brief.BadLimits("name the task with --task <id>")
        result = keep(a.command, a.issue_dir, a.task) if a.do == "keep" else brief(a.command, a.issue_dir, a.task, a.plan)
    except (agent_brief.BadLimits, depths.BadDepth, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
