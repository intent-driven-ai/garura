#!/usr/bin/env python3
"""Run one arm's full sequence on one brief: first ask, fixed answer, change in a new session, fixed answer.
usage: seq.py <kind: lite|reference|garura> <variant> <brief: clinic|tax> <rep>
Writes runs/<name>/ (the project) and runs/<name>.steps.json (cost, turns, time per step)."""
import json, os, re, shutil, subprocess, sys, time

import os as _os
T = _os.environ.get("BAKEOFF_ROOT", _os.path.abspath("bakeoff-run"))  # working folder for runs and results
GARURA = _os.environ.get("GARURA_SOURCE", _os.path.abspath("."))  # the Garura checkout to install from
ANSWER = open(f"{T}/prompts/answer.txt").read()
kind, variant, brief, rep = sys.argv[1:5]
name = f"{kind}-{variant}-{brief}-r{rep}"
proj = f"{T}/runs/{name}"
steps_out = f"{T}/runs/{name}.steps.json"
os.makedirs(f"{T}/runs", exist_ok=True)
if os.path.exists(proj):
    shutil.rmtree(proj)
os.makedirs(proj)
B = f"{T}/briefs/{brief}"
git = lambda *a: subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *a], cwd=proj, check=True, capture_output=True)
git("init", "-q")
shutil.copy(f"{B}/brief.md", f"{proj}/brief.md")
if kind in ("lite", "lited"):
    shutil.copytree(f"{T}/skills/{variant}/specify", f"{proj}/.claude/skills/specify")
if kind == "lited":
    shutil.copytree(f"{T}/skills/design/design", f"{proj}/.claude/skills/design")
if kind == "commands":
    # the 11 commands, installed from this checkout the way a project gets them
    subprocess.run(["python3", "core/components/plays/install-garura/scripts/install.py", "--target", proj,
                    "--tool", "claude", "--context-dest", f"{T}/garura-shared-context",
                    "--phoenix-place", f"{T}/phoenix-place", "--quiet"], cwd=GARURA, check=True, capture_output=True)
if kind == "commands" and variant.split("-")[0] in ("light", "deep"):
    cfg = f"{proj}/.garura/core/config.yaml"          # the depth this arm runs at
    open(cfg, "a").write("") ; t = open(cfg).read()
    open(cfg, "w").write(re.sub(r"(?m)^depth:.*$", "depth: " + variant.split("-")[0], t))
if kind == "garura":
    subprocess.run(["python3", "core/components/plays/install-garura/scripts/install.py", "--target", proj,
                    "--tool", "claude", "--memory-dest", f"{T}/garura-shared-mem", "--quiet"], cwd=GARURA, check=True, capture_output=True)
git("add", "-A"); git("commit", "-qm", "start")
if kind == "garura":
    git("checkout", "-qb", "feature/1-run")
    os.makedirs(f"{proj}/.garura/project/issues/1/review/loop", exist_ok=True)

def contract(arg, run_id):
    c = {"loop_run_id": run_id, "loop": "loop-product-spec", "branch": "feature/1-run", "issue": 1,
         "review_dir": ".garura/project/issues/1/review/loop/", "round": 1,
         "plays": ["specify-intent", "specify-domains", "specify-capabilities"],
         "inputs": {"specify-intent": {"argument": arg}}, "answers": {}}
    p = f".garura/project/issues/1/contract-{run_id}.json"
    json.dump(c, open(f"{proj}/{p}", "w"), indent=2)
    return p

steps = []
def run(label, prompt, resume=None):
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--permission-mode", "auto", "--max-budget-usd", "25"]
    if kind == "reference":
        cmd += ["--plugin-dir", _os.environ.get("REFERENCE_PLUGIN", f"{T}/../reference")]
    if resume:
        cmd += ["--resume", resume]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=proj, capture_output=True, text=True)
    wall = round(time.time() - t0)
    try:
        d = json.loads(r.stdout)
    except Exception:
        d = {"is_error": True, "result": r.stdout[-2000:] + r.stderr[-2000:]}
    steps.append({"step": label, "cost_session": d.get("total_cost_usd"), "turns": d.get("num_turns"), "wall_s": wall,
                  "session": d.get("session_id"), "error": d.get("is_error"), "result": (d.get("result") or "")[:3000]})
    json.dump(steps, open(steps_out, "w"), indent=2)
    return d.get("session_id")

def say(text, fname):
    return f"{text} It is in {fname} in this folder:\n\n" + open(f"{proj}/{fname}").read()

if kind in ("lite", "lited"):
    s = run("specify", "/specify " + say("Here is what the owner wants.", "brief.md"))
    run("specify-answer", ANSWER, s)
    shutil.copy(f"{B}/change.md", f"{proj}/change.md")
    s = run("change", "/specify " + say("The owner has a change.", "change.md"))
    run("change-answer", ANSWER, s)
    if kind == "lited":
        s = run("design", "/design")
        run("design-answer", ANSWER, s)
elif kind == "commands":
    s = run("specify", "/specify-product " + say("Here is what the owner wants.", "brief.md"))
    run("specify-answer", ANSWER, s)
    shutil.copy(f"{B}/change.md", f"{proj}/change.md")
    s = run("change", "/specify-product " + say("The owner has a change.", "change.md"))
    run("change-answer", ANSWER, s)
    s = run("design-ux", "/design-ux")
    run("design-ux-answer", ANSWER, s)
    s = run("design-tech", "/design-tech")
    run("design-tech-answer", ANSWER, s)
    s = run("shape-work", "/shape-work")
    run("shape-work-answer", ANSWER, s)
elif kind == "reference":
    PREFIX = _os.environ.get("REFERENCE_PREFIX")
    if not PREFIX:
        sys.exit("REFERENCE_PREFIX is not set. Set it to the reference plugin's command prefix, "
                 "the part before the colon in a command such as /<prefix>:spec.")
    s = run("spec", f"/{PREFIX}:spec " + say("Here is what the owner wants.", "brief.md"))
    run("spec-answer", ANSWER, s)
    run("plan", f"/{PREFIX}:plan", s)
    run("plan-answer", ANSWER, s)
    shutil.copy(f"{B}/change.md", f"{proj}/change.md")
    s = run("change", f"/{PREFIX}:spec " + say("The owner has a change.", "change.md"))
    run("change-answer", ANSWER, s)
    run("change-plan", f"/{PREFIX}:plan Update the plan for the change.", s)
    run("change-plan-answer", ANSWER, s)
elif kind == "garura":
    p = contract("brief.md", "run-specify")
    run("specify-intent", f"/specify-intent --contract {p}")
    run("specify-domains", f"/specify-domains --contract {p}")
    run("specify-capabilities", f"/specify-capabilities --contract {p}")
    shutil.copy(f"{B}/change.md", f"{proj}/change.md")
    p = contract("change.md", "run-change")
    run("change-intent", f"/specify-intent --contract {p}")
print(json.dumps({"name": name, "steps": [(s["step"], s["cost_session"], s["wall_s"]) for s in steps]}))
