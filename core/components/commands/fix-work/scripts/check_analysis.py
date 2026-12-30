#!/usr/bin/env python3
"""Check the analysis of a fix that the author-change-analysis skill writes, before any test or fix, and cut its two parts.

Usage:
    python3 check_analysis.py --analysis <W>/analysis.json --parts <W>/parts
                              --report <W>/report.md --product product --repo . [--issue-dir <I>]

It prints one line of JSON and exits 0 when the analysis can be used, 1 when it cannot, 2 when
an input cannot be read:
    {"ok": true, "outcome": "fix", "errors": [], "warnings": []}
With --issue-dir, an analysis that passes is also read for what is risky in it (depth.py), and
`settings` says in plain words how the fix is made. For a fix, `risk_words` are the words of the report, the
cause and the scope that mark work a person says yes to first, `risky` is true when there are any, and
`revert_flags` says what a revert of the files of the scope would leave behind (rollback.py).

It cuts the test writer's part (parts/tests.md) and the builder's part (parts/builder.md) out of the analysis itself (_shared/analysis.py), so
that neither is written by hand and neither holds what the other must not see. For several findings fixed together (`items`) each item is
checked as an analysis of its own, and findings.py takes the parts of one finding when its turn comes.

What it checks, by outcome:
  every outcome   a known outcome and a one-sentence summary
  fix and test    the parts a person approves (analysis.py), each holding what it must
  fix             reproduction steps, the command or action that showed it, what was seen and
                  what was expected (and they differ); the location (a file that exists); the
                  cause (what and why) in its own words, sharing no run of 8 words with the
                  report or with what was seen; the feature (an id in <product>/_index.yaml that
                  is not superseded or dropped) and the criterion (a line that its page holds);
                  the scope (files that exist or are marked new, none a test, none under
                  <product>, <ux> or <arch>, not <arch>/CONSTRAINTS.md); at least one source; and the two parts:
                  parts/tests.md (steps, wrong result, right result; names no scope file and no
                  cause) and parts/builder.md (cause and scope; names no test file)
  test            for a finding whose code is right and no test guards it (S18): the feature and the
                  criterion, as for a fix; "guarded", the one line that gives the behaviour and what
                  it reads broken (it is in the code, word for word, and not in a test); an empty
                  scope; at least one source; and parts/tests.md (what to do, right result), which
                  names neither the file nor the line
  new_need        the need in words, the features that were read, an empty scope; a product
                  model must exist to call anything a new need
  cannot_reproduce  what was tried, a question for the person, an empty scope
  needs_decision, needs_design  the reason, a question for the person, an empty scope
When the project has no product model (<product>), a fix may name no feature: it sets "model": "absent".

Python 3 and PyYAML (the same as the rest of Garura's scripts).
"""
import argparse
import os
import re
import sys

import yaml

from fix_common import BadInput, bad, emit, folders, is_protected, is_test, norm, read_json
from guard_check import problems_of

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "_shared"))
import analysis  # noqa: E402
import depth as depths  # noqa: E402
import places  # noqa: E402
import rollback  # noqa: E402
import where  # noqa: E402

OUTCOMES = ("fix", "test", "new_need", "cannot_reproduce", "needs_decision", "needs_design")
STOPS = ("cannot_reproduce", "needs_decision", "needs_design")
RUN = 8
WORD = re.compile(r"[a-z0-9]+")
TEST_NAME = re.compile(r"[\w./-]*(?:test_[\w.-]+|_test\.\w+|\.(?:test|spec)\.\w+)")


def blank(value):
    return not str(value or "").strip()


def words(text):
    return WORD.findall(str(text or "").lower())


def shared_run(text, other, n=RUN):
    """The first run of n words that text shares with other, or None."""
    a, b = words(text), words(other)
    runs = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    for i in range(len(a) - n + 1):
        if tuple(a[i:i + n]) in runs:
            return " ".join(a[i:i + n])
    return None


def flat(text):
    return " ".join(words(text))


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def live_features(product):
    """{feature id: page path} of the features in _index.yaml that are neither superseded nor dropped."""
    path = os.path.join(product, "_index.yaml")
    try:
        with open(path, encoding="utf-8") as fh:
            index = yaml.safe_load(fh) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise BadInput("the product index cannot be read (%s): %s" % (path, exc)) from exc
    out = {}
    for f in index.get("features") or []:
        if isinstance(f, dict) and f.get("stage") not in ("superseded", "dropped"):
            out[str(f.get("id"))] = f.get("page")
    return out


def check_feature(a, product, errors, needed=False):
    """A fix names a feature only when the analyst had to look in the product model; one it names is there, and quoted. A missing test
    (`needed`) always does: the promise is what the test guards."""
    feature = a.get("feature") or {}
    if not os.path.isdir(product) or not feature and not needed:
        return
    features = live_features(product)
    fid = feature.get("id") if isinstance(feature, dict) else None
    if blank(fid):
        errors.append("No feature of the product model is named; a defect breaks a feature, or it is a new need.")
        return
    if fid not in features:
        errors.append("The feature %s is not a live feature in %s." % (fid, os.path.join(product, "_index.yaml")))
        return
    page = read_text(os.path.join(product, features[fid] or ""))
    criterion = feature.get("criterion")
    if blank(criterion):
        errors.append("No criterion is named: quote the line of the feature page the defect breaks.")
    elif page is None:
        errors.append("The page of %s cannot be read." % fid)
    elif flat(criterion) not in flat(page):
        errors.append("The criterion is not a line of the page of %s: quote it as the page says it." % fid)


def names_whole(text, name):
    """Does the text name this file? test_lessons.py does not name lessons.py (#1286)."""
    return bool(re.search(r"(?<![\w-])(?<![\w-]\.)%s(?![\w-])" % re.escape(name), text))


def check_parts(a, tests, builder, errors):
    scope = [norm(s.get("file")) for s in a.get("scope") or [] if isinstance(s, dict)]
    location = norm((a.get("location") or {}).get("file") or "")
    for path in sorted(set(scope + ([location] if location else []))):
        if path and (names_whole(tests, path) or "/" in path and names_whole(tests, os.path.basename(path))):
            errors.append("The test writer's part names %s, a file of the cause or the scope: say the steps, the results, the expectations and why a "
                          "test is rewritten without it." % path)
    cause = a.get("cause") or {}
    for key in ("what", "why"):
        hit = shared_run(tests, cause.get(key))
        if hit:
            errors.append("The test writer's part repeats the cause ('%s')." % hit)
    for name in sorted(set(TEST_NAME.findall(builder or ""))):
        errors.append("The builder's part names a test (%s); the builder never sees the tests." % name)


def check_fix(a, args, report_text, parts, errors, warnings):
    rep = a.get("reproduction") or {}
    if not rep.get("steps"):
        errors.append("No reproduction steps: write how the defect is made to happen.")
    if blank(rep.get("command")):
        errors.append("No reproduction command or action: name what was run to see it.")
    if rep.get("reproduced") is not True:
        errors.append("The defect was not reproduced; a fix needs it reproduced (or use cannot_reproduce).")
    if blank(rep.get("seen")) or blank(rep.get("expected")):
        errors.append("Say what was seen and what was expected.")
    elif flat(rep.get("seen")) == flat(rep.get("expected")):
        errors.append("What was seen and what was expected are the same.")
    loc = a.get("location") or {}
    if blank(loc.get("file")):
        errors.append("No location: name the file where the wrong logic is.")
    elif not os.path.exists(os.path.join(args.repo, loc["file"])):
        errors.append("The location %s does not exist." % loc["file"])
    cause = a.get("cause") or {}
    for key in ("what", "why"):
        if blank(cause.get(key)):
            errors.append("The cause has no '%s'." % key)
            continue
        for other, name in ((report_text, "the report"), (rep.get("seen"), "what was seen")):
            hit = shared_run(cause.get(key), other)
            if hit:
                errors.append("The cause's '%s' repeats %s ('%s'): name the cause, not the symptom." % (key, name, hit))
    check_feature(a, args.product, errors)
    scope = a.get("scope") or []
    if not scope:
        errors.append("The scope is empty: name each file the fix may change.")
    for item in scope:
        f = norm((item or {}).get("file") or "") if isinstance(item, dict) else ""
        if not f:
            errors.append("A scope entry names no file.")
            continue
        if blank(item.get("change")):
            errors.append("The scope entry %s does not say what changes in it." % f)
        if is_test(f):
            errors.append("The scope names the test %s; the tests are the test writer's." % f)
        if is_protected(f):
            errors.append("The scope names %s; a fix never changes the product model, the design or the quality bar (needs_design)." % f)
        if not item.get("new") and not os.path.exists(os.path.join(args.repo, f)):
            errors.append("The scope file %s does not exist (mark a new file with \"new\": true)." % f)
    if not blank(loc.get("file")) and norm(loc["file"]) not in {norm((i or {}).get("file") or "") for i in scope if isinstance(i, dict)}:
        warnings.append("The location %s is not in the scope; say why in the run record." % loc["file"])
    if not a.get("sources"):
        errors.append("No sources: name what each part rests on (file and lines, the report, the page).")
    check_parts(a, *parts, errors)


def check_test(a, args, tests, errors):
    """S18: the code is right, and a test must guard it."""
    check_feature(a, args.product, errors, needed=True)
    errors.extend(problems_of(a.get("guarded"), args.repo))
    if a.get("scope"):
        errors.append("The code is right, so nothing in it changes: the scope stays empty.")
    if not a.get("sources"):
        errors.append("No sources: name what each part rests on (file and lines, the finding, the page).")
    guarded = a.get("guarded") or {}
    for key in ("file", "from"):
        if not blank(guarded.get(key)) and str(guarded[key]).strip() in tests:
            errors.append("The test writer's part names the guarded line (%s); the test checks what a person sees, not that line."
                          % str(guarded[key]).strip())


def rewritten_problems(a, repo):
    """A test the analysis says is rewritten is one that is there."""
    out = []
    for path, names in sorted(analysis.rewritten(a).items()):
        there = read_text(os.path.join(repo, path)) if is_test(path) else None
        if there is None or any(n not in there for n in names or ()):
            out.append("The blast radius says that %s is rewritten, and there is no such test: name its file, as tests/test_x.py::name." % "::".join([path, *sorted(names or ())]))
    return out


def write_parts(folder, tests, builder):
    os.makedirs(folder, exist_ok=True)
    for name, text in (("tests.md", tests), ("builder.md", builder)):
        path = os.path.join(folder, name)
        if text is not None:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        elif os.path.exists(path):
            os.remove(path)


def check(args):
    """The whole file, and for several findings fixed together each item of it as an analysis of its own."""
    a = read_json(args.analysis, "analysis")
    items = analysis.listed(a.get("items"))
    if len(args.findings or []) > 1 and not items:
        return {"ok": False, "outcome": a.get("outcome"), "warnings": [], "errors": ["The analysis has no items: each of %s needs one of its own." % ", ".join(args.findings)]}
    whole = [] if a.get("outcome") not in ("fix", "test") else ["%s." % p.rstrip(".") for p in analysis.problems(
        a, args.product if a.get("model") != "absent" else None, args.repo)] + rewritten_problems(a, args.repo)
    whole += ["%s." % p for p in analysis.item_problems(a)]
    if not items:
        out = check_one(a, args, None)
        out["errors"] = whole + out["errors"]
        if out["ok"] and a.get("outcome") in ("fix", "test"):
            write_parts(args.parts, *analysis.cut_parts(a))
        return dict(out, ok=not out["errors"])
    errors, warnings, scope, wanted = whole, [], set(), args.findings or []
    named = [str(i.get("finding")) for i in items]
    errors += ["The analysis has no item for %s." % f for f in wanted if f not in named] + ["The analysis has an item for %s, which is not fixed in this run." % f for f in named if wanted and f not in wanted]
    for i in items:
        if i.get("outcome") == "bar":  # a script puts a lowered bar back, and nobody analyses it; the person reads what comes back
            errors += ["%s: say in its summary what was lowered and what comes back." % i.get("finding")] if blank(i.get("summary")) else []
            continue
        one = check_one(analysis.for_finding(dict(a, scope=[], stop=None), i.get("finding")), args, i.get("finding"))
        errors += ["%s: %s" % (i.get("finding"), e) for e in one["errors"]]
        warnings += ["%s: %s" % (i.get("finding"), w) for w in one["warnings"]]
        scope |= {norm(s.get("file")) for s in analysis.listed(i.get("scope"))}
    if {norm(s.get("file")) for s in analysis.listed(a.get("scope"))} != scope:
        errors.append("The scope of the whole analysis holds every file of its items, and no other.")
    outcomes = {i.get("outcome") for i in items}
    if a.get("outcome") != ("fix" if outcomes & {"fix", "bar"} else "test" if "test" in outcomes else a.get("outcome")):
        errors.append("The outcome of the whole analysis is fix as soon as one finding is built.")
    return {"ok": not errors, "outcome": a.get("outcome"), "errors": errors, "warnings": warnings}


def check_one(a, args, finding):
    report_text = read_text(args.report)
    if report_text is None:
        raise BadInput("the report cannot be read: %s" % args.report)
    errors, warnings = [], []
    outcome = a.get("outcome")
    if outcome not in OUTCOMES:
        errors.append("The outcome must be one of %s." % ", ".join(OUTCOMES))
    if blank(a.get("summary")):
        errors.append("No summary: say what is wrong in one sentence of your own.")
    if outcome == "fix":
        check_fix(a, args, report_text, analysis.cut_parts(a, finding), errors, warnings)
    elif outcome == "test":
        check_test(a, args, analysis.cut_parts(a, finding)[0], errors)
    elif outcome == "new_need":
        if blank(a.get("new_need")):
            errors.append("The outcome is a new need, but the need is not written.")
        if not os.path.isdir(args.product):
            errors.append("There is no product model, so nothing can be called a new need.")
        if not a.get("features_read"):
            errors.append("Name the features that were read and found not to cover the report.")
    elif outcome in STOPS:
        stop = a.get("stop") or {}
        if blank(stop.get("reason")) or blank(stop.get("question")):
            errors.append("A stop needs its reason and the question for the person.")
        if outcome == "cannot_reproduce" and not a.get("tried"):
            errors.append("Say what was tried to reproduce it (timing, environment, state, data).")
    if outcome in ("new_need",) + STOPS and a.get("scope"):
        errors.append("Nothing is fixed when the outcome is %s, so the scope stays empty." % outcome)
    return {"ok": not errors, "outcome": outcome, "errors": errors, "warnings": warnings}


def main(argv=None):
    p = argparse.ArgumentParser(description="Check a defect analysis.")
    p.add_argument("--analysis", required=True)
    p.add_argument("--parts", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--product")
    where.arguments(p, issue=False)
    p.add_argument("--out", default=None)
    p.add_argument("--issue-dir")
    p.add_argument("--findings", type=lambda v: [f.strip().upper() for f in v.split(",") if f.strip()], help="F1,F3: the findings one analysis covers")
    args = p.parse_args(argv)
    try:
        folders(args)
        args.product = args.product or os.path.join(args.home, places.path("product", args.home))
        result = check(args)
        if args.issue_dir and result["ok"]:  # the cause is known now, so what is risky in it is too
            result["settings"] = depths.write("fix-work", args.issue_dir.rstrip("/"), root=args.home)["plain"]
        if result["ok"] and result["outcome"] == "fix":
            a = read_json(args.analysis, "analysis")
            files = [i["file"] for i in a.get("scope") or []]
            builders = [analysis.cut_parts(a, i.get("finding"))[1] or "" for i in analysis.listed(a.get("items")) or [{}]]
            said = "\n".join([read_text(args.report)] + builders + files)
            words = depths.ask_words(said)
            result.update(risk_words=words, risky=bool(words), revert_flags=rollback.flag_lines(rollback.flags_in(files)))
        return emit(result, args.out)
    except analysis.Bad as exc:
        return bad("check_analysis.py", exc)
    except depths.BadDepth as exc:
        return bad("check_analysis.py", exc)
    except BadInput as exc:
        return bad("check_analysis.py", exc)


if __name__ == "__main__":
    sys.exit(main())
