#!/usr/bin/env python3
"""Push the branch, and open its one pull request or update the open one.

Usage:
    python3 open_pr.py open --title T --base main --body-file body.md --out pr.json [--config C] [--draft]
    python3 open_pr.py push

open  1 pushes the branch (`git push -u origin HEAD`); with no git remote it skips the push and
        `note` says so;
      2 asks the host for the branch's open pull request (view-pr with no number);
      3 when one is open, puts the new body on it: edit-issue-body on GitHub (a pull request is
        an issue there); GitLab has no verb that edits a merge request, so the new body is
        posted as a note instead (comment-pr), and `updated` says which;
      4 when none is open, opens one (create-pr) against the base, then reads it back;
      5 writes pr.json: {"number", "url", "state", "base", "on_target", "action", "updated"}.
      on_target is true when the host's base is the base asked for, false when it differs, and
      null when the host could not be read; the caller treats null as not met.
      It never opens a second pull request for a branch, and never merges.
push  pushes the branch only, for a commit made after the pull request was opened.

Every host call goes through the shared tracker client (`_shared/tracker.py`, beside the
installed skills), for GitHub (gh), GitLab (glab) and `local`, where the pull request is a file in
the project; the platform is `tracker.platform` in .garura/core/config.yaml. A `none` left in an older config is read as local, and `notice` holds the line that says so. `run` is injected, so tests never reach git or a host.

One line of JSON on stdout. Exit 0 done, 1 the push or the host refused, 2 bad input.

Python 3, standard library only.
"""

import argparse
import functools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))                  # installed
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "commands", "_shared"))  # source
import tracker  # noqa: E402
import where  # noqa: E402

default_run = tracker.default_run
read_config = tracker.read_config
NO_REMOTE = "There is no git remote, so nothing was pushed."


class Host:
    """What this script needs from the tracker client, as (exit code, stdout, stderr)."""

    def __init__(self, config, run=default_run):
        import settings
        stop = settings.no_pull_requests(config.get("platform"))
        if stop:
            raise ValueError(stop)
        if config.get("platform") not in ("github", "gitlab", "local"):
            raise ValueError("tracker.platform %s is not supported; use github, gitlab or local" % config.get("platform"))
        self.platform = config["platform"]
        self.tracker = tracker.Tracker(config, run=run)

    def view_pr(self, number=""):
        pr = self.tracker.view_pr(number or None)
        if not pr:
            return None
        return {"number": pr["number"], "state": pr["state"], "base": pr["base"], "url": pr.get("url")}

    def create_pr(self, title, body, base, draft=False):
        try:
            made = self.tracker.open_pr(None, base, title, body, draft)
        except tracker.HostError as exc:
            return 1, "", str(exc)
        return 0, made.get("url") or "", ""

    def update_body(self, number, body):
        """GitHub and local: the new body on the pull request. GitLab: the new body as a note."""
        try:
            if self.platform == "local" or self.platform == "github" and self.tracker.code_slug:
                self.tracker.update_pr(number, body=body)
                return 0, "", "", "body"
            note = "The description of this change was updated; this is the current one.\n\n" + body
            self.tracker.comment_pr(number, note)
            return 0, "", "", "comment"
        except tracker.HostError as exc:
            return 1, "", str(exc), None


def push(run, remote="origin"):
    """(ok, pushed, what to say)."""
    if run(["git", "remote", "get-url", remote])[0] != 0:
        return True, False, NO_REMOTE
    code, out, err = run(["git", "push", "-u", remote, "HEAD"])
    return code == 0, code == 0, None if code == 0 else (err or out).strip()


def open_pr(host, title, body, base, draft=False, run=default_run, remote="origin"):
    ok, pushed, said = push(run, remote)
    if not ok:
        return {"ok": False, "error": "the push failed: %s" % said}
    try:
        found = host.view_pr()
    except tracker.HostError as exc:  # not "there is none": a second pull request could be the answer to that
        return {"ok": False, "error": "the branch is pushed, and the host did not say whether its pull request is open: %s" % exc}
    if found and found["state"] == "open":
        code, out, err, how = host.update_body(found["number"], body)
        if code != 0:
            return {"ok": False, "error": "the open pull request could not be updated: %s" % (err or out).strip()}
        rec = dict(found, action="updated", updated=how)
    else:
        code, out, err = host.create_pr(title, body, base, draft)
        if code != 0:
            return {"ok": False, "error": "the pull request could not be opened: %s" % (err or out).strip()}
        try:
            rec = host.view_pr()
        except tracker.HostError:
            rec = None
        rec = rec or {"number": None, "state": "open", "base": None, "url": (out or "").strip() or None}
        rec.update(action="opened", updated=None)
    rec["on_target"] = None if rec.get("number") is None or rec.get("base") is None else rec["base"] == base
    rec["asked_base"] = base
    rec.update(ok=True, pushed=pushed, note=said)
    return rec


def main(argv=None, run=default_run):
    ap = argparse.ArgumentParser(description="Push the branch and open or update its pull request.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("open")
    o.add_argument("--title", required=True)
    o.add_argument("--base", required=True)
    o.add_argument("--body-file", required=True)
    o.add_argument("--out", required=True)
    o.add_argument("--config", default=".garura/core/config.yaml")
    o.add_argument("--draft", action="store_true")
    sub.add_parser("push")
    for s in sub.choices.values():
        where.arguments(s)
    ns = ap.parse_args(argv)
    try:
        place = where.of(ns)
        if place.apart and run is default_run:  # the code, its branch and its host are the repository's own (#1206)
            run = functools.partial(default_run, cwd=place.code)
        remote = where.remote_of(place)
        if place.apart:
            wrong = where.not_the_teams(place, where.committed(place))
            if wrong:
                raise where.Stop(wrong.replace("This commit holds", "The commits of this branch hold").replace("Nothing was committed.", "Nothing was pushed."))
    except (where.Stop, where.settings.BadSetting) as exc:
        print(json.dumps({"ok": False, "error": str(exc), "plain": str(exc)}))
        return 2
    if ns.cmd == "push":
        ok, pushed, said = push(run, remote)
        print(json.dumps({"ok": ok, "pushed": pushed, "note": said if ok else None, "error": None if ok else said}))
        return 0 if ok else 1
    try:
        with open(ns.body_file, encoding="utf-8") as fh:
            body = fh.read()
        host = Host(where.tracker_config(place) if place.apart else read_config(ns.config), run)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    rec = open_pr(host, ns.title, body, ns.base, ns.draft, run, remote)
    if rec.get("ok") and host.tracker.config.get("notice"):
        rec["notice"] = host.tracker.config["notice"]
    if rec.get("ok"):
        with open(ns.out, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, indent=2)
    print(json.dumps(rec))
    return 0 if rec.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
