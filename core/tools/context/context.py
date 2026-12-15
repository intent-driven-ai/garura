#!/usr/bin/env python3
"""
context.py — the context tool: the one way context is found (contract version 5).

    python3 context.py health
    python3 context.py find   --issue N --glob GLOB [--tier T | --every-tier]
    python3 context.py search --issue N --pattern P [--fixed] [--ignore-case] [--glob GLOB]
                             [--tier T | --every-tier] [--max M]
    python3 context.py read   --issue N --tier T --path PATH [--start S] [--end E]
    python3 context.py gather --issue N --for-command NAME --page P... --for READER... --why W [--must] [--fresh]
    python3 context.py propose --request '{"issue": 658, "missing": ..., "target_path": "658/...", ...}'
    python3 context.py updates [--status waiting]
    python3 context.py decide  --request '{"id": "mu-...", "verdict": "approve", "by": ..., "reply": ..., "decided_in": "review-tool" | "session"}'
    python3 context.py apply   --id mu-...
    python3 context.py cite    --request '{"issue": 659, "question": ..., "answer": ..., "trace": [{"asked", "found", "source"}...], ...}'
    python3 context.py citations --issue 659 [--play /specify-domains] [--check]
    python3 context.py offers  [--role R]
    python3 context.py ask     --issue N --role R --work "..." --project "..." --want KIND,KIND [--question "..."]...
                             [--topic "..."]... [--facts technology=..., industry=..., region=..., size=...] [--search full|shortlist|quick]
    python3 context.py have    --issue N --role R
    python3 context.py gaps    --issue N --role R --work "..." --project "..."
    python3 context.py prepare
    python3 context.py trace   --id c1108-...
    python3 context.py used    --issue N --role R --for-command NAME --id c1108-...    (by a command's script, when the work is finished)
    python3 context.py answer  --issue N --role R --question "..." --answer "..." --source web|model|person [--link URL]... [--by WHO] [--instead-of "..."]
    python3 context.py approve --id mu-... --by "<the person>"        (or refuse, with --reason "...")
    python3 context.py keep    --id mu-...
    python3 context.py rule draft  --id mu-... [--title T --when KEY=VALUE... --do D --because B] [--decides AREA]... [--points-to SUBJECT]...
                                          (or, with no approved answer: --role R --source finding|web|model --rests-on "..." [--link URL]... in place of --id)
    python3 context.py rule submit --id <rule> [--by "<the person>"]
    python3 context.py rule status
    python3 context.py <command> --request '{"issue": 657, ...}'

Each request field is a flag, or the whole request is one JSON object (--request). Every
answer is one JSON object per line, in the contract's shapes (contract/v5.json). A request
that does not match the contract is refused with bad_request.

Lookups go short-term -> project -> phoenix and stop at the first tier that answers.
Short-term context is read only in the request's issue folder; a request with no issue has
no short-term context and starts at Project context. Project context is read only in its folders,
in order: core/context, then the product model (product) — nothing else in project context's
root is project context. Phoenix context is read only at its approved version (phoenix_ref).

The tool never copies a Phoenix file into project context (ADR 039). Every write it makes goes to
the issue's short-term context: the pages gathered for one run, context updates and decision records. Moving context up to
Garura or Phoenix context is a promotion a person makes, outside this tool.

Settings — where each tier lives — come from one source: the JSON file CONTEXT_SETTINGS
names, else the environment, else settings.json beside this file (an install writes it).
Relative places in a file are relative to the file.

    key              environment               what
    engine           CONTEXT_ENGINE             "folder" (the only engine built; a server
                                               engine is one setting away)
    short-term       CONTEXT_SHORT_TERM_ROOT    folder holding one folder per issue
    project          CONTEXT_PROJECT_ROOT        project context's root: the project's Garura
                                               folder
    project_folders   CONTEXT_PROJECT_FOLDERS     the folders inside that root that are Garura
                                               context, in lookup order (a comma list in the
                                               environment, a list in a file; default
                                               core/context, product/product: the product model)
    phoenix          CONTEXT_PHOENIX_ROOT       Phoenix context's git repository: a place on
                                               this machine, shared by every project. A copy in
                                               the folder's earlier name is used where it is
    phoenix_source   CONTEXT_PHOENIX_SOURCE     where Phoenix context is downloaded from. When
                                               its place is empty, the first command that
                                               needs Phoenix context downloads it there;
                                               health only reports. When the address does not
                                               answer, the repository's other name is asked
    phoenix_ref      CONTEXT_PHOENIX_REF        Phoenix context's approved version
                                               (default origin/main)
    shipped          CONTEXT_SHIPPED_ROOT       the pages the install laid on this machine. They
                                               stand in for Phoenix context when it cannot be
                                               reached, and for a page it lacks once it is up to
                                               date; a page of it has the tier phoenix and a
                                               version that starts with "shipped-"
    updates_dir      CONTEXT_UPDATES_DIR        where an issue's context updates are kept,
                                               inside its short-term folder
                                               (default: review/context-updates)
    citations_file   CONTEXT_CITATIONS_FILE     where an issue's decision records are kept,
                                               inside its short-term folder
                                               (default: context/citations.jsonl)

    decisions        CONTEXT_DECISIONS_ROOT     the folder of the project's decision records, <arch>/adr
                                               (product/arch/adr in the project's Garura folder). Only the accepted ones are read
    finder           CONTEXT_FINDER             where the logic of ask runs: local (default), or the
                                               address of an API, which is not built yet
    finder_model     CONTEXT_FINDER_MODEL       the model that picks, once for each request (default sonnet)
    finder_prepare_model CONTEXT_FINDER_PREPARE_MODEL  the model that prepare uses (default haiku)
    finder_prepare   CONTEXT_FINDER_PREPARE     auto (default), or off: `prepare --if-new` then does nothing. The
                                               environment wins over a settings file here
    finder_search    CONTEXT_FINDER_SEARCH      the search ask uses when the caller names none: full (default), shortlist or quick;
                                               `offers` says what each does
    finder_seconds   CONTEXT_FINDER_SECONDS     how long one request may take (default 60)
    finder_budget    CONTEXT_FINDER_BUDGET      the most one run of it may cost, in US dollars (default 0.25)
    finder_cache     CONTEXT_FINDER_CACHE       where the list of what Phoenix context holds is kept on
                                               this machine (default: beside Phoenix context)
    rules_to         CONTEXT_RULES_TO           the repository a rule is submitted to (default: phoenix_source,
                                               else the copy at phoenix)
    project_names    CONTEXT_PROJECT_NAMES      names of the project and its clients that a rule may never hold, beside
                                               the ones the tool finds itself

Exit 0 when every answer is ok, 1 when any is an error or gather found no source for a page the
run must have. Standard library only, Python 3.10
or newer.
"""

import argparse
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "contract"))

import check_contract  # noqa: E402
import pull as phoenix_git  # noqa: E402
from pull import CONTRACT_VERSION, SAFE_PATH, Refusal, error, glob_regex  # noqa: E402
import asking  # noqa: E402
import learning  # noqa: E402
import library  # noqa: E402
from citations import CitationStore  # noqa: E402
from gathered import Gathered, is_copy  # noqa: E402
from local_finder import settings_problem  # noqa: E402
from updates import UpdateStore  # noqa: E402

CONTRACT = check_contract.load(os.path.join(HERE, "contract", "v5.json"))
ORDER = CONTRACT["lookup_order"]
KEYS = {"engine": "CONTEXT_ENGINE", "short-term": "CONTEXT_SHORT_TERM_ROOT",
        "project": "CONTEXT_PROJECT_ROOT", "phoenix": "CONTEXT_PHOENIX_ROOT",
        "phoenix_source": "CONTEXT_PHOENIX_SOURCE",
        "phoenix_ref": "CONTEXT_PHOENIX_REF", "shipped": "CONTEXT_SHIPPED_ROOT", "project_folders": "CONTEXT_PROJECT_FOLDERS",
        "updates_dir": "CONTEXT_UPDATES_DIR", "citations_file": "CONTEXT_CITATIONS_FILE", "decisions": "CONTEXT_DECISIONS_ROOT",
        "finder": "CONTEXT_FINDER", "finder_model": "CONTEXT_FINDER_MODEL", "finder_prepare_model": "CONTEXT_FINDER_PREPARE_MODEL", "finder_prepare": "CONTEXT_FINDER_PREPARE", "finder_search": "CONTEXT_FINDER_SEARCH", "finder_seconds": "CONTEXT_FINDER_SECONDS",
        "finder_budget": "CONTEXT_FINDER_BUDGET", "finder_cache": "CONTEXT_FINDER_CACHE", "rules_to": "CONTEXT_RULES_TO", "project_names": "CONTEXT_PROJECT_NAMES"}
FINDER = {"finder": "local", "finder_model": "sonnet", "finder_prepare_model": "haiku", "finder_prepare": "auto", "finder_search": "full", "finder_seconds": 60, "finder_budget": 0.25}
PLACES = ("shipped", "decisions", "finder_cache")  # the settings beside the tiers that name a place
# The old names: an earlier install called context memory. They are still read when the new name is not set.
OLD_KEYS = {"CONTEXT_PROJECT_ROOT": "MEMORY_GARURA_ROOT", "CONTEXT_PROJECT_FOLDERS": "MEMORY_GARURA_FOLDERS"}
OLD_SETTINGS_KEYS = {"project": "garura", "project_folders": "garura_folders"}
TIER_ALIASES = {"garura": "project"}  # "garura" is still accepted as a tier name in a request
SETTINGS_BESIDE = os.path.join(HERE, "settings.json")  # what an install writes
TOOL_FOLDER = HERE  # the tool's own files are never context, wherever it is installed
SHIPPED_LIST = ".garura-shipped.json"  # what the install keeps beside the pages it laid: their version and their names
NOT_REACHED = "Phoenix context cannot be reached; the pages that came with this install are used"
ASK_AGAIN = 900  # seconds before a source that gave no answer is asked again, while the shipped pages stand in
PROJECT_FOLDERS = ["core/context", "product/product"]  # project context inside its root, in lookup order


def fingerprint(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def ok(command, **fields):
    return {"ok": True, "contract_version": CONTRACT_VERSION, "command": command, **fields}


# --- settings ------------------------------------------------------------------------

def env_value(env, name):
    """An environment setting by its CONTEXT_ name, else by the MEMORY_ name an earlier install used."""
    return env.get(name) or env.get(OLD_KEYS.get(name, name.replace("CONTEXT_", "MEMORY_", 1)))


def load_settings(env=None):
    """The tool's settings from one source: the CONTEXT_SETTINGS file, else the environment,
    else the settings file beside the tool."""
    env = os.environ if env is None else env
    path = env_value(env, "CONTEXT_SETTINGS")
    if not path and not any(env_value(env, KEYS[t]) for t in ORDER) and os.path.isfile(SETTINGS_BESIDE):
        path = SETTINGS_BESIDE
    if path:
        try:
            with open(os.path.expanduser(path), encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError) as exc:
            raise Refusal("settings_missing", f"The settings file cannot be read: {exc}.")
        base = os.path.dirname(os.path.abspath(os.path.expanduser(path)))
        settings = {k: raw.get(k) or raw.get(OLD_SETTINGS_KEYS.get(k, k)) for k in KEYS}
        for tier in [*ORDER, *PLACES]:
            if settings[tier]:
                settings[tier] = os.path.join(base, os.path.expanduser(settings[tier]))
    else:
        settings = {k: env_value(env, v) for k, v in KEYS.items()}
        for tier in [*ORDER, *PLACES]:
            if settings[tier]:
                settings[tier] = os.path.abspath(os.path.expanduser(settings[tier]))
    settings["phoenix"] = phoenix_git.here(settings["phoenix"])
    settings["finder_prepare"] = env.get(KEYS["finder_prepare"]) or settings["finder_prepare"]  # so a test or a build machine can turn it off
    if not any(settings[t] for t in ORDER):
        raise Refusal("settings_missing", "The context tool has no settings: set CONTEXT_SETTINGS, "
                      "or CONTEXT_SHORT_TERM_ROOT, CONTEXT_PROJECT_ROOT and CONTEXT_PHOENIX_ROOT.")
    settings["engine"] = settings["engine"] or "folder"
    settings["phoenix_ref"] = settings["phoenix_ref"] or "origin/main"
    settings["project_folders"] = project_folders(settings["project_folders"])
    settings["updates_dir"] = settings["updates_dir"] or "review/context-updates"
    settings["citations_file"] = settings["citations_file"] or "context/citations.jsonl"
    for key, value in FINDER.items():
        settings[key] = settings[key] or value
    settings["finder_cache"] = settings["finder_cache"] or os.path.join(
        os.path.dirname(settings["phoenix"] or settings["shipped"] or settings["short-term"] or HERE), ".context-finder")
    if settings["engine"] != "folder":
        raise Refusal("settings_missing", f"Engine {settings['engine']!r} is not built; "
                      "the only engine is 'folder'.")
    return settings


def project_folders(value):
    """The folders inside project context's root that are project context, in lookup order."""
    if value is None or value == "" or value == []:
        return list(PROJECT_FOLDERS)
    folders = value.split(",") if isinstance(value, str) else value
    if not isinstance(folders, list) or not all(isinstance(f, str) for f in folders):
        raise Refusal("settings_missing", "project_folders is not a list of folders.")
    out = []
    for folder in folders:
        folder = folder.strip().rstrip("/")
        if not folder or not SAFE_PATH.match(folder) or any(p in ("", ".") for p in folder.split("/")):
            raise Refusal("settings_missing", f"project_folders names {folder!r}, which is not a folder "
                          "inside project context's root.")
        out.append(folder)
    return out


# --- the folder engine ---------------------------------------------------------------

class FolderEngine:
    """Short-term and project context are folders; Phoenix context is a git repository read at
    its approved ref. Every method takes and returns paths relative to the tier's root."""

    def __init__(self, settings):
        self.s = settings
        self._down, self._refreshed, self._own, self._at = False, False, None, None  # False and None: not looked at yet

    # the shipped copy
    def shipped(self):
        """The folder of the pages the install laid, or None."""
        path = self.s.get("shipped")
        return path if path and os.path.isdir(path) else None

    def shipped_version(self):
        try:
            with open(os.path.join(self.shipped(), SHIPPED_LIST), encoding="utf-8") as fh:
                return "shipped-" + str(json.load(fh)["version"])
        except (OSError, ValueError, KeyError, TypeError):
            return "shipped-unknown"

    def shipped_files(self):
        found, root = [], self.shipped()
        for dirpath, dirnames, names in os.walk(root or ""):
            dirnames[:] = sorted(d for d in dirnames if d != ".git")
            found += [os.path.relpath(os.path.join(dirpath, n), root).replace(os.sep, "/") for n in names]
        return sorted(f for f in found if f != SHIPPED_LIST)

    def shipped_bytes(self, path):
        root = self.shipped()
        full = os.path.realpath(os.path.join(root, path)) if root else ""
        if path == SHIPPED_LIST or not full.startswith(os.path.realpath(root or "/") + os.sep) or not os.path.isfile(full):
            return None
        with open(full, "rb") as fh:
            return fh.read()

    def phoenix_down(self):
        """Why Phoenix context cannot be read, when the shipped copy stands in for it; None when it answers, or when there
        is no shipped copy (the lookup then fails, as a tier out of reach does)."""
        if self._down is False:
            self._down = None
            if self.shipped():
                asked = os.path.join(os.path.dirname(self.s.get("phoenix") or ""), ".phoenix-no-answer")
                try:
                    if not os.path.exists(self.s.get("phoenix") or "") and os.path.exists(asked) and \
                            time.time() - os.path.getmtime(asked) < ASK_AGAIN:
                        raise Refusal("tier_missing", "Phoenix context's source gave no answer a short while ago.", "phoenix")
                    self.phoenix_root()
                except Refusal as exc:
                    self._down = exc
                    if self.s.get("phoenix_source") and os.path.isdir(os.path.dirname(asked)) and "a short while ago" not in exc.message:
                        with contextlib.suppress(OSError), open(asked, "w", encoding="utf-8"):
                            pass
        return self._down

    def refresh(self):
        """Bring Phoenix context up to its source, once in a request. Says whether it moved."""
        if self._refreshed or self.phoenix_down():
            return False
        self._refreshed, self._own, self._at = True, None, None
        return phoenix_git.refresh(self.root("phoenix"), self.s["phoenix_ref"])

    def own_files(self):
        """The files Phoenix context itself holds."""
        if self._own is None:
            self._own = set() if self.phoenix_down() else set(phoenix_git.files(self.root("phoenix"), self.s["phoenix_ref"]))
        return self._own

    # where things are
    def root(self, tier, download=True):
        """A tier's folder. Phoenix context not yet on this machine is downloaded from its
        source the first time a command needs it — never when download is False (health). When it
        cannot be reached, the pages the install laid stand in for it."""
        if tier == "phoenix" and download and self.phoenix_down():
            return self.shipped()
        return self.phoenix_root(download) if tier == "phoenix" else self.reach(tier)

    def phoenix_root(self, download=True):
        return self.reach("phoenix", download)

    def reach(self, tier, download=True):
        path = self.s.get(tier)
        if not path:
            raise Refusal("tier_missing", f"{tier} context has no setting: no folder or server "
                          "is configured for it.", tier)
        if tier == "phoenix" and download and not os.path.exists(path) and self.s.get("phoenix_source"):
            phoenix_git.download(self.s["phoenix_source"], path)
        if not os.path.isdir(path):
            raise Refusal("tier_missing", f"{tier} context cannot be reached at its setting.", tier)
        if tier == "phoenix":
            phoenix_git.version(path, self.s["phoenix_ref"])
        return path

    def version(self, tier, download=True):
        if tier == "phoenix":
            if download and self.phoenix_down():
                return self.shipped_version()
            if self._at is None:
                self._at = phoenix_git.version(self.root(tier, download), self.s["phoenix_ref"])
            return self._at
        self.root(tier)
        return None

    def version_of(self, tier, path):
        """The version a file was read at: Phoenix's own, or the install's when the file came with it."""
        if tier == "phoenix" and self.shipped() and path not in self.own_files():
            return self.shipped_version()
        return self.version(tier)

    def excluded(self, tier):
        """What a lookup in this tier never reads, as prefixes of the folder it scans.

        Inside project context, the short-term folder is short-term context, not project context,
        and the tool's own folder (an install puts it there) is not context at all. Nor are the rules the
        project only wants to pass on, which nobody may use before they are approved (learning.py).
        A page gathered for one run is a copy, so a lookup leaves it out too (is_copy): the page is
        always found at its source. Inside an issue's short-term context, the context updates are drafts waiting for a
        person (nothing in them is used until one is approved and applied), and the decision
        records are not context (an agent never decides from its own earlier decision), nor is what
        another agent was given (asking.py)."""
        if tier == "short-term":
            return (self.s["updates_dir"].strip("/") + "/", self.s["citations_file"].strip("/"), asking.ASKED + "/")
        if tier != "project" or not self.s.get("project"):
            return ()
        # on the folders the settings reach, so a link or another spelling of a root changes nothing
        project_root, inside = os.path.realpath(self.s["project"]), [f"{self.s['project_folders'][0]}/{library.LEARNING}/"]
        for folder in (self.s.get("short-term"), TOOL_FOLDER):
            rel = os.path.relpath(os.path.realpath(folder), project_root) if folder else ".."
            if rel != "." and not rel.startswith(".."):
                inside.append(rel.replace(os.sep, "/").rstrip("/") + "/")
        return tuple(inside)

    def hidden(self, tier, path):
        """True when a path is one a lookup never reads, decided on the file it reaches — not on
        how the path is spelled (a '.' segment, a doubled slash, other letter case, a link) — or
        when it reaches outside its tier."""
        root = os.path.realpath(self.root(tier))
        try:
            real = os.path.realpath(os.path.join(root, path))
        except ValueError:  # a character no file name can hold: nothing to read
            return True
        if real != root and not real.startswith(root + os.sep):
            return True
        if tier == "project" and not any(real == f or real.startswith(f + os.sep) for f in self.project_reals()):
            return True  # only project context's folders are project context
        rel = os.path.relpath(real, root).replace(os.sep, "/")
        if tier == "short-term":
            rel = rel.split("/", 1)[1] if "/" in rel else ""
            if is_copy(rel):
                return True
        return rel.lower().startswith(tuple(p.lower() for p in self.excluded(tier)))

    def project_reals(self):
        """Project context's folders, as the folders they reach, in lookup order."""
        root = os.path.realpath(self.root("project"))
        return [os.path.realpath(os.path.join(root, f)) for f in self.s["project_folders"]]

    def folders(self, tier, issue):
        """The folders a lookup reads in this tier, in order, each with the prefix its paths carry."""
        if tier == "project":
            root = self.root(tier)
            return [(os.path.join(root, f), f + "/") for f in self.s["project_folders"]]
        return [self.scope(tier, issue)]

    def scope(self, tier, issue):
        """The folder a lookup reads in this tier, and the prefix its paths carry."""
        root = self.root(tier)
        if tier == "short-term":
            return os.path.join(root, str(issue)), f"{issue}/"
        return root, ""

    # finding
    def files(self, tier, issue):
        if tier == "phoenix":
            return sorted(self.own_files() | set(self.shipped_files()))
        found = []
        for folder, prefix in self.folders(tier, issue):
            for dirpath, dirnames, names in os.walk(folder):
                dirnames[:] = sorted(d for d in dirnames if d != ".git")
                for name in sorted(names):
                    rel = os.path.relpath(os.path.join(dirpath, name), folder).replace(os.sep, "/")
                    if self.hidden(tier, prefix + rel) or prefix + rel in found:
                        continue
                    found.append(prefix + rel)
        return found

    def grep(self, tier, issue, pattern, fixed, ignore_case):
        """(path, line, text) for every matching line, with git grep's ERE (or plain text)."""
        flags = ["-n", "-z", "-I", "-F" if fixed else "-E"] + (["-i"] if ignore_case else [])
        own = set()
        if tier == "phoenix":
            ref, runs = self.s["phoenix_ref"], []
            if not self.phoenix_down():
                own = self.own_files()
                runs.append((phoenix_git.git(self.root(tier), "grep", *flags, "-e", pattern, ref, "--"), ref + ":", ""))
            if self.shipped():  # only the pages Phoenix context lacks are read here
                runs.append((subprocess.run(["git", "-C", self.shipped(), "grep", "--no-index", *flags, "-e", pattern, "--"],
                                            capture_output=True), "", None))
        else:
            runs = [(subprocess.run(["git", "-C", folder, "grep", "--no-index", *flags, "-e", pattern, "--"],
                                    capture_output=True), "", prefix)
                    for folder, prefix in self.folders(tier, issue) if os.path.isdir(folder)]
        hits, seen = [], set()
        for run, strip, prefix in runs:
            if run.returncode == 1:
                continue
            if run.returncode != 0:
                raise Refusal("bad_request", f"The pattern {pattern!r} cannot be searched: "
                              f"{run.stderr.decode(errors='replace').strip()}")
            for record in run.stdout.decode("utf-8", errors="replace").split("\n"):
                parts = record.split("\0")
                if len(parts) != 3:
                    continue
                path, line, text = parts
                path = path[len(strip):] if strip and path.startswith(strip) else path
                if prefix is None and (path in own or path == SHIPPED_LIST):
                    continue
                path = (prefix or "") + path
                if path.startswith(".git/") or "/.git/" in path or (tier != "phoenix" and self.hidden(tier, path)):
                    continue
                if (path, int(line)) in seen:  # one folder nested in another: one hit
                    continue
                seen.add((path, int(line)))
                hits.append((path, int(line), text))
        return hits

    def read(self, tier, path, shipped=True):
        """The text of one file, or None when the tier has no such file. A page Phoenix context lacks, also once it is up
        to date, comes from the shipped copy, unless `shipped` is False."""
        if tier == "phoenix":
            data = None if self.phoenix_down() else phoenix_git.show(self.root(tier), path, self.s["phoenix_ref"])
            if data is None and shipped and self.shipped_bytes(path) is not None:
                data = phoenix_git.show(self.root(tier), path, self.s["phoenix_ref"]) if self.refresh() else None
                data = self.shipped_bytes(path) if data is None else data
        else:
            if self.hidden(tier, path):
                return None
            full = os.path.join(self.root(tier), path)
            if not os.path.isfile(full):
                return None
            with open(full, "rb") as fh:
                data = fh.read()
        return None if data is None else data.decode("utf-8", errors="replace")

    def updates(self):
        return UpdateStore(self.root("short-term"), self.s["updates_dir"])

    def citations(self):
        return CitationStore(self.root("short-term"), self.s["citations_file"])

    def gathered(self, issue, command):
        return Gathered(self.root("short-term"), issue, command)

    def places(self, tier, issue, page):
        """Where a page named by its path in context may be in a tier, in order."""
        if tier == "short-term":
            return [f"{issue}/{page}", f"{issue}/context/{page}"]
        return [f"{f}/{page}" for f in self.s["project_folders"]] if tier == "project" else [page]


# --- the commands --------------------------------------------------------------------

def tiers_for(request):
    """The tiers a lookup reads, in order, and whether it stops at the first answer."""
    if request.get("tier") and request.get("every_tier"):
        raise Refusal("bad_request", "Ask for tier or every_tier, not both.")
    if request.get("issue") is None and request.get("tier") == "short-term":
        raise Refusal("bad_request", "Short-term context is one issue's context: a lookup without an "
                      "issue cannot ask for it.", "short-term")
    if request.get("tier"):
        return [request["tier"]], True
    order = ORDER if request.get("issue") is not None else [t for t in ORDER if t != "short-term"]
    return list(order), not request.get("every_tier")


def safe_glob(glob):
    if not SAFE_PATH.match(glob):
        raise Refusal("bad_request", f"{glob!r} is not a path inside a tier.")
    return glob_regex(glob)


def matches_glob(rx, tier, issue, path):
    """A short-term glob is matched inside the issue's folder, with or without its prefix."""
    inner = path[len(f"{issue}/"):] if tier == "short-term" else path
    return bool(rx.match(inner) or rx.match(path))


def lookup(engine, request, results_of):
    """Run results_of(tier) over the tiers in order; build looked_in and answered_by."""
    order, stop_first = tiers_for(request)
    looked_in, answered_by, results = [], None, []
    for tier in order:
        engine.root(tier)  # a tier with no setting or out of reach fails the lookup
        looked_in.append(tier)
        found = results_of(tier)
        if found and answered_by is None:
            answered_by = tier
        results += found
        if found and stop_first:
            break
    return looked_in, answered_by, results


def cmd_health(engine, request):
    tiers = []
    for tier in ORDER:
        try:  # health only reports: it never downloads Phoenix context
            tiers.append({"tier": tier, "reachable": True, "kind": "folder",
                          "version": engine.version(tier, download=False)})
        except Refusal:
            stands_in = tier == "phoenix" and engine.shipped()
            tiers.append(dict({"tier": tier, "reachable": False, "kind": "folder",
                               "version": engine.shipped_version() if stands_in else None}, **({"note": NOT_REACHED} if stands_in else {})))
    return ok("health", tiers=tiers)


def cmd_find(engine, request):
    issue, rx = request.get("issue"), safe_glob(request["glob"])

    def found(tier):
        return [{"tier": tier, "path": p, "version": engine.version_of(tier, p)}
                for p in engine.files(tier, issue) if matches_glob(rx, tier, issue, p)]

    looked_in, answered_by, matches = lookup(engine, request, found)
    return ok("find", looked_in=looked_in, answered_by=answered_by, matches=matches)


def cmd_search(engine, request):
    issue = request.get("issue")
    rx = safe_glob(request["glob"]) if request.get("glob") else None

    def found(tier):
        return [{"tier": tier, "path": p, "line": n, "text": t, "fingerprint": fingerprint(t)}
                for p, n, t in engine.grep(tier, issue, request["pattern"], request.get("fixed", False),
                                           request.get("ignore_case", False))
                if rx is None or matches_glob(rx, tier, issue, p)]

    looked_in, answered_by, hits = lookup(engine, request, found)
    most = request.get("max")
    truncated = most is not None and len(hits) > most
    return ok("search", looked_in=looked_in, answered_by=answered_by,
              hits=hits[:most] if truncated else hits, truncated=truncated)


def cmd_read(engine, request):
    issue, tier, path = request.get("issue"), request["tier"], request["path"]
    if tier == "short-term" and not path.startswith(f"{issue}/"):
        raise Refusal("bad_request", f"Short-term path {path} is outside issue {issue}; "
                      "short-term context is that issue only.", tier)
    start, end = request.get("start", 1), request.get("end")
    if end is not None and end < start:
        raise Refusal("bad_request", f"end {end} is before start {start}.", tier)
    text = engine.read(tier, path)
    if text is None:
        raise Refusal("not_found", f"{tier} context has no file {path}.", tier)
    lines = text.split("\n")
    if lines and lines[-1] == "" and text.endswith("\n"):
        lines.pop()
    end = len(lines) if end is None else end
    if start > len(lines) or end > len(lines):
        raise Refusal("out_of_range", f"{path} has {len(lines)} lines; asked {start} to {end}.", tier)
    chunk = "\n".join(lines[start - 1:end])
    # a read of Phoenix context writes nothing: the tool never copies a Phoenix file (ADR 039)
    return ok("read", tier=tier, path=path, start=start, end=end, text=chunk,
              fingerprint=fingerprint(chunk), version=engine.version_of(tier, path))


def cmd_propose(engine, request):
    return ok("propose", update=engine.updates().propose(request))


def cmd_updates(engine, request):
    return ok("updates", updates=engine.updates().list(request.get("status")))


def cmd_decide(engine, request):
    return ok("decide", update=engine.updates().decide(request))


def cmd_apply(engine, request):
    update, written = engine.updates().apply(request)
    return ok("apply", update=update, written=written)


def cmd_cite(engine, request):
    citation_id, stored = engine.citations().cite(request, engine, engine.updates())
    return ok("cite", citation_id=citation_id, stored=stored)


def cmd_citations(engine, request):
    records, problems = engine.citations().citations(request, engine)
    return ok("citations", records=records, problems=problems)


def cmd_gather(engine, request):
    """Copy each page to the run's own folder from the first tier that holds it. A page no tier holds
    may be newer than this machine's copy of Phoenix context, so that copy is brought up to date once
    and the pages are gathered again, all from the one version. What is missing even then comes from the pages
    the install laid, and its version says so."""
    issue = request.get("issue")
    tiers = [t for t in ORDER if t != "short-term" or issue is not None]

    def source(shipped):
        def of(page):
            for tier in tiers:
                engine.root(tier)  # a tier out of reach fails the command; it is never "not found"
                for path in engine.places(tier, issue, page):
                    text = engine.read(tier, path, shipped)
                    if text is not None:
                        return {"tier": tier, "path": path, "version": engine.version_of(tier, path)}, text
            return None, None
        return of

    listed, stands_in = engine.gathered(issue, request["for_command"]), bool(engine.phoenix_down())
    pages, missing = listed.gather(request["pages"], source(stands_in), request.get("fresh", False))
    if missing and not stands_in and (engine.refresh() or engine.shipped()):
        pages, missing = listed.gather(request["pages"], source(True), request.get("fresh", False))
    return ok("gather", list=listed.list_path, complete=not any(m["must"] for m in missing),
              pages=pages, missing=missing)


def asked(name, answer):
    """A command of asking.py or learning.py as a command of the tool."""
    def command(engine, request):
        settings_problem(engine.s)
        return ok(name, **answer(engine, request))
    return command


COMMANDS = {"health": cmd_health, "find": cmd_find, "search": cmd_search, "read": cmd_read,
            "gather": cmd_gather,
            "propose": cmd_propose, "updates": cmd_updates,
            "decide": cmd_decide, "apply": cmd_apply, "cite": cmd_cite, "citations": cmd_citations,
            **{n: asked(n, getattr(asking, n)) for n in ("offers", "ask", "have", "gaps", "prepare", "trace", "used")},
            **{n: asked(n, getattr(learning, n.replace("-", "_"))) for n in ("answer", "approve", "refuse", "keep", "rule-draft", "rule-submit", "rule-status")}}


def check_request(command, request):
    """Refuse any request the contract would refuse, before the tool touches context."""
    schema = CONTRACT["commands"][command]["request"]
    for field in ("tier", "target_tier"):
        if request.get(field) in TIER_ALIASES:
            request[field] = TIER_ALIASES[request[field]]
    for step in request.get("trace") or []:
        source = step.get("source") if isinstance(step, dict) else None
        if isinstance(source, dict) and source.get("tier") in TIER_ALIASES:
            source["tier"] = TIER_ALIASES[source["tier"]]
    problems = check_contract.validate(request, schema, CONTRACT)
    if problems:
        raise Refusal("bad_request", "The request does not match the contract: " + "; ".join(problems))


def run(command, request, env=None):
    """Answer one request. Returns the list of its answers (one)."""
    try:
        check_request(command, request)
        engine = FolderEngine(load_settings(env))
        answers = COMMANDS[command](engine, request)
    except Refusal as r:
        answers = error(command, r)
    except OSError as exc:
        # most writes are to short-term context: copies, decisions and context updates
        if command in ("gather", "cite", "citations", "propose", "updates", "decide", "apply", "ask", "answer", "approve", "refuse"):
            verb = "read" if command in ("citations", "updates") else "written"
            refusal = Refusal("tier_missing", f"Short-term context cannot be {verb}: {exc}.", "short-term")
        elif command in ("keep", "used", "rule-draft", "rule-submit", "rule-status"):
            refusal = Refusal("tier_missing", f"Project context cannot be written: {exc}.", "project")
        else:
            refusal = Refusal("tier_missing", f"Context cannot be read: {exc}.", request.get("tier"))
        answers = error(command, refusal)
    return answers if isinstance(answers, list) else [answers]


# --- the command line ----------------------------------------------------------------

class BadFlags(Exception):
    """A command line the tool cannot read; answered as bad_request, never a bare usage error."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise BadFlags(message)


def condition(text):
    """One `--when key=value` of a rule."""
    key, _, value = text.partition("=")
    if not key.strip() or not value.strip():
        raise argparse.ArgumentTypeError(f"{text!r} is not a condition: write it as industry=banking")
    return key.strip(), value.strip()


def facts(text):
    """`technology=Java 21, industry=health` as {name: value}. A value may hold a comma: a new fact starts only at a name and its =."""
    found = {m[1]: m[2].strip() for m in re.finditer(r"([\w-]+)=(.*?)(?=[\s,;]+[\w-]+=|[\s,;]*$)", text)}
    if not found or not all(found.values()) or not re.match(r"\s*[\w-]+=", text):
        raise BadFlags(f"{text!r} names no fact: write it as technology=..., industry=..., region=..., size=...")
    return found


def parse(argv):
    if argv[:1] == ["rule"]:  # `rule draft` is the command rule-draft
        argv = ["-".join(argv[:2]), *argv[2:]]
    ap = Parser(description=__doc__.splitlines()[1])
    sub = ap.add_subparsers(dest="command", required=True)
    for name in COMMANDS:
        p = sub.add_parser(name)
        p.add_argument("--request", help="the whole request as one JSON object")
        if name in ("find", "search", "read", "gather"):
            p.add_argument("--issue", type=int)
        if name in ("find", "search"):
            p.add_argument("--glob")
            p.add_argument("--tier")
            p.add_argument("--every-tier", dest="every_tier", action="store_true", default=None)
        if name == "search":
            p.add_argument("--pattern")
            p.add_argument("--fixed", action="store_true", default=None)
            p.add_argument("--ignore-case", dest="ignore_case", action="store_true", default=None)
            p.add_argument("--max", type=int)
        if name == "read":
            p.add_argument("--tier")
            p.add_argument("--path")
            p.add_argument("--start", type=int)
            p.add_argument("--end", type=int)
        if name == "gather":
            p.add_argument("--for-command", dest="for_command")
            p.add_argument("--page", action="append")
            p.add_argument("--for", dest="readers", action="append")
            p.add_argument("--why")
            p.add_argument("--must", action="store_true", default=None)
            p.add_argument("--fresh", action="store_true", default=None)
        if name == "updates":
            p.add_argument("--status")
        if name in ("ask", "have", "gaps", "answer"):
            p.add_argument("--issue", type=int)
        if name in ("ask", "have", "gaps", "offers", "answer"):
            p.add_argument("--role")
        if name in ("ask", "gaps"):
            p.add_argument("--work")
        if name in ("ask", "gaps"):
            p.add_argument("--project")
        if name == "answer":
            p.add_argument("--question")
            p.add_argument("--answer")
            p.add_argument("--source")
            p.add_argument("--link", dest="links", action="append")
        if name == "prepare":
            p.add_argument("--if-new", dest="if_new", action="store_true", default=None)
        if name in ("approve", "refuse", "answer", "rule-submit"):
            p.add_argument("--by")
        if name == "answer":
            p.add_argument("--instead-of", dest="instead_of")
        if name in ("approve", "refuse"):
            p.add_argument("--reason")
        if name == "rule-draft":
            p.add_argument("--title")
            p.add_argument("--when", type=condition, action="append")
            p.add_argument("--do")
            p.add_argument("--because")
            p.add_argument("--points-to", dest="points_to", action="append")
            p.add_argument("--decides", action="append")
            p.add_argument("--role")
            p.add_argument("--source")
            p.add_argument("--rests-on", dest="rests_on")
            p.add_argument("--link", dest="links", action="append")
        if name == "ask":
            p.add_argument("--want", type=lambda kinds: [k.strip() for k in kinds.split(",") if k.strip()])
            p.add_argument("--question", dest="questions", action="append")
            p.add_argument("--topic", dest="topics", action="append")
            p.add_argument("--facts", nargs="+", action="extend")
            p.add_argument("--search")
        if name == "used":
            p.add_argument("--issue", type=int)
            p.add_argument("--role")
            p.add_argument("--for-command", dest="for_command")
            p.add_argument("--id", dest="ids", action="append")
        if name in ("apply", "trace", "approve", "refuse", "keep", "rule-draft", "rule-submit"):
            p.add_argument("--id")
        if name == "citations":
            p.add_argument("--issue", type=int)
            p.add_argument("--play")
            p.add_argument("--check", action="store_true", default=None)
    for name, p in sub.choices.items():
        p.__class__ = Parser
    ns = ap.parse_args(argv)
    if ns.request:
        try:
            request = json.loads(ns.request)
        except ValueError as exc:
            raise BadFlags(f"--request is not one JSON object: {exc}") from exc
        if not isinstance(request, dict):
            raise BadFlags("--request is not one JSON object.")
    else:
        request = {k: v for k, v in vars(ns).items() if k not in ("command", "request") and v not in (None, [])}
        if "when" in request:
            request["when"] = dict(request["when"])
        if "facts" in request:
            request["facts"] = facts(" ".join(request["facts"]))
        if ns.command == "gather":  # one reader list and one reason for every page named
            about = {"for": request.pop("readers", None), "why": request.pop("why", None), "must": request.pop("must", None)}
            about = {k: v for k, v in about.items() if v is not None}
            request["pages"] = [dict(page=page, **about) for page in request.pop("page", [])]
    return ns.command, request


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        command, request = parse(argv)
    except BadFlags as exc:
        command = "-".join(argv[:2]) if argv[:1] == ["rule"] else argv[0] if argv else None
        command = command if command in COMMANDS else None
        if command is None:
            print(f"context.py: {exc}. Commands: {', '.join(COMMANDS)}.", file=sys.stderr)
            return 2
        print(json.dumps(error(command, Refusal("bad_request", str(exc)))))
        return 1
    answers = run(command, request)
    for a in answers:
        print(json.dumps(a))
    return 0 if all(a["ok"] and a.get("complete", True) for a in answers) else 1


if __name__ == "__main__":
    sys.exit(main())
