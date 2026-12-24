#!/usr/bin/env python3
"""
updates.py — context updates, kept in the issue's short-term context (contract version 5).

A context update is raised when no tier answers. It waits for a person. A person approves or
rejects it, one at a time, in the review tool or in a session. An approved update is written to the
issue's own short-term context, or, for a lesson of merged work, to project context: /learn-work raises
such an update with the target tier `project`, and only a person's yes at its stop lets it be written.
A project update goes to a page (.md) inside project context's first folder (core/context), never into
a folder no lookup reads, and never as research the person has not seen: its draft comes from the
context or from a person. No update ever targets Phoenix context; a rule reaches it only as a
submission its reviewer merges (learning.py).

Each update is one JSON file: <short-term root>/<issue>/<updates_dir>/<id>.json, holding the
update as the contract shapes it, plus the fingerprint its target had when it was proposed
(so apply can tell when the target changed since). Standard library only.
"""

import datetime
import hashlib
import json
import os
import re

from gathered import UNFILED, folder_of, issue_of
from pull import SAFE_PATH, Refusal

ID = re.compile(r"^mu-(\d{8})-(\d{3,})$")
TIERS = ("short-term", "project")  # where an update may be written; never Phoenix context


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fingerprint(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class UpdateStore:
    def __init__(self, short_term_root, updates_dir, project=None, home=None, hidden=None):
        """`project` gives project context's root when it is needed, `home` is its first folder (core/context),
        and `hidden(path)` says whether a lookup never reads a path of project context."""
        self.root, self.dir = short_term_root, updates_dir.strip("/")
        self.project, self.home, self.hidden = project, (home or "").strip("/"), hidden

    # where things are
    def folder(self, issue):
        return os.path.join(self.root, folder_of(issue), self.dir)

    def records(self):
        """(path, record) for every update in short-term context, oldest id first."""
        found = []
        for issue in sorted(os.listdir(self.root)):
            folder = os.path.join(self.root, issue, self.dir)
            if not (issue_of(issue) is not None or issue == UNFILED) or not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                if ID.match(name[:-5]) and name.endswith(".json"):
                    path = os.path.join(folder, name)
                    with open(path, encoding="utf-8") as fh:
                        found.append((path, json.load(fh)))
        return sorted(found, key=lambda pr: pr[1]["update"]["id"])

    def find(self, uid):
        for path, record in self.records():
            if record["update"]["id"] == uid:
                return path, record
        raise Refusal("not_found", f"No context update {uid}.", "short-term")

    def save(self, path, record):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(record, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)

    def target(self, update):
        if update["target_tier"] == "project":
            return os.path.join(self.project(), update["target_path"])
        return os.path.join(self.root, update["target_path"])

    def project_target(self, request):
        """Refuse a project update that is not a page a lookup of project context reads, inside its first folder."""
        target = request["target_path"]
        if not (self.project and self.home):
            raise Refusal("tier_missing", "Project context has no setting, so nothing can be written to it.", "project")
        parts = target.split("/")
        if (not SAFE_PATH.match(target) or not target.startswith(self.home + "/") or not target.endswith(".md")
                or any(p in ("", ".", "..") for p in parts) or (self.hidden and self.hidden(target))):
            raise Refusal("bad_request", f"An update to project context is a page (.md) inside {self.home}/ that a lookup reads: "
                          f"{target} is not.", "project")
        if request["draft_source"] not in ("context", "person"):
            raise Refusal("bad_request", "Research a person has not seen goes to short-term context first: an update to project "
                          "context is drawn from the context or said by a person.", "project")

    def target_fingerprint(self, update):
        path = self.target(update)
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as fh:
            return fingerprint(fh.read())

    def next_id(self):
        day = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        taken = [int(m.group(2)) for _, r in self.records()
                 if (m := ID.match(r["update"]["id"])) and m.group(1) == day]
        return f"mu-{day}-{max(taken, default=0) + 1:03d}"

    # the four commands
    def propose(self, request, about=None):
        """`about` is what the one who raised it wants kept beside the update (learning.py)."""
        issue, target, tier = request["issue"], request["target_path"], request.get("target_tier", "short-term")
        inside = folder_of(issue)
        if tier not in TIERS:
            raise Refusal("bad_request", f"An update is written to short-term or project context, never to {tier} context.", tier)
        if tier == "project":
            self.project_target(request)
        elif not target.startswith(f"{inside}/"):
            raise Refusal("bad_request", f"An update to short-term context goes in its own issue: {target} "
                          f"is outside issue {issue}.", "short-term")
        if tier == "short-term" and (target.startswith(f"{inside}/{self.dir}/") or target == f"{inside}/{self.dir}"):
            raise Refusal("bad_request", f"{target} is where context updates are kept, not where an answer "
                          "is written.", "short-term")
        update = {
            "id": self.next_id(), "status": "waiting", "issue": issue, "missing": request["missing"],
            "target_tier": tier, "target_path": target, "draft": request["draft"],
            "draft_source": request["draft_source"], "sources": request["sources"],
            "requested_by": request["requested_by"], "requested_at": now(),
            "decided_by": None, "reply": None, "decided_at": None, "applied_version": None,
            "blocking": request.get("blocking", False), "decided_in": None,
        }
        record = {"update": update, "target_fingerprint_at_propose": self.target_fingerprint(update), **({"about": about} if about else {})}
        self.save(os.path.join(self.folder(issue), update["id"] + ".json"), record)
        return update

    def list(self, status=None):
        return [r["update"] for _, r in self.records() if status is None or r["update"]["status"] == status]

    def decide(self, request):
        path, record = self.find(request["id"])
        update = record["update"]
        if update["status"] != "waiting":
            raise Refusal("wrong_state", f"Context update {update['id']} is {update['status']}, not waiting: "
                          "a person decides an update once.", "short-term")
        update.update({"status": "approved" if request["verdict"] == "approve" else "rejected",
                       "decided_by": request["by"], "reply": request["reply"], "decided_at": now(),
                       "decided_in": request["decided_in"]})
        self.save(path, record)
        return update

    def apply(self, request):
        path, record = self.find(request["id"])
        update = record["update"]
        if update["status"] == "applied":
            raise Refusal("wrong_state", f"Context update {update['id']} is already applied.", "short-term")
        if update["status"] != "approved":
            raise Refusal("not_approved", f"Context update {update['id']} is {update['status']}: only an update "
                          "a person approved is written.", "short-term")
        if self.target_fingerprint(update) != record["target_fingerprint_at_propose"]:
            raise Refusal("changed", f"{update['target_path']} changed after the update was proposed; propose "
                          "again from the current text.", "short-term")
        data = update["draft"].encode("utf-8")
        target = self.target(update)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(data)
        update["status"] = "applied"
        self.save(path, record)
        written = {"tier": update["target_tier"], "path": update["target_path"], "version": None,
                   "fingerprint": fingerprint(data)}
        return update, written
