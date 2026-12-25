#!/usr/bin/env python3
"""Read the Claude Code session record of a run: what each sub-agent was told and what it opened,
what the person typed and what they were shown. run_check.py uses it; it is not run on its own.

Claude Code writes each session as <projects>/<folder>/<session>.jsonl, one record a line, and each
sub-agent as <projects>/<folder>/<session>/subagents/agent-<id>.jsonl with an agent-<id>.meta.json
that names its type. The session is the one CLAUDE_CODE_SESSION_ID names, else the newest file of
the current folder.

What counts as opened: the path of a Read, Grep, Edit or Write; a path a shell command names; and a
line of a search result that shows a file's text (`tests/test_a.py:12: ...`).

A listing is kept apart from a file opened, because it shows names and sizes and no file's text: a
Glob, and the shell's ls, find, wc, tree, du, stat, cd, mkdir, touch and git ls-files. It is a listing
only while nothing reads what it names: `find x -exec cat`, `find x | xargs cat`, `cat $(ls x)` and
`ls x | while read` open the files. A path after `cd x` is read from x.

Not seen: a file a script opens by itself, a path held in a shell variable, and what a test run
prints without a file and line. `shown` keeps the text each call gave back, so a caller that holds
a file can see whether its words reached the reader, however the path was written.

Python 3, standard library only.
"""
import glob
import json
import os
import re
import shlex

PATH_KEYS = ("file_path", "path", "notebook_path")
SENT = re.compile(r"\AThe coordinator sent a message while you were working:\n(.*?)(?:\n+Address this before completing your current task\.)?\Z", re.S)
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
RESULT_LINE = re.compile(r"^\s*(?:E\s+)?([^\s:]+?):\d+[:\-]", re.M)
DIFF_LINE = re.compile(r"^diff --git a/(\S+) b/", re.M)
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n(.*?)\n\s*\2\b", re.S)
SCRIPT_PATH = re.compile(r"""['"]([^'"\s]+)['"]""")
SAYS_ONLY = {"echo", "printf", "export", "true", "false", "test", "["}
SEARCHES = {"grep", "egrep", "fgrep", "rg", "ag", "sed", "awk", "jq"}
OPENS = SEARCHES | {"cat", "head", "tail", "less", "more", "find", "ls", "cd", "tree", "cp", "mv",
                    "pytest", "wc", "diff", "python", "python3", "node", "open", "bat", "nl"}
LISTS = {"ls", "find", "wc", "tree", "du", "stat", "cd", "pushd", "mkdir", "touch"}
LIST_TOOLS = {"Glob", "LS"}
FOR_EACH_FOUND = ("-exec", "-execdir", "-ok", "-okdir")
LEAVES_OUT = re.compile(r"^--?(?:exclude|ignore|not-path|deselect|skip)[\w-]*(=|$)|^:\(exclude\)|^:!|^!")
TAKES_NEXT = {"--exclude", "--exclude-dir", "--ignore", "--ignore-glob", "--deselect", "-not", "!", "-prune"}


def projects_dir():
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(base, "projects")


def folder_of(cwd):
    return "".join(c if c.isalnum() else "-" for c in os.path.realpath(cwd))


def current_session(projects=None, cwd="."):
    """The id of the session this runs in, or None."""
    named = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if named:
        return named
    files = glob.glob(os.path.join(projects or projects_dir(), folder_of(cwd), "*.jsonl"))
    return os.path.basename(max(files, key=os.path.getmtime))[:-6] if files else None


def model_now(session, projects=None):
    """The model the session runs on now: the one its last answer names, or None."""
    found = None
    for path in glob.glob(os.path.join(projects or projects_dir(), "*", "%s.jsonl" % session)) if session else []:
        for rec in records(path):
            name = (rec.get("message") or {}).get("model") if rec.get("type") == "assistant" and not rec.get("isSidechain") else None
            found = name if name and not name.startswith("<") else found
    return found


def records(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict):
                yield rec


def copied(rec):
    """Is this what Claude Code copied into a new agent's record from the session that started it (what was said
    there before, a notice)? It comes ahead of the agent's own brief and was never said to the agent."""
    att = rec.get("attachment") or {}
    return rec.get("type") == "attachment" and att.get("type") == "queued_command" and bool(att.get("isMeta")) and \
        (att.get("origin") or {}).get("kind") == "unclassified"


def said(rec, people_only=False):
    """The words a record hands to the one who reads the session, or None: a prompt, a message sent
    while it worked. Claude Code's own reminders, tool results, notices and copied background are not words."""
    att = rec.get("attachment") or {}
    if copied(rec):
        return None
    if rec.get("type") == "attachment" and att.get("type") == "queued_command":
        kind, text = (att.get("origin") or {}).get("kind"), att.get("prompt")
        if kind is None and att.get("commandMode") == "task-notification":
            return None
    elif rec.get("type") == "user" and (not rec.get("isMeta") or (rec.get("origin") or {}).get("kind") == "coordinator") and not rec.get("isCompactSummary"):
        kind, content = (rec.get("origin") or {}).get("kind"), (rec.get("message") or {}).get("content")
        if isinstance(content, list):
            content = "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
        text = content
    else:
        return None
    if kind == "task-notification" or (people_only and kind not in (None, "human")):
        return None
    if isinstance(text, list):
        text = "\n".join(p.get("text", "") for p in text if isinstance(p, dict))
    text = REMINDER.sub("", text or "").strip()
    text = SENT.sub(lambda m: m[1].strip(), text) if kind == "coordinator" else text  # Claude Code's own words around a message to an agent
    return text if text and not text.startswith("[Request interrupted") else None


def calls(rec):
    if rec.get("type") != "assistant":
        return []
    content = (rec.get("message") or {}).get("content")
    return [p for p in content if isinstance(p, dict) and p.get("type") == "tool_use"] if isinstance(content, list) else []


def results(rec):
    """(tool call id, text) of each tool result in a record."""
    content = (rec.get("message") or {}).get("content") if rec.get("type") == "user" else None
    for part in content if isinstance(content, list) else []:
        if isinstance(part, dict) and part.get("type") == "tool_result":
            body = part.get("content")
            if isinstance(body, list):
                body = "\n".join(b.get("text", "") for b in body if isinstance(b, dict))
            yield part.get("tool_use_id"), body or ""


def segments(command):
    """The shell command, taken apart: a list of words for each simple command, and between them the
    marks "|", "(", ")" and ";". None when it cannot be split."""
    lex = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=";|&()<>")
    lex.whitespace_split = True
    lex.commenters = ""
    out, current = [], []
    try:
        for word in lex:
            if word and set(word) <= set(";|&()"):
                out += [current] if current else []
                out += list(word.replace("||", ";").replace("&", ";"))
                current = []
            elif not (word and set(word) <= set("<>")):
                current.append(word)
    except ValueError:
        return None
    return out + ([current] if current else [])


def only_lists(words):
    """Do these words run nothing but a program that shows names, never a file's text?"""
    names = {os.path.basename(w) for w in words}
    return bool(names & LISTS) and not names & (OPENS - LISTS)


def is_listing(words, after, outer):
    """Does this simple command show names only? `after` is what follows it, `outer` the words of the
    command whose $( ) holds it."""
    program = os.path.basename(words[0])
    if program not in LISTS and not (program == "git" and {"ls-files", "ls-tree"} & set(words)):
        return False
    if "-delete" in words:
        return False
    for i, word in enumerate(words):
        if word in FOR_EACH_FOUND and not only_lists(words[i + 1:i + 2]):
            return False
    if outer and not (re.match(r"^\w+=", outer[0]) or outer[0] in SAYS_ONLY or only_lists(outer[:1])):
        return False
    for item in after:
        if item in (";", "(", ")"):
            break
        if isinstance(item, list) and (item[0] in ("while", "sh", "bash", "zsh", "parallel")
                                       or item[0] == "xargs" and not only_lists(item[1:])):
            return False
    return True


def in_script(text):
    """The quoted paths of a script typed on the command line."""
    return [p for p in SCRIPT_PATH.findall(text) if "/" in p or re.search(r"\w\.[A-Za-z]\w*$", p)]


def shell_paths(command):
    """(path, is it only listed) for each path a shell command names. The text it writes into a file is
    not a path, and neither is a path it leaves out of a search."""
    found = []

    def body(m):
        writes = ">" in m.group(3) or re.search(r">\s*\S+\s*$", command[:m.start()].splitlines()[-1] if command[:m.start()] else "")
        if not writes:
            found.extend((p, False) for p in in_script(m.group(4)))
        return m.group(3) + "\n"
    command = HEREDOC.sub(body, command)
    parts = segments(command)
    if parts is None:
        parts = [command.split()]
    base, outer, around = "", None, []  # the folder `cd` went to, and what a "(" came after
    for at, words in enumerate(parts):
        if words == "(":
            around.append((base, outer))
            before = parts[at - 1] if at else None
            outer = before[:-1] if isinstance(before, list) and before[-1].endswith("$") else outer
            if isinstance(before, list) and re.match(r"^\w+=\$$", before[-1]):
                outer = None  # F=$(ls x): the names go into a variable
        elif words == ")" and around:
            base, outer = around.pop()
        if not isinstance(words, list):
            continue
        while words and (re.match(r"^\w+=", words[0]) or words[0] in ("sudo", "time", "env", "xargs", "command", "do", "then", "{")):
            words = words[1:]
        if not words or words[0] in SAYS_ONLY:
            continue
        listed = is_listing(words, parts[at + 1:], outer)
        for path in named_paths(words):
            inside = base and not path.startswith(("/", "~", "$"))
            found.append((os.path.join(base, path) if inside else path, listed))
        if words[0] in ("cd", "pushd"):
            to = next((w for w in words[1:] if not w.startswith("-")), "$")
            base = "" if "$" in to or "`" in to else os.path.join(base, os.path.expanduser(to))
    return found


def named_paths(words):
    """The paths one simple command names."""
    found, program = [], os.path.basename(words[0])
    pattern_next, skip = program in SEARCHES, False
    if program == "find" and "-prune" in words:
        words = [w for i, w in enumerate(words) if words[i - 1] not in ("-path", "-name")]
    for i, word in enumerate(words):
        if skip:
            skip = False
            continue
        if word in TAKES_NEXT:
            skip = True
            if word in ("-not", "!") and i + 1 < len(words) and words[i + 1] in ("-path", "-name", "-ipath"):
                words[i + 1], skip = "!", False
            continue
        if LEAVES_OUT.match(word) or i == 0 and "/" not in word:
            continue
        if word.startswith("-"):
            if word == "-e" and program in SEARCHES:
                skip, pattern_next = True, False
            if "=" in word and "/" in word:
                found.append(word.partition("=")[2])
            if word in ("-m", "--message") and program == "git":
                skip = True
            if word == "-c" and program in ("python", "python3", "node", "bash", "sh"):
                found.extend(in_script(words[i + 1]) if i + 1 < len(words) else [])
                skip = True
            continue
        if i and pattern_next:
            pattern_next = False
            continue
        if "/" in word or re.search(r"\w\.[A-Za-z]\w*$", word) or program in OPENS:
            found.append(re.sub(r"^\w+:(?=[\w.]+/)", "", word))
    return found


class Agent:
    """One sub-agent of a session, or with `since` the main conversation from then on. `opened` holds
    (path, folder, tool, is it only listed)."""

    def __init__(self, path, root, since=None):
        self.path, self.root = path, root
        self.id = os.path.basename(path)[:-6]
        try:
            with open(path[:-6] + ".meta.json", encoding="utf-8") as fh:
                self.type = json.load(fh).get("agentType")
        except (OSError, ValueError):
            self.type = None
        self.told_at = []
        self.told, self.opened, self.commands, self.shown, self.started = [], [], [], [], None
        self.wrote = []  # (path, folder) of each file it wrote or edited with a tool; a write inside a script is not seen
        by_id = {}
        for rec in records(path):
            if since and rec.get("timestamp") and rec["timestamp"] < since or copied(rec):
                continue
            self.started = self.started or rec.get("timestamp")
            words = said(rec)
            if words:
                self.told.append(words)
                self.told_at.append(rec.get("timestamp"))
            cwd = rec.get("cwd")
            for call in calls(rec):
                tool, given = call.get("name"), call.get("input") or {}
                by_id[call.get("id")] = (tool, cwd)
                if tool == "Bash":
                    command = str(given.get("command") or "")
                    self.commands.append(command)
                    self.opened += [(p, cwd, tool, listed) for p, listed in shell_paths(command)]
                    continue
                if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
                    self.wrote += [(given[k], cwd) for k in ("file_path", "notebook_path") if isinstance(given.get(k), str)]
                self.opened += [(given[k], cwd, tool, tool in LIST_TOOLS) for k in PATH_KEYS if isinstance(given.get(k), str)]
                if tool in ("Grep", "Glob"):
                    glob_path = given.get("glob") if tool == "Grep" else given.get("pattern")
                    if isinstance(glob_path, str) and "/" in glob_path and not glob_path.startswith(("!", "*")):
                        self.opened.append((os.path.join(given.get("path") or "", glob_path), cwd, tool, tool in LIST_TOOLS))
            for call_id, text in results(rec):
                tool, cwd2 = by_id.get(call_id, (None, None))
                if tool in ("Bash", "Read"):
                    self.shown.append(text)
                if tool in ("Bash", "Grep"):
                    shown = RESULT_LINE.findall(text) + DIFF_LINE.findall(text)
                    self.opened += [(p, cwd2, tool, False) for p in dict.fromkeys(shown)]


class Session:
    """The sessions a run was made in. `found` is False when none can be read."""

    def __init__(self, ids, root=".", projects=None, since=None):
        projects = projects or projects_dir()
        self.since = since
        self.files = [f for i in dict.fromkeys(ids) if i for f in glob.glob(os.path.join(projects, "*", i + ".jsonl"))]
        self.found = bool(self.files)
        self.main = [Agent(f, root, since) for f in self.files]
        self.agents = []
        for f in self.files:
            for path in sorted(glob.glob(os.path.join(f[:-6], "subagents", "**", "agent-*.jsonl"), recursive=True)):
                agent = Agent(path, root)
                if not (since and agent.started and agent.started < since):
                    self.agents.append(agent)

    def typed(self, before_too=False):
        """What the person typed since the run began; with before_too, in the whole session, which
        holds the command they started the run with."""
        out = []
        for f in self.files:
            for rec in records(f):
                at = rec.get("timestamp") or (rec.get("attachment") or {}).get("timestamp")
                if self.since and at and at < self.since and not before_too:
                    continue
                words = said(rec, people_only=True)
                if words:
                    out.append(words)
        return out

    def showed(self, wanted, words_of):
        """Did Claude show the person these words, in one message of the main conversation?"""
        for f in self.files:
            for rec in records(f):
                at = rec.get("timestamp")
                if rec.get("type") != "assistant" or (self.since and at and at < self.since):
                    continue
                content = (rec.get("message") or {}).get("content")
                parts = [content] if isinstance(content, str) else [
                    p.get("text", "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text"]
                if " %s " % wanted in " %s " % words_of("\n".join(parts)):
                    return True
        return False

    def asked(self):
        """The prompt of each agent the main session started."""
        return [str((c.get("input") or {}).get("prompt") or "") for f in self.files for rec in records(f)
                for c in calls(rec) if c.get("name") in ("Agent", "Task")]
