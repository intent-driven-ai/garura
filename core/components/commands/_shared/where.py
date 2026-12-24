#!/usr/bin/env python3
"""Garura's home and the team's code: the one place that says where each is, for one issue (#1206).

The HOME is the folder that holds Garura: the product model, the issues, the plans and the records. The CODE is the folder that
holds what is built. In most projects they are one folder, and nothing is set. When they are apart, the home's config names each
code repository under `code:`

    code:
      web-app:
        path: ../web-app       the team's clone, seen from the home
        remote: https://gitlab.example.com/shop/web-app.git
        platform: gitlab       where its merge requests open: github, gitlab or local (then `remote` may be left out)
        base: main             (may be left out) the branch work starts from; else the host's own default
        setup: npm ci          (may be left out) run once in each new copy

An executor is one issue in one repository. It works in a copy of its own, a git worktree of the team's clone in
<home>/.garura/copies/<issue>/<repository>/, which git in the home never sees. The team's clone is fetched into, and its files and
its branch are never touched. What is kept for each repository inside an issue, so that two executors never meet:

    the copy                <home>/.garura/copies/<issue>/<repository>/        this machine only
    the working files       <context>/<command>@<repository>/                 Place.work(command)
    branch, base, commits,  <evidence>/code/<repository>.json                 keep() and record(): committed with the notes, and
    request, landing                                                          with no path of this machine in it
    whose session, and the  <checkpoint>/code.json                            this machine only
    changes it left

    find(home, issue_dir, code, typed, session, of_product)   the Place of one issue: the repository typed, else the one this
                                          session works in, else the only one the issue has, else the product's, else the only one set
    open_copy(place, branch)              the same Place with its copy, made when it is not there: the branch is cut from the newest base
    begin(place)                          what a run starts with: no change in the copy that this work did not make
    leave(place)                          what a run ends with: remembers the changes it leaves
    code_of(place)                        the code's folder, or Stop when there is no copy yet
    changed(place)                        the paths with an uncommitted change in the code
    keep(place, commits, request, landed) add to the record of the repository; record(place) reads it
    needs(home, issue_dir, code, names)   the repositories the plan says the issue needs
    waits(home, issue_dir)                those whose work has not landed: the issue closes when none is left
    clear(place)                          remove the copy, never one that holds something unsaved
    issue_of_session(home, session)       the issue a session works on, where no branch of the home can say it
    not_yet(command, home), refuse(...)   why a command cannot run with the code apart, or None; its first script asks
    not_the_teams(place, paths)           why these files may not go into the team's repository, or None

A script takes its folders in one way, and guesses none:

    where.arguments(parser)      adds --home and --code (older names --root and --repo), --issue-dir
    place = where.of(args)       place.home, place.code

Every way a folder can be wrong is a Stop, whose text is the one plain line for the person. Nothing else is used in its place.

    python3 where.py show  --issue-dir <I> [--code <repository>]    where the home and the code are, and which repositories wait
    python3 where.py clear --issue-dir <I> [--code <repository>]    remove the copy

Each prints one line of JSON. Exit 0 ok, 1 stopped. Python 3, standard library only.
"""
import argparse
import contextlib
import datetime
import fcntl
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import garura_install  # noqa: E402
import places  # noqa: E402
import settings  # noqa: E402
import tracker  # noqa: E402
from issue_id import shown  # noqa: E402

COPIES = ".garura/copies"
KEYS = ("path", "remote", "platform", "base", "setup")
PLATFORMS = ("github", "gitlab", "local")
AT = "@"  # between a command and a repository in the name of a working folder: neither can hold it


class Stop(Exception):
    """The run stops here, and this is what the person is told."""


class Place:
    """The home and the code of one issue in one repository. `code` is None while its copy is not made."""

    def __init__(self, home, code, issue_dir=None, repository=None, entry=None, session=None):
        self.home, self.code, self.issue_dir = home, code, issue_dir
        self.repository, self.entry, self.session = repository, entry, session
        self.apart = repository is not None
        self.issue = os.path.basename(issue_dir.rstrip("/")) if issue_dir else None

    def work(self, command):
        """The command's working folder inside the issue's."""
        name = command + AT + self.repository if self.apart else command
        return "/".join((places.path("context", self.home, issue_dir=self.issue_dir), name))

    def says(self):
        """The line a run starts with, or None when home and code are one folder."""
        if not self.apart:
            return None
        return "Home: here. Code: %s, in its own copy for %s, from %s." % (self.repository, shown(self.issue), record(self).get("base") or "its base")

    @property
    def team(self):
        """The team's own clone."""
        return os.path.normpath(os.path.join(self.home, self.entry["path"]))

    @property
    def copy(self):
        return os.path.join(os.path.abspath(self.home), COPIES, self.issue, self.repository)


def command_of(name):
    """(the command, the repository or None) a working folder is named by."""
    command, _, repository = name.partition(AT)
    return command, repository or None


# --- plumbing --------------------------------------------------------------------------------------

def git(at, *args):
    """(exit code, what it printed, what it complained of)."""
    done = subprocess.run(["git", "-C", at, *args], capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr.strip()


def must(what, at, *args):
    code, out, err = git(at, *args)
    if code != 0:
        raise Stop("%s: %s" % (what, no_login(err or out.strip() or "git gave no reason")[-300:]))
    return out.strip()


def no_login(text):
    return re.sub(r"(\w+://)[^/@\s]+@", r"\1", text)


@contextlib.contextmanager
def held(home, name):
    """One at a time, over every session of the home."""
    folder = os.path.join(home, COPIES)
    os.makedirs(folder, exist_ok=True)
    ignore = os.path.join(folder, ".gitignore")
    if not os.path.isfile(ignore):
        with open(ignore, "w", encoding="utf-8") as fh:
            fh.write("*\n")
    with open(os.path.join(folder, ".%s.lock" % name), "w", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise Stop("%s cannot be read: %s." % (os.path.basename(path), exc)) from exc
    return data if isinstance(data, dict) else {}


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    os.replace(path + ".new", path)


def now():
    return datetime.datetime.now().isoformat(timespec="microseconds")


# --- the setting -----------------------------------------------------------------------------------

def setting(home="."):
    """The `code:` block of the home's config, as it stands there; None when there is none."""
    return settings.code_of(home)


WORKS_APART = ()  # the commands built for code outside the home; #1206 adds each with its step


def not_yet(command, home="."):
    """The line that refuses a command that is not built for it, or None. Its first script asks, before it does anything."""
    if command in WORKS_APART or not setting(home):
        return None
    return "/%s cannot work yet on code outside the home. Nothing was changed." % command


def refuse(command, home="."):
    """The answer such a script prints, or None."""
    line = not_yet(command, home)
    return {"ok": False, "next": "stop", "plain": line} if line else None


def entries(code, home="."):
    """{repository: its lines} of the `code:` block, each line checked; {} when home and code are one folder."""
    if code in (None, {}, ""):
        return {}
    if not isinstance(code, dict):
        raise Stop("%s must give each code repository a name of its own under `code:`." % settings.CONFIG)
    out, seen, here = {}, {}, os.path.realpath(home)
    for name, lines in code.items():
        say = "%s, under `code:`: " % settings.CONFIG
        if not places.is_name(name):
            raise Stop("%s%s is no name for a repository: use lower-case letters, digits and hyphens, such as web-app." % (say, name))
        if not isinstance(lines, dict):
            raise Stop("%s%s needs a path, a remote and a platform." % (say, name))
        for key in lines:
            if key not in KEYS:
                raise Stop("%s%s holds %s, which Garura does not know. Its lines are %s." % (say, name, key, ", ".join(KEYS)))
        entry = {k: str(v).strip() for k, v in lines.items() if v not in (None, "", {})}
        if entry.get("platform") not in PLATFORMS:
            raise Stop("%s%s needs `platform`, where its merge requests open: github, gitlab or local." % (say, name))
        for key in ("path",) + (("remote",) if entry["platform"] != "local" else ()):
            if key not in entry:
                raise Stop("%s%s needs `%s`." % (say, name, key))
        folder = os.path.realpath(os.path.join(home, entry["path"]))
        if folder == here:
            raise Stop("%s%s is the home itself. When home and code are one folder, leave `code:` out." % (say, name))
        if here.startswith(folder + os.sep):
            raise Stop("%s%s holds the home, so Garura's files would stand in the team's code. Put the home in a folder of its own." % (say, name))
        if folder in seen:
            raise Stop("%s%s and %s are the same folder." % (say, seen[folder], name))
        seen[folder] = name
        out[name] = entry
    return out


def _parts(remote):
    """(host or None, path) of a git address, however it is written."""
    text = str(remote or "").strip().rstrip("/")
    m = re.match(r"^\w[\w+.-]*://(?:[^/@]*@)?([^/:]*)(?::\d+)?/(.*)$", text)
    if not m and not text.startswith(("/", ".", "~")):
        m = re.match(r"^(?:[^/@:]+@)?([^/:]+):(?!//)(.*)$", text)
    host, path = (m[1].lower(), m[2].strip("/")) if m else (None, text)
    return host or None, path[:-4] if path.endswith(".git") else path


def same_remote(a, b):
    (host_a, path_a), (host_b, path_b) = _parts(a), _parts(b)
    if host_a is None and host_b is None:
        return os.path.realpath(path_a) == os.path.realpath(path_b)
    return host_a == host_b and path_a.lower() == path_b.lower()


def slug(remote):
    host, path = _parts(remote)
    return path if host else os.path.basename(path)


# --- which repository ------------------------------------------------------------------------------

def _record_file(home, issue_dir, repository):
    return os.path.join(home, places.path("evidence", home, issue_dir=issue_dir), "code", repository + ".json")


def _local_file(home, issue_dir):
    return os.path.join(home, places.path("checkpoint", home, issue_dir=issue_dir), "code.json")


def _of_issue(home, issue_dir):
    """{repository: its record} of the issue."""
    found = {os.path.basename(f)[:-5]: read_json(f) for f in sorted(glob.glob(_record_file(glob.escape(home), issue_dir, "*")))}
    return {name: data for name, data in found.items() if data.get("repository")}


def _not_set(given, known):
    return "%s is not set under `code:` in %s. Name one that is: %s." % (given, settings.CONFIG, ", ".join(known) or "there is none")


def which(home, issue_dir, known, typed=None, session=None, of_product=None):
    if typed:
        if typed not in known:
            raise Stop(_not_set(typed, known))
        return typed
    mine = ((read_json(_local_file(home, issue_dir)).get("sessions") or {}).get(session or "") or {}).get("repository")
    for found in ([mine], _of_issue(home, issue_dir), of_product or [], known):
        found = [n for n in found if n in known]
        if len(found) == 1:
            return found[0]
        if len(found) > 1:
            raise Stop("Which code repository is this work in: %s? Type it with the command, such as --code %s." % (", ".join(found), found[-1]))
    raise Stop("No code repository is set under `code:` in %s." % settings.CONFIG)


def find(home, issue_dir, code, typed=None, session=None, of_product=None):
    """The Place of an issue. With no `code` setting, home and code are one folder. A copy that is there is checked."""
    known = entries(code, home)
    if not known:
        return Place(home, home, issue_dir, session=session)
    name = which(home, issue_dir, known, typed, session, of_product)
    place = Place(home, None, issue_dir, name, known[name], session)
    if os.path.lexists(place.copy):
        _check_team(place)
        _check_copy(place)
        place.code = place.copy
    return place


# --- each way a folder can be wrong ------------------------------------------------------------------

def _check_team(place):
    path, wanted = place.entry["path"], place.entry.get("remote")
    if not os.path.isdir(place.team):
        raise Stop("%s is not at %s. Clone it there, or correct `path` under `code:` in %s." % (place.repository, path, settings.CONFIG))
    code, top, _ = git(place.team, "rev-parse", "--show-toplevel")
    if code != 0 or os.path.realpath(top.strip()) != os.path.realpath(place.team):
        raise Stop("%s is not a git repository." % path)
    if not wanted:
        return
    found = [git(place.team, *args)[1].strip() for args in (("config", "remote.origin.url"), ("remote", "get-url", "origin"))]
    if not any(found):
        raise Stop("%s has no remote named origin, so nothing says that it is %s." % (path, slug(wanted)))
    beside = [os.path.join(place.team, f) if _parts(f)[0] is None and not os.path.isabs(f) else f for f in found if f]
    if not any(same_remote(f, wanted) for f in beside):
        raise Stop("%s is a clone of %s, not of %s." % (path, slug(found[0] or found[1]), slug(wanted)))


def _common(at):
    code, out, _ = git(at, "rev-parse", "--git-common-dir")
    return os.path.realpath(os.path.join(at, out.strip())) if code == 0 else None


def _check_copy(place):
    says = "The copy of %s for %s" % (place.repository, shown(place.issue))
    code, top, _ = git(place.copy, "rev-parse", "--show-toplevel") if os.path.isdir(place.copy) and not os.path.islink(place.copy) else (1, "", "")
    if code != 0 or os.path.realpath(top.strip()) != os.path.realpath(place.copy) or _common(place.copy) != _common(place.team):
        raise Stop("%s/%s/%s is not the copy of %s that Garura made. Move it away, and run this again." % (COPIES, place.issue, place.repository, place.repository))
    wanted, on = record(place).get("branch"), git(place.copy, "symbolic-ref", "--short", "-q", "HEAD")[1].strip()
    if on != wanted:
        raise Stop("%s is on %s, not on %s." % (says, on or "no branch", wanted or "a branch of this issue"))


def code_of(place):
    if not place.code:
        raise Stop("There is no copy of %s for %s yet: the command that starts the work makes it." % (place.repository, shown(place.issue)))
    return place.code


def changed(place):
    code, out, err = git(code_of(place), "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames")
    if code != 0:
        raise Stop("What changed in the code cannot be read: %s" % err[-300:])
    return sorted(e[3:] for e in out.split("\0") if len(e) > 3)


def _print_of(place, path):
    full = os.path.join(place.code, path)
    if os.path.islink(full):
        return "link " + os.readlink(full)
    if not os.path.isfile(full):
        return "gone"
    with open(full, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def begin(place):
    """Refuse a copy with a change this work did not make. One folder for both is judged by each command, as always."""
    if not place.apart:
        return
    ours = (read_json(_local_file(place.home, place.issue_dir)).get("left") or {}).get(place.repository) or {}
    strange = [p for p in changed(place) if ours.get(p) != _print_of(place, p)]
    if strange:
        raise Stop("The copy of %s for %s holds changes this work did not make: %s. Commit them or take them out." % (
            place.repository, shown(place.issue), ", ".join(strange)))
    _remember(place)


def _remember(place, **more):
    """Whose session works in which repository, and what is known of its copy on this machine."""
    path = _local_file(place.home, place.issue_dir)
    with held(place.home, "record"):
        data = read_json(path)
        if place.session:
            data.setdefault("sessions", {})[place.session] = {"repository": place.repository, "at": now()}
        for key, value in more.items():
            data.setdefault(key, {})[place.repository] = value
        write_json(path, data)


def leave(place):
    """Remember what this run leaves uncommitted, so the next one knows it for its own work."""
    if place.apart:
        _remember(place, left={p: _print_of(place, p) for p in changed(place)})


def not_the_teams(place, paths):
    """Garura's own files never go into the team's repository."""
    if not place.apart:
        return None
    laid = garura_install.read(place.home)
    bad = [p for p in paths if p == ".garura" or p.startswith(".garura/") or garura_install.ours(p, laid)]
    return "This commit holds files of Garura: %s. They stay in the home. Nothing was committed." % ", ".join(bad) if bad else None


# --- the record ------------------------------------------------------------------------------------

def record(place):
    if not place.apart:
        return {}
    found = read_json(_record_file(place.home, place.issue_dir, place.repository))
    return dict({"repository": place.repository, "branch": None, "base": None, "start": None, "commits": [], "request": None, "landed": None}, **found)


def keep(place, commits=(), request=None, landed=None, **more):
    """Add to the record. A commit after a landing opens the work again: what landed goes to `landed_before`."""
    if not place.apart:
        return {}
    with held(place.home, "record"):
        data = record(place)
        new = [c for c in commits if c not in data["commits"]]
        data["commits"] = data["commits"] + new
        if new and data["landed"]:
            data["landed_before"] = data.get("landed_before", []) + [data["landed"]]
            data["landed"] = None
        data.update({k: v for k, v in dict(more, request=request).items() if v is not None})
        if landed:
            data["landed"] = dict({"at": now()[:19]}, **landed)
        write_json(_record_file(place.home, place.issue_dir, place.repository), data)
    return data


ONE_FOLDER = "home"  # the record's name where home and code are one folder


def landed_here(home, issue_dir, issue, merge):
    """In one folder: keep the commit an issue landed as, when its commits may not name it (issue_name.py). None when they do."""
    import issue_name  # it asks this file about addresses
    if not merge or issue_name.said(issue, home):
        return None
    path = _record_file(home, issue_dir, ONE_FOLDER)
    landed = [c for c in read_json(path).get("landed") or [] if c != merge] + [merge]
    write_json(path, {"landed": landed})
    return os.path.relpath(path, home)


def landings_here(home, issue_dir):
    """The commits landed_here kept, the oldest first."""
    return read_json(_record_file(home, issue_dir, ONE_FOLDER)).get("landed") or []


def needs(home, issue_dir, code, names):
    """Record that the issue needs these repositories, so that it waits for each of them."""
    known = entries(code, home)
    for name in names:
        if name not in known:
            raise Stop(_not_set(name, known))
    for name in names:
        keep(Place(home, None, issue_dir, name, known[name]))


def waits(home, issue_dir):
    return [name for name, data in _of_issue(home, issue_dir).items() if not data.get("landed")]


def issue_of_session(home, session):
    if not session:
        return None
    found = []
    for path in glob.glob(os.path.join(glob.escape(home), places.path("issues", home), "*", places.in_issue("checkpoint", home), "code.json")):
        mine = (read_json(path).get("sessions") or {}).get(session)
        if mine:
            found.append((mine.get("at") or "", os.path.basename(os.path.dirname(os.path.dirname(path)))))
    return max(found)[1] if found else None


# --- the copy --------------------------------------------------------------------------------------

def _has(at, ref):
    return git(at, "rev-parse", "--verify", "--quiet", ref + "^{commit}")[0] == 0


def _add(place, branch):
    """Make the worktree: on the branch the issue already has, else on a new one from the newest base."""
    team, kept, hosted = place.team, record(place), "remote" in place.entry
    if hosted:
        must("The host of %s could not be reached" % place.repository, team, "fetch", "--quiet", "origin")
    base = kept["base"] or place.entry.get("base") or tracker.default_branch(team)
    onto = "origin/" + base if hosted else base
    if not _has(team, onto):
        raise Stop("%s has no branch %s to start from. Correct `base` under `code:` in %s." % (place.repository, base, settings.CONFIG))
    mine = kept["branch"]
    branch = mine or branch
    here, there = _has(team, "refs/heads/" + branch), hosted and _has(team, "refs/remotes/origin/" + branch)
    if hosted and not there and not mine:  # a name just made on the host, which a clone may not fetch
        there = bool(must("The host of %s could not be asked for its branches" % place.repository, team, "ls-remote", "--heads", "origin", "refs/heads/" + branch))
    if (here or there) and not mine:
        raise Stop("%s has a branch %s there already, and this work did not make it. It is never reused, reset or deleted." % (place.repository, branch))
    git(team, "worktree", "prune")
    os.makedirs(os.path.dirname(place.copy), exist_ok=True)
    if not mine:
        keep(place, branch=branch, base=base, start=must("The base cannot be read", team, "rev-parse", onto + "^{commit}"))
    args = [place.copy, branch] if here else ["--no-track", "-b", branch, place.copy, "origin/" + branch if there else onto]
    code, _, err = git(team, "worktree", "add", "--quiet", *args)
    if code != 0:
        if not mine:  # nothing was made, so nothing is claimed
            with held(place.home, "record"):
                write_json(_record_file(place.home, place.issue_dir, place.repository), kept)
        raise Stop("The copy of %s for %s could not be made: %s" % (place.repository, shown(place.issue), err[-300:]))


def open_copy(place, branch):
    """The Place with its copy, on the issue's branch. A copy that is there already is used as it is."""
    if not place.apart:
        return place
    if not place.issue or place.issue == "_unfiled":
        raise Stop("Work on %s needs an issue first, so that it gets a copy of its own." % place.repository)
    with held(place.home, "copies"):
        _check_team(place)
        if os.path.lexists(place.copy):
            _check_copy(place)
        else:
            _add(place, branch)
            _remember(place, left={}, ready=False)
    out = Place(place.home, place.copy, place.issue_dir, place.repository, place.entry, place.session)
    with held(place.home, "%s-%s" % (place.issue, place.repository)):
        if not (read_json(_local_file(place.home, place.issue_dir)).get("ready") or {}).get(place.repository):
            _set_up(out)
    _remember(out)
    return out


def _set_up(place):
    command = place.entry.get("setup")
    if command:
        done = subprocess.run(command, shell=True, cwd=place.code, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        if done.returncode != 0:
            last = [ln.strip() for ln in done.stdout.splitlines() if ln.strip()]
            raise Stop("The copy of %s for %s could not be set up: `%s` failed%s" % (
                place.repository, shown(place.issue), command, ": " + no_login(last[-1])[:300] if last else "."))
    _remember(place, ready=True, left={p: _print_of(place, p) for p in changed(place)})


def clear(place):
    """Remove the copy. One with a change nobody committed, or a commit that is nowhere else, is kept."""
    if not place.apart or not place.code:
        return
    says = "The copy of %s for %s is kept: it holds work that is not saved or not pushed." % (place.repository, shown(place.issue))
    left = changed(place)
    if left:
        raise Stop(says + " Not saved: %s." % ", ".join(left))
    kept = record(place)
    safe = ["--remotes"] + ([kept["base"]] if "remote" not in place.entry and kept["base"] else [])
    landed = (kept.get("landed") or {}).get("head")
    safe += [landed] if landed and _has(place.code, landed) else []
    alone = int(must("Its commits cannot be read", place.code, "rev-list", "--count", "HEAD", "--not", *safe))
    if alone:
        raise Stop(says + " Not pushed: %d commit%s." % (alone, "" if alone == 1 else "s"))
    with held(place.home, "copies"):
        must("git could not remove the copy of %s for %s" % (place.repository, shown(place.issue)), place.team, "worktree", "remove", place.copy)
        with contextlib.suppress(OSError):  # another repository's copy of this issue is still there
            os.rmdir(os.path.dirname(place.copy))
    place.code = None


# --- one way for every script ------------------------------------------------------------------------

def arguments(parser, issue=True):
    """The folders every script takes. `issue=False` where the script already has its own --issue-dir."""
    parser.add_argument("--home", "--root", dest="home", help="the folder that holds Garura; the folder at hand when left out")
    parser.add_argument("--code", "--repo", dest="code", help="the code repository of the issue; needed only when it has several")
    if issue:
        parser.add_argument("--issue-dir", dest="issue_dir")


def _issue_dir(args, home, session):
    """The issue's folder: the one given, else that of the issue this session works on."""
    given, mine = getattr(args, "issue_dir", None), issue_of_session(home, session)
    if not given and not mine:
        raise Stop("The code of this project is in a repository of its own, so say which issue this is for: --issue-dir <the issue's folder>.")
    return given or "%s/%s" % (places.path("issues", home), mine)


def of(args, code=None, session=None):
    """The Place a script works in. Apart, the code is the issue's own copy, and any other folder is refused."""
    code = code if code is not None else setting(args.home or ".")
    if not code:
        given = args.home or args.code or "."
        return Place(given, args.code or given, getattr(args, "issue_dir", None))
    home, known = args.home or ".", entries(code, args.home or ".")
    session = session or os.environ.get("CLAUDE_CODE_SESSION_ID")
    place = find(home, _issue_dir(args, home, session), code, args.code if args.code in known else None, session)
    typed = args.code in known
    code_of(place)
    if args.code and not typed and os.path.realpath(args.code) != os.path.realpath(place.code):
        raise Stop(_not_set(args.code, known))
    return place


def main(argv=None):
    p = argparse.ArgumentParser(description="Where the home and the code of an issue are.")
    p.add_argument("do", choices=("show", "clear"))
    arguments(p)
    a = p.parse_args(argv)
    try:
        home, session = a.home or ".", os.environ.get("CLAUDE_CODE_SESSION_ID")
        code = setting(home)
        place = find(home, _issue_dir(a, home, session) if code else a.issue_dir, code, a.code, session)
        if a.do == "clear":
            clear(place)
        out = {"ok": True, "apart": place.apart, "home": place.home, "code": place.code, "repository": place.repository,
               "plain": place.says() or "Home and code are one folder."}
        if place.apart:
            out.update(record(place), waits=waits(place.home, place.issue_dir))
    except (Stop, settings.BadSetting) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
