#!/usr/bin/env python3
"""The settings that decide how much work a run does: the one place they are named, read and resolved.

They are in .garura/core/config.yaml. `depth` is a preset: a setting on `auto` takes the value of its
row in AUTO below. A value a person set wins over the preset, also for risky parts. depth.py uses this
file to decide each setting for each part of a run, and every command and script asks depth.py.

    read(root)            {name: the value a person set, or None for auto}, and "depth"
    for_level(name, lvl)  what `auto` means at a depth
    more(name, values)    the value of several that asks for the most work

An unknown value or an unknown key is an error that names what is allowed, never a default.

`checks.test-scope` says which tests /build-work's checkpoints, /fix-work and /review-work's reviewers run: `checkpoint`
(light and standard) at a checkpoint in the middle of a run the tests of what changed since the last one, `branch` (deep)
those of what changed since the base branch, `full` the whole suite. The end of a run, /fix-work and /review-work read
`checkpoint` and `branch` alike: what changed since their base. An older config's `changed` is read as auto. A run typed
with `--rc`, a release candidate, runs the whole suite whatever it says (depth.py); pick_tests.py picks the tests.

`checks.test-level` says what a test of an acceptance criterion calls: `unit` (light and standard) the smallest piece of
code the design names for it, `interface` (deep) the product's interface. A "Must never" test goes through the interface
at every level.

`tracker.platform` says where issues and pull requests are kept: local, github or gitlab, and local when nothing is set.
`tracker.issues` says where the issues are when it is another place: jira (ado and linear are not built yet); tracker_issues(data)
reads it. An older config's `none` is read as local. tracker_platform(data) reads it; nothing guesses it from the git
remote. An older config's `platform:` and `trackers.work.platform` still count until the install turns them
into tracker.platform.

The `code` block names the repositories that hold the code, when it is not in this one; code_of(root) reads it and
where.py is the helper every script asks (#1206). Requests then open where each repository's own `platform` says.

`drift.since` is the day from which on Drift, in the panel of /view-orchestrator, counts the finished issues; drift_since(root) reads it
(#1256).

The `places` block of the same file says where Garura keeps its work. PLACES below holds the layout the
product owner set on 2026-04-13, and places_of(root) reads the block and checks it against that layout;
places.py is the helper every script asks.

Python 3, standard library only. Not run on its own.
"""
import datetime
import difflib
import os
import re

import issue_id
import tracker

CONFIG = os.path.join(".garura", "core", "config.yaml")
LEVELS = ("light", "standard", "deep")

# each setting: its values from the least work to the most, and what auto is at light, standard, deep
AUTO = {
    "evidence": (("off", "summary", "full"), ("off", "summary", "full")),
    "checks.fresh-review": (("off", "risky", "once", "twice"), ("off", "once", "twice")),
    "checks.reviewer-thinking": (("low", "medium", "high"), ("low", "medium", "high")),
    "checks.code-reviewers": (("1", "3", "4"), ("1", "3", "4")),
    "checks.test-writer": (("same", "separate"), ("same", "separate", "separate")),
    "checks.hidden-tests": (("off", "must-never", "all"), ("off", "all", "all")),
    "checks.quality-bar": (("basic", "end", "checkpoint", "every-task"), ("end", "checkpoint", "every-task")),
    "checks.quality-guard": (("off", "on"), ("on", "on", "on")),
    "checks.doubt-check": (("off", "once", "twice"), ("off", "once", "twice")),
    "checks.test-scope": (("checkpoint", "branch", "full"), ("checkpoint", "checkpoint", "branch")),
    "checks.test-level": (("unit", "interface"), ("unit", "unit", "interface")),
    "screen-flows": (("off", "wires", "wireframes", "designed"), ("wires", "wireframes", "designed")),
}
# what a value of an older config means now
BEFORE = {("checks.doubt-check", "on"): "once", ("screen-flows", "on"): "wireframes", ("checks.test-scope", "changed"): "auto"}
NO_AUTO = ("checks.quality-guard",)  # the same at every depth
# about the whole run, or with a scope of its own: a risky part never changes them
WHOLE_RUN = ("evidence", "checks.quality-guard", "checks.fresh-review", "checks.hidden-tests", "checks.doubt-check",
             "checks.test-scope")
CHECKS = tuple(n for n in AUTO if n.startswith("checks."))


# Where Garura keeps its work: the first four from the project's root, the last five inside an issue's folder. The first
# three hold one folder for each product (places.py decides which one a run is on, #1137).
# The layout is fixed: a place may be renamed inside its own part of .garura/, never moved out of it.
PLACES = {
    "product": ".garura/product/product",   # the product model
    "ux": ".garura/product/ux",             # the screens and the design system
    "arch": ".garura/product/arch",         # the technical design, the quality bar and the decision records
    "issues": ".garura/project/issues",     # one folder for each issue
    "specs": "specs",                       # the plan and the task list
    "evidence": "evidence",                 # run records and proofs, and the hidden eval in eval/
    "checkpoint": "checkpoint",             # the status of each command and each stop
    "context": "context",                   # briefs, hand-ins and what was gathered
    "review": "review",                     # review comments and verdicts
}
IN_ISSUE = ("specs", "evidence", "checkpoint", "context", "review")
UNDER = {"product": ".garura/product/", "ux": ".garura/product/", "arch": ".garura/product/", "issues": ".garura/project/"}


class BadSetting(Exception):
    pass


# Where issues and pull requests are kept: tracker.platform, and local when nothing is set. tracker.issues names the place
# of the issues when it is another one (#1203).
PLATFORMS = ("local", "github", "gitlab", "jira", "ado", "linear")
ISSUES_ONLY = ("jira", "ado", "linear")  # these keep no pull requests
NOT_BUILT = ("ado", "linear")
NONE_GONE = "tracker.platform none is gone and is read as local: run the Garura install to change it in the config."


def not_built(platform):
    return "The %s tracker is not built yet: set tracker.platform to local, github or gitlab." % platform


def no_pull_requests(platform):
    """What to say when tracker.platform names a tracker that keeps no pull requests, or None."""
    if platform in NOT_BUILT:
        return not_built(platform)
    if platform in ISSUES_ONLY:
        return "%s keeps issues and no pull requests: set tracker.issues to %s, and tracker.platform to local, github or gitlab." % (platform, platform)
    return None


def no_issues(platform):
    """What to say when tracker.issues names a tracker that is not built yet, or None."""
    return "The %s tracker is not built yet: set tracker.issues to jira, or take the line out." % platform if platform in NOT_BUILT else None


def tracker_issues(data, platform):
    """Where the issues are: tracker.issues, else where the pull requests are."""
    block = data.get("tracker") if isinstance(data.get("tracker"), dict) else {}
    word = str(block.get("issues") or "").strip().lower() if not isinstance(block.get("issues"), dict) else ""
    can = (platform,) + tuple(p for p in ISSUES_ONLY if p != platform)
    if word and word not in can:
        raise BadSetting("%s says tracker.issues is %s, and it can be %s." % (CONFIG, word, ", ".join(can[:-1]) + " or " + can[-1]))
    own = data.get(word) if word and word != platform and isinstance(data.get(word), dict) else {}
    if own.get("project") and not issue_id.WORD.match(str(own["project"]).strip().upper()):
        raise BadSetting("%s says %s.project is %s, and it must be letters, digits and _, starting with a letter: the word before the dash of its "
                         "issues, such as PAY." % (CONFIG, word, own["project"]))
    return word or platform


def says_none(data):
    """True when the config still says tracker.platform `none`, a value that is gone."""
    return _raw_platform(data)[0] == "none"


def tracker_platform(data):
    """(the platform, the older keys it was read from or None). An older config named the code host in a
    top-level `platform:` and the issues in `trackers.work.platform`; where issues lived wins. A `none`
    left in a config is read as local."""
    word, older = _raw_platform(data)
    return ("local" if word == "none" else word), older


def _raw_platform(data):
    block = data.get("tracker") if isinstance(data.get("tracker"), dict) else {}
    value, older = block.get("platform"), None
    if value in (None, "", {}):
        trackers = data.get("trackers") if isinstance(data.get("trackers"), dict) else {}
        work = trackers.get("work") if isinstance(trackers.get("work"), dict) else {}
        found = [(k, v) for k, v in (("trackers.work.platform", work.get("platform")), ("platform", data.get("platform")))
                 if v not in (None, "", {})]
        if not found:
            return "local", None
        value, older = found[0][1], [k for k, _ in found]
    word = str(value).strip().lower()
    if word not in PLATFORMS and word != "none":
        raise BadSetting("%s says tracker.platform is %s, and it can be %s." % (
            CONFIG, value, ", ".join(PLATFORMS[:-1]) + " or " + PLATFORMS[-1]))
    return word, older


def allowed(name):
    values = list(LEVELS) if name == "depth" else ([] if name in NO_AUTO else ["auto"]) + list(AUTO[name][0])
    return ", ".join(values[:-1]) + " or " + values[-1]


def for_level(name, level):
    return AUTO[name][1][LEVELS.index(level)]


def more(name, values):
    return max(values, key=AUTO[name][0].index)


def word_of(value):
    word = str(value).strip().lower()
    return {"true": "on", "false": "off", "yes": "on", "no": "off"}.get(word, word)


def of_v3(name, value):
    """v3.0.0 had an `evidence:` block of another shape (record, plays). An update keeps a project's config,
    so the block can still be there; it says nothing about today's setting."""
    return name == "evidence" and isinstance(value, dict) and "record" in value and set(value) <= {"record", "plays"}


def value_of(name, value):
    """A value as a person wrote it: one of the setting's own, None for auto, else an error."""
    if of_v3(name, value):
        return None
    word = word_of(value)
    word = BEFORE.get((name, word), word)
    if word == ("auto" if name not in NO_AUTO else for_level(name, "standard")):
        return None  # the default, so no one chose it
    if word not in AUTO[name][0]:
        raise BadSetting("%s says %s is %s, and it can be %s." % (CONFIG, name, value, allowed(name)))
    return word


def level(value, where):
    word = str(value).strip().lower()
    if word not in LEVELS:
        raise BadSetting("%s says the depth is %s, and it can be %s." % (where, value, allowed("depth")))
    return word


def unknown(key, known):
    near = difflib.get_close_matches(key, known, 1, 0.6)
    return "%s holds the setting %s, which Garura does not know%s The settings are depth, %s." % (
        CONFIG, key, ". Did you mean %s?" % near[0] if near else ".", ", ".join(AUTO))


def config_of(root="."):
    try:
        with open(os.path.join(root, CONFIG), encoding="utf-8") as fh:
            return tracker.parse_config(fh.read())
    except OSError:
        return {}


def read(root="."):
    """{"depth": the level or None, <each setting>: the value a person set, or None for auto}."""
    data = config_of(root)
    given = {}
    checks = data.get("checks")
    if checks not in (None, {}, "") and not isinstance(checks, dict):
        raise BadSetting("%s must give each check a line of its own under checks:, such as \"fresh-review: once\"." % CONFIG)
    for key, value in (checks or {}).items():
        if "checks." + key not in AUTO:
            raise BadSetting(unknown("checks." + key, CHECKS))
        given["checks." + key] = value
    top = [n for n in AUTO if "." not in n] + ["depth"]
    short = [n.split(".", 1)[1] for n in CHECKS]
    for key, value in data.items():
        if key in top or key in AUTO:
            given[key] = value
        elif key.startswith("checks.") or key in short or difflib.get_close_matches(key, top + ["checks"] + short, 1, 0.8) and key != "checks":
            raise BadSetting(unknown(key, ["checks." + key] if key in short else list(AUTO) + ["depth", "checks"]))
    out = {name: None if given.get(name) in (None, {}, "") else value_of(name, given[name]) for name in AUTO}
    out["depth"] = None if given.get("depth") in (None, {}, "") else level(given["depth"], CONFIG)
    return out


def code_of(root="."):
    """The `code:` block, which names the repositories of the code when they are not the home; None when it is not there.
    where.py checks its lines and is the one that uses it (#1206)."""
    data = config_of(root)
    if "code" in data and not data["code"]:
        raise BadSetting("%s holds `code:` with nothing under it. Indent each repository under it, or take the line out." % CONFIG)
    return data.get("code") or None


def drift_since(root="."):
    """The day of `since` under `drift:`, as it is written, such as 2026-12-24, or None when the project sets none."""
    block = config_of(root).get("drift")
    if block in (None, {}, ""):
        return None
    if not isinstance(block, dict) or set(block) != {"since"}:
        raise BadSetting("%s may give `drift:` one line under it, such as \"since: 2026-12-24\", and nothing else." % CONFIG)
    day = block["since"]
    if day in (None, {}, ""):
        return None
    try:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(day)):
            raise ValueError
        datetime.date(*map(int, str(day).split("-")))
    except ValueError:
        raise BadSetting("%s says the start date for Drift is %s, and it can be a day, such as 2026-12-24." % (CONFIG, day)) from None
    return str(day)


def places_of(root="."):
    """{word: path} of the places of the config's `places` block, each checked against the layout; a place the
    block does not name keeps the layout's own."""
    block = config_of(root).get("places")
    if block in (None, {}, ""):
        block = {}
    if not isinstance(block, dict):
        raise BadSetting("%s must give each place a line of its own under places:, such as \"product: .garura/product/product\"." % CONFIG)
    out = dict(PLACES)
    for word, value in block.items():
        if word not in PLACES:
            raise BadSetting("%s names the place %s, which Garura does not know. The places are %s." % (CONFIG, word, ", ".join(PLACES)))
        path = os.path.normpath(str(value).strip()).replace(os.sep, "/").rstrip("/")
        if word in IN_ISSUE:
            ok = bool(path) and "/" not in path and not path.startswith(".")
            where = "one folder name inside an issue's folder"
        else:
            ok = path.startswith(UNDER[word]) and ".." not in path.split("/") and path != UNDER[word].rstrip("/")
            where = "a folder under %s" % UNDER[word]
        if not ok:
            raise BadSetting("%s says the place %s is %s, and it must be %s: the layout of .garura/ is fixed." % (CONFIG, word, value, where))
        out[word] = path
    inside = [out[w] for w in IN_ISSUE]
    if len(set(inside)) != len(inside):
        raise BadSetting("%s gives two places of an issue's folder the same name." % CONFIG)
    return out
