#!/usr/bin/env python3
"""The hidden eval of shape-work: who writes it, from what, and what happens when its check fails (S8, S9, S18, S22).

    hidden_eval.py start --issue-dir <I>     after the plan passed its check and its review: the line to start the eval engineer with
    hidden_eval.py next  --issue-dir <I>     after the eval engineer ended: what comes next

The eval is written by its own role, the eval engineer, from the feature pages and the design only. It never sees the plan,
and the delivery lead never sees the eval (agent_limits.yaml). What passes between them goes through this script, never through
the command or the lead:

start   with checks.hidden-tests off, as at light, `go-on`: no eval is written, also for what is risky, and nobody is started.
        Else it copies each step library the context holds (standards/schemas/eval/*.yaml) into <eval>/libraries/, writes the ids
        each planned feature must cover to <W>/to-eval-engineer-criteria.json (the features the plan's Features line names, and
        which of them get their "Must never" lines only), and writes the brief. It prints `start` with the `agent`, the `prompt`,
        the `model` (models.eval-engineer-design, opus when the config names none) and the `effort`.
next    reads what the eval engineer handed in (handoff.py hand-in), keeps its points for a person with the issue's questions, so
        they reach the last page and no other role, and runs the eval's check (check_task_plan.py check-eval). It prints `go-on`
        when the check passes; `start` with every error at once for one new eval engineer, once in a run; and `stop` with what
        fails after that round, or when the eval engineer could not work.

Each prints one line of JSON. Python 3 with PyYAML.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import check_task_plan as ctp  # noqa: E402
import depth as depths  # noqa: E402
import gather  # noqa: E402
import handoff  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402

ROLE, JOB, COMMAND = "eval-engineer", "eval", "shape-work"
TRIES = 1
LIBRARIES = "**/standards/schemas/eval/*.yaml"  # a project tier names its folder first (core/context/...)
TASK = ("Write the hidden eval of each planned feature, one `<feature-id>.feature` file in the eval folder: one scenario for each id the file "
        "of ids names (for a feature listed under `must_never_only`, each \"Must never\" id only), or an Untestable line with its reason. "
        "The step libraries you may use are in the eval folder's `libraries/`; copy the one you use beside the eval files, as it is.\n\n"
        "What you need to know covers at least:\n\n- the rule every eval file meets\n- the shape of one eval file\n\n"
        "When only a person can clear an Untestable line, put it in `ask` as a question for the product owner, with the answer you propose. "
        "Hand in `done` with `notes` for whoever runs the eval.")


def run_of(issue_dir, manifest=None):
    return run_check.Run(COMMAND, issue_dir, manifest=manifest)


def check_line(run):
    """The eval's check as the eval engineer types it from the project's root."""
    full, root = os.path.realpath(os.path.join(HERE, "check_task_plan.py")), os.path.realpath(run.root) + os.sep
    shown = full[len(root):] if full.startswith(root) else ".claude/skills/%s/scripts/check_task_plan.py" % COMMAND
    return "python3 %s check-eval --issue-dir %s" % (shown, run.dir)


def lay_libraries(run, eval_dir):
    """Copy every step library the context holds into <eval>/libraries/, the first tier that has a name winning. Returns the names."""
    issue = gather.issue_of(run)
    request = {"glob": LIBRARIES, "every_tier": True, **({"issue": issue} if issue is not None else {})}
    found, laid = gather.ask(run.root, "find", request)["matches"], []
    for m in found:
        name = os.path.basename(m["path"])
        if name in laid:
            continue
        said = gather.ask(run.root, "read", {"tier": m["tier"], "path": m["path"], **({"issue": issue} if issue is not None and m["tier"] == "short-term" else {})})
        path = os.path.join(run.root, eval_dir, "libraries", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(said["text"])
        laid.append(name)
    return laid


def brief(run, say):
    import agent_brief
    root = run.root
    product, design, ux, eval_dir = (places.path(w, root, issue_dir=run.dir) for w in ("product", "design", "ux", "eval"))
    inputs = ["the feature pages, with the capability pages beside them=" + product, "the design=" + design, "the eval folder=" + eval_dir,
              "the ids each planned feature must cover=" + os.path.join(run.work, "to-%s-criteria.json" % ROLE)]
    if os.path.isdir(os.path.join(root, ux)):
        inputs.append("the screens, their sources only=" + ux)
    args = argparse.Namespace(agent=ROLE, job=JOB, run=run.work, input=inputs, text=None, say=[say, "", "Before you hand in, run `%s`: it names every problem "
                              "at once. Put all of them right in one pass, and run it again." % check_line(run)], plain=None, task=None, plan=None, base=None,
                              limits=agent_brief.LIMITS, manifest=run.manifest_file)
    out = agent_brief.write_brief(args, root)
    if not out["ok"]:
        raise handoff.Wrong(out["plain"])
    return {"ok": True, "next": "start", "agent": ROLE, "prompt": out["prompt"], "model": handoff.model_of(run, ROLE, "design"),
            **({"effort": out["effort"]} if out.get("effort") else {})}


def start(run):
    held = os.path.join(run.root, depths.file_of(run.dir, COMMAND))
    decided = depths.load(held) if os.path.isfile(held) else None
    if depths.now(decided, "checks.hidden-tests") == "off":
        return {"ok": True, "next": "go-on", "plain": "checks.hidden-tests is off, so no hidden eval is written, also for what is risky."}
    eval_dir, plan = places.path("eval", run.root, issue_dir=run.dir), os.path.join(run.root, places.path("plan", run.root, issue_dir=run.dir))
    os.makedirs(os.path.join(run.root, eval_dir), exist_ok=True)
    laid = lay_libraries(run, eval_dir)
    scope = ctp.plan_features(ctp.read(plan)) if os.path.isfile(plan) else None
    features = {f: v for f, v in ctp.criteria(os.path.join(run.root, places.path("product", run.root))).items() if scope is None or f in scope}
    only_never = [f for f in features if depths.value(decided, "checks.hidden-tests", f) == "must-never"]
    ctp.save(os.path.join(run.root, run.work, "to-%s-criteria.json" % ROLE), {"features": features, "must_never_only": only_never, "libraries": laid})
    return brief(run, TASK)


def next_step(run):
    state = handoff.read(run)
    form = handoff.last_form(state, ROLE)
    if not form:
        raise handoff.Wrong("the eval engineer handed nothing in; start it again with the same line")
    if form.get("next"):
        return form["next"]  # asked twice, answered the same
    if form["status"] == "stopped":
        return {"ok": True, "next": "stop", "plain": "The eval engineer could not work: %s" % form["says"]}
    if form.get("ask") and "q" not in form["ask"][0]:
        form = handoff.number(run, form)
        state["forms"][[i for i, f in enumerate(state["forms"]) if f["role"] == ROLE][-1]] = form
        handoff.keep_questions(run, form)
    result = ctp.check_hidden_eval(run.dir)
    ctp.save(os.path.join(run.root, run.work, "eval-check.json"), result)
    if result["ok"]:
        out = {"ok": True, "next": "go-on", "says": form["says"]}
    elif state.get("eval-tries", 0) >= TRIES:
        out = {"ok": True, "next": "stop", "errors": result["errors"], "plain": "The hidden eval still fails its check after one round of fixes, so it stops here "
               "for you. What fails (%d): %s" % (len(result["errors"]), "; ".join(result["errors"]))}
    else:
        state["eval-tries"] = state.get("eval-tries", 0) + 1
        path = os.path.join(run.work, "to-%s-%d.json" % (ROLE, state["eval-tries"]))
        ctp.save(os.path.join(run.root, path), {"from": "a script", "problems": result["errors"]})
        out = brief(run, "`%s` names what is wrong with the hidden eval, as its check found it: every point, at once. Put all of them right in one pass, "
                         "each in the file it stands in, adding scenarios and never changing one that was there before this run, and change nothing "
                         "else. Hand in `done` with only what this round adds.\n\n%s" % (path, TASK))
    form["used"], form["next"] = handoff.time.time(), out
    handoff.save(run, state)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="The hidden eval of shape-work.")
    p.add_argument("do", choices=("start", "next"))
    p.add_argument("--issue-dir", required=True)
    p.add_argument("--manifest")
    a = p.parse_args(argv)
    run = run_of(a.issue_dir, a.manifest)
    try:
        out = start(run) if a.do == "start" else next_step(run)
    except handoff.Wrong as exc:
        out = {"ok": False, "plain": str(exc)}
    except (gather.BadGather, depths.BadDepth, OSError, KeyError) as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
