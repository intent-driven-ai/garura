#!/usr/bin/env python3
"""The copy a command works in, and the person's yes to the line that sets a new one up (where.py, #1206).

    open_copy(place, branch, typed)    the Place with its copy; where.NeedsYes while the set-up line waits for the person

The yes is an explicit one, typed after the line was shown, as the session record holds it. With no record to read there is no yes this
way, and the person gives it at a terminal.

Python 3, standard library only. Not run on its own.
"""
import where


def said_yes(typed, ask):
    import run_check
    import session_reads
    said = run_check.words_of(typed)
    if not said:
        return False
    place = ask.place
    session = session_reads.Session([session_reads.current_session(None, place.home)], place.home, since=where.asked_at(place))
    if not session.found:
        raise where.Stop("this session's record cannot be read, so the yes cannot be seen. Say it at a terminal, in the home: "
                         "python3 .claude/skills/_shared/where.py allow-setup --issue-dir %s --code %s" % (place.issue_dir, place.repository))
    if said not in [run_check.words_of(t) for t in session.typed()] or not where.says_yes(said):
        return False
    where.allow_setup(place)
    return True


def open_copy(place, branch, typed=""):
    was_asked = where.asked_at(place)  # before this call asks again
    try:
        return where.open_copy(place, branch)
    except where.NeedsYes as ask:
        if not typed or not was_asked or not said_yes(typed, ask):
            raise
        return where.open_copy(place, branch)
