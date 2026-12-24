#!/usr/bin/env python3
"""Does a file look like a secret? Asked before every commit a command makes.

Usage:
    python3 secret_check.py --files <path> ... [--repo .]

    why(path, text, before)  the reason in plain words, or None
    found(repo, paths)     [{"file", "why"}] of the paths that look like one
    refusal(repo, paths)   one line for the person, or None
    blank(path, text)      the text, or the change of a file, with a note in the place of each value that looks like one
    in_words(text)         does a person's sentence hold one? There a value may stand unquoted, in the middle of a line

By its name: an environment file (.env, prod.env, .envrc), *.tfvars, .aws/credentials, a key (*.pem,
id_rsa), a credentials or secrets file. A name that says it is an example (.env.example) is fine, and its
words are read like any other's. .npmrc and .pypirc are found by a token in them, not by their name.
By its words: a private key, a key in the form of a known provider, a password in an address, and a value
written beside a name that ends in password, secret, token or a kind of key. An empty value, a
placeholder ("changeme", "<token>"), a value taken from the environment and a plain name are no secret.

It never prints what it found, only the file. A file that is gone is no secret: its removal may land. Words the last
commit holds already are no news, so a file with a made-up password in it can still be worked on.
Exit 0 none looks like one, 1 one does, 2 a file cannot be read. Python 3, standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

MOST = 1_000_000  # read at most this much of a file
NAME = re.compile(
    r"(?i)(^|/)(\.env([._-][\w.-]+)?|[\w.-]+\.env(\.[\w-]+)?|\.envrc|\.netrc|\.htpasswd|\.git-credentials|id_(rsa|dsa|ecdsa|ed25519)|"
    r"\.aws/credentials|\.docker/config\.json|\.kube/config|"
    r"[^/]*(credentials?|secrets?|service[-_]?account)[^/]*\.(json|ya?ml|txt|ini|toml|env|csv))$|"
    r"\.(pem|key|p12|pfx|jks|keystore|kdbx|tfvars(\.json)?)$")
EXAMPLE = re.compile(r"(?i)[._-](example|sample|template|dist)(\.\w+)?$|(^|/)(example|sample|template)[._-][^/]*$")
PROVIDER = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-----|\bA[KS]IA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{20,}|"
    r"\bglpat-[\w-]{20,}|\bxox[abprs]-[\w-]{10,}|hooks\.slack\.com/services/T\w+/B\w+/\w+|\b[rs]k_(?:live|test)_[A-Za-z0-9]{16,}|"
    r"\bwhsec_[A-Za-z0-9+/=]{20,}|\bsk-(?=[\w-]*\d)[\w-]{24,}|\bAIza[\w-]{35}|\bnpm_[A-Za-z0-9]{36}\b|\bpypi-[\w-]{32,}|"
    r"\bSG\.[\w-]{16,}\.[\w-]{32,}|\bhf_[A-Za-z0-9]{30,}|\bdop_v1_[a-f0-9]{40,}|\bshp(?:at|ca|pa|ss)_[a-fA-F0-9]{32}|"
    r"\bAccountKey=[A-Za-z0-9+/=]{40,}")
IN_ADDRESS = re.compile(r"\b[a-z][\w+.-]*://[^\s/:@'\"]*:([^\s/@'\"]{6,})@([\w.-]+)", re.I)
HERE_ONLY = re.compile(r"(?i)^(localhost|127\.|0\.0\.0\.0|.*\bexample\b)")
# a name that ends in one of these holds the thing itself; "password_label" and "token_type" do not
KEY = r"[\w.-]*(?:pass(?:word|wd|phrase)|pwd|secret|(?:api|access|private|secret|signing|encryption|auth|account)[_-]?key|token|credentials?)(?:_?\d+)?"
QUOTED = re.compile(r"(?i)(?<![\w-])(%s)[\"']?\s*(?::\s*\w+\s*)?(?::=|[:=]|=>)\s*[\"']([^\"'\s]{8,})[\"']" % KEY)
BARE = re.compile(r"(?im)^\s*(?:-\s+|export\s+|ENV\s+|ARG\s+|set\s+)?[\"']?(?:\S*:)?(%s)[\"']?\s*(?:=|:\s)\s*([^\s\"'#]{6,})\s*(?:#.*)?$" % KEY)
BARE_IN = re.compile(r"(?i)(^|/)(\.?env[^/]*|[^/]*\.(env|envrc|tfvars|properties|ini|cfg|conf|ya?ml|sh|bash|zsh|toml|example|sample|template|dist)|"
                     r"dockerfile[^/]*|\.npmrc|\.pypirc|[^./]+)$")
IN_WORDS = re.compile(r"(?i)(?<![\w-])(%s)[\"'`]?\s*([:=])\s*[\"'`]?([^\s\"'`,;]{6,})" % KEY)
PLACEHOLDER = re.compile(r"(?i)[$<>{}()*\[\]]|^(.)\1+$|x{4,}|\.\.\.|(?<![a-z])(example|sample|change[-_]?(me|it|this)|place[-_]?holder|dummy|fake|"
                         r"your|todo|replace|insert|none|null|true|false|undefined|redacted|required|optional|test(ing)?|string)(?![a-z])")
NAMES = re.compile(r"(?i)pass(word|wd|wort|phrase)|secret|token|key|credential")
DOTTED = re.compile(r"^[A-Za-z_][\w-]*(\.[A-Za-z_][\w-]*)+$")


def is_secret_value(key, value, bare):
    """False for a placeholder, a name of something, and a word a person reads."""
    if PLACEHOLDER.search(value) or DOTTED.match(value) and not re.search(r"\d", value):
        return False
    digit = re.search(r"\d", value)
    if not digit and NAMES.search(value):
        return False  # "client_secret", "X-Api-Key"
    if re.search(r"(?i)(token|credentials?)\d*$", key):
        return bool(digit) and len(value) >= 16
    if bare:
        return bool(digit)
    return bool(digit) or len(value) >= 12


def held(path, text):
    """Each value in a text that looks like a secret. It never leaves this file."""
    out = {m.group(0) for m in PROVIDER.finditer(text)}
    out |= {m.group(1) for m in IN_ADDRESS.finditer(text) if not PLACEHOLDER.search(m.group(1)) and not HERE_ONLY.match(m.group(2))
            and m.group(1).lower() not in ("password", "secret")}
    out |= {m.group(2) for m in QUOTED.finditer(text) if is_secret_value(m.group(1), m.group(2), False)}
    if BARE_IN.search(path):
        out |= {m.group(2) for m in BARE.finditer(text) if is_secret_value(m.group(1), m.group(2), True)}
    return out


def in_words(text):
    """True when a sentence holds what looks like a key or a password, written as name=value or name: value."""
    return bool(held("a note", text)) or any(is_secret_value(m.group(1), m.group(3).rstrip(".)]"), m.group(2) == ":") for m in IN_WORDS.finditer(text))


GONE = "[left out: it looks like a key or a password]"
KEY_BEGINS, KEY_ENDS = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY( BLOCK)?-----"), re.compile(r"-----END [A-Z ]*PRIVATE KEY( BLOCK)?-----")


def blank(path, text):
    """The text with GONE in the place of each value that looks like a secret, and of every line of a private key. It reads the change
    of a file too, where each line starts with a sign."""
    plain = "\n".join(l[1:] if l[:1] in ("+", "-", " ") else l for l in text.split("\n"))
    values = held(path, text) | held(path, plain) | {m.group(3).rstrip(".)]") for m in IN_WORDS.finditer(text) if is_secret_value(m.group(1), m.group(3).rstrip(".)]"), m.group(2) == ":")}
    out, inside = [], False
    for line in text.split("\n"):
        if inside and line.startswith(("@@ ", "diff --git ")):
            inside = False
        begins, ends = KEY_BEGINS.search(line), KEY_ENDS.search(line)
        if begins or inside:
            out += [(line[:1] if line[:1] in ("+", "-", " ") else "") + GONE] if begins else []
            inside = not ends
            continue
        for value in sorted(values, key=len, reverse=True):
            line = line.replace(value, GONE)
        out.append(line)
    return "\n".join(out)


def why(path, text="", before=""):
    """Why a file looks like a secret, or None. `before` is its text in the last commit: what is there already is no news."""
    if NAME.search(path) and not EXAMPLE.search(path):
        return "its name is the name of a secret or an environment file"
    new = held(path, text)
    return "it holds something that looks like a key or a password" if new and new - held(path, before) else None


def words_in(full):
    with open(full, encoding="utf-8", errors="ignore") as fh:
        return fh.read(MOST)


def last_text(repo, path):
    try:
        p = subprocess.run(["git", "-C", repo, "show", "HEAD:./%s" % path], capture_output=True)
    except OSError:
        return ""
    return p.stdout[:MOST].decode("utf-8", errors="ignore") if p.returncode == 0 else ""


def found(repo, paths):
    out = []
    for path in dict.fromkeys(paths):
        full = os.path.join(repo, path)
        files = [os.path.relpath(os.path.join(at, n), repo).replace(os.sep, "/") for at, _, names in os.walk(full) for n in names] \
            if os.path.isdir(full) and not os.path.islink(full) else [path]
        for name in files:
            full = os.path.join(repo, name)
            reason = why(name, words_in(full) if os.path.isfile(full) else "") if os.path.lexists(full) else None
            if reason and not why(name):
                reason = why(name, words_in(full), last_text(repo, name))
            if reason:
                out.append({"file": name, "why": reason})
    return out


def refusal(repo, paths):
    hits = found(repo, paths)
    return None if not hits else "%s. Move it out of the project or add it to .gitignore, then run this again" % "; ".join(
        "%s looks like a secret: %s" % (h["file"], h["why"]) for h in hits)


def main(argv=None):
    p = argparse.ArgumentParser(description="Does a file look like a secret?")
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--repo", default=".")
    a = p.parse_args(argv)
    try:
        hits, said = found(a.repo, a.files), refusal(a.repo, a.files)
    except OSError as exc:
        print(json.dumps({"ok": False, "cannot_run": str(exc)}))
        return 2
    print(json.dumps({"ok": not hits, "secret": hits, "plain": said and "Nothing was committed. %s." % said}))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
