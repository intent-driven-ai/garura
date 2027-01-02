#!/usr/bin/env python3
"""Collect what happened in merged work, as numbered evidence a lesson can cite: the commits of the work,
and the issue's short-term context.

Usage:
    python3 collect_lessons_input.py --issue 42 [--pr 17] [--repo .] [--config C] [--out lessons-input.json]
    python3 collect_lessons_input.py --commits 0d7692d..57b653d [--issue 42] ...
    python3 collect_lessons_input.py --prs 17,18,20-22 [--issue 42] ...
    python3 collect_lessons_input.py --issues 12-15,18 [--issue 42] ...        also PAY-7,PAY-9 and PAY-7..PAY-9
    any of them with --unfiled: also what was kept before the work had an issue number (_unfiled)
    any of them with --scope: only say which issues the run is about, and keep that as <context>/learn-work/scope.json
    python3 collect_lessons_input.py --from-scope <context>/learn-work/scope.json      the tech lead collects

The merged commits come from git alone; no pull request is needed. For an issue they are the commits of the main
branch whose title names #<n>, whose message closes it, or which a merge of its branch (<kind>/<n>-...) brought in;
naming it elsewhere in a message does not count. --commits takes the first and the last commit, and both are
included. --issues takes the commits of each issue it names; one where nothing landed is passed over, and `problems` says so. In a squash title such as "... (#12) (#15)" the last number is the pull request's; a number that stands alone
is taken as the issue's, unless the tracker says it is a pull request.

A pull request says which commits it merged, and what a person accepted in its review (`owed`), when the tracker can read it: for an issue the --pr
typed, else the merged ones the tracker finds (find-prs), else the `pr` in the issue's status files (merge-work.json, review-work.json) or "pull
request #<n>" in its run records; for --commits the numbers the commits name; for --prs each in turn, and one that is not
merged is listed and left out. What people wrote on a pull request, and the verdicts on the work, are no fact: no lesson rests on them (#1295). It collects:
  - each merged commit once, however it was found, by its title: it says which code landed, and its message is no source of a lesson;
  - the issue's short-term context, by a fixed list and nothing outside it: what the person gave with the issue
    (<context>/sources/, a paragraph each), the questions and the person's answers
    (<context>/grounding-questions.md), the answers from outside a person approved (<context>/answers/), what a
    role asked the context and nothing answered (<context>/asked/<role>.json), and what the person said was wrong
    while the product or the design was written (<context>/corrections/ of specify-product, design-ux and design-tech), and each
    decision record kept in the issue's folder. The hidden eval is never read, nor what its author asked or was told;
  - each file the commits changed, as one fact, with its whole change in <context>/learn-work/change.diff beside the facts: the code, the
    tests, the screens, the design and the decision records. Never a README or a page of a docs folder, except a decision record kept there;
    never the product model or what else sits under .garura/ (so never the hidden eval), a file an install of Garura laid, the changelog, a
    lock file or one that is no text. Each fact says in `read` how much of the change is handed over (`whole`, `part`, or `named`: the name
    alone) and in `used_by` how many other files of the project use the file. At most MOST_CHANGE characters in a run: a new file that other
    files use comes first, then the files by how many others use them, then by how many issues changed them, because the next builder has to
    know the parts that others rest on. A file that others use has its opening text too. A quarter is kept for tests, the new ones first. In
    a large change each file gets a small share, and the room that is left goes to the files again in the same order. `problems` names the
    first ones that found no room, and left-out.md every one that was not read whole. A file whose name is that of a secret is left out, a
    value that looks like one is blanked, and nothing is read through a link;
  - what a change built by hand left, with no command (<evidence>/by-hand-<time>.md, keep_note.py): each decision, each
    correction and what was left open;
  - the tasks of the issue's <specs>/todo.md as they stood in the merge, done and open, read by the shared
    reader _shared/tasks.py;
  - the issue's run records: every command's "Seen, left alone" and "Left open" lists, and each fix-work run whole;
  - what the person approved at each stop, from the issue's <evidence>/approvals.md;
Beside the facts, for the sign-off only: `owed`, each review finding a person accepted instead of fixing (what, who, why and until when), from the
pull request and the issue's <review>/accepted.md, and a quality guard that was off.
What an earlier run of /learn-work left (what its analyst asked, its record, what the person said at its stop) is no fact of the work
and is never collected.
Every fact becomes an evidence item {id, kind, issue, source, text} (and `path`, `line` when it
comes from a file), so each lesson names the lines it rests on. Nothing is written but --out; without it, that is
<context>/learn-work/lessons-input.json of the run's issue: the --issue typed, else the newest issue of the range.
`problems` says in one line each what is not there to learn from; `read` says what was read. With no merged commit,
no merged pull request, no run record and no short-term context, the answer says so: {"empty": true, "plain": ...}.

Prints one line of JSON, with `issue_dir`, the folder of the run's issue. Exit 0 ok (also when empty), 2 when the
repository or the range cannot be read, or no issue is known. Python 3 with PyYAML.
"""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "_shared"))
import approvals  # noqa: E402
import garura_install  # noqa: E402
import git_plain  # noqa: E402
import issue_id  # noqa: E402
import keep_note  # noqa: E402
import learned  # noqa: E402
import places  # noqa: E402
import review_record as rr  # noqa: E402
import secret_check  # noqa: E402
import tracker  # noqa: E402
import where  # noqa: E402
import tasks as tasklist  # noqa: E402

ISSUES = places.path("issues")
RUN_NAME = re.compile(r"^([a-z]+-[a-z]+)-(\d{8}-\d{4,6})\.md$")
LISTS = {"noticed": re.compile(r"(?i)seen, left alone"), "left-open": re.compile(r"(?i)^#*\s*left open\b")}
TITLE_PR = re.compile(r"\(#(\d+)\)\s*$")  # a squash title ends with its pull request's number
MERGE_PR = re.compile(r"(?i)\bmerge pull request #(\d+)|\bsee merge request \S*!(\d+)")
TRAILER = re.compile(r"(?i)^\s*(?:(?:co-authored|signed-off|reviewed|acked|tested)-by\s*:|\W*generated with\b)")
RECORDS = re.compile(r"(?:^|/)(?:adrs?|decisions|decision-records)/(?:.*/)?(?!README\b)[^/_][^/]*$")  # a decision record, and no list of them
QUESTIONS = "grounding-questions.md"
UNFILED = "_unfiled"  # the folder of work that had no issue number
BY_HAND = re.compile(r"^\s*[-*]\s+(?:(Decided|Corrected|Left open):\s*)?(\S.*)$")
BY_HAND_KINDS = {"Decided": "decision", "Corrected": "correction", "Left open": "left-open", None: "decision"}
CORRECTED_IN = ("specify-product", "design-ux", "design-tech")  # never shape-work or validate-work: a correction there may speak of the hidden eval
EVAL_AUTHOR = "eval-engineer"
OF_THE_EVAL = re.compile(r"(?i)\beval")
CORRECTION = re.compile(r'(?ms)^- (\d{4}-\d\d-\d\d \d\d:\d\d), on (.*?): "(.*?)"(?=\n- \d{4}-\d\d-\d\d |\s*\Z)')
OWN = "learn-work"  # what this command itself left is no fact of the work
OWN_COMMIT = re.compile(r"^docs\(learn\): lessons of ")
LINK_MODE = re.compile(r"(?m)^(?:(?:new|deleted) file mode|old mode|new mode|index \S+) 120000$")
OWN_ROLE = "tech-lead"  # it asks for the design too, and that is a fact of the work: only what it asked after the work landed was for this command
OWN_ROLE_BEFORE = "lessons-analyst"  # who asked for this command in a run before #1295
MOST_ISSUES = 100  # one run may name: each asks the tracker
MOST_CHANGE = 200000  # characters of the change that one run hands over
KEPT_FOR_TESTS = 4  # one part in so many of it is kept for tests; what they do not use goes to the other files
LEFT_OUT = "left-out.md"  # beside the facts: every changed file that was not read whole
MOST_OF_A_FILE, MOST_OF_MANY = 40000, 4000  # characters of one file in it; fewer when all of them do not fit, so that more files are read
CUT = "\n[the rest of this file's change is left out]\n"
MOST_OF_AN_OPENING = 1500  # characters of the start of a file that others use: what it is for, and how it is called
DESIGN = tuple(places.top(w) + "/" for w in ("ux", "arch"))  # every product's: the only parts of .garura/ that are the work. What the product does is no lesson
DOC = re.compile(r"(?i)(^|/)README(\.\w+)?$|(^|/)docs?/(.*/)?[^/]+\.(md|mdx|rst|adoc|txt|html?)$")
GIVEN = "sources"  # in an issue's context: what the person gave with it
NO_TEXT = re.compile(r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|Cargo\.lock|composer\.lock|Gemfile\.lock|go\.sum|uv\.lock|CHANGELOG\.md)$|"
                     r"\.(min\.(js|css)|map|svg|snap)$|(^|/)(node_modules|vendor|dist|build)/")
CODE_SKIP = (".garura/", "docs/", "CHANGELOG.md", "README.md")
TEST_FOLDER = re.compile(r"(^|/)(tests?|__tests__|specs?)/|(^|/)conftest\.py$")
FILE_NAMED = re.compile(r"[\w.@-]+(?:/[\w.@-]+)*")
IMPORTS = re.compile(r"(?m)^[ \t]*(?:from[ \t]+[\w.]+[ \t]+import\b|import\b|#[ \t]*include\b|using\b|(?:pub[ \t]+)?use[ \t]+[\w:\\]+).*$|"
                     r"^.*(?:\brequire|\bimport)[ \t]*\(.*$|^.*\bfrom[ \t]+['\"].*$|^.*\brequire(?:_relative)?[ \t]+['\"].*$")
NAMED_BY_FOLDER = ("index", "__init__", "mod")  # an import names such a file by its folder


# a tracker that cannot be reached, or a record of an older Garura that lacks a part: neither stops the collection
UNREADABLE = (tracker.HostError, tracker.Unsupported, ValueError, KeyError, TypeError)


class CannotRead(Exception):
    pass


class Collector:
    def __init__(self, repo, client, run=tracker.default_run):
        self.repo, self.client, self.run = repo, client, run
        self.ids = issue_id.of(repo)  # what an issue is called here: a number or a key
        self.evidence, self.problems, self.accepted, self.unguarded = [], [], [], None
        self.shas, self.tasked, self.unread = set(), set(), None
        self.unlisted = False  # the tracker could not say which pull requests an issue has
        self.unmerged = set()  # the issues of which work still waits for its merge
        self.reached = False  # the tracker gave at least one pull request
        self.asked = set()  # the issues whose pull requests the tracker listed
        self.off_main = set()  # the commits of a range that are not on the main branch
        self.landed = {}  # issue -> when its newest commit landed, as the context tool writes a time
        self.touched = {}  # path -> {"issues": the issues that changed it, "commits": the commits that did, oldest last}
        self.how_read = {}  # path -> how much of its change is handed over: whole, part or named
        self.name, self.remote, self.others = None, "origin", []  # a repository of its own, and the collectors of each (#1206)
        self.base = None  # the branch its work lands on, when that is set; else the default one
        self.home = None  # the issue the notes without a number are learned under (--unfiled)

    # -- plumbing
    def git(self, *args):
        code, out, _ = self.run(["git", "-C", self.repo] + list(args))
        return out if code == 0 else None

    def linked(self, rel):
        """True when a link stands on the way to a path: what it leads to is not this file, and may lie outside the project or in the hidden eval."""
        return os.path.realpath(os.path.join(self.repo, rel)) != os.path.join(os.path.realpath(self.repo), *os.path.normpath(rel).split(os.sep))

    def read(self, rel):
        if self.linked(rel):
            return None
        try:
            with open(os.path.join(self.repo, rel), encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return None

    def add(self, kind, issue, source, text, path=None, line=None, **more):
        item = {"id": "E%d" % (len(self.evidence) + 1), "kind": kind, "issue": self.home if issue == UNFILED else issue,
                "source": "%s, %s" % (self.name, source) if self.name else source, "text": secret_check.blank("a note", text.strip())}
        if path and not self.name:  # a file of another repository is not in this folder to be opened
            item.update(path=path, line=line)
        item.update(more)
        self.evidence.append(item)
        return item["id"]

    # -- the merged commits, with git alone
    def main_refs(self):
        """The main branch as the remote last had it and as it stands here: a local merge may not be pushed yet."""
        name = self.base or tracker.default_branch(self.repo, self.run)
        refs = [r for r in ("refs/remotes/%s/%s" % (self.remote, name), "refs/heads/" + name)
                if self.git("rev-parse", "--verify", "--quiet", r) is not None]
        return refs or ["HEAD"]

    def tips(self):
        """The commits the project's files are read at: the newest of the main branch's refs, or each when they went apart. In one folder what is
        checked out counts too, since work may land on another branch than the default one."""
        refs = self.main_refs()
        if not self.name and self.git("rev-parse", "--verify", "--quiet", "HEAD") is not None:
            refs.append("HEAD")
        return (self.git("merge-base", "--independent", *refs) or "").split()

    def merged_files(self):
        """(path, its content's id, or None for a link and for another repository) of each file in one of the tips."""
        found = {}
        for commit in self.tips():
            for entry in git_plain.names(self.git("ls-tree", "-r", "-z", commit)):
                (mode, _, blob), path = entry.split("\t", 1)[0].split(), entry.split("\t", 1)[1]
                found[path, blob if mode.startswith("100") else None] = True
        return list(found)

    def texts(self, files):
        """(path, text) of each (path, content's id), all read with one git call; what is no text is passed over."""
        with tempfile.TemporaryFile() as asked:
            asked.write("".join(blob + "\n" for _, blob in files).encode())
            asked.seek(0)
            with subprocess.Popen(["git", "-C", self.repo, "cat-file", "--batch"], stdin=asked, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as told:
                for path, _ in files:
                    head = told.stdout.readline().split()
                    if len(head) != 3:  # git does not have it
                        continue
                    held = told.stdout.read(int(head[2]) + 1)[:-1]
                    try:
                        yield path, held.decode("utf-8")
                    except ValueError:  # it is no text
                        continue

    def log(self, *revs):
        """The commits of `revs`, newest first: {sha, parents, subject, body}."""
        out = []
        for rec in (self.git("log", "--topo-order", "--format=%H%x1f%P%x1f%s%x1f%b%x1e", *revs, "--") or "").split("\x1e"):
            if rec.strip("\n"):
                sha, parents, subject, body = rec.strip("\n").split("\x1f", 3)
                out.append({"sha": sha, "parents": parents.split(), "subject": subject, "body": message_body(body)})
        return out

    def commits_of_issue(self, issue):
        """The issue's commits on the main branch, by their titles, what they close and the merges of its branch."""
        log = self.log(*self.main_refs())
        by_sha, mine = {c["sha"]: c for c in log}, []
        kept = where.landings_here(self.repo, places.issue_dir(issue, self.repo))  # where a number in a title may be another issue's
        for c in log:
            if c["sha"] in kept if kept else issue in named(c, self.ids)[0]:
                mine += self.log("%s^1..%s" % (c["sha"], c["sha"])) if len(c["parents"]) > 1 else [by_sha[c["sha"]]]
        return [dict(c, issue=issue) for c in mine if len(c["parents"]) < 2]

    def commits_of_range(self, text):
        """(the commits from the first to the last, both included; the numbers that are or may be pull requests)."""
        first, _, last = text.partition("..")
        last = last or first
        shas = []
        for rev in (first, last):
            found = None if not rev or rev.startswith(("-", ".")) else self.git("rev-parse", "--verify", "--quiet", rev + "^{commit}")
            if not found:
                raise CannotRead("%s is not a commit of this clone; give the first and the last commit, such as 0d7692d..57b653d" % (rev or text))
            shas.append(found.strip())
        if self.run(["git", "-C", self.repo, "merge-base", "--is-ancestor"] + shas)[0] != 0:
            raise CannotRead("%s does not come before %s in one line of history" % (first, last))
        if not any(self.run(["git", "-C", self.repo, "merge-base", "--is-ancestor", shas[1], r])[0] == 0 for r in self.main_refs()):
            self.problems.append("%s is not on the main branch, so some of these commits may not be merged." % last)
        before = self.git("rev-parse", "--verify", "--quiet", shas[0] + "^1")
        log = self.log(*([shas[1]] + (["^" + before.strip()] if before else [])))
        prs, brought = {}, {}
        for c in log:
            issues, pr, alone = named(c, self.ids)
            if pr:
                prs[pr] = True
            elif alone:
                prs.setdefault(alone, False)
            if len(c["parents"]) > 1 and issues:  # what the merge of an issue's branch brought in is that issue's
                for sha in (self.git("rev-list", "%s^1..%s" % (c["sha"], c["sha"])) or "").split():
                    brought.setdefault(sha, issues[0])
            c["issues"] = issues or ([brought[c["sha"]]] if c["sha"] in brought else [])
            c["issue"] = c["issues"][0] if c["issues"] else None
        self.off_main = set((self.git("rev-list", shas[1], *("^" + r for r in self.main_refs())) or "").split())
        return [c for c in log if len(c["parents"]) < 2], prs

    def commit(self, c, issue):
        """One merged commit as one fact, however often it is found. A commit that holds what an earlier run of this command wrote is none."""
        if c["sha"] in self.shas or OWN_COMMIT.match(c["subject"]):
            return
        self.shas.add(c["sha"])
        self.add("commit", issue, "commit %s" % c["sha"][:12], c["subject"])
        seconds = (self.git("show", "-s", "--format=%ct", c["sha"]) or "").strip()
        if seconds.isdigit():
            when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(seconds)))
            for i in c.get("issues") or [issue]:
                self.landed[i] = max(self.landed.get(i, ""), when)
        for name in git_plain.names(self.git("diff-tree", "--root", "--no-commit-id", "--name-only", "--no-renames", "-r", "-z", c["sha"])):
            at = self.touched.setdefault(name, {"issues": [], "commits": []})
            at["commits"].append(c["sha"])
            at["issues"] += [i for i in c.get("issues") or [issue] if i and i not in at["issues"]]

    def used_by(self, paths, laid):
        """{path: how many other files of the project use it}: they import it, or name it as a file. A document only describes it. Where
        several files have one name, as much of the path has to be named as tells them apart, or the path from the file that uses it.
        They are read from git, at the tips: a clone of the team is only fetched into, so its folder may not hold the merged work."""
        merged = [(p, blob) for p, blob in self.merged_files() if not p.startswith(".garura/") and not NO_TEXT.search(p) and not garura_install.ours(p, laid)]
        everything = {p for p, _ in merged} | set(paths)
        ends, modules = collections.Counter(e for p in everything for e in ends_of(p)), collections.Counter(module_of(p)[0] for p in everything)
        alone = {p: next(e for e in ends_of(p) if ends[e] == 1 or e == p) for p in paths}  # the shortest end of the path that no other file has
        bases, users = {os.path.basename(p) for p in paths}, {p: set() for p in paths}
        for user, text in self.texts([(p, blob) for p, blob in merged if blob and not p.startswith(CODE_SKIP) and not secret_check.why(p)]):
            named, imported = {}, {}
            for name in FILE_NAMED.findall(text):
                name = name.rstrip(".")
                if os.path.basename(name) in bases:
                    named.setdefault(os.path.basename(name), set()).add(name)
            for line in IMPORTS.findall(text):
                quoted = re.findall(r"['\"]([^'\"]+)['\"]", line)
                words = set(re.findall(r"[\w-]+", " ".join(quoted) or re.split(r"\s#\s", line)[0]))
                for word in words & modules.keys():
                    imported.setdefault(word, set()).update(words - {word})
            for path in paths:
                (module, holder), here = module_of(path), os.path.dirname(user)
                names_it = any(("/" + n).endswith("/" + alone[path]) or os.path.normpath(os.path.join(here, n)) == path for n in named.get(os.path.basename(path), ()))
                imports_it = module in imported and (modules[module] == 1 or here == os.path.dirname(path) or holder in imported[module])
                if user != path and (names_it or imports_it):
                    users[path].add(user)
        return {p: len(u) for p, u in users.items()}

    def opening(self, path, commit):
        """The first lines of a file as `commit` has it: there it says what it is for and how it is called."""
        text = self.git("show", "%s:%s" % (commit, path)) or ""
        if not text.strip():
            return ""
        text = secret_check.blank(path, text)
        start = text if len(text) <= MOST_OF_AN_OPENING else text[:MOST_OF_AN_OPENING].rsplit("\n", 1)[0]
        return "# How %s starts today, beside what the work changed in it\n%s\n" % (path, start.rstrip("\n"))

    def files(self, home):
        """Each file the work changed as one fact, and the changes that are handed over as one text."""
        import pick_tests
        laid = garura_install.read(self.repo, self.main_refs()[0])
        mine = [p for p in self.touched if (p.startswith(DESIGN) or not p.startswith(".garura/")) and not is_doc(p) and not re.search(r"(^|/)eval/", p)
                and not NO_TEXT.search(p) and not garura_install.ours(p, laid) and not self.linked(p) and not secret_check.why(p)]
        parts = {p: [] for p in mine}
        for sha in reversed(list(dict.fromkeys(s for p in mine for s in self.touched[p]["commits"]))):  # each commit is read once, however many files it changed
            shown = self.git("-c", "core.quotepath=false", "show", "--format=", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", sha) or ""
            for piece in re.split(r"(?m)^(?=diff --git )", shown):
                m = re.match(r"diff --git a/(.*) b/\1\n", piece)
                if m and m.group(1) in parts and "\n@@ " in piece:  # a file that is no text, or is empty, has no part that changed
                    parts[m.group(1)].append(piece)
        change = {p: secret_check.blank(p, "".join(texts)) for p, texts in parts.items() if texts and not any(LINK_MODE.search(x) for x in texts)}
        used = self.used_by(list(change), laid)
        new = {p for p in change if re.search(r"(?m)^new file mode ", "".join(parts[p]))}
        tips = self.tips()
        alone = {t: set((self.git("rev-list", t, *("^" + o for o in tips if o != t)) or "").split()) for t in tips} if len(tips) > 1 else {}

        def tip_of(path):  # the tip that has the most of the file's change
            return max(tips, key=lambda t: len(alone.get(t, set()).intersection(self.touched[path]["commits"])))

        starts = {p: self.opening(p, tip_of(p)) if used[p] and p not in new else "" for p in change}  # the change of a new file starts with it

        def first(path):
            return not (path in new and used[path]), -used[path], -len(self.touched[path]["issues"]), path.endswith(".md"), len(change[path]), path

        found = sorted(change, key=first)
        large = sum(len(starts[p]) + len(change[p]) for p in found) > MOST_CHANGE
        share = dict.fromkeys(found, MOST_OF_MANY if large else MOST_OF_A_FILE)

        def text_of(path):
            whole = len(change[path]) <= share[path]
            return starts[path] + (change[path] if whole else change[path][:share[path]].rsplit("\n", 1)[0] + CUT)

        texts = {p: text_of(p) for p in found}
        tests = sorted((p for p in found if pick_tests.is_test_file(p) or TEST_FOLDER.search(p)), key=lambda p: (p not in new, first(p)))
        others, taken, size = [p for p in found if p not in tests], set(), 0
        for group, room in ((tests, MOST_CHANGE // KEPT_FOR_TESTS), (others, MOST_CHANGE), (tests, MOST_CHANGE)):
            for path in group:
                if path not in taken and size + len(texts[path]) <= room:
                    taken.add(path)
                    size += len(texts[path])
        for path in [p for p in found if p in taken and large and len(change[p]) > share[p]]:  # what is left goes to the files again, the most used first
            held = len(texts[path])
            share[path] = max(share[path], min(MOST_OF_A_FILE, held - len(starts[path]) - len(CUT) + MOST_CHANGE - size))
            texts[path] = text_of(path)
            size += len(texts[path]) - held
        for path in found:
            at, body = self.touched[path], change[path].splitlines()
            count = lambda sign: sum(l.startswith(sign) and not l.startswith(sign * 3) for l in body)  # noqa: E731
            issues = sorted(at["issues"], key=issue_id.order) or [home]
            read = "named" if path not in taken else "whole" if len(change[path]) <= share[path] else "part"
            self.how_read[path] = read
            self.add("file", issues[-1], "commit%s %s" % ("" if len(at["commits"]) == 1 else "s", ", ".join(s[:12] for s in at["commits"][:5])),
                     "%s changed, %d lines added and %d taken away%s" % (path, count("+"), count("-"), {
                         "whole": "", "part": "; only the start of its change is handed over", "named": "; its change is not handed over"}[read]),
                     path, 1, issues=issues, read=read, used_by=used[path])
        left = [p for p in found if p not in taken]
        if left:
            self.problems.append("%s of the %d changed files are left out, because one run reads at most %s characters of changes; the new files "
                                 "that others use came first, then the files by how many others use them, then by how many issues changed them. Left out: %s%s, all listed in %s. A smaller range reads them all." % (
                                     len(left), len(found), format(MOST_CHANGE, ","), ", ".join(sorted(left)[:5]), " and %d more" % (len(left) - 5) if len(left) > 5 else "", LEFT_OUT))
        return "".join(texts[p] for p in found if p in taken), left

    def finished(self, issues):
        """The issues whose work has landed, which get the mark of /learn-work: no work of it still waits for its merge, and a commit of it
        is on the main branch, or its folder is. The folder alone says nothing when the tracker could not say what waits."""
        apart = where.setting(self.repo)  # then the issue's record said what waits (located_apart)
        self.unlisted = self.unlisted or bool(self.unread) and not self.reached  # a tracker out of reach is tried once
        for i in issues if not apart else ():
            if i not in self.asked and not self.unlisted:
                try:
                    self.requests_of(i)
                except UNREADABLE:
                    self.unlisted = True
        on = set()
        for ref in self.main_refs() if any(i not in self.landed for i in issues) else ():
            on |= {n.split("/")[-1] for n in git_plain.names(self.git("ls-tree", "-z", "--name-only", "--full-tree", ref, "--", ISSUES + "/"))}
        return [i for i in issues if i not in self.unmerged and (i in self.landed or str(i) in on and not self.unlisted)]

    # -- which pull requests
    def requests_of(self, issue):
        """The pull requests of an issue, as the tracker lists them. One that is open says that work of the issue waits."""
        its = [p for p in self.client.find_prs(issue=issue) if belongs(p, issue, self.ids)]
        self.asked.add(issue)
        self.unmerged |= {issue} if any(p["state"] == "open" for p in its) else set()
        return its

    def prs_of_issue(self, issue):
        """The issue's merged pull requests from the tracker; the files when it cannot answer."""
        try:
            merged = [p["number"] for p in self.requests_of(issue) if p["state"] == "merged"]
        except UNREADABLE as exc:
            if not self.unlisted:  # said once, also over a range of issues
                self.problems.append("The tracker could not list the pull requests of %s (%s); the status files "
                                     "and run records answer instead." % (issue_id.shown(issue), why_unread(exc)))
            self.unlisted, merged = True, []
        if merged:
            return sorted(merged)
        found = self.pr_from_files(issue)
        return [found] if found else []

    def is_request(self, number):
        """True when the tracker says that a number is a pull request's."""
        try:
            return isinstance(number, int) and bool(self.client.view_pr(number))
        except UNREADABLE:
            return False

    def pr_from_files(self, issue):
        folder = os.path.join(ISSUES, str(issue))
        for name in ("merge-work.json", "review-work.json"):
            try:
                data = json.loads(self.read(os.path.join(places.path("checkpoint", issue_dir=folder), name)) or "{}")
            except ValueError:
                continue
            if str(data.get("pr", "")).isdigit():
                return int(data["pr"])
        for path in sorted(glob.glob(os.path.join(self.repo, places.path("evidence", issue_dir=folder), "*-work-*.md")), reverse=True):
            if os.path.basename(path).split("-")[0] in ("merge", "review"):
                m = re.search(r"(?i)pull request\s+#?(\d+)", self.read(os.path.relpath(path, self.repo)) or "")
                if m:
                    return int(m.group(1))
        return None

    # -- one merged pull request
    def pull_request(self, number, issue_hint=None):
        try:
            pr = self.client.view_pr(number)
        except UNREADABLE as exc:
            self.unread = why_unread(exc)
            return None
        if pr is None:
            return None
        self.reached = True
        issue = next(iter(self.ids.closed(pr.get("body"))), None) or self.ids.in_branch(pr.get("head"), loose=True) or issue_hint
        out = {"number": pr["number"], "title": pr["title"], "state": pr["state"], "issue": issue,
               "head": pr.get("head"), "base": pr.get("base"), "merge_id": pr.get("merge_id"),
               "commits": [], "changed": []}
        if pr["state"] != "merged":
            self.unmerged.add(issue)
            self.problems.append("Pull request #%s is %s, not merged; it is left out." % (number, pr["state"]))
            return out
        mid = pr.get("merge_id")
        if not mid or not any(self.run(["git", "-C", self.repo, "merge-base", "--is-ancestor", mid, r])[0] == 0 for r in self.main_refs()):
            self.unmerged.add(issue)  # it merged into another branch, or this clone does not hold it yet
        if not mid or self.git("cat-file", "-e", mid + "^{commit}") is None:
            self.problems.append("The merge commit of pull request #%s is not in this clone; pull the base "
                                 "branch and run again." % number)
        else:
            for c in self.log("%s^1..%s" % (mid, mid)):
                if len(c["parents"]) < 2 or c["body"]:
                    out["commits"].append({"sha": c["sha"], "subject": c["subject"]})
                    self.commit(c, issue)
            out["changed"] = git_plain.names(self.git("diff", "--name-only", "--no-renames", "-z", mid + "^1", mid))
            self.tasks(issue, mid)
        self.accepted += rr.acceptances(pr.get("comments"))
        self.unguarded = self.unguarded or rr.guard_off(pr.get("comments"))
        return out

    def words(self, kind, issue, source, text, path=None, line=None):
        """What a person wrote as one fact, without the notes a page hides and without anything of the hidden eval."""
        text = re.sub(r"(?s)<!--.*?-->", "", text).strip()
        if text and not keep_note.EVAL.search(text):
            self.add(kind, issue, source, text, path, line)

    def tasks(self, issue, ref):
        if not issue or issue in self.tasked:
            return  # the plan and the task list are kept in the issue's folder
        plan_path, todo_path = tasklist.plan_of(issue=issue), tasklist.todo_of(issue=issue)
        plan, todo = self.git("show", ref + ":" + plan_path), self.git("show", ref + ":" + todo_path)
        if not todo:
            return
        self.tasked.add(issue)
        joined = tasklist.join(tasklist.parse_plan(plan) if plan else None, tasklist.parse_todo(todo))
        if joined["issue"] and issue and joined["issue"] != issue:
            return
        for it in joined["items"]:
            self.add("task", issue, "%s:%d (in the merge)" % (todo_path, it["line"]),
                     "%s (%s)" % (tasklist.label(it), "done" if it["done"] else "open"))

    # -- the issue's short-term context: a fixed list, and nothing outside it
    def note(self, issue, rel):
        """(path, text) of one file of the issue's context; no text when it is not there or a link leads out of that folder."""
        folder = places.path("context", issue_dir=os.path.join(ISSUES, str(issue)))
        path = "%s/%s" % (folder, rel)
        home, real = (os.path.realpath(os.path.join(self.repo, p)) for p in (folder, path))
        return path, (self.read(path) or "") if real == os.path.join(home, *rel.split("/")) else ""

    def notes(self, issue):
        """What was asked, answered and corrected in the issue's work. True when anything was kept."""
        before = len(self.evidence)
        self.given(issue)
        self.questions(issue)
        self.answers(issue)
        self.unanswered(issue)
        self.decided(issue)
        for command in CORRECTED_IN:
            for rel in ("corrections/%s.md" % command, command + "/corrections.md"):  # the second is where an older Garura kept them
                path, text = self.note(issue, rel)
                for m in CORRECTION.finditer(text):
                    self.add("correction", issue, "%s:%d" % (path, line_of(text, m.start())), "The person said, on %s of /%s: \"%s\""
                             % (m.group(2), command, m.group(3)), path, line_of(text, m.start()))
        return len(self.evidence) > before

    def given(self, issue):
        """What the person gave with the issue, a paragraph for each fact."""
        folder = os.path.join(self.repo, places.path("given", issue_dir=os.path.join(ISSUES, str(issue))))
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not name.endswith((".md", ".txt")) or secret_check.why(name):
                continue
            try:
                path, text = self.note(issue, "%s/%s" % (GIVEN, name))
            except ValueError:  # it is no text
                self.problems.append("%s, which the person gave with %s, could not be read as text." % (name, issue_id.shown(issue)))
                continue
            for m in re.finditer(r"(?:^[^\n]*\S[^\n]*(?:\n|\Z))+", text, re.M):
                if not re.fullmatch(r"#+ [^\n]*\s*", m.group(0)):  # a heading alone says nothing
                    line = line_of(text, m.start())
                    self.words("given", issue, "%s:%d" % (path, line), m.group(0), path, line)

    def questions(self, issue):
        path, text = self.note(issue, QUESTIONS)
        for m in re.finditer(r"(?ms)^- id:.*?(?=^- id:|^```|^#|\Z)", text):
            try:
                q = yaml.safe_load(m.group(0))[0]
            except (yaml.YAMLError, TypeError, KeyError, IndexError):
                continue
            if not isinstance(q, dict) or not q.get("question") or any(
                    OF_THE_EVAL.search(str(q.get(k) or "")) for k in ("source", "pipeline_source", "topic")):
                continue
            answer, proposed = q.get("user_answer") or q.get("user_decision"), q.get("proposed_answer")
            said = "The person answered: %s" % answer if answer else "Nobody answered%s" % ("; proposed: %s" % proposed if proposed else "")
            line = line_of(text, m.start())
            self.add("question", issue, "%s:%d" % (path, line), "Asked: %s %s" % (q["question"], said), path, line)

    def answers(self, issue):
        """The answers from outside a person approved: a page stands for one only when its context update was applied on a yes."""
        folder = os.path.join(self.repo, places.path("review", issue_dir=os.path.join(ISSUES, str(issue))), "context-updates")
        for name in sorted(glob.glob(os.path.join(folder, "*.json"))):
            try:
                update = json.loads(self.read(os.path.relpath(name, self.repo)) or "")
                target = str(update.get("target_path") or "")
            except (OSError, ValueError, AttributeError):
                continue
            if update.get("status") != "applied" or not update.get("decided_by") or str(update.get("requested_by") or "").startswith(EVAL_AUTHOR) \
                    or not re.fullmatch(r"%s/context/answers/[\w.-]+\.md" % re.escape(str(issue)), target):
                continue
            path, text = self.note(issue, "answers/" + target.rsplit("/", 1)[1])
            m = re.search(r"(?ms)^## Answer\s*\n(.*?)(?=^## |\Z)", text)
            said = m.group(1).strip() if m else text.strip()
            if said:
                line = line_of(text, m.start(1)) if m else 1
                self.add("answer", issue, "%s:%d" % (path, line), "Asked: %s Approved answer: %s" % (update.get("missing") or "", said), path, line)

    def decided(self, issue):
        """Each decision record that is kept in the issue's own folder, whole."""
        home = os.path.join(ISSUES, str(issue))
        for folder, _, names in sorted(os.walk(os.path.join(self.repo, home))):
            for name in sorted(names):
                path = os.path.relpath(os.path.join(folder, name), self.repo).replace(os.sep, "/")
                if name.endswith(".md") and RECORDS.search(path[len(home) + 1:]) and not re.search(r"(^|/)eval/", path) and not secret_check.why(path):
                    try:
                        self.words("record", issue, path, self.read(path) or "", path, 1)
                    except ValueError:  # it is no text
                        self.problems.append("%s, a decision record kept with %s, could not be read as text." % (name, issue_id.shown(issue)))

    def unanswered(self, issue):
        folder = os.path.join(self.repo, places.path("asked", issue_dir=os.path.join(ISSUES, str(issue))))
        for name in sorted(os.path.basename(p) for p in glob.glob(os.path.join(folder, "*.json"))):
            role = name[:-len(".json")]
            if role in (EVAL_AUTHOR, OWN_ROLE_BEFORE):
                continue
            path, text = self.note(issue, "asked/" + name)
            try:
                records = json.loads(text)["asked"]
            except (ValueError, KeyError, TypeError):
                continue
            if role == OWN_ROLE and issue in self.landed:
                records = [r for r in records if str(r.get("at") or "") <= self.landed[issue]]
            for q in dict.fromkeys(str(q) for r in records for q in r.get("unanswered") or []):
                at = max(text.find(json.dumps(q, ensure_ascii=False)), 0)
                self.add("unanswered", issue, "%s:%d" % (path, line_of(text, at)),
                         "The %s asked, and nothing in the context answered: %s" % (role.replace("-", " "), q), path, line_of(text, at))

    # -- the issue's own files
    def run_records(self, issue):
        folder = places.path("evidence", issue_dir=os.path.join(ISSUES, str(issue)))
        names = sorted(os.listdir(os.path.join(self.repo, folder))) if os.path.isdir(
            os.path.join(self.repo, folder)) else []
        records = []
        for name in names:
            m = RUN_NAME.match(name)
            if not m:
                continue
            if m.group(1) == OWN:
                continue
            rel = "%s/%s" % (folder, name)
            lines = (self.read(rel) or "").splitlines()
            records.append({"command": m.group(1), "time": m.group(2), "path": rel})
            if m.group(1) == "by-hand":
                for n, line in enumerate(lines, 1):
                    said = None if learned.ABOUT.match(line) else BY_HAND.match(line)
                    if said and not keep_note.EVAL.search(line):
                        self.add(BY_HAND_KINDS[said.group(1)], issue, "%s:%d" % (rel, n),
                                 "By hand, %s: %s" % ((said.group(1) or "noted").lower(), said.group(2)), rel, n)
                continue
            current = None
            for n, line in enumerate(lines, 1):
                src = "%s:%d" % (rel, n)
                if learned.ABOUT.match(line):  # the title of the issue, which anybody may have written: it only names a line of Drift
                    continue
                if m.group(1) == "fix-work" and line.strip() and not line.startswith("#"):
                    self.add("fix-run", issue, src, line, rel, n)
                    continue
                hit = next((k for k, rx in LISTS.items() if rx.search(line)), None)
                if hit:
                    current = hit
                    tail = re.split(r"(?i)seen, left alone|left open", line, maxsplit=1)[-1].strip(" :-#*")
                    if tail and not line.startswith("#"):
                        self.add(hit, issue, src, tail, rel, n)
                    continue
                if current and re.match(r"^\s*[-*]\s+\S", line):
                    if not re.match(r"^\s*[-*]\s+(none|nothing)\.?\s*$", line, re.I):
                        self.add(current, issue, src, line.strip()[2:], rel, n)
                    continue
                if current and (line.startswith("#") or (line.strip() and not line.startswith(" "))):
                    current = None
        return records

    def owed(self, issues):
        """What a person accepted in the review and is still owed, each once: for the sign-off, and no fact a lesson may rest on."""
        texts = [self.read(os.path.join(ISSUES, str(i), rr.ACCEPTED)) for i in issues]
        found = {json.dumps(a, sort_keys=True): a for t in texts if t for a in rr.acceptances(text=t)}
        found.update({json.dumps(a, sort_keys=True): a for a in self.accepted})
        lines = []
        for row in rr.owed(sorted(found.values(), key=lambda a: a["at"])):
            lines.append(rr.owed_line(row))
        if self.unguarded:
            lines.append(self.unguarded)
        return lines

    def waiting(self):
        """True when work that had no issue number left notes."""
        folder = os.path.join(self.repo, ISSUES, UNFILED)
        return any(glob.glob(os.path.join(folder, places.in_issue(at), name)) for at, name in (
            ("evidence", "*.md"), ("context", "grounding-questions.md"), ("context", "corrections/*.md"), ("asked", "*.json")))

    def approved(self, issue):
        """What the person approved, and what the issue keeps no record of."""
        path = os.path.join(ISSUES, str(issue), approvals.FILE)
        for n, line in enumerate((self.read(path) or "").splitlines(), 1):
            for said in approvals.lines([a for a in approvals.read(text=line) if a["command"] != OWN]):
                self.add("approval", issue, "%s:%d" % (path, n), said, path, n)


def is_doc(path):
    """A README or a page of a docs folder: no source of a lesson. A decision record is one, also when it is kept in that folder."""
    return bool(DOC.search(path)) and not RECORDS.search(path)


def message_body(text):
    """The message under a commit's title, without the lines that only name people or tools."""
    return "\n".join(l.rstrip() for l in text.splitlines() if not TRAILER.match(l)).strip()


def belongs(pr, issue, ids):
    """False for a pull request of another issue that only mentions this one in its text."""
    closed = ids.closed("%s\n%s" % (pr.get("title") or "", pr.get("body") or ""))
    return not closed or issue in closed or ids.in_branch(pr.get("head"), loose=True) == issue or issue in ids.named(pr.get("title"))


def why_unread(exc):
    return "one of its records lacks %s" % exc if isinstance(exc, KeyError) else str(exc)


def ends_of(path):
    """The path's ends, the shortest first: c.py, b/c.py, a/b/c.py."""
    parts = path.split("/")
    return ["/".join(parts[-n:]) for n in range(1, len(parts) + 1)]


def module_of(path):
    """(the name an import calls a file by, the folder it is in); no name for a document."""
    folder, name = os.path.split(path)
    stem = os.path.splitext(name)[0]
    if stem in NAMED_BY_FOLDER:
        folder, stem = os.path.split(folder)
    return "" if name.endswith(".md") else stem, os.path.basename(folder)


def not_whole(how_read):
    """The page that lists each changed file that was not read whole."""
    out = ["# Changed files this run did not read whole", ""]
    for how, says in (("named", "Only the name is known"), ("part", "Only the start of the change was read")):
        names = sorted(p for p, h in how_read.items() if h == how)
        out += ["## %s" % says, ""] + ["- %s" % n for n in names] + [""] if names else []
    return "\n".join(out if len(out) > 2 else out + ["None: every changed file was read whole."]).rstrip("\n") + "\n"


def counted(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else many or one + "s")


def line_of(text, at):
    return text.count("\n", 0, at) + 1


def named(c, ids):
    """(the issues a commit names, its pull request, a number that stands alone and may be either)."""
    closed = ids.closed(c["subject"] + "\n" + c["body"])
    if len(c["parents"]) > 1:
        m = MERGE_PR.search(c["subject"] + "\n" + c["body"])
        branch = ids.in_merge(c["subject"])
        return list(dict.fromkeys(([branch] if branch else []) + closed)), int(m.group(1) or m.group(2)) if m else None, None
    numbers, last = ids.named(c["subject"]), TITLE_PR.search(c["subject"])
    if ids.project:  # a number is then always the pull request's
        return list(dict.fromkeys(numbers + closed)), int(last.group(1)) if last else None, None
    pr = numbers.pop() if last and len(numbers) > 1 else None
    if closed and last and numbers and pr is None and numbers[-1] not in closed:
        pr = numbers.pop()  # the message closes another number, so the title's own is the pull request
    alone = numbers[0] if last and pr is None and len(numbers) == 1 and not closed else None
    return list(dict.fromkeys(numbers + closed)), pr, alone


def some(issues, of):
    """The issues by number, or how many of them when they are too many to read."""
    return ", ".join(issue_id.shown(i) for i in issues) if len(issues) <= 5 else "%d of the %d issues" % (len(issues), len(of))


def parse_issues(text):
    """The issues a person named together: 12-15,18, or with a tracker's keys PAY-7,PAY-9 and PAY-7..PAY-9. None when a part names none."""
    out = []
    for part in [p.strip().lstrip("#") for p in text.split(",") if p.strip()]:
        first, _, last = part.partition("..")
        if not last and re.fullmatch(r"\d+\s*-\s*#?\d+", part):
            first, last = re.split(r"\s*-\s*", part)
        try:
            a, b = (issue_id.argument(x.strip().lstrip("#")) for x in (first, last or first))
        except (ValueError, argparse.ArgumentTypeError):
            return None
        lead, ends = (str(a).rpartition("-")[0], str(b).rpartition("-")[0]), [int(str(x).rpartition("-")[2]) for x in (a, b)]
        if lead[0] != lead[1] or ends[0] > ends[1]:
            return None
        if len(out) + ends[1] - ends[0] >= MOST_ISSUES:
            return None
        out += [issue_id.argument("%s-%d" % (lead[0], n) if lead[0] else str(n)) for n in range(ends[0], ends[1] + 1)]
    return list(dict.fromkeys(out)) or None


def parse_prs(text):
    out = []
    for part in [p.strip().lstrip("#") for p in text.split(",") if p.strip()]:
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def located(repo, client, issue=None, pr=None, prs=None, run=tracker.default_run, commits=None, named_issues=None):
    """What the run is about: (the collector, the commits found, the pull requests, the issues, the run's own issue)."""
    c = Collector(repo, client, run)
    if c.git("rev-parse", "--git-dir") is None:
        raise CannotRead("%s is not a git repository" % repo)
    found, tried, of_pr = [], {}, {}
    if named_issues:
        bare = []
        for i in named_issues:
            mine, his = c.commits_of_issue(i), c.prs_of_issue(i)
            if mine and all(named(x, c.ids)[2] == i for x in mine) and not his and c.is_request(i):
                c.problems.append("%s is the number of a pull request here, and no issue, so it is passed over." % issue_id.shown(i))
                continue
            found += [x for x in mine if x["sha"] not in {y["sha"] for y in found}]
            tried.update(dict.fromkeys(his, True))
            of_pr.update(dict.fromkeys(his, i))
            if not mine and not his and not os.path.isdir(os.path.join(repo, ISSUES, str(i))):
                bare.append(i)
        if bare:
            c.problems.append("Nothing landed for %s, so there is nothing of %s to learn from." % (some(bare, named_issues), "it" if len(bare) == 1 else "them"))
    elif commits:
        found, tried = c.commits_of_range(commits)
    elif prs:
        tried = dict.fromkeys(prs, True)
    elif issue:
        found = c.commits_of_issue(issue)
        tried = dict.fromkeys([pr] if pr else c.prs_of_issue(issue), True)
    pulls = []
    for n in tried:
        by = next((x["issue"] for x in found if n not in x.get("issues", [n]) and "(#%d)" % n in x["subject"]), None)
        got = c.pull_request(n, of_pr.get(n) or (issue if not commits else by))
        if got:
            pulls.append(got)
        elif c.unread and commits:
            break  # the tracker cannot be reached: the next number would fail the same way
    read = {p["number"] for p in pulls}
    missing = [n for n, sure in tried.items() if sure and n not in read]
    if missing and pulls:
        c.problems.append("Pull requests %s could not be read, so what a person accepted in their reviews is not here for the sign-off." % some(missing, tried))
    elif not pulls:
        c.problems.append("No pull request could be read%s, so what a person accepted in a review is not here for the sign-off; the commits come from git."
                          % (" (%s)" % c.unread if c.unread else ""))
    for x in found:  # a number that stands alone and is a pull request is no issue
        x["issues"] = [i for i in x.get("issues", [x["issue"]]) if i and (i not in read or i == issue or i in (named_issues or ()))]
        x["issue"] = x["issues"][0] if x["issues"] else next((p["issue"] for p in pulls if x["sha"] in {k["sha"] for k in p["commits"]}), None)
    if named_issues and found:  # the newest first, whatever order the issues were named in
        at = {s: n for n, s in enumerate((c.git("log", "--format=%H", *c.main_refs(), "--") or "").split())}
        found.sort(key=lambda x: at.get(x["sha"], len(at)))
    newest = [x["issue"] for x in found if x["issue"]] or [p["issue"] for p in sorted(pulls, key=lambda p: -p["number"]) if p["issue"]]
    home = issue if issue else newest[0] if newest else None
    kept = [i for i in named_issues or () if os.path.isdir(os.path.join(repo, ISSUES, str(i)))]  # notes alone are something to learn from
    home = home or max(kept, key=issue_id.order, default=None)
    if home is None and named_issues:
        raise CannotRead("nothing landed for any of those issues")
    if home is None:
        raise CannotRead("no issue is named by those commits or pull requests; type the issue to keep the lessons under beside them, such as #42")
    return c, found, pulls, sorted({p["issue"] for p in pulls if p["issue"]} | {i for x in found for i in x["issues"]} | set(kept) | {home}, key=issue_id.order), home


def clone_of(place, client, run=tracker.default_run):
    """The collector of a repository of its own, on the branch the issue's work lands on there: the one its record names, else the one that is set."""
    one = Collector(place.team, client, run)
    one.remote, one.base = where.remote_of(place), where.record(place)["base"] or place.entry.get("base")
    return one


def kept_of(repo, issue, named_issues):
    """(the issues of a range that have a folder here, the run's own issue): with the code apart, an issue's folder is what knows its work."""
    if not named_issues:
        return [issue], issue
    kept = [i for i in named_issues if os.path.isdir(os.path.join(repo, ISSUES, str(i)))]
    if not kept:
        raise CannotRead("nothing is kept here for any of those issues")
    return kept, issue or max(kept, key=issue_id.order)


def located_apart(home, client, issues, main_issue, run=tracker.default_run):
    """The same with the code in repositories of its own: what landed in each comes from the issue's record, since a title there may name no issue."""
    c, pulls, ones = Collector(home, client, run), [], {}
    known = where.entries(where.setting(home), home)
    for issue in issues:
        folder = places.issue_dir(issue, home)
        if where.waits(home, folder):
            c.unmerged.add(issue)
        for name in where.parts(home, folder):
            if name not in known:
                c.problems.append("%s is no longer set under `code:`, so what landed there is not here." % name)
                continue
            place = where.Place(home, None, folder, name, known[name])
            kept = where.record(place)
            one = ones[name] = ones.get(name) or clone_of(place, client, run)
            one.name, one.ids, one.evidence, one.problems, one.accepted, one.landed = name, c.ids, c.evidence, c.problems, c.accepted, c.landed
            landed = [(l, (l.get("request") or {}).get("number")) for l in kept.get("landed_before") or []] + ([(kept["landed"], (kept["request"] or {}).get("number"))] if kept["landed"] else [])
            if not landed:
                c.problems.append("Nothing of %s has landed yet%s." % (name, " for %s" % issue_id.shown(issue) if len(issues) > 1 else ""))
            for at, number in landed:
                merge = at.get("merge")
                if merge and one.git("cat-file", "-e", merge + "^{commit}") is None:
                    one.git("fetch", "--quiet", one.remote, "+refs/heads/%s:refs/remotes/%s/%s" % (kept["base"], one.remote, kept["base"]))
                if not merge or one.git("cat-file", "-e", merge + "^{commit}") is None:
                    c.problems.append("The merge commit of %s is not in its clone, so its change is not here." % name)
                else:
                    brought = [x for x in one.log("%s^1..%s" % (merge, merge)) if len(x["parents"]) < 2 or x["body"]]
                    for x in brought:
                        one.commit(dict(x, issues=[issue]), issue)
                    pulls.append({"number": number, "title": brought[0]["subject"] if brought else "", "state": "merged", "issue": issue, "repository": name,
                                  "merge_id": merge, "commits": [{"sha": x["sha"], "subject": x["subject"]} for x in brought], "changed": sorted(one.touched)})
                if number:
                    try:
                        pr = tracker.Tracker(where.tracker_config(place), run=run).view_pr(number) or {}
                    except (*UNREADABLE, where.Stop) as exc:
                        c.problems.append("The request of %s could not be read (%s)." % (name, why_unread(exc)))
                        pr = {}
                    one.accepted += rr.acceptances(pr.get("comments"))
                    c.unguarded = c.unguarded or rr.guard_off(pr.get("comments"))
        c.tasks(issue, "HEAD")
    c.others = list(ones.values())
    return c, [], pulls, sorted(issues, key=issue_id.order), main_issue


def collect(repo, client, issue=None, pr=None, prs=None, run=tracker.default_run, commits=None, unfiled=False, named_issues=None):
    """(the facts, the change of the files as one text)."""
    if where.setting(repo):
        c, found, pulls, issues, home = located_apart(repo, client, *kept_of(repo, issue, named_issues), run)
    else:
        c, found, pulls, issues, home = located(repo, client, issue, pr, prs, run, commits, named_issues)
    for x in found:
        c.unmerged |= set(x["issues"] or [home]) if x["sha"] in c.off_main else set()
        c.commit(x, x["issue"] or home)
        for i in x["issues"]:
            c.tasks(i, x["sha"])
    for e in c.evidence:
        e["issue"] = e["issue"] or home
    records, kept = {}, []
    for i in issues:
        noted = c.notes(i)
        records[i] = c.run_records(i)
        if noted or any(r["command"] == "by-hand" for r in records[i]):
            kept.append(i)
        c.approved(i)
    if not kept:
        c.problems.append("No short-term context was kept for %s (nothing given with it, no question, answer or correction), so the lessons rest on the files "
                          "that changed and what else is listed." % some(issues, issues))
    elif len(kept) < len(issues):
        c.problems.append("Short-term context was kept for %s only; for the other issues the lessons rest on the commits." % some(kept, issues))
    bare = [i for i in issues if not records[i]]
    if bare:
        c.problems.append("No run record is kept for %s, so what the builders left alone, left open or decided on the way is "
                          "not here to learn from." % some(bare, issues))
    waiting, c.home = c.waiting(), home
    if unfiled and not waiting:
        c.problems.append("No notes are kept without an issue number.")
    elif unfiled:
        unfiled = c.notes(UNFILED)
        records[UNFILED] = c.run_records(UNFILED)
        c.approved(UNFILED)
    elif waiting:
        c.problems.append("Notes kept before their work had an issue number are waiting, and are not read here. If they belong to %s, type "
                          "/learn-work %s --unfiled." % (issue_id.shown(home), issue_id.shown(home)))
    owed = c.owed(issues)
    change, left = c.files(home)
    how_read = dict(c.how_read)
    for one in c.others:
        text, more = one.files(home)
        change, left = change + ("# %s\n" % one.name + text if text else ""), left + ["%s: %s" % (one.name, m) for m in more]
        how_read.update({"%s: %s" % (one.name, p): h for p, h in one.how_read.items()})
        c.shas |= one.shas
    merged = [p for p in pulls if p["state"] == "merged"]
    count = lambda kinds: sum(e["kind"] in kinds for e in c.evidence)  # noqa: E731
    in_part = sum(h != "whole" for h in how_read.values())
    read_line = "Read: %s, %s%s, %s and %s." % (
        counted(len(c.shas), "commit"), counted(count(("file",)), "changed file"), " (%d of them not whole)" % in_part if in_part else "", counted(len(merged), "merged pull request"),
        counted(count(("given", "question", "answer", "unanswered", "correction", "decision", "record")), "note of what was given, asked, answered, decided or corrected",
                "notes of what was given, asked, answered, decided or corrected"))
    out = {"ok": True, "issues": issues, "finished": c.finished(issues), "home": home, "read": read_line, "pull_requests": pulls, "run_records": records,
           "owed": owed, "evidence": c.evidence, "problems": c.problems, "left_out": len(left), "how_read": how_read}
    if not c.shas and not merged and not any(records.values()) and not kept and not (unfiled and waiting):
        out.update(empty=True, plain="Nothing to learn from yet: no merged commit, no merged pull request, no run record and no short-term "
                                     "context was found for %s." % (issue_id.shown(issue) if issue else "those pull requests"))
    else:
        out["empty"] = False
    return out, change


def main(argv, run=tracker.default_run):
    p = argparse.ArgumentParser(description="Collect the evidence of merged work.")
    p.add_argument("--issue", type=issue_id.argument)
    p.add_argument("--pr", type=int)
    many = p.add_mutually_exclusive_group()
    many.add_argument("--commits")
    many.add_argument("--prs")
    many.add_argument("--issues")
    p.add_argument("--unfiled", action="store_true")
    p.add_argument("--scope", action="store_true")
    p.add_argument("--from-scope")
    p.add_argument("--repo", default=".")  # Garura's home; the code of an issue comes from its record
    p.add_argument("--config", default=".garura/core/config.yaml")
    p.add_argument("--issue-dir")
    p.add_argument("--out")
    a = p.parse_args(argv)
    refused = where.refuse("learn-work", a.repo)
    if refused:
        print(json.dumps(refused))
        return 1
    if a.from_scope:
        try:
            with open(os.path.join(a.repo, a.from_scope), encoding="utf-8") as fh:
                said = json.load(fh)
            a.issue, a.pr, a.prs, a.commits, a.unfiled, a.issue_dir = (said[k] for k in ("issue", "pr", "prs", "commits", "unfiled", "issue_dir"))
            a.issues = said.get("named")
        except (OSError, ValueError, KeyError) as exc:
            print(json.dumps({"ok": False, "plain": "Nothing was collected: %s says not what the run is about (%s)." % (a.from_scope, exc)}))
            return 2
    if not a.issue and not a.prs and not a.commits and not a.issues:
        print(json.dumps({"ok": False, "plain": "Name an issue, or a range of issues, commits or pull requests."}))
        return 2
    named_issues = parse_issues(a.issues) if a.issues else None
    if a.issues and not named_issues:
        print(json.dumps({"ok": False, "plain": "%s names no issues: write a list or a range, such as 12-15,18 or PAY-7..PAY-9, of at most %d." % (a.issues, MOST_ISSUES)}))
        return 2
    if where.setting(a.repo) and (a.commits or a.prs or a.pr or not (a.issue or named_issues)):
        print(json.dumps({"ok": False, "plain": "The code is in repositories of its own, so name the issue, or a range of issues: its record knows what landed in each."}))
        return 2
    client = tracker.Tracker(tracker.read_config(os.path.join(a.repo, a.config)), run=run)
    prs, change = parse_prs(a.prs) if a.prs else None, None
    try:
        if a.scope:
            issues, home = kept_of(a.repo, a.issue, named_issues) if where.setting(a.repo) else located(a.repo, client, a.issue, a.pr, prs, run, a.commits, named_issues)[3:]
            result = {"home": home, "issues": issues, **{k: getattr(a, k) for k in ("issue", "pr", "prs", "commits", "unfiled")}, "named": a.issues}
        else:
            result, change = collect(a.repo, client, a.issue, a.pr, prs, run, a.commits, a.unfiled, named_issues)
    except (CannotRead, where.Stop) as exc:
        print(json.dumps({"ok": False, "plain": "Nothing was collected: %s." % exc}))
        return 2
    issue_dir = a.issue_dir or "%s/%s" % (ISSUES, result["home"])
    work = os.path.join(a.repo, places.path("context", issue_dir=issue_dir), OWN)
    out = a.out or os.path.join(work, "scope.json" if a.scope else "lessons-input.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if a.scope:
        result["issue_dir"] = issue_dir
    else:
        with open(os.path.join(os.path.dirname(os.path.abspath(out)), "change.diff"), "w", encoding="utf-8") as fh:
            fh.write(change)
        with open(os.path.join(os.path.dirname(os.path.abspath(out)), LEFT_OUT), "w", encoding="utf-8") as fh:
            fh.write(not_whole(result.pop("how_read")))
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    if a.scope:
        print(json.dumps({"ok": True, "issues": result["issues"], "issue_dir": issue_dir,
                          "plain": "This run learns from %s." % some(result["issues"], result["issues"])}))
        return 0
    print(json.dumps({"ok": True, "empty": result["empty"], "evidence": len(result["evidence"]),
                      "issues": result["issues"], "issue_dir": issue_dir, "read": result["read"], "problems": result["problems"],
                      "plain": result.get("plain")}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
