#!/usr/bin/env python3
"""The mechanical steps of a fix-work run: its issue, branch, settings, status, tick, commit and commit check.

Usage:
    python3 fix_run.py issue --typed "<what the person typed>" [--repo .]
    python3 fix_run.py read-issue --issue <n> [--config .garura/core/config.yaml]
    python3 fix_run.py file-issue --title "<a few words>" --body "<the report>" [--config ...]
    python3 fix_run.py take --issue <n>
    python3 fix_run.py branch --issue <n> --title "<the issue's title>" [--cut] [--code <repository>] [--setup-yes "<their words>"]
    python3 fix_run.py commit --issue <n> --subject "<fix(scope): what now works>" [--analysis <W>/analysis.json] [--body "<more>"]
                              --files <file> ...
    python3 fix_run.py settings [--config .garura/core/config.yaml]
    python3 fix_run.py status --issue-dir <I> --step <step> [--set key=value ...]
    python3 fix_run.py tick --issue <n> [--todo <specs>/todo.md]
    python3 fix_run.py check-commit --start-head <sha> --issue <n> [--tests <file> ...] [--scope <file> ...]
                                    [--finding F3] [--repo .]

issue         the issue number: "#12" or "12" typed, else the number in the branch name
              (fix/12-..., feature/12-...), else "_unfiled"
read-issue    the issue's title, text and state, through the shared tracker client
file-issue    files one issue of type Bug (a "bug" label where the tracker has no types). `found` is what /specify-product was asked when it
              found a bug that had no issue yet
take          when that is the same bug: moves the lines of the model it kept, and what the person gave for it, to this issue, and nothing else
branch        fix/<n>-<slug>, the slug made of the title's first five words; with --cut it also cuts that branch from
              the current commit and switches to it, when no branch of that name is here or on origin. It never pushes. With
              the code in a repository of its own it makes the issue's copy there instead (where.py), on a branch that holds
              the id only where it means something, and refuses one with changes this work did not make or did not commit.
              `start_head` is the commit the fix starts from, `code` the copy. `needs: setup-yes` holds in `show` the line that sets a
              new copy up, which nobody on this machine said yes to: after the person's yes, run it again with --setup-yes
commit        one commit of exactly the files named, after secret_check.py found none that looks like a secret (it is then
              never printed): the subject; a body that opens with the cause of the analysis in one sentence, when --analysis
              names it, then --body; and the line "Issue: #<n>" where that id means something, with no trailer. It says what is
              still changed in the tree. With the code apart, the files under .garura/ go into a commit of the home
settings      fix-work.tries (3 when absent) and `human`, which is always on: no setting skips the yes to a fix
status        writes <checkpoint>/fix-work.json with the step, the time and any key=value given
tick          ticks each open task or checkpoint of the branch's task list (<specs>/todo.md) whose title names #<n>
              ("- [ ] Task 4: Take each code off once (#12)"), through the shared reader
              _shared/tasks.py; ticks nothing, and says so, when none names it
check-commit  exactly one commit since the start commit; its message is a "fix" commit naming
              #<n>; it holds at least one of the tests and at least one file of the scope; and
              no test or scope file is left uncommitted. With --finding, the subject ends with
              "(F3, #<n>)", and --scope is left out when only a test was missing, --tests when a
              lowered bar was put back (the scope is then the files restore_bar.py names)

Each prints one line of JSON. Exit 0 ok, 1 not ok, 2 cannot run.

Python 3, standard library only.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

from fix_common import analysis_of, BadInput, bad, emit, folders, git, norm, open_copy, read_json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import git_plain  # noqa: E402
import issue_id  # noqa: E402
import issue_name  # noqa: E402
import places  # noqa: E402
import run_check  # noqa: E402
import secret_check  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
import tasks as tasklist  # noqa: E402


def issue(args):
    typed = (args.typed or "").strip()
    ids = issue_id.of(args.repo)
    found = ids.typed(typed)
    if found is not None:
        return {"ok": True, "issue": str(found), "from": "typed"}
    if where.setting(args.home):
        mine = places.issue_dir(None, args.home).rsplit("/", 1)[1]
        return {"ok": True, "issue": mine, "from": "none" if mine == "_unfiled" else "session", "branch": ""}
    try:
        branch = git(args.repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    except BadInput:
        branch = ""
    found = ids.in_branch(branch, strict=True)
    if found is not None:
        return {"ok": True, "issue": str(found), "from": "branch", "branch": branch}
    return {"ok": True, "issue": "_unfiled", "from": "none", "branch": branch}


def read_issue(args, client):
    found = client.view_issue(args.issue)
    if not found:
        return {"ok": False, "issue": None, "note": "issue %s does not exist" % issue_id.shown(args.issue)}
    return {"ok": True, "issue": found}


def file_issue(args, client):
    try:
        made = client.create_issue(args.title.strip(), args.body.strip(), kind="Bug", labels=["bug"])
    except tracker.Waiting as exc:
        return {"ok": False, "issue": None, "plain": str(exc), "waits": exc.waits(), **({"found": asked} if (asked := unfiled_bug(getattr(args, "home", "."))) else {})}
    asked = unfiled_bug(getattr(args, "home", "."))
    return {"ok": True, "issue": made, "created": True, **({"found": asked} if asked else {})}


def unfiled(home):
    """(the folder of what has no issue yet, the text of what /specify-product found there of a bug, or "")."""
    old = os.path.join(home, places.path("context", home, issue_dir=places.issue_dir("_unfiled", home)))
    try:
        with open(os.path.join(old, "model-parts.md"), encoding="utf-8") as fh:
            return old, fh.read()
    except OSError:
        return old, ""


def unfiled_bug(home="."):
    """What was asked when /specify-product found a bug that had no issue yet, or None: whether it is the bug that is filed now, the command compares."""
    said = re.search(r"(?m)^What is asked: (.+)$", unfiled(home)[1])
    return said[1] if said else None


def take_unfiled(issue, home="."):
    """The lines of the model that /specify-product kept of this bug, and what the person gave for it, go to its issue. Nothing else of _unfiled does."""
    old, text = unfiled(home)
    new, moved = os.path.join(home, places.path("context", home, issue_dir=places.issue_dir(issue, home))), []
    given = os.path.basename(places.in_issue("given", home))
    names = [os.path.join(given, os.path.basename(p)) for p in re.findall(r"(?m)^- (\S.*/%s/.+)$" % re.escape(given), text.split("\n## ")[0])]
    for name in (["model-parts.md"] if text else []) + names:
        if os.path.isfile(os.path.join(old, name)) and not os.path.lexists(os.path.join(new, name)):
            os.makedirs(os.path.dirname(os.path.join(new, name)), exist_ok=True)
            os.replace(os.path.join(old, name), os.path.join(new, name))
            moved.append(name)
    return {"ok": bool(moved), "moved": moved, "plain": "What was found of this bug is kept with its issue." if moved else "Nothing was found of a bug that has no issue yet."}


def branch_apart(args, slug):
    """The issue's own copy of the code, on its branch."""
    try:
        place = where.of_run(args.home, places.issue_dir(args.issue, args.home), args.code)
    except where.Stop as exc:
        return {"ok": False, "plain": str(exc)}
    named = issue_name.said(place.issue, place.home, place).lstrip("#")
    name = "fix/%s" % "-".join(x for x in (named, slug) if x)
    if not args.cut:
        return {"ok": True, "branch": name}
    try:
        place = open_copy(place, name, args.setup_yes)
        where.begin(place)
    except where.NeedsYes as ask:
        return {"ok": False, "needs": "setup-yes", "show": str(ask), "plain": str(ask)}
    except where.Stop as exc:
        return {"ok": False, "branch": name, "plain": str(exc)}
    left = where.changed(place)
    if left:
        return {"ok": False, "branch": name, "plain": "A fix starts clean, and the copy of %s holds changes this work did not commit: %s." % (
            place.repository, ", ".join(left[:8]))}
    head = git(place.code, "rev-parse", "HEAD").strip()
    run = run_check.Run("fix-work", place.issue_dir, place.home)
    if run.data and not run.data.get("head"):
        run.data["head"] = head
        run.save()
    return {"ok": True, "branch": where.record(place)["branch"], "cut": True, "start_head": head, "code": where.seen(place), "where": place.says()}


def branch(args):
    words = re.findall(r"[a-z0-9]+", args.title.lower())[:5]
    slug = ("-".join(words) or "defect")[:40].strip("-")
    if where.setting(args.home):
        return branch_apart(args, slug)
    name = "fix/%s-%s" % (args.issue, slug)
    if not getattr(args, "cut", False):
        return {"ok": True, "branch": name}
    there = git(args.repo, "branch", "--list", name).strip()
    if not there and "origin" in git(args.repo, "remote").split():
        there = subprocess.run(["git", "-C", args.repo, "ls-remote", "--heads", "origin", name], capture_output=True, text=True).stdout.strip()
    if there:
        return {"ok": False, "branch": name, "plain": "A branch named %s is there already; it is never reused, reset or deleted." % name}
    git(args.repo, "switch", "-q", "-c", name)
    return {"ok": True, "branch": name, "cut": True, "start_head": git(args.repo, "rev-parse", "HEAD").strip(), "code": "."}


def commit(args):
    files, ours = [norm(f) for f in args.files], []
    if args.place.apart:
        files, ours = [f for f in files if not f.startswith(".garura/")], [f for f in files if f.startswith(".garura/")]
        folder = next((f for f in files if os.path.isdir(os.path.join(args.repo, f)) and not os.path.islink(os.path.join(args.repo, f))), None)
        wrong = where.not_the_teams(args.place, files) or (None if files else "No file of the code is named, so nothing was committed.") or (
            folder and "%s is a folder: name each file, so that nothing else goes into the commit." % folder)
        if wrong:
            return {"ok": False, "plain": wrong}
    found = subprocess.run([sys.executable, os.path.join(HERE, "..", "..", "_shared", "secret_check.py"), "--files"] + files,
                           capture_output=True, text=True, cwd=args.repo)
    if found.returncode:
        said = (found.stdout.strip().splitlines() or ["{}"])[-1]
        try:
            plain = json.loads(said).get("plain")
        except ValueError:
            plain = None
        return {"ok": False, "plain": plain or "A file looks like a secret, so nothing was committed."}
    cause = (analysis_of(args.analysis).get("cause") or {}) if args.analysis else {}
    said = "%s, and %s." % (cause["what"].rstrip(". "), cause["why"].rstrip(". ")) if cause.get("what") and cause.get("why") else ""
    body = " ".join(p for p in (said[:1].upper() + said[1:], (args.body or "").strip()) if p)
    done = args.place.apart and not git(args.repo, "status", "--porcelain", "--", *files).strip() and \
        git(args.repo, "rev-parse", "HEAD").strip() in where.record(args.place)["commits"]  # an earlier call made it, and the home's commit was refused
    if not done:
        git(args.repo, "add", "--", *files)
    named = issue_name.line(args.issue, args.home, args.place)
    if not done:
        git(args.repo, "commit", "-q", "-m", args.subject.strip(), *[w for text in (body, named) if text for w in ("-m", text)], "--", *files)
    left = [norm(n[3:]) for n in git_plain.names(git(args.repo, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all"))]
    out = {"ok": True, "commit": git(args.repo, "rev-parse", "--short", "HEAD").strip(), "files": files, "still_changed": left}
    if args.place.apart:
        where.keep(args.place, commits=[git(args.repo, "rev-parse", "HEAD").strip()])
        where.leave(args.place)
        folder = args.place.issue_dir + "/"
        ours += [folder + places.in_issue(w, args.home) for w in ("evidence",) if os.path.isdir(os.path.join(args.home, folder, places.in_issue(w, args.home)))]
        ours = list(dict.fromkeys(ours))
        secret = secret_check.refusal(args.home, [f for f in ours if os.path.isfile(os.path.join(args.home, f))])
        try:
            out["home"] = None if secret else where.commit_home(args.place, ours, "docs(runs): fix-work run%s" % issue_name.run_of(args.issue, args.home))
        except where.Stop as exc:
            return dict(out, ok=False, plain="The fix is committed. %s Put that right and run this again." % exc)
        out.update({"plain": secret} if secret else {})
    return out


def _setting(text, block, key):
    m = re.search(r"^%s:\s*\n((?:[ \t]+.*\n?)*)" % re.escape(block), text, re.M)
    if not m:
        return None
    k = re.search(r"^[ \t]+%s:\s*([^\s#]+)" % re.escape(key), m.group(1), re.M)
    return k.group(1) if k else None


def settings(args):
    try:
        with open(args.config, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        text = ""
    tries = _setting(text, "fix-work", "tries")
    return {"ok": True, "tries": int(tries) if tries and tries.isdigit() and int(tries) > 0 else 3,
            "human": "on"}  # a person always reads the analysis of a fix


def status(args):
    path = where.mine(os.path.join(places.path("checkpoint", issue_dir=args.issue_dir), "fix-work.json"))
    data = {}
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except ValueError:
            data = {}
    data["step"] = args.step
    data["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    for pair in args.set or []:
        key, _, value = pair.partition("=")
        data[key] = value
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    return {"ok": True, "status": path, "data": data}


def tick(args):
    args.todo = args.todo or tasklist.todo_of()
    if not os.path.isfile(args.todo):
        return {"ok": True, "ticked": [], "note": "no %s" % args.todo}
    names = issue_id.names(args.issue)
    text = tasklist.read(args.todo)
    ticked = []
    for item in tasklist.open_items(tasklist.parse_todo(text)["items"]):
        if names.search(item["title"]):
            text, line = tasklist.tick_text(text, item["id"])
            ticked.append(line)
    if ticked:
        with open(args.todo, "w", encoding="utf-8") as fh:
            fh.write(text)
    return {"ok": True, "ticked": ticked,
            "note": None if ticked else "no open task names %s" % issue_id.shown(args.issue)}


def check_commit(args):
    problems = []
    commits = git(args.repo, "rev-list", "%s..HEAD" % args.start_head).split()
    if len(commits) != 1:
        problems.append("There are %d commits since the start; the test and the fix go in one." % len(commits))
        return {"ok": False, "problems": problems}
    message = git(args.repo, "log", "-1", "--format=%B").strip()
    files = {norm(f) for f in git_plain.names(git(args.repo, "show", "--no-renames", "--name-only", "-z", "--format=", "HEAD"))}
    if not re.match(r"^fix(\([^)]*\))?!?: \S", message):
        problems.append("The commit message is not a conventional 'fix' commit.")
    named = issue_name.said(args.issue, args.home, args.place)
    if named and not issue_id.names(args.issue).search(message):
        problems.append("The commit message does not name %s." % issue_id.shown(args.issue))
    ends = "(%s)" % ", ".join(x for x in (args.finding, named) if x)
    if args.finding and not message.splitlines()[0].strip().endswith(ends):
        problems.append("The commit's subject does not end with %s, so the next review cannot tell what it fixed." % ends)
    tests = {norm(t) for t in args.tests}
    scope = {norm(s) for s in args.scope}
    if not tests and not scope or not args.finding and not (tests and scope):
        raise BadInput("name the tests and the scope; a finding may leave one of them out")
    if tests and not files & tests:
        problems.append("The commit holds none of the tests that prove the defect.")
    if scope and not files & scope:
        problems.append("The commit holds no file of the fix's scope.")
    for line in git_plain.names(git(args.repo, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all")):
        path = norm(line[3:])
        if path in tests or path in scope:
            problems.append("%s is changed but not in the commit." % path)
    return {"ok": not problems, "commit": commits[0], "files": sorted(files), "problems": problems}


def main(argv=None, client=None):
    p = argparse.ArgumentParser(description="The mechanical steps of a fix-work run.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("issue")
    s.add_argument("--typed", default="")
    where.arguments(s)
    s = sub.add_parser("read-issue")
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--config", default=".garura/core/config.yaml")
    s = sub.add_parser("file-issue")
    s.add_argument("--title", required=True)
    s.add_argument("--body")
    s.add_argument("--analysis")
    s.add_argument("--config", default=".garura/core/config.yaml")
    s = sub.add_parser("take")
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s = sub.add_parser("branch")
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--title", required=True)
    s.add_argument("--cut", action="store_true")
    s.add_argument("--setup-yes", default="")
    where.arguments(s)
    s = sub.add_parser("commit")
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--subject", required=True)
    s.add_argument("--body")
    s.add_argument("--analysis")
    s.add_argument("--files", nargs="+", required=True)
    where.arguments(s)
    s = sub.add_parser("settings")
    s.add_argument("--config", default=".garura/core/config.yaml")
    s = sub.add_parser("status")
    s.add_argument("--issue-dir", required=True)
    s.add_argument("--step", required=True)
    s.add_argument("--set", nargs="*")
    s = sub.add_parser("tick")
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--todo")
    s = sub.add_parser("check-commit")
    s.add_argument("--start-head", required=True)
    s.add_argument("--issue", type=issue_id.typed_text, required=True)
    s.add_argument("--tests", nargs="+", default=[])
    s.add_argument("--scope", nargs="+", default=[])
    s.add_argument("--finding")
    where.arguments(s)
    args = p.parse_args(argv)
    refused = where.refuse("fix-work", getattr(args, "home", None) or ".")
    if refused:
        return emit(refused)
    steps = {"issue": issue, "branch": branch, "settings": settings, "status": status,
             "tick": tick, "commit": commit, "check-commit": check_commit}
    try:
        if args.cmd in ("commit", "check-commit"):
            folders(args)
        elif args.cmd in ("issue", "branch"):
            one = not where.setting(args.home or ".")
            args.repo = args.home = args.home or (args.code if one else None) or "."
        if args.cmd == "take":
            return emit(take_unfiled(args.issue))
        if args.cmd in ("read-issue", "file-issue"):
            client = client or tracker.Tracker(tracker.read_config(args.config))
            step = read_issue if args.cmd == "read-issue" else file_issue
            return emit(step(args, client))
        return emit(steps[args.cmd](args))
    except (tracker.HostError, tracker.Unsupported) as exc:
        return emit({"ok": False, "error": str(exc)})
    except (where.Stop, places.settings.BadSetting) as exc:
        return emit({"ok": False, "plain": str(exc)})
    except BadInput as exc:
        return bad("fix_run.py", exc)


if __name__ == "__main__":
    sys.exit(main())
