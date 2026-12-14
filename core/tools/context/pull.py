#!/usr/bin/env python3
"""
pull.py — the context tool's Phoenix side, on a git repository (contract version 5).

The context tool's one entry is context.py. It calls these functions with its settings; this
file has no command line of its own.

Phoenix context is a git repository on disk, read only at its approved version: the commit
its ref names (default origin/main — a change reaches it when a person merges it, outside
this tool). Working-tree edits and unmerged commits are never read. Its place comes from
the tool's settings — never from a fixed path. When the place is empty, the first command
that needs Phoenix context downloads it there from its source (download).

Its repository was called phoenix-memory, and its folder on a machine ~/.phoenix/core/memory, until
both were renamed to say context (#1103). Either name still leads to it: other_address and here say
how, and they are the only code that knows the old names.

The tool reads Phoenix context and never copies a file from it (ADR 039). A project's Garura
context is built from only the part it needs, by initialize and by promotion — not here.

Standard library only, Python 3.10 or newer.
"""

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile

CONTRACT_VERSION = "5"
SAFE_PATH = re.compile(r"^(?!/)(?!.*\.\.)[^\\\n\r]+\Z")
DOWNLOAD_SECONDS = 600  # the longest a first-use download may take
REFRESH_SECONDS = 30  # how long an update of a copy already here may take
OTHER_NAME = {"context": "memory", "memory": "context"}  # today's name and the one before it, each way round
NAMED = re.compile(r"(.*[/:]phoenix-)(context|memory)((?:\.git)?/?)\Z")
MACHINE_FOLDER = os.path.join(".phoenix", "core")  # where a machine keeps its copy, unless a person chose another place


class Refusal(Exception):
    """An answer the contract gives as an error."""

    def __init__(self, code, message, tier=None):
        super().__init__(message)
        self.code, self.message, self.tier = code, message, tier


def error(command, refusal):
    return {"ok": False, "contract_version": CONTRACT_VERSION, "command": command,
            "error": {"code": refusal.code, "message": refusal.message, "tier": refusal.tier}}


def glob_regex(pattern):
    """A shell-style glob as a regex over '/'-separated paths: * within one folder,
    ** any depth, ? one character."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def git(phoenix, *args):
    return subprocess.run(["git", "-C", phoenix, *args], capture_output=True)


def run_limited(cmd, seconds, env):
    """Run a command for at most `seconds`. At the limit it is stopped with every process it
    started (git's network and password helpers too), so none is left waiting. Returns
    (exit code, stderr), or (None, b"") when it hit the limit."""
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env,
                            start_new_session=True)
    try:
        _, err = proc.communicate(timeout=seconds)
        return proc.returncode, err
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        proc.communicate()
        return None, b""


def other_address(source):
    """The same address with the repository's other name, or None for an address that has none."""
    match = NAMED.match(source or "")
    return match and match[1] + OTHER_NAME[match[2]] + match[3]


def here(place):
    """Where Phoenix context is on this machine: the place the settings name or, when nothing is there,
    the copy under the folder's other name. A copy is used where it is and never moved: a move would
    pull the folder from under a person who works in it, and the projects whose tool still names the old
    folder would download a second copy."""
    parent, name = os.path.split(place or "")
    if name not in OTHER_NAME or not os.path.normpath(parent).endswith(os.sep + MACHINE_FOLDER) or os.path.exists(place):
        return place
    other = os.path.join(parent, OTHER_NAME[name])
    return other if os.path.exists(os.path.join(other, ".git")) else place


def ask(source, seconds, command, env=None):
    """Run command(address), a git command, for the address and, only when it is refused, for its other
    name. Returns (the address that answered or None, the reason of each one that did not). At the time
    limit the other name is not asked: it is on the same host."""
    reasons = []
    for address in filter(None, (source, other_address(source))):
        code, err = run_limited(command(address), seconds, dict(env or os.environ, GIT_TERMINAL_PROMPT="0"))
        if code == 0:
            return address, reasons
        if code is None:
            return None, reasons + [f"no answer from {address} within {seconds} seconds"]
        said = err.decode(errors="replace").strip().splitlines() or ["git gave no reason"]
        reasons.append(f"{address}: " + next((s for s in said if s.startswith(("fatal:", "ERROR:", "remote:"))), said[-1]))
    return None, reasons


def tell(source, address, what):
    """Say on stderr which address was used, when it is not the one that was asked for."""
    if address and address != source:
        print(f"{source} did not answer, so Phoenix context was {what} from its other name, {address}.", file=sys.stderr)


def download(source, phoenix):
    """Download Phoenix context to its place on this machine, the first time it is needed.
    It is cloned beside the place and moved in whole, so a cut-off download never looks like
    Phoenix context, and two first runs at once keep one copy."""
    parent = os.path.dirname(os.path.abspath(phoenix))
    try:
        os.makedirs(parent, exist_ok=True)
        part = tempfile.mkdtemp(prefix=".phoenix-context-download-", dir=parent)
    except OSError as exc:
        raise Refusal("tier_missing", f"Phoenix context is not on this machine, and there is no room "
                      f"to download it: {exc}.", "phoenix") from exc
    # never wait for a password nobody is there to type, nor on a stalled network: fail and say so
    address, reasons = ask(source, DOWNLOAD_SECONDS, lambda a: ["git", "clone", "--quiet", "--", a, part])
    if not address:
        shutil.rmtree(part, ignore_errors=True)
        raise Refusal("tier_missing", "Phoenix context is not on this machine, and downloading it "
                      f"failed: {'; '.join(reasons)}.", "phoenix")
    tell(source, address, "downloaded")
    try:
        os.rename(part, phoenix)
    except OSError as exc:
        shutil.rmtree(part, ignore_errors=True)
        if not os.path.isdir(phoenix):  # not another first run that got there first: say why
            raise Refusal("tier_missing", "Phoenix context was downloaded but could not be put in "
                          f"its place, {phoenix}: {exc}.", "phoenix") from exc


def refresh(phoenix, ref):
    """Bring the approved version of a copy that is already on this machine up to its source, and say
    whether it moved. Only git's record of the source changes, never the copy's own files or branches.
    With no source, no network or no answer in time the copy stays as it is: a page it lacks is then
    named as missing, as before."""
    remote, _, branch = ref.partition("/")
    if not branch or remote not in git(phoenix, "remote").stdout.decode().split():
        return False
    before = git(phoenix, "rev-parse", "--verify", "--quiet", ref).stdout
    source = git(phoenix, "config", "--get", f"remote.{remote}.url").stdout.decode().strip()
    address, _ = ask(source, REFRESH_SECONDS, lambda a: ["git", "-C", phoenix, "fetch", "--quiet", "--", *(
        [remote] if a == source else [a, f"+refs/heads/*:refs/remotes/{remote}/*"])])
    tell(source, address, "brought up to date")
    return address is not None and git(phoenix, "rev-parse", "--verify", "--quiet", ref).stdout != before


def version(phoenix, ref="HEAD"):
    """Phoenix context's version: the commit its approved ref is at."""
    run = git(phoenix, "rev-parse", "--short=12", "--verify", "--quiet", ref + "^{commit}")
    if run.returncode != 0 or not run.stdout.strip():
        raise Refusal("tier_missing", f"Phoenix context has no approved version at {ref!r} "
                      "(not a git repository, or no such commit).", "phoenix")
    return run.stdout.decode().strip()


def files(phoenix, ref="HEAD"):
    """Every file in Phoenix context at the approved ref, as paths relative to its root."""
    run = git(phoenix, "ls-tree", "-r", "--name-only", "-z", ref)
    if run.returncode != 0:
        raise Refusal("tier_missing", f"Phoenix context cannot be listed at {ref!r}.", "phoenix")
    return sorted(p for p in run.stdout.decode().split("\0") if p)


def show(phoenix, rel, ref="HEAD"):
    """The bytes of one file in Phoenix context at the approved ref, or None."""
    run = git(phoenix, "cat-file", "blob", f"{ref}:{rel}")
    return run.stdout if run.returncode == 0 else None
