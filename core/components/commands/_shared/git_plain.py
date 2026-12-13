#!/usr/bin/env python3
"""How Garura's scripts ask git for names: each name as it is, and each file of a diff as a/<name> b/<name>.

PLAIN goes between `git` and the verb of a diff that is read line by line. Without it git writes a name with any
letter outside ASCII in quotes and numbers, and a person's own settings (diff.noprefix) change how a diff names
its files, so a script would not see the file at all. A list of names is read with -z, through names().

Python 3, standard library only. Not run on its own.
"""

PLAIN = ("-c", "core.quotePath=false", "-c", "diff.noprefix=false", "-c", "diff.mnemonicPrefix=false")


def names(text):
    """The names in the answer of a git command that was asked with -z."""
    return [n for n in (text or "").split("\0") if n.strip()]


def pairs(text):
    """[(state, name)] in the answer of `git diff --name-status --no-renames -z`."""
    parts = names(text)
    return list(zip(parts[::2], parts[1::2]))
