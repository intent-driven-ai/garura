#!/usr/bin/env python3
"""Push the branch, and open its one pull request or update the open one.

Usage:
    python3 open_pr.py open --title T --base main --body-file body.md --out pr.json [--config C] [--draft]
    python3 open_pr.py push

open  1 pushes the branch (`git push -u origin HEAD`);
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

Every host call is one of the platform adapter's verbs, run with the commands its reference
lists for GitHub (gh) and GitLab (glab); the platform is `platform:` in .garura/core/config.yaml.
`run` is injected, so tests never reach git or a host.

One line of JSON on stdout. Exit 0 done, 1 the push or the host refused, 2 bad input.

Python 3, standard library only.
"""

import argparse
import json
import re
import subprocess
import sys


def default_run(argv):
    done = subprocess.run(argv, capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def read_config(path):
    platform, owner, name, block = "github", None, None, None
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"^platform:\s*(\S+)", line)
                if m:
                    platform = m.group(1).strip("\"'")
                if re.match(r"^(github|gitlab):\s*$", line):
                    block = line.split(":")[0]
                    continue
                if block and re.match(r"^\S", line):
                    block = None
                km = re.match(r"\s+(owner|name):\s*(\S+)", line)
                if block and km:
                    if km.group(1) == "owner":
                        owner = km.group(2).strip("\"'")
                    else:
                        name = km.group(2).strip("\"'")
    except OSError:
        pass
    return {"platform": platform, "owner": owner, "name": name}


class Host:
    """The platform adapter's verbs this script needs, for GitHub and GitLab."""

    def __init__(self, config, run=default_run):
        self.platform = config["platform"]
        self.owner, self.name = config.get("owner"), config.get("name")
        self.run = run
        if self.platform not in ("github", "gitlab"):
            raise ValueError("platform %s is not supported; use github or gitlab" % self.platform)

    def view_pr(self, number=""):                      # verb: view-pr
        num = [str(number)] if number else []
        argv = (["gh", "pr", "view"] + num + ["--json", "number,state,baseRefName,headRefName,url"]
                if self.platform == "github" else ["glab", "mr", "view"] + num + ["--output", "json"])
        code, out, _ = self.run(argv)
        if code != 0 or not out.strip():
            return None
        try:
            data = json.loads(out)
        except ValueError:
            return None
        state = str(data.get("state", "")).lower()
        return {"number": data.get("number", data.get("iid")),
                "state": "open" if state in ("open", "opened") else state,
                "base": data.get("baseRefName", data.get("target_branch")),
                "url": data.get("url", data.get("web_url"))}

    def create_pr(self, title, body, base, draft=False):  # verb: create-pr
        if self.platform == "github":
            argv = ["gh", "pr", "create", "--title", title, "--body", body, "--base", base]
        else:
            argv = ["glab", "mr", "create", "--title", title, "--description", body,
                    "--target-branch", base, "--yes"]
        if draft:
            argv.append("--draft")
        return self.run(argv)

    def update_body(self, number, body):               # verb: edit-issue-body, else comment-pr
        if self.platform == "github" and self.owner and self.name:
            argv = ["gh", "api", "-X", "PATCH", "repos/%s/%s/issues/%s" % (self.owner, self.name, number),
                    "-f", "body=%s" % body]
            return self.run(argv) + ("body",)
        note = "The description of this change was updated; this is the current one.\n\n" + body
        argv = (["gh", "pr", "comment", str(number), "--body", note] if self.platform == "github"
                else ["glab", "mr", "note", str(number), "--message", note])
        return self.run(argv) + ("comment",)


def push(run):
    code, out, err = run(["git", "push", "-u", "origin", "HEAD"])
    return code == 0, (err or out).strip()


def open_pr(host, title, body, base, draft=False, run=default_run):
    ok, why = push(run)
    if not ok:
        return {"ok": False, "error": "the push failed: %s" % why}
    found = host.view_pr()
    if found and found["state"] == "open":
        code, out, err, how = host.update_body(found["number"], body)
        if code != 0:
            return {"ok": False, "error": "the open pull request could not be updated: %s" % (err or out).strip()}
        rec = dict(found, action="updated", updated=how)
    else:
        code, out, err = host.create_pr(title, body, base, draft)
        if code != 0:
            return {"ok": False, "error": "the pull request could not be opened: %s" % (err or out).strip()}
        rec = host.view_pr() or {"number": None, "state": "open", "base": None,
                                 "url": (re.search(r"https?://\S+", out or "") or [None])[0]}
        rec.update(action="opened", updated=None)
    rec["on_target"] = None if rec.get("number") is None or rec.get("base") is None else rec["base"] == base
    rec["asked_base"] = base
    rec["ok"] = True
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
    ns = ap.parse_args(argv)
    if ns.cmd == "push":
        ok, why = push(run)
        print(json.dumps({"ok": ok, "error": None if ok else why}))
        return 0 if ok else 1
    try:
        with open(ns.body_file, encoding="utf-8") as fh:
            body = fh.read()
        host = Host(read_config(ns.config), run)
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    rec = open_pr(host, ns.title, body, ns.base, ns.draft, run)
    if rec.get("ok"):
        with open(ns.out, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, indent=2)
    print(json.dumps(rec))
    return 0 if rec.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
