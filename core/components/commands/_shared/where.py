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
    the working files       <context>/<command>@<repository>/                 mine(path) gives it, for any path of a command's own
    branch, base, commits,  <evidence>/code/<repository>.json                 keep() and record(): committed with the notes, and
    request, landing                                                          with no path of this machine in it
    whose session, and the  <checkpoint>/code.json                            this machine only
    changes it left

    find(home, issue_dir, code, typed, session, of_product)   the Place of one issue: the repository typed, else the one this
                                          session works in, else the only one the issue has, else the product's, else the only one set
    allow_setup(place)                    the person said yes to the repository's `setup` line, on this machine; until then open_copy
                                          raises NeedsYes, which holds the line to show. The yes is kept in ~/.garura/, in no repository
    open_copy(place, branch)              the same Place with its copy, made when it is not there: the branch is cut from the newest base
    begin(place)                          what a run starts with: no change in the copy that this work did not make
    leave(place)                          what a run ends with: remembers the changes it leaves
    code_of(place)                        the code's folder, or Stop when there is no copy yet
    changed(place)                        the paths with an uncommitted change in the code
    keep(place, commits, request, landed) add to the record of the repository; record(place) reads it
    needs(home, issue_dir, code, names)   the repositories the plan says the issue needs
    waits(home, issue_dir)                those whose work has not landed: the issue closes when none is left
    clear(place)                          remove the copy, and its branch once it landed; never one that holds something unsaved
    copies(home, issue, repository)       the Place of each copy that is there; sessions(home, issue_dir) who works where
    issue_of_session(home, session)       the issue a session works on, where no branch of the home can say it
    not_yet(command, home), refuse(...)   why a command cannot run with the code apart, or None; its first script asks
    not_the_teams(place, paths)           why these files may not go into the team's repository, or None

A script takes its folders in one way, and guesses none:

    where.arguments(parser)      adds --home and --code (older names --root and --repo), --issue-dir
    place = where.of(args)       place.home, place.code

Every way a folder can be wrong is a Stop, whose text is the one plain line for the person. Nothing else is used in its place.

    python3 where.py show  --issue-dir <I> [--code <repository>]    where the home and the code are, and which repositories wait
    python3 where.py clear --issue-dir <I> [--code <repository>]    remove the copy
    python3 where.py commit --issue-dir <I> [--message "<subject>"] [--files <file> ...]  commit the issue's plan, records and reviews in the home, and nothing else
    python3 where.py allow-setup --issue-dir <I> [--code <repository>]   a person at a terminal says yes to the set-up line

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
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import garura_install  # noqa: E402
import places  # noqa: E402
import secret_check  # noqa: E402
import settings  # noqa: E402
import tracker  # noqa: E402
import issue_id  # noqa: E402
from issue_id import shown  # noqa: E402

COPIES = ".garura/copies"
KEYS = ("path", "remote", "platform", "base", "setup")
PLATFORMS = ("github", "gitlab", "local")
LOGIN = re.compile(r"(?i)(?:https?://[^/@\s]+@|\w[\w+.-]*://[^/@:\s]*:[^/@\s]+@)")  # a name or a password in an address
FULL = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
BUILT = re.compile(r"(^|/)(__pycache__|node_modules|\.pytest_cache|\.mypy_cache|\.ruff_cache|\.venv|venv|dist|build|out|coverage|htmlcov|target|\.next|\.cache)/|"
                   r"(^|/)(\.DS_Store|Thumbs\.db|\.coverage)$|\.(log|tmp|pyc)$")  # what a tool makes again
AT = "@"  # between a command and a repository in the name of a working folder: neither can hold it


class Stop(Exception):
    """The run stops here, and this is what the person is told."""


class Which(Stop):
    """Several repositories, and nothing says which: the person is asked once."""


class NeedsYes(Stop):
    """The person has not seen the set-up line of a repository on this machine. `line` is what they say yes to: allow_setup()."""

    def __init__(self, place):
        repository, line = place.repository, place.entry["setup"]
        super().__init__("%s sets a command that runs once in each new copy, and nobody has said yes to it on this machine:\n\n    %s\n\n"
                         "Say yes to run it, or take `setup` out under `code:` in %s." % (repository, line, settings.CONFIG))
        self.place, self.repository, self.line = place, repository, line


class Place:
    """The home and the code of one issue in one repository. `code` is None while its copy is not made."""

    def __init__(self, home, code, issue_dir=None, repository=None, entry=None, session=None):
        self.home, self.code, self.issue_dir = home, code, issue_dir
        self.repository, self.entry, self.session = repository, entry, session
        self.apart = repository is not None
        self.whole = False  # the whole issue is worked on, in the home, and its code is elsewhere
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
        return os.path.realpath(os.path.join(self.home, self.entry["path"]))

    @property
    def copy(self):
        return os.path.join(os.path.abspath(self.home), COPIES, self.issue, self.repository)


def command_of(name):
    """(the command, the repository or None) a working folder is named by."""
    command, _, repository = name.partition(AT)
    return command, repository or None


# --- plumbing --------------------------------------------------------------------------------------

NETWORK, HERE_ONLY, SET_UP = 300, 120, 1800  # seconds before a call that hangs, for a password or a host, is ended


def run(command, cwd, limit):
    """(exit code, what it printed, what it complained of). It asks nobody anything, and after `limit` seconds it is ended with all
    it started. A command that is a text runs in a shell."""
    made = subprocess.Popen(command, shell=isinstance(command, str), cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, errors="replace", start_new_session=True, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    try:
        out, err = made.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(OSError):
            os.killpg(made.pid, signal.SIGKILL)
        made.communicate()
        return 124, "", "it did not end within %d seconds" % limit
    return made.returncode, out, err


def git(at, *args):
    """(exit code, what it printed, what it complained of, with no login in it)."""
    limit = NETWORK if args[0] in ("fetch", "ls-remote") else SET_UP if args[:2] == ("worktree", "add") else HERE_ONLY
    code, out, err = run(["git", "-c", "safe.bareRepository=explicit", "-C", at, *args], None, limit)
    return code, out, no_login(err.strip())


def must(what, at, *args):
    code, out, err = git(at, *args)
    if code != 0:
        raise Stop("%s: %s" % (what, (err or no_login(out.strip()) or "git gave no reason")[-300:]))
    return out.strip()


def no_login(text):
    return re.sub(r"(\w+://)[^/@\s]+@", r"\1", text)


@contextlib.contextmanager
def held(home, name):
    """One at a time, over every session of the home."""
    folder = os.path.join(home, COPIES)
    os.makedirs(folder, exist_ok=True)
    _within(folder, home)
    with _no_link(os.path.join(folder, ".gitignore")) as fh:
        if fh.read() != "*\n":
            fh.seek(0)
            fh.truncate()
            fh.write("*\n")
    with _no_link(os.path.join(folder, ".%s.lock" % name)) as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield


def _within(folder, root):
    """Stop when a folder about to be written in is not inside `root` once its links are followed."""
    real, inside = os.path.realpath(folder), os.path.realpath(root)
    if real != inside and not real.startswith(inside + os.sep):
        raise Stop("%s leads out of %s by a link, so nothing was written there." % (os.path.relpath(folder, root), "Garura's home"))


def _no_link(path):
    """A file to read and write, made when it is not there, and never the target of a link."""
    try:
        return os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644), "r+", encoding="utf-8")
    except OSError as exc:
        raise Stop("%s is a link or cannot be opened, so nothing was written." % os.path.basename(path)) from exc


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise Stop("%s cannot be read: %s." % (os.path.basename(path), exc)) from exc
    return data if isinstance(data, dict) else {}


def write_json(path, data, root):
    """Written beside its place under a name of its own, then moved there, so a link in its place is replaced and never followed."""
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    _within(folder, root)
    made, new = tempfile.mkstemp(dir=folder, prefix=".new-")
    with os.fdopen(made, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")
    os.chmod(new, 0o644)
    os.replace(new, path)


def now():
    return datetime.datetime.now().isoformat(timespec="microseconds")


# --- the setting -----------------------------------------------------------------------------------

def setting(home="."):
    """The `code:` block of the home's config, as it stands there; None when there is none. Started in a copy, or in a clone that has
    copies, this is no home with one folder for both: it stops."""
    _is_no_code(home)
    return settings.code_of(home)


def _is_no_code(at):
    real, inside = os.path.realpath(at), "/%s/" % COPIES
    found = real if inside in real + "/" else None
    if not found and not os.path.isfile(os.path.join(at, settings.CONFIG)) and os.path.isdir(at):
        listed = git(at, "worktree", "list", "--porcelain")[1].splitlines()
        found = next((l for l in listed if l.startswith("worktree ") and inside in l), "")[len("worktree "):]
    if found:
        raise Stop("This folder holds code of the team and is not Garura's home. Run this from %s." % found.split(inside)[0])


WORKS_APART = ("fix-work", "review-work", "view-work", "merge-work", "view-orchestrator", "shape-work", "build-work", "validate-work", "learn-work",
               "specify-product", "design-ux", "design-tech")  # the commands built for code outside the home


OF_THE_ISSUE = ("shape-work", "learn-work", "specify-product", "design-ux", "design-tech")  # these work on the whole issue, in the home, whichever repositories it needs
IN_ONE = ("fix-work", "build-work", "review-work", "merge-work", "validate-work")  # these work in one of them: each has its own files


def of_run(home, issue_dir, typed=None, session=None, command=None):
    """The Place of a command's run: the issue in one repository, with its copy when that is made; for a command on the whole issue the home."""
    session = session or os.environ.get("CLAUDE_CODE_SESSION_ID")
    if command in OF_THE_ISSUE:
        place = Place(home, home, issue_dir, session=session)
        place.whole = bool(setting(home))
        return place
    return find(home, issue_dir, setting(home), typed, session)


_OWN = re.compile(r"/(?:(?:%s|%s)/(?:%s)(?=/|$|\.json$|-task\.json$)|%s/rollback(?=\.md$))" % (
    re.escape(places.in_issue("context")), re.escape(places.in_issue("checkpoint")), "|".join(IN_ONE + ("executor",)), re.escape(places.in_issue("evidence"))))


def mine(path, home=".", typed=None):
    """A command's own file or folder inside an issue, as this session's repository has it: <context>/build-work@api, <checkpoint>/build-work@api.json,
    <evidence>/rollback@api.md, so that two sessions on one issue never meet. As it stands in one folder, and while nothing says which repository."""
    path = str(path)
    m = _OWN.search(path)
    if not m:
        return path
    try:
        code = setting(home)
        if not code:
            return path
        issue_dir = path[:m.start()]
        issue_dir = os.path.relpath(issue_dir, os.path.abspath(home)) if os.path.isabs(issue_dir) else issue_dir
        name = which(home, issue_dir, entries(code, home), typed, os.environ.get("CLAUDE_CODE_SESSION_ID"))
    except (Stop, settings.BadSetting):
        return path
    return path[:m.end()] + AT + name + path[m.end():]


def repository_here(home, issue_dir):
    """The repository this session works in on the issue, or None: in one folder, and while nothing says which."""
    try:
        code = setting(home)
        return which(home, issue_dir, entries(code, home), None, os.environ.get("CLAUDE_CODE_SESSION_ID")) if code else None
    except (Stop, settings.BadSetting):
        return None


def own_paths(args, home="."):
    """The same for each path somebody typed as it is called in one folder, <I>/context/build-work/..., also behind a label and "="."""
    def one(value):
        label, sep, path = value.rpartition("=") if "=" in value and _OWN.search(value) else ("", "", value)
        return label + sep + mine(path, home)
    for name, value in vars(args).items():
        if isinstance(value, str) and _OWN.search(value):
            setattr(args, name, one(value))
        elif isinstance(value, list) and any(isinstance(v, str) for v in value):
            setattr(args, name, [one(v) if isinstance(v, str) else v for v in value])
    return args


def settle(place, command):
    """What a command wrote before it knew the repository, or an older Garura kept without its name, goes to the repository's own folder."""
    if not place.apart or command not in IN_ONE:
        return
    for word, end in (("context", ""), ("checkpoint", ".json")):
        old = os.path.join(place.home, places.path(word, place.home, issue_dir=place.issue_dir), command + end)
        new = os.path.join(place.home, places.path(word, place.home, issue_dir=place.issue_dir), command + AT + place.repository + end)
        if end or not os.path.isdir(old):
            if end and os.path.isfile(old):
                os.replace(old, new)
            continue
        os.makedirs(new, exist_ok=True)
        for name in os.listdir(old):
            there = os.path.join(new, name)
            if os.path.isdir(there) and not os.path.islink(there):
                shutil.rmtree(there)
            os.replace(os.path.join(old, name), there)
        os.rmdir(old)


def seen(place):
    """The code's folder as a person or an agent names it: from the home, or None while there is no copy."""
    return os.path.relpath(place.code, os.path.realpath(place.home)) if place.apart and place.code else "." if not place.apart else None


def tracker_config(place, path=None):
    """tracker.read_config, where requests open on the host of the repository, and gh or glab runs in the copy."""
    config = tracker.read_config(path or os.path.join(place.home, settings.CONFIG), root=place.home if not place.apart else os.path.abspath(place.home))
    if not place.apart:
        return config
    if place.entry["platform"] == "local":
        raise Stop("Requests of %s would be kept on this machine only, and that is not built yet for code outside the home. Set its `platform` to github or gitlab." % place.repository)
    work = config["work"]
    if work["platform"] in ("github", "gitlab") and not (work["owner"] and work["name"]):
        raise Stop("%s does not say where the issues are: fill `owner` and `name` under `%s:`." % (settings.CONFIG, work["platform"]))
    host, path = _parts(place.entry.get("remote"))
    owner, _, name = path.rpartition("/")
    return dict(config, platform=place.entry["platform"], owner=owner or None, name=name or None, host=host, repo=place.entry.get("remote"),
                notice=None, cwd=place.code or place.team)


def request_of(place, client):
    """The request the home remembers for this work, as its host shows it, or None. One of another repository is none of ours."""
    number = (record(place)["request"] or {}).get("number")
    pr = client.view_pr(number) if number else None
    host, path = _parts(place.entry.get("remote"))
    if pr and pr.get("url") and host and not re.match(r"https?://[^/]+/%s/" % re.escape(path), pr["url"], re.I):
        raise Stop("The request %s the home remembers for %s is not one of %s." % (number, shown(place.issue), path))
    return pr


def commit_home(place, paths, subject):
    """Commit files of Garura in the home, and nothing else that stands there, on the branch the home is on. The commit's id, or None
    with nothing to commit or a home that is no git repository."""
    paths = [p for p in paths if p]
    if not paths or git(place.home, "rev-parse", "--git-dir")[0] != 0:
        return None
    with held(place.home, "git"):
        there = [p for p in paths if git(place.home, "check-ignore", "-q", "--", p)[0] != 0]
        if not there or not git(place.home, "status", "--porcelain", "--untracked-files=all", "--", *there)[1].strip():
            return None
        for _ in range(20):  # a person's own git, or the panels, may hold the index for a moment
            code, _, err = git(place.home, "add", "--", *there)
            if code == 0:
                code, _, err = git(place.home, "commit", "-q", "-m", subject, "--", *there)
            if code == 0 or "index.lock" not in err:
                break
            time.sleep(0.5)
        if code != 0:
            raise Stop("Garura's own files could not be committed in the home: %s" % err[-300:])
    return git(place.home, "rev-parse", "HEAD")[1].strip()


def not_yet(command, home="."):
    """The line that refuses a command that is not built for it, or None. Its first script asks, before it does anything."""
    if not setting(home) or command in WORKS_APART:  # the setting is read either way: a wrong folder or an empty block stops every command
        return None
    return "/%s cannot work yet on code outside the home. Nothing was changed." % command


def refuse(command, home="."):
    """The answer such a script prints, or None."""
    try:
        line = not_yet(command, home)
    except (Stop, settings.BadSetting) as exc:
        line = str(exc)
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
        if LOGIN.match(entry.get("remote", "")):
            raise Stop("%sthe remote of %s holds a login. Take it out, and let git's own credential helper sign in." % (say, name))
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
    return "%s/%s" % (host, path) if host else os.path.basename(path)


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
    def gone(name):
        return Stop("%s is in %s, which is no longer set under `code:` in %s. Those set are %s." % (
            shown(os.path.basename(issue_dir)), name, settings.CONFIG, ", ".join(known)))
    mine = ((read_json(_local_file(home, issue_dir)).get("sessions") or {}).get(session or "") or {}).get("repository")
    if mine and mine not in known:
        raise gone(mine)
    of_issue = [n for n, data in _of_issue(home, issue_dir).items() if n in known or not data.get("landed")]
    for name in of_issue:
        if name not in known:
            raise gone(name)
    if of_product and not set(of_product) & set(known):
        raise Stop("The product's repositories are %s, and none of them is set under `code:` in %s." % (", ".join(of_product), settings.CONFIG))
    for found in ([mine], of_issue, of_product or [], known):
        found = [n for n in found if n in known]
        if len(found) == 1:
            return found[0]
        if len(found) > 1:
            raise Which("Which code repository is this work in: %s? Type it with the command, such as --code %s." % (", ".join(found), found[-1]))
    raise Stop("No code repository is set under `code:` in %s." % settings.CONFIG)


def _inside(home, issue_dir):
    """The issue's folder from the home; Stop when it is no folder of an issue there."""
    issues = os.path.realpath(os.path.join(home, places.path("issues", home)))
    real = os.path.realpath(os.path.join(home, issue_dir or ""))
    name = os.path.basename(real)
    if os.path.dirname(real) != issues or name != "_unfiled" and issue_id.of_folder(name) is None:
        raise Stop("%s is not the folder of an issue in %s." % (issue_dir or "Nothing", places.path("issues", home)))
    return "%s/%s" % (places.path("issues", home), name)


def find(home, issue_dir, code, typed=None, session=None, of_product=None):
    """The Place of an issue. With no `code` setting, home and code are one folder. A copy that is there is checked."""
    known = entries(code, home)
    if not known:
        return Place(home, home, issue_dir, session=session)
    issue_dir = _inside(home, issue_dir)
    name = which(home, issue_dir, known, typed, session, of_product)
    place = Place(home, None, issue_dir, name, known[name], session)
    if os.path.lexists(place.copy):
        _check_team(place)
        _check_copy(place)
        place.code = place.copy
    return place


# --- each way a folder can be wrong ------------------------------------------------------------------

def _check_team(place):
    """The name of the clone's remote that is the one set, or None where none is set."""
    path, wanted = place.entry["path"], place.entry.get("remote")
    if not os.path.isdir(place.team):
        raise Stop("%s is not at %s. Clone it there, or correct `path` under `code:` in %s." % (place.repository, path, settings.CONFIG))
    if not os.path.lexists(os.path.join(place.team, ".git")):  # asked before git reads anything there: a committed folder can look like a repository
        raise Stop("%s is not a git repository." % path)
    if git(place.home, "ls-files", "--", place.team)[1].strip():
        raise Stop("%s is part of the home's own repository, and no clone of %s." % (path, place.repository))
    code, top, _ = git(place.team, "rev-parse", "--show-toplevel")
    if code != 0 or os.path.realpath(top.strip()) != os.path.realpath(place.team):
        raise Stop("%s is not a git repository." % path)
    if not wanted:
        return None
    theirs = {}
    for name in git(place.team, "remote")[1].split():
        for args in (("config", "remote.%s.url" % name), ("remote", "get-url", name)):
            address = git(place.team, *args)[1].strip()
            if address:
                local = _parts(address)[0] is None and not os.path.isabs(address)
                theirs.setdefault(name, []).append(os.path.join(place.team, address) if local else address)
    right = [n for n, found in theirs.items() if any(same_remote(f, wanted) for f in found)]
    if right:
        return "origin" if "origin" in right else right[0]
    if not theirs:
        raise Stop("%s has no remote, so nothing says that it is a clone of %s." % (path, slug(wanted)))
    first = theirs.get("origin") or next(iter(theirs.values()))
    raise Stop("%s is a clone of %s, not of %s.%s" % (path, slug(first[0]), slug(wanted), (
        " If they are the same, set `remote` under `code:` to the address `git remote -v` shows there." if _parts(first[0])[1].lower() == _parts(wanted)[1].lower() else "")))


def remote_of(place):
    """The name the clone gives the remote that is set; origin in one folder."""
    return (_check_team(place) if place.apart else None) or "origin"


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
        if record(place)["landed"]:
            raise Stop("The work of %s in %s has landed, and its copy is gone: nothing is left to do." % (shown(place.issue), place.repository))
        raise Stop("There is no copy of %s for %s yet: the command that starts the work makes it." % (place.repository, shown(place.issue)))
    return place.code


def changed(place):
    code, out, err = git(code_of(place), "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames")
    if code != 0:
        raise Stop("What changed in the code cannot be read: %s" % err[-300:])
    return sorted(e[3:] for e in out.split("\0") if len(e) > 3)


def committed(place):
    """Every path a commit of this work touches, from the commit it started at."""
    start = record(place)["start"]
    out = must("The commits of this work cannot be read", code_of(place), "log", "--format=", "--name-only", "-z", "%s..HEAD" % start if start else "HEAD")
    return sorted({p.strip("\n") for p in out.split("\0")} - {""})


def _print_of(place, path):
    full = os.path.join(place.code, path)
    if os.path.islink(full):
        return "link " + os.readlink(full)
    if not os.path.isfile(full):
        return "gone"
    with open(full, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def begin(place, going=False):
    """Refuse a copy with a change this work did not make. One folder for both is judged by each command, as always. `going`: a task of
    this copy was begun and never ended, so what stands here is its half-done work, also when the session closed before it was remembered."""
    if not place.apart:
        return
    if going:
        leave(place)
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
        write_json(path, data, place.home)


def chosen(place):
    """This session works on this issue in this repository from now on, also before its copy is made."""
    if place.session and (place.apart or place.whole):
        _remember(place)


def leave(place):
    """Remember what this run leaves uncommitted, so the next one knows it for its own work."""
    if place.apart:
        _remember(place, left={p: _print_of(place, p) for p in changed(place)})


def not_the_teams(place, paths):
    """Garura's own files never go into the team's repository."""
    if not place.apart:
        return None
    laid = {p.casefold() for p in garura_install.read(place.home)}

    def ours(path):
        parts = os.path.normpath(path).replace(os.sep, "/").casefold().split("/")
        return ".garura" in parts or any(garura_install.ours("/".join(parts[n:]), laid) for n in range(len(parts)))
    bad = [p for p in paths if ours(p)]
    return "This commit holds files of Garura: %s. They stay in the home. Nothing was committed." % ", ".join(bad) if bad else None


# --- the record ------------------------------------------------------------------------------------

def record(place):
    if not place.apart:
        return {}
    found = read_json(_record_file(place.home, place.issue_dir, place.repository))
    data = {"repository": place.repository, "branch": None, "base": None, "start": None, "commits": [], "request": None, "landed": None}
    data.update({k: v for k, v in found.items() if k in data or k == "landed_before"})
    request, base = data["request"], data["base"]
    before = data.get("landed_before") or []
    if not isinstance(before, list) or not all(isinstance(b, dict) for b in before):
        before = data["landed_before"] = [{"request": "not a record"}]
    landings, requests = [data["landed"] or {}] + before, [request] + [b.get("request") for b in before]
    ids = [data["start"], *[at.get(key) for at in landings for key in ("head", "merge")], *data["commits"]]
    odd = any(r is not None and not (isinstance(r, dict) and type(r.get("number")) is int) for r in requests) or \
        base is not None and (not re.match(r"[A-Za-z0-9][\w./-]*\Z", str(base)) or base == "HEAD")
    if odd or any(i is not None and not FULL.match(str(i)) for i in ids) or data["branch"] and _wrong_branch(place, data["branch"], data["base"]):
        raise Stop("The record of %s for %s does not hold what Garura wrote there: %s. Put it back from git." % (
            place.repository, shown(place.issue), os.path.relpath(_record_file(place.home, place.issue_dir, place.repository), place.home)))
    return data


def _wrong_branch(place, branch, base):
    """Why a branch cannot be this issue's, or None."""
    import issue_name  # it asks this file about addresses
    kind = re.match(r"(?:feature|fix)/([A-Za-z0-9][\w.-]*)\Z", str(branch))
    if not kind or branch == base or ".." in branch or branch.endswith((".", ".lock")):
        return "it is no branch of an issue, feature/<a few words> or fix/<a few words>"
    named = issue_name.said(place.issue, place.home, place).lstrip("#")
    if named:
        return None if kind[1].startswith(named + "-") else "it does not start with %s" % named
    return "its number means nothing in %s" % place.repository if re.match(r"\d+(?:-|\Z)", kind[1]) else None


def keep(place, commits=(), request=None, landed=None, **more):
    """Add to the record. A commit after a landing opens the work again: what landed goes to `landed_before`."""
    if not place.apart:
        return {}
    with held(place.home, "record"):
        data = record(place)
        new = [c for c in commits if c not in data["commits"]]
        if new and data["landed"]:
            _open_again(data, data["landed"].get("head"))
        data["commits"] = data["commits"] + new
        data.update({k: v for k, v in dict(more, request=request).items() if v is not None})
        if landed:
            data["landed"] = dict({"at": now()[:19]}, **landed)
        write_json(_record_file(place.home, place.issue_dir, place.repository), data, place.home)
    return data


def _open_again(data, start):
    """Work goes on after a landing: what landed, with its request, moves to `landed_before`, and the rest starts afresh."""
    data["landed_before"] = data.get("landed_before", []) + [dict(data["landed"], request=data["request"])]
    data.update(landed=None, request=None, start=start or data["start"])


ONE_FOLDER = "home"  # the record's name where home and code are one folder


def landed_here(home, issue_dir, issue, merge):
    """In one folder: keep the commit an issue landed as, when its commits may not name it (issue_name.py). None when they do."""
    import issue_name  # it asks this file about addresses
    if not merge or issue_name.said(issue, home):
        return None
    path = _record_file(home, issue_dir, ONE_FOLDER)
    landed = [c for c in read_json(path).get("landed") or [] if c != merge] + [merge]
    write_json(path, {"landed": landed}, home)
    return os.path.relpath(path, home)


def landings_here(home, issue_dir):
    """The commits landed_here kept, the oldest first."""
    return read_json(_record_file(home, issue_dir, ONE_FOLDER)).get("landed") or []


def needs(home, issue_dir, code, names):
    """Record that the issue needs these repositories, so that it waits for each of them. One an earlier plan named, where no work began,
    is needed no more."""
    known = entries(code, home)
    for name in names:
        if name not in known:
            raise Stop(_not_set(name, known))
    for name, data in _of_issue(home, issue_dir).items():
        if name not in names and not (data.get("branch") or data.get("commits") or data.get("landed")):
            os.remove(_record_file(home, issue_dir, name))
    for name in names:
        keep(Place(home, None, issue_dir, name, known[name]))


def parts(home, issue_dir):
    """{repository: its record} of the issue: one for each repository it needs."""
    return _of_issue(home, issue_dir)


def waits(home, issue_dir):
    return [name for name, data in _of_issue(home, issue_dir).items() if not data.get("landed")]


def clones(home="."):
    """{repository: the team's own clone, from the home} of every repository set, each one checked; {} in one folder. They are read, never changed."""
    known = entries(setting(home), home)
    for name in known:
        _check_team(Place(home, None, None, name, known[name]))
    return {name: known[name]["path"] for name in known}


def sessions(home, issue_dir):
    """{session: the repository it works in} of the issue, on this machine."""
    return {s: at["repository"] for s, at in (read_json(_local_file(home, issue_dir)).get("sessions") or {}).items() if at.get("repository")}


def copies(home, issue="*", repository="*"):
    """The Place of each copy that is there now. One that cannot be read as Garura made it is left out."""
    known, out = entries(setting(home), home), []
    for path in sorted(glob.glob(os.path.join(glob.escape(os.path.abspath(home)), COPIES, str(issue), repository))):
        issue_name, name = path.split(os.sep)[-2:]
        if name in known and os.path.isdir(path):
            place = Place(home, None, "%s/%s" % (places.path("issues", home), issue_name), name, known[name])
            with contextlib.suppress(Stop):
                _check_copy(place)
                place.code = place.copy
                out.append(place)
    return out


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


def _asked(place, remote, *branches):
    """(the host's own default branch or None, those of `branches` it holds)."""
    said = must("The host of %s could not be asked for its branches" % place.repository, place.team, "ls-remote", "--symref", remote, "HEAD",
                *["refs/heads/" + b for b in branches if b])
    default = re.search(r"(?m)^ref: refs/heads/(\S+)\tHEAD$", said)
    return default and default[1], {m for m in re.findall(r"(?m)^[0-9a-f]+\trefs/heads/(\S+)$", said)}


def _fetch(place, remote, branch):
    """One branch by its name, also in a clone that fetches only some. Nothing the team has checked out moves."""
    must("The host of %s could not be reached" % place.repository, place.team, "fetch", "--quiet", "--no-tags", remote,
         "+refs/heads/%s:refs/remotes/%s/%s" % (branch, remote, branch))
    return "%s/%s" % (remote, branch)


def _add(place, branch, remote):
    """Make the worktree: on the branch the issue already has, else on a new one from the newest base. The record is written once
    something is there, so a copy that could not be made leaves nothing for the issue to wait for."""
    team, kept = place.team, record(place)
    mine, base = kept["branch"], kept["base"] or place.entry.get("base")
    branch, there = mine or branch, False
    no_base = "%s has no branch %s to start from. Correct `base` under `code:` in %s."
    if remote:
        default, held_there = _asked(place, remote, base, branch)
        base = base or default
        if not base:
            raise Stop("The host of %s does not say which branch work starts from. Write it as `base` under `code:` in %s." % (place.repository, settings.CONFIG))
        if base not in held_there and base != default:
            raise Stop(no_base % (place.repository, base, settings.CONFIG))
        onto, there = _fetch(place, remote, base), branch in held_there
    else:
        base = onto = base or tracker.default_branch(team)
        if not _has(team, "refs/heads/" + base):
            raise Stop(no_base % (place.repository, base, settings.CONFIG))
    wrong = _wrong_branch(place, branch, base)
    if wrong:
        raise Stop("%s cannot be the branch of %s: %s." % (branch, shown(place.issue), wrong))
    here = _has(team, "refs/heads/" + branch)
    if (here or there) and not mine:
        raise Stop("%s has a branch %s there already, and this work did not make it. It is never reused, reset or deleted." % (place.repository, branch))
    if mine and not here and not there and not kept["landed"]:
        raise Stop("The branch %s of %s is neither in %s nor on its host, so its work cannot be found. Bring the branch back." % (
            branch, shown(place.issue), place.entry["path"]))
    if mine and there and not here:
        onto = _fetch(place, remote, branch)
    start = must("The base cannot be read", team, "rev-parse", onto + "^{commit}")
    if any(l == "worktree " + place.copy for l in git(team, "worktree", "list", "--porcelain")[1].splitlines()):
        git(team, "worktree", "remove", "--force", place.copy)  # our own copy, whose folder is gone; the team's own entries are left
    os.makedirs(os.path.dirname(place.copy), exist_ok=True)
    _within(os.path.dirname(place.copy), os.path.join(place.home, COPIES))
    args = [place.copy, branch] if here else ["--no-track", "-b", branch, place.copy, onto]
    code, out, err = git(team, "worktree", "add", "--quiet", *args)
    if code == 124:  # half a copy is none
        git(team, "worktree", "remove", "--force", place.copy)
        if not here:
            git(team, "branch", "-D", branch)
    if not mine and (os.path.isdir(place.copy) or _has(team, "refs/heads/" + branch)):  # also when a hook of theirs failed after it
        keep(place, branch=branch, base=base, start=start)
    elif kept["landed"] and code == 0 and not here and not there:  # its branch went with the landing, so this one is new
        with held(place.home, "record"):
            data = record(place)
            _open_again(data, start)
            write_json(_record_file(place.home, place.issue_dir, place.repository), data, place.home)
    if code != 0:
        with contextlib.suppress(OSError):
            os.rmdir(os.path.dirname(place.copy))
        raise Stop("The copy of %s for %s could not be made: %s" % (
            place.repository, shown(place.issue), (err or no_login(out.strip()) or "git, or a hook of the repository, failed and gave no reason")[-300:]))


def _wait_for_yes(place):
    """Stop until the person said yes to the set-up line on this machine. A yes counts from the first time the line was shown."""
    if not _yes(place).get("yes"):
        if not asked_at(place):
            _say(place, asked=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))
        raise NeedsYes(place)


def open_copy(place, branch):
    """The Place with its copy, on the issue's branch. A copy that is there already is used as it is."""
    if not place.apart:
        return place
    if not place.issue or place.issue == "_unfiled":
        raise Stop("Work on %s needs an issue first, so that it gets a copy of its own." % place.repository)
    line = place.entry.get("setup")
    ready = os.path.isdir(place.copy) and (read_json(_local_file(place.home, place.issue_dir)).get("ready") or {}).get(place.repository)
    if line and not ready:
        _wait_for_yes(place)
    with held(place.home, "copies"):
        remote = _check_team(place)
        if os.path.lexists(place.copy):
            _check_copy(place)
        else:
            _add(place, branch, remote)
            _remember(place, left={}, ready=False, made={})
    out = Place(place.home, place.copy, place.issue_dir, place.repository, place.entry, place.session)
    with held(place.home, "%s-%s" % (place.issue, place.repository)):
        if not (read_json(_local_file(place.home, place.issue_dir)).get("ready") or {}).get(place.repository):
            _set_up(out)
    _remember(out)
    return out


def built(place):
    """The Place as it is checked: its copy, else the folder lay_out() made of what landed."""
    if place.apart and not place.code and os.path.isdir(place.copy + AT + "landed"):
        place.code = place.copy + AT + "landed"
    return place


def lay_out(place):
    """What landed, in a folder of its own beside the copies and on no branch, so that it can be checked after its copy is gone. gather_in() takes it away."""
    merge = (record(place)["landed"] or {}).get("merge")
    if place.code or not merge:
        code_of(place) if not merge else None
        return place
    if place.entry.get("setup"):
        _wait_for_yes(place)
    folder = place.copy + AT + "landed"
    with held(place.home, "copies"):
        remote = _check_team(place)
        gather_in(place)
        if remote and not _has(place.team, merge):
            _fetch(place, remote, record(place)["base"])
        os.makedirs(os.path.dirname(folder), exist_ok=True)
        _within(os.path.dirname(folder), os.path.join(place.home, COPIES))
        must("What landed in %s could not be laid out" % place.repository, place.team, "worktree", "add", "--quiet", "--detach", folder, merge)
    place.code = folder
    if place.entry.get("setup") and run(place.entry["setup"], folder, SET_UP)[0] != 0:
        gather_in(place)
        raise Stop("Setting up what landed in %s failed, so it cannot be checked." % place.repository)
    return place


def gather_in(place):
    """Take the folder of lay_out() away: nobody works in it, so nothing in it can be lost."""
    folder = place.copy + AT + "landed" if place.apart else ""
    if folder and os.path.isdir(folder):
        git(place.team, "worktree", "remove", "--force", folder)
        with contextlib.suppress(OSError):
            os.rmdir(os.path.dirname(folder))
        place.code = None if place.code == folder else place.code


def _yes_file():
    """In the person's own folder, outside every repository: a yes that somebody commits is none."""
    return os.path.join(os.path.expanduser("~"), ".garura", "setup-yes.json")


def setup_id(place):
    """What a yes is for: this line, for this clone of this repository, in this home."""
    said = [os.path.realpath(place.home), place.repository, place.team, place.entry.get("remote") or "", place.entry.get("setup") or ""]
    return hashlib.sha256("\0".join(said).encode("utf-8")).hexdigest()


def _yes(place):
    return read_json(_yes_file()).get(setup_id(place)) or {}


def _say(place, **what):
    path = _yes_file()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = read_json(path)
    data[setup_id(place)] = dict(data.get(setup_id(place)) or {}, **what)
    write_json(path, data, os.path.dirname(path))


def asked_at(place):
    """When the line as it stands now was first shown to the person on this machine, or None."""
    return _yes(place).get("asked") if place.apart and place.entry.get("setup") else None


def allow_setup(place):
    """The person said yes to the line as it stands now, on this machine. Another line, clone or home asks again."""
    _say(place, yes=now()[:19])


def _ignored(place):
    """The files of the copy that git leaves out."""
    return [f for f in git(place.code, "ls-files", "-z", "--others", "--ignored", "--exclude-standard")[1].split("\0") if f]


def _set_up(place):
    """Run the set-up line, which the person said yes to, and know what it changed for its own. The line is never said back: it may
    hold a token."""
    command = place.entry.get("setup")
    if not command:
        return _remember(place, ready=True)
    state = read_json(_local_file(place.home, place.issue_dir))
    before = {p: _print_of(place, p) for p in changed(place)}
    code, out, err = run(command, place.code, SET_UP)
    after = {p: _print_of(place, p) for p in changed(place)}
    left = {p: f for p, f in dict((state.get("left") or {}).get(place.repository) or {}, **{p: f for p, f in after.items() if before.get(p) != f}).items() if p in after}
    _remember(place, ready=code == 0, left=left, made={**{f.split("/")[0]: None for f in _ignored(place)}, **{f: _print_of(place, f) for f in _ignored(place) if secret_check.why(f)}})
    if code != 0:
        last = [ln.strip() for ln in (out + "\n" + err).splitlines() if ln.strip()]
        try:
            words = shlex.split(command)
        except ValueError:
            words = []
        program = next((w for w in words if not re.match(r"\w+=", w)), "the command")
        said = places.shown(no_login(secret_check.blank("a note", last[-1])), place.home)[:300] if last else "it gave no reason"
        for word in words:
            if len(word) > 11 and re.search(r"\d", word):
                said = said.replace(word, secret_check.GONE)
        raise Stop("Setting up the copy of %s for %s failed: %s: %s" % (place.repository, shown(place.issue), program, said))


def clear(place):
    """Remove the copy, and say which files git did not know went with it. One with a change nobody committed, a commit that is nowhere
    else, or a file that neither the set-up nor a build tool made is kept: those cannot be made again."""
    if not place.apart or not place.code:
        return []
    says = "The copy of %s for %s is kept: it holds work that is not saved or not pushed." % (place.repository, shown(place.issue))
    left = changed(place)
    if left:
        raise Stop(says + " Not saved: %s." % ", ".join(left))
    kept = record(place)
    safe = ["--remotes"] + (["refs/heads/" + kept["base"]] if "remote" not in place.entry and kept["base"] else [])
    landed = (kept.get("landed") or {}).get("head")
    safe += [landed] if landed and _has(place.code, landed) else []
    alone = int(must("Its commits cannot be read", place.code, "rev-list", "--count", "HEAD", "--not", *safe))
    if alone:
        raise Stop(says + " Not pushed: %d commit%s." % (alone, "" if alone == 1 else "s"))
    made = (read_json(_local_file(place.home, place.issue_dir)).get("made") or {}).get(place.repository) or {}
    unknown = [f for f in _ignored(place) if f.split("/")[0] not in made]
    own = [f for f in unknown if not BUILT.search(f)] + [f for f, was in made.items() if was and _print_of(place, f) not in (was, "gone")]
    if own:
        raise Stop(says + " Git does not know %s, which somebody put there." % ", ".join(own))
    if os.path.isfile(os.path.join(place.code, ".gitmodules")):
        raise Stop("The copy of %s for %s holds submodules, and git does not remove such a copy by itself. When you no longer need it: "
                   "git -C %s worktree remove --force %s" % (place.repository, shown(place.issue), place.entry["path"], os.path.relpath(place.copy, os.path.realpath(place.home))))
    tip = git(place.code, "rev-parse", "HEAD")[1].strip()
    with held(place.home, "copies"):
        must("git could not remove the copy of %s for %s" % (place.repository, shown(place.issue)), place.team, "worktree", "remove", place.copy)
        if landed and kept["branch"] and git(place.team, "merge-base", "--is-ancestor", tip, landed)[0] == 0:
            git(place.team, "branch", "-D", kept["branch"])  # Garura made it for this work, and all of it landed
        with contextlib.suppress(OSError):  # another repository's copy of this issue is still there
            os.rmdir(os.path.dirname(place.copy))
    place.code = None
    return sorted({f.split("/")[0] for f in unknown})


# --- one way for every script ------------------------------------------------------------------------

def arguments(parser, issue=True):
    """The folders every script takes. `issue=False` where the script already has its own --issue-dir."""
    parser.add_argument("--home", "--root", dest="home", help="the folder that holds Garura; the folder at hand when left out")
    parser.add_argument("--code", "--repo", dest="code", help="the code repository of the issue; needed only when it has several")
    if issue:
        parser.add_argument("--issue-dir", dest="issue_dir")


def _issue_dir(args, home, session):
    """The issue's folder: the one given, else that of the issue typed, else that of the issue this session works on."""
    given, mine = getattr(args, "issue_dir", None), issue_of_session(home, session)
    if not given and getattr(args, "issue", None):
        given = places.issue_dir(args.issue, home)
    if not given and not mine:
        raise Stop("The code of this project is in a repository of its own, so say which issue this is for: --issue-dir <the issue's folder>.")
    return given or "%s/%s" % (places.path("issues", home), mine)


def of(args, code=None, session=None, landed=False):
    """The Place a script works in. Apart, the code is the issue's own copy, and any other folder is refused. With `landed`, for a script
    that only checks, also what lay_out() laid."""
    code = code if code is not None else setting(args.home or ".")
    if not code:
        given = args.home or args.code or "."
        return Place(given, args.code or given, getattr(args, "issue_dir", None))
    home, known = args.home or ".", entries(code, args.home or ".")
    session = session or os.environ.get("CLAUDE_CODE_SESSION_ID")
    place = find(home, _issue_dir(args, home, session), code, args.code if args.code in known else None, session)
    typed = args.code in known
    code_of(built(place) if landed else place)
    own_paths(args, home)
    if args.code and not typed and os.path.realpath(args.code) != os.path.realpath(place.code):
        raise Stop(_not_set(args.code, known))
    return place


def folders(args, code=None, landed=False):
    """`of`, for a script whose functions take `args`: args.home and args.repo (the code) are the folders, args.place both."""
    args.place = of(args, code, landed=landed)
    args.home, args.repo = args.place.home, as_code(args.place)
    return args.place


class Code(str):
    """The code's folder as the scripts of a command pass it on: a path that knows its home, the name of its remote and its Place."""
    home, remote, place = None, "origin", None


def as_code(place):
    out = Code(place.code)
    out.home, out.place, out.remote = place.home, place if place.apart else None, remote_of(place)
    return out


def home_of(code):
    return getattr(code, "home", None) or code


def remote_name(code):
    return getattr(code, "remote", "origin")


def place_apart(code):
    """The Place, where the code is in a repository of its own; else None."""
    return getattr(code, "place", None)


YES = re.compile(r"(?:yes|go|approved?|run it|do it)\b")
NO = re.compile(r"\b(?:no|not|don t|dont|never|stop|wait)\b")


def says_yes(words):
    """An explicit yes to a line that is about to run on this machine: `words` in lower case, with no signs."""
    return bool(YES.match(words)) and not NO.search(words)


def main(argv=None):
    p = argparse.ArgumentParser(description="Where the home and the code of an issue are.")
    p.add_argument("do", choices=("show", "clear", "allow-setup", "commit"))
    arguments(p)
    p.add_argument("--message", default="docs(runs): the notes of the work")
    p.add_argument("--files", nargs="+", default=[], help="for commit: other files of Garura this run wrote, such as pages of the model")
    a = p.parse_args(argv)
    try:
        home, session = a.home or ".", os.environ.get("CLAUDE_CODE_SESSION_ID")
        code = setting(home)
        if a.do == "commit" and code:
            given = _inside(home, _issue_dir(a, home, session))
            folders_ = [f for f in (places.path(w, home, issue_dir=given) for w in ("specs", "evidence", "review")) if os.path.isdir(os.path.join(home, f))]
            files = [os.path.relpath(os.path.join(d, f), home) for folder in folders_ for d, _, names in os.walk(os.path.join(home, folder)) for f in names] + a.files
            strange = [f for f in a.files if not os.path.normpath(f).startswith(".garura" + os.sep)]
            if strange:
                raise Stop("%s is no file of Garura, so nothing was committed." % ", ".join(strange))
            secret = secret_check.refusal(home, files)
            if secret:
                raise Stop(secret)
            made = commit_home(Place(home, home, given), folders_ + a.files, a.message)
            print(json.dumps({"ok": True, "committed": made, "plain": "Garura's files of %s are committed in the home." % shown(os.path.basename(given)) if made else "Nothing was left to commit."}))
            return 0
        place = find(home, _issue_dir(a, home, session) if code else a.issue_dir, code, a.code, session)
        if a.do == "allow-setup":  # for a person at a terminal; an agent has none, and asks the person instead
            if not sys.stdin.isatty():
                raise Stop("Only a person at a terminal says yes this way.")
            if place.apart and place.entry.get("setup"):
                print("%s runs this once in each new copy:\n\n    %s\n" % (place.repository, place.entry["setup"]))
                if not says_yes(input("Type yes to run it: ").strip().lower()):
                    raise Stop("Nobody said yes, so it does not run.")
                allow_setup(place)
        gone = clear(place) if a.do == "clear" else []
        out = {"ok": True, "apart": place.apart, "home": place.home, "code": place.code, "repository": place.repository,
               "plain": place.says() or "Home and code are one folder."}
        if gone:
            out["plain"] = "The copy is gone, and with it what git did not know: %s." % ", ".join(gone)
        if place.apart:
            out.update(record(place), waits=waits(place.home, place.issue_dir))
    except (Stop, settings.BadSetting) as exc:
        out = {"ok": False, "plain": str(exc)}
    print(json.dumps(out))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
