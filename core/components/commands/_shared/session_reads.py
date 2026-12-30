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

What an agent did to a file is kept in order too, in `acts`: it opened it, or wrote it, and how. A write is
a Write or an Edit, a shell redirect, `tee`, a script's --out or --log, or being the target of `cp`, `mv` or
`sed -i`. `read_back` holds what the answer of a Read shows of other files, as a search result would.

Not seen: a file a script opens by itself, a path held in a shell variable, and what a test run
prints without a file and line. `shown` keeps the text each call gave back, so a caller that holds
a file can see whether its words reached the reader, however the path was written.

Python 3, standard library only.
"""
import collections
import datetime
import glob
import json
import math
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

# what an agent did to a file: these three make it, whole; "open" only reads it, "other" is any other write
MAKES = ("new file", "script", "shell")
Act = collections.namedtuple("Act", "how began ended")  # the times of the call and of its answer; None when not known
# `ended` is math.inf for a command that went on in the background: its answer came before its end, which nothing shows
MOVED = re.compile(r"\ACommand (?:did not complete within its \S+ timeout and was moved to the background"
                   r"|was moved to the background|was manually backgrounded by user|running in background) (?:\(ID: |with ID: )")
NOTICE = re.compile(r"<task-notification>.*?<task-id>([^<]+)</task-id>", re.S)
TASK = re.compile(r"ID: ([\w-]+)")
GARURA_SCRIPT = re.compile(r"(?:^|/)(?:\.claude/skills|\.garura/core/tools)/.+\.py$")
SAVES_TO = ("--out", "--log")
RAN = re.compile(r"\s*(?:Exit code \d+|Command timed out)")  # how the answer of a failed command that did run begins
READ_NUMBER = re.compile(r"^[ ]*\d+(?:\t|\u2192)", re.M)  # what Read puts before each line of a file
# what `marked` puts for a mark of the shell: a file written whole, added to, read, no file at all, and a `||`
WHOLE, ADDS, READS, NO_FILE, OR_ELSE = "\ue001", "\ue002", "\ue003", "\ue004", "\ue005"
HIDE = {ord(c): 0xE010 + i for i, c in enumerate("<>|;&()\n")}  # a mark inside quotes, so that nothing takes it for one
SHOW = {v: k for k, v in HIDE.items()}
SHELL_MARK = re.compile(r"""'[^']*'|"(?:[^"\\]|\\.)*"|\\.|(?<!\S)\#[^\n]*
    |(?<!\S)[{}](?![^\s;|&)])|(?:(?<![^\s;|&()])\d+)?(?:[<>]&\s*[\d-]+|<<<|<<-?|&>>|>>|&>|>\||>&|>|<)|\|\|""", re.S | re.X)
NAME = re.compile(r"\$(?:\{(\w+)\}|(\w+))")
WILD = re.compile(r"(\$\{[^}]*\}|\$\w*|\*+|\?|\[[^\]]*\])")  # a variable, or a mark of a glob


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


def without_scripts(command, instead):
    """The command without the text of its heredocs; `instead` gives the words to put for the paths such a text names, which
    are none when the text is written into a file."""
    def body(m):
        writes = ">" in m.group(3) or re.search(r">\s*\S+\s*$", command[:m.start()].splitlines()[-1] if command[:m.start()] else "")
        return instead([] if writes else in_script(m.group(4))) + m.group(3) + "\n"
    return HEREDOC.sub(body, command)


def shell_paths(command):
    """(path, is it only listed) for each path a shell command names. The text it writes into a file is
    not a path, and neither is a path it leaves out of a search."""
    found = []

    def body(paths):
        found.extend((p, False) for p in paths)
        return ""
    command = without_scripts(command, body)
    parts = segments(command)
    if parts is None:
        parts = [command.split()]
    for words, base, listed in simple_commands(parts):
        if words and words[0] not in SAYS_ONLY:
            found.extend((inside(base, path), listed) for path in named_paths(words))
    return found


def inside(base, path):
    """The path as seen from the folder `cd` went to."""
    return os.path.join(base, path) if base and not path.startswith(("/", "~", "$")) else path


def simple_commands(parts):
    """(its words from the program on, the folder `cd` went to, does it only list) for each simple command."""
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
        if not words:
            continue
        yield words, base, is_listing(words, parts[at + 1:], outer)
        if words[0] in ("cd", "pushd"):
            to = next((w for w in words[1:] if not w.startswith("-")), "$")
            base = "" if "$" in to or "`" in to else os.path.join(base, os.path.expanduser(to))


def marked(m):
    """A mark of the shell as a word of its own, which `segments` keeps; one inside quotes hidden, a comment left out."""
    text = m.group(0)
    if text[0] in "'\"":
        return text.translate(HIDE)
    if text[0] == "\\":
        return " " if text[1] == "\n" else text[1].translate(HIDE) if ord(text[1]) in HIDE else text
    if text[0] == "#" or re.search(r"&\s*[\d-]+$", text):  # 2>&1 names no file
        return ""
    return {"||": " ; %s " % OR_ELSE, "{": " ( ", "}": " ) "}.get(text) or " %s " % (
        NO_FILE if "<<" in text else READS if "<" in text else ADDS if ">>" in text else WHOLE)


def made_known(parts, cwd=None):
    """Put its value for each variable the command itself set before (and for PWD, the folder the command ran in),
    and mark at its end each command behind a `||`."""
    values, maybe, around = ({"PWD": cwd} if cwd else {}), False, []  # `maybe` as it was before each "("
    for part in parts:
        if part == "(":
            around.append(maybe)
        elif part == ")":
            maybe = around.pop() if around else False
        elif part == ";":
            maybe = around[-1] if around else False
        elif part != "|":
            maybe = maybe or part[0] == OR_ELSE
            words = [NAME.sub(lambda m: values.get(m[1] or m[2]) or m[0], w).translate(SHOW) for w in part if w != OR_ELSE]
            given = words[1:] if words[:1] == ["export"] else words
            if all(re.match(r"^\w+=", w) for w in given):
                for name, _, value in (w.partition("=") for w in given):
                    value = NAME.sub(lambda m: values.get(m[1] or m[2]) or m[0], value)
                    values[name] = None if maybe or "$" in value or "`" in value else value
            elif "for" in words[:2]:
                values = {k: v for k, v in values.items() if k not in words[:3]}
            part[:] = words + [OR_ELSE] * maybe or [NO_FILE]
    return parts


def shell_acts(command, cwd=None):
    """(path, how) of each file a shell command opens or writes, in the order of its parts; how is "open" or a write, as in Act."""
    text = without_scripts(command, lambda paths: "".join(" %s %s %s %s" % (READS, shlex.quote(p), ADDS, shlex.quote(p))
                                                         for p in paths))
    parts, found = segments(SHELL_MARK.sub(marked, text)), []
    if parts is None:
        return [(p, "open") for p, listed in shell_paths(command) if not listed]
    for words, base, listed in simple_commands(made_known(parts, cwd)):
        kinds = {WHOLE: "shell", ADDS: "other", READS: "open", NO_FILE: None}
        if words[0] not in SEARCHES | SAYS_ONLY:
            garura = any(GARURA_SCRIPT.search(inside(base, w)) for w in words)
            kinds.update(dict.fromkeys(SAVES_TO, "script" if garura else "other"))
        rest, acts, after = [], [], None  # the words that name no write; the mark or the option before the word
        for word in words:
            option, _, value = word.partition("=")
            if after or value and option in kinds:
                acts.append((word if after else value, kinds[after or option]))
                after = None
            elif word in kinds:
                after = word
            elif word != OR_ELSE:
                rest.append(word)
        rest, writes = written_by(rest)
        reads = named_paths(rest) if rest and rest[0] not in SAYS_ONLY and not listed else []
        scripted = []  # a path a script typed on the command line names may be one it writes, not only one it opens
        if rest and os.path.basename(rest[0]) in ("python", "python3", "node", "bash", "sh"):
            scripted = [p for i, word in enumerate(rest) if word == "-c" and i + 1 < len(rest) for p in in_script(rest[i + 1])]
        acts += writes + [(p, "open") for p in reads] + [(p, "other") for p in scripted]
        acts.sort(key=lambda act: act[1] != "open")  # one command opens before it writes: `sort x > x`
        found += [(inside(base, p), how) for p, how in acts if how == "open" or how and words[-1] != OR_ELSE]
    return found


def written_by(words):
    """(the words that write nothing, (path, how) of each file the program writes) of tee, cp, mv and sed -i."""
    program, names = os.path.basename(words[0]) if words else "", [w for w in words[1:] if not w.startswith("-")]
    options = " ".join(w for w in words[1:] if w.startswith("-"))
    if program == "tee":
        return [], [(w, "other" if re.search(r"(?:^| )-(?:\w*a|-append)", options) else "shell") for w in names]
    if program in ("cp", "mv") and len(names) > 1:
        to = names.pop()
        return [program] + names, [(p, "other") for p in [to] + [os.path.join(to, os.path.basename(n)) for n in names]]
    if program == "sed" and re.search(r"(?:^| )-(?:[nErsuz]*i|-in-place)", options):
        return [], [(p, "other") for p in named_paths(words)]
    return words, []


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


def paths_shown(text):
    """The files whose text an answer shows: each path before a line number, and each file of a diff."""
    return list(dict.fromkeys(RESULT_LINE.findall(text) + DIFF_LINE.findall(text)))


def seconds(timestamp):
    """The time of a record, as a file's time of change is counted; None when it holds none."""
    try:
        return datetime.datetime.fromisoformat(str(timestamp).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def acts_of(call):
    """(path, how) of each file one call opened or wrote, in order. A call that failed did nothing, but a command that ran and
    ended with failures did. What a call with no answer wrote is an "other" write: nothing shows that it made the file."""
    tool, given, answer = call["tool"], call["given"], call["answer"]
    if tool in LIST_TOOLS or call["failed"] and not (tool == "Bash" and RAN.match(answer)):
        return []
    if tool == "Bash":
        acts = [(p, how if answer is not None or how == "open" else "other")
                for p, how in shell_acts(str(given.get("command") or ""), call.get("cwd"))]
    else:
        created = tool == "Write" and (answer or "").startswith("File created successfully at:")
        how = "new file" if created else "other" if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit") else "open"
        acts = [(given[k], how) for k in PATH_KEYS if isinstance(given.get(k), str)]
    return acts + [(p, "open") for p in call["shows"]]


def stands_for(path, folder):
    """The whole path of a file, or for one with a variable or a glob a pattern of the files it may stand for; None when
    nothing but a variable or a glob is known of it."""
    path = os.path.expanduser(path)
    if not WILD.search(path):
        return os.path.realpath(os.path.join(folder, path))
    if not re.search(r"\w", WILD.sub("", path)):
        return None
    start = "" if path.startswith(("/", "$")) else os.path.realpath(folder) + "/"
    pieces = []
    for i, piece in enumerate(WILD.split(os.path.normpath(path))):
        piece = re.escape(piece) if not i % 2 else ".*" if piece[0] == "$" else "[^/]*"
        if not piece:
            continue
        if pieces and piece in (".*", "[^/]*") and pieces[-1] in (".*", "[^/]*"):
            pieces[-1] = ".*" if ".*" in (piece, pieces[-1]) else "[^/]*"
            continue
        pieces.append(piece)
    return re.compile(re.escape(start) + "".join(pieces) + r"\Z")


def notice(rec):
    """(task id, time) a background command's completion notice names, or None."""
    att = rec.get("attachment") or {}
    text = att.get("prompt") if isinstance(att.get("prompt"), str) else ""
    if not text:
        content = (rec.get("message") or {}).get("content")
        text = content if isinstance(content, str) else ""
    found = NOTICE.search(text)
    at = seconds(rec.get("timestamp") or att.get("timestamp"))
    return (found.group(1), at) if found and at is not None else None


class Agent:
    """One sub-agent of a session, or with `since` the main conversation from then on. `opened` holds
    (path, folder, tool, is it only listed), `acts` (path, folder, Act) of each file it opened or wrote, in order, and
    `read_back` (path, folder, the paths its text shows with a line number) of each file a Read gave back."""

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
        self.read_back, self.placed = [], None
        by_id, notices = {}, {}
        for rec in records(path):
            if since and rec.get("timestamp") and rec["timestamp"] < since or copied(rec):
                continue
            self.started = self.started or rec.get("timestamp")
            seen = notice(rec)
            if seen:
                notices[seen[0]] = seen[1]
            words = said(rec)
            if words:
                self.told.append(words)
                self.told_at.append(rec.get("timestamp"))
            cwd = rec.get("cwd")
            for call in calls(rec):
                tool, given = call.get("name"), call.get("input") or {}
                by_id[call.get("id")] = {"tool": tool, "given": given, "cwd": cwd, "began": seconds(rec.get("timestamp")),
                                         "ended": None, "answer": None, "failed": False, "shows": []}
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
                call = by_id.get(call_id, {})
                tool, cwd2 = call.get("tool"), call.get("cwd")
                call.update(answer=text, ended=seconds(rec.get("timestamp")), shows=paths_shown(text) if tool in ("Bash", "Grep") else [],
                            failed=any(p.get("is_error") and p.get("tool_use_id") == call_id for p in rec["message"]["content"] if isinstance(p, dict)))
                if tool == "Bash" and (call["given"].get("run_in_background") or MOVED.match(text)):
                    call["ended"] = math.inf
                    found = TASK.search(text)
                    if found:
                        call["task"] = found.group(1)
                if tool in ("Bash", "Read"):
                    self.shown.append(text)
                self.opened += [(p, cwd2, tool, False) for p in call["shows"]]
                if tool == "Read":
                    self.read_back.append((str(call["given"].get("file_path") or ""), cwd2, paths_shown(READ_NUMBER.sub("", text))))
        for call in by_id.values():
            if call.get("ended") == math.inf and notices.get(call.get("task")) is not None:
                call["ended"] = notices[call["task"]]
        self.acts = [(path, call["cwd"], Act(how, call["began"], call["ended"])) for call in by_id.values() for path, how in acts_of(call)]

    def acts_on(self, full):
        """What it did to the file with this whole path, in order. A path that still holds a variable or a glob counts for each
        file it may stand for; it cannot show that the file was made, so its write is an "other" one."""
        if self.placed is None:
            self.placed = [(stands_for(path, cwd or self.root), act) for path, cwd, act in self.acts]
        return [act if isinstance(place, str) or act.how == "open" else act._replace(how="other") for place, act in self.placed
                if place == full or not isinstance(place, str) and place and place.match(full)]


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

    def answered(self, page, words, words_of, until):
        """Did the person type exactly these words, and nothing beside them, as the first thing after Claude had shown them this page, and
        no later than `until`? What they typed after that may answer something else."""
        waits = False
        for f in self.files:
            for rec in records(f):
                content = (rec.get("message") or {}).get("content") if rec.get("type") == "assistant" else None
                parts = [content] if isinstance(content, str) else [p.get("text", "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text"]
                waits = waits or bool(parts) and " %s " % page in " %s " % words_of("\n".join(parts))
                typed = said(rec, people_only=True)
                if waits and typed and words_of(typed) == words and (rec.get("timestamp") or "") <= until:
                    return True
                waits = waits and not typed
        return False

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
