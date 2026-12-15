#!/usr/bin/env python3
"""
submissions.py — how a rule of a project is handed to the reviewer of Phoenix context (#1108).

This is the one seam between the context tool and the way a submission travels. Nothing above it knows which way that is:

  submit(id, text, title, body, attempt)   hand it over; gives {branch, link}
  state(rule)                              what became of it: (submitted | approved | refused, the reviewer's reason or None)

Today a submission is a branch `rule/<id>` in the repository of Phoenix context, with one file in it. Where the address names a code host, one
pull request (or merge request) is opened from that branch, through gh for GitHub and glab for any other host. Where it is a plain repository
on this machine, the branch is all: merged by the reviewer it is approved, taken away it is refused. Later an API stands here.

The main branch is never written and nothing is ever merged here. The work is done in a copy that is thrown away, so the machine's own copy of
Phoenix context is not touched. The commit carries the name of the tool and not of a person. Standard library only.
"""

import contextlib
import json
import os
import re
import subprocess
import tempfile
from urllib.parse import quote

from pull import Refusal
from rules import FOLDER

SECONDS = 120
WHO = ("-c", "user.name=Context tool", "-c", "user.email=context-tool@localhost", "-c", "commit.gpgsign=false")


def run(args, cwd=None):
    """What a program says. A program that fails, or is not there, is the refusal not_submitted, in its own words."""
    try:
        done = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=SECONDS, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), stdin=subprocess.DEVNULL)
    except FileNotFoundError as exc:
        raise Refusal("not_submitted", f"There is no {args[0]} command on this machine, and Phoenix context's repository needs it.", "phoenix") from exc
    except subprocess.TimeoutExpired as exc:
        raise Refusal("not_submitted", f"Phoenix context's repository gave no answer within {SECONDS} seconds.", "phoenix") from exc
    if done.returncode != 0:
        said = (done.stderr.strip() or done.stdout.strip() or "it gave no reason").splitlines()
        raise Refusal("not_submitted", f"Phoenix context's repository did not take it: {next((s for s in said if s.startswith(('fatal:', 'error:', 'remote:'))), said[-1])}", "phoenix")
    return done.stdout.strip()


def client_of(address):
    """(the client that talks to the host of an address, the repository as that client names it), or (None, None) for a place on this machine."""
    found = re.match(r"(?:(?:https?|ssh)://(?:[^@/]+@)?([^/:]+)(?::\d+)?/|(?:[^@/]+@)([^:/]+):)(.+?)(?:\.git)?/?\Z", address)
    if not found:
        return None, None
    host = found[1] or found[2]
    return "gh" if "github" in host else "glab", f"{host}/{found[3]}"


class GitSubmissions:
    def __init__(self, address, main):
        self.address, self.main = address, main
        self.client, self.name = client_of(address)

    def holds(self, rule_id):
        """True when the main branch holds a rule of this name."""
        with tempfile.TemporaryDirectory() as folder:
            self.copy(folder)
            return os.path.exists(os.path.join(folder, FOLDER, rule_id + ".md"))

    def copy(self, folder):
        run(["git", "clone", "--quiet", "--branch", self.main, "--single-branch", *(["--depth", "1"] if self.client else []), "--", self.address, folder])

    def branches(self):
        return re.findall(r"refs/heads/(\S+)", run(["git", "ls-remote", "--heads", "--", self.address]))

    def submit(self, rule_id, text, title, body, attempt):
        branch = f"rule/{rule_id}" + (f"-{attempt}" if attempt > 1 else "")
        path = os.path.join(FOLDER, rule_id + ".md")
        with tempfile.TemporaryDirectory() as folder:
            self.copy(folder)
            if os.path.exists(os.path.join(folder, path)):
                raise Refusal("wrong_state", f"Phoenix context already holds a rule of this name, {rule_id}. Draft it again under another title.", "phoenix")
            run(["git", "checkout", "--quiet", "-b", branch], folder)
            os.makedirs(os.path.join(folder, FOLDER), exist_ok=True)
            with open(os.path.join(folder, path), "w", encoding="utf-8") as fh:
                fh.write(text)
            run(["git", "add", "--", path], folder)
            run(["git", *WHO, "commit", "--quiet", "-m", f"A rule for choosing: {title}"], folder)
            run(["git", "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}"], folder)
            try:
                return {"branch": branch, "link": self.open(branch, f"A rule for choosing: {title}", body, folder)}
            except Refusal:  # a branch nobody was asked to look at is taken back
                with contextlib.suppress(Refusal):
                    run(["git", "push", "--quiet", "origin", "--delete", branch], folder)
                raise

    def open(self, branch, title, body, folder):
        if not self.client:
            return None
        if self.client == "gh":
            said = run(["gh", "pr", "create", "--repo", self.name, "--base", self.main, "--head", branch, "--title", title, "--body", body], folder)
        else:
            said = run(["glab", "mr", "create", "--repo", "https://" + self.name, "--source-branch", branch, "--target-branch", self.main, "--title", title, "--description", body, "--yes"], folder)
        links = re.findall(r"https?://\S+/(?:pull|merge_requests)/\d+", said)
        if not links:
            raise Refusal("not_submitted", "Phoenix context's repository did not say where the request to look at the rule is.", "phoenix")
        return links[-1]

    def state(self, rule):
        if not self.client:
            if self.holds(rule["id"]):
                return "approved", None
            return ("submitted", None) if rule["branch"] in self.branches() else ("refused", "The reviewer took the branch away and gave no reason.")
        if self.client == "gh":
            said = json.loads(run(["gh", "pr", "view", rule["link"], "--json", "state,reviews,comments"]))
            spoken = sorted((c.get("submittedAt") or c.get("createdAt") or "", c.get("body") or "") for c in said.get("reviews", []) + said.get("comments", []))
            state, words = said["state"].lower(), [text for _, text in spoken if text.strip()]
        else:
            host, _, project = self.name.partition("/")
            place = f"projects/{quote(project, safe='')}/merge_requests/{rule['link'].rsplit('/', 1)[1]}"
            state, words = json.loads(run(["glab", "api", place, "--hostname", host]))["state"], []
            if state == "closed":
                notes = json.loads(run(["glab", "api", place + "/notes?sort=asc&per_page=100", "--hostname", host]))
                words = [n["body"] for n in notes if not n.get("system") and n["body"].strip()]
        if state == "merged":
            return "approved", None
        return ("refused", words[-1] if words else "The reviewer gave no reason.") if state == "closed" else ("submitted", None)


def make(engine):
    """The way the settings name: the repository in `rules_to`, or the one Phoenix context is downloaded from, or its copy on this machine."""
    address = engine.s.get("rules_to") or engine.s.get("phoenix_source") or engine.s.get("phoenix")
    if not address:
        raise Refusal("settings_missing", "No setting names the repository of Phoenix context, so a rule cannot be submitted.", "phoenix")
    return GitSubmissions(address, engine.s["phoenix_ref"].split("/", 1)[-1])
