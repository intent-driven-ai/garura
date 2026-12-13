#!/usr/bin/env python3
"""Run the Garura commands from a written need to built code, in a project where they are installed,
and record cost, time and every stop. The same fixed answer is sent at every stop.

usage: build_arm.py <project> <steps-out.json> [--repo owner/name]
Steps: /specify-product need.md, /design-tech, /shape-work, /build-work auto.
--repo names the one repository the person allowed GitHub writes in; the permission goes into
every prompt, because each session's own rules forbid a write the person did not name in that turn.
"""
import argparse, json, re, subprocess, time

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("out")
ap.add_argument("--repo", default="")
ap.add_argument("--answer-file", required=True)
ap.add_argument("--max-answers", type=int, default=6)
ap.add_argument("--depth", choices=["light", "standard", "deep"], help="set depth in the project config first")
args = ap.parse_args()

GH = (f" You have my yes, in this turn, for every GitHub write this command makes in the throwaway "
      f"repo {args.repo}: push, issues, pull requests, comments and merges.") if args.repo else ""
ANSWER = "approved." + GH + " " + open(args.answer_file).read()
WAITING = re.compile(r"\b(reply|answer|confirm|approve|approved|yes|go ahead|proceed)\b|\?\s*$", re.I)
steps = []
if args.depth:
    cfg = args.project + "/.garura/core/config.yaml"
    t = open(cfg).read()
    open(cfg, "w").write(re.sub(r"(?m)^depth:.*$", "depth: " + args.depth, t))


def run(label, prompt, resume=None):
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--permission-mode", "auto", "--max-budget-usd", "40"]
    if resume:
        cmd += ["--resume", resume]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=args.project, capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        d = {"is_error": True, "result": (r.stdout + r.stderr)[-2000:]}
    steps.append({"step": label, "cost_session": d.get("total_cost_usd"), "turns": d.get("num_turns"),
                  "wall_s": round(time.time() - t0), "session": d.get("session_id"),
                  "error": d.get("is_error"), "result": (d.get("result") or "")[:4000]})
    json.dump(steps, open(args.out, "w"), indent=2)
    return d.get("session_id"), (d.get("result") or "")


def command(label, prompt):
    s, out = run(label, prompt + GH)
    for i in range(args.max_answers):
        if not WAITING.search(out[-800:]):
            break
        s, out = run(f"{label}-answer-{i + 1}", ANSWER, s)


command("specify-product", "/specify-product need.md")
command("design-tech", "/design-tech")
command("shape-work", "/shape-work")
command("build-work", "/build-work auto")
print(json.dumps([(x["step"], x["cost_session"], x["wall_s"]) for x in steps]))
