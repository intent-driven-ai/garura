#!/usr/bin/env python3
"""Blind-judge every finished run of one brief.
usage: judge.py <brief> <round-label> <run-name> [<run-name> ...]
Packages each run's written output as set-A, set-B ... (shuffled), runs 2 Sonnet judges, saves the key."""
import json, os, random, re, shutil, subprocess, sys

import os as _os
T = _os.environ.get("BAKEOFF_ROOT", _os.path.abspath("bakeoff-run"))  # working folder for runs and results
brief, label, names = sys.argv[1], sys.argv[2], sys.argv[3:]
J = f"{T}/judge-{brief}-{label}"
if os.path.exists(J):
    shutil.rmtree(J)
os.makedirs(J)
shutil.copy(f"{T}/briefs/{brief}/brief.md", J)
shutil.copy(f"{T}/briefs/{brief}/change.md", J)
QUESTIONS = {
    "clinic": ("the front desk books an appointment for a patient who phones",
               "there is NO late-cancellation fee, three late cancels force phone booking, and the waitlist exists"),
    "tax": ("a client uploads a document against their checklist and sees what is still missing",
            "paper is no longer accepted and nothing is scanned in by the office manager, and an accountant can reject a document with a reason"),
}
need, truth = QUESTIONS[brief]
# The words judges must not see. The reference set's own names come from REFERENCE_NAMES, a
# |-separated list of regular expressions, and are required when any run is a reference arm.
_words = ["[Gg]arura", "GARURA", "product-os", "ProductOS", "Phoenix"]
if any(n.startswith("reference") for n in names):
    _ref = _os.environ.get("REFERENCE_NAMES")
    if not _ref:
        sys.exit("REFERENCE_NAMES is not set. Set it to a |-separated list of the names the reference "
                 "set is known by, so they can be stripped from what the judges read.")
    _words.append(_ref)
strip_names = re.compile("|".join(_words))
random.seed(label + brief)
order = names[:]
random.shuffle(order)
key = {}
for i, n in enumerate(order):
    s = f"set-{chr(65 + i)}"
    key[s] = n
    proj = f"{T}/runs/{n}" if os.path.isdir(f"{T}/runs/{n}") else f"{T}/{n}"
    dst = f"{J}/{s}"
    if n.startswith("lite") or os.path.isdir(f"{proj}/product"):
        shutil.copytree(f"{proj}/product", dst)
        for extra in ("design", "docs/adr", "CONSTRAINTS.md", "tasks"):
            if os.path.exists(f"{proj}/{extra}"):
                (shutil.copytree if os.path.isdir(f"{proj}/{extra}") else shutil.copy)(f"{proj}/{extra}", f"{dst}/{extra.replace('/', '-')}")
        if False:
            shutil.copytree(f"{proj}/design", f"{dst}/design")
    elif n.startswith("reference") or os.path.isdir(f"{proj}/spec"):
        os.makedirs(dst)
        for d in ("spec", "tasks"):
            if os.path.isdir(f"{proj}/{d}"):
                shutil.copytree(f"{proj}/{d}", f"{dst}/{d}")
        for f in ("SPEC.md",) + tuple(x for x in os.listdir(proj) if x.startswith("SPEC")):
            if os.path.isfile(f"{proj}/{f}"):
                shutil.copy(f"{proj}/{f}", dst)
    else:
        shutil.copytree(f"{proj}/.garura/product/product-os", dst)
        q = f"{proj}/.garura/project/issues/1/review/loop"
        if os.path.isdir(q):
            shutil.copytree(q, f"{dst}/open-questions")
    for src in ("brief.md", "change.md"):
        os.makedirs(f"{dst}/sources", exist_ok=True)
        if not os.path.exists(f"{dst}/sources/{src}"):
            shutil.copy(f"{T}/briefs/{brief}/{src}", f"{dst}/sources/{src}")
for root, _d, files in os.walk(J):
    for fn in files:
        if fn.endswith((".md", ".yaml", ".yml", ".json")):
            p = os.path.join(root, fn)
            t = open(p, errors="ignore").read()
            t2 = strip_names.sub("system", t)
            if t2 != t:
                open(p, "w").write(t2)
json.dump(key, open(f"{T}/results/judge-{brief}-{label}-key.json", "w"), indent=2)
sets = sorted(key)
prompt = open(f"{T}/judge-prompt-template.md").read().format(sets=", ".join(f"`{s}/`" for s in sets), need=need, truth=truth, n=len(sets))
open(f"{J}/JUDGE-PROMPT.md", "w").write(prompt)
procs = []
for k in (1, 2):
    out = open(f"{T}/results/judge-{brief}-{label}-j{k}.json", "w")
    procs.append(subprocess.Popen(["claude", "-p", prompt, "--model", "sonnet", "--output-format", "json",
                                   "--permission-mode", "auto", "--max-budget-usd", "10"], cwd=J, stdout=out, stderr=subprocess.DEVNULL))
for p in procs:
    p.wait()
for k in (1, 2):
    d = json.load(open(f"{T}/results/judge-{brief}-{label}-j{k}.json"))
    open(f"{T}/results/judge-{brief}-{label}-j{k}.md", "w").write(d.get("result") or "")
print(json.dumps(key))
