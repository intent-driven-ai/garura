#!/usr/bin/env python3
"""
finder.py — the finder: a request goes in, the sections that fit it come out.

This is the one seam between the context tool and the logic that finds (#1108, principle 13). The finder has two
homes, and one setting, `finder`, says which is used:

  local                 the logic runs on this machine, over the context folders (local_finder.py)
  an http(s) address    the logic runs on a server, behind an API. Not built yet: it says so, plainly

Both answer the same questions, and nothing above this file knows which one answered:

  offers()              the kinds of context held and the subjects of each
  find(request)         request: {issue, role, work, project, want: [kind], questions: [text]}
                        answer: {rules, sections, conflicts, choices, unanswered, missing_facts, notes, cost}
                        a rule: {rule, when, do, because, how, decides, points_to, source}, a rule that says what to decide first for a role that plans; `led_by` of a section or an option holds the places in this
                        list of the rules that led to it
                        a section: {subject, heading, text, kind, source, follows, only_if, disputed, led_by}; its text is as it was written
                        a choice: {question, decides, options: [{option, fits, does_not_fit, kind, source, follows, led_by}]}, where
                        question is its number in the request, 0 for the work itself
                        `source` is for the audit only: {tier, path, version, start, end, quote}
  source_text(source)   the lines a source names, as they are now, or None when they are gone; still_says(source)
                        whether it still holds the statement; title_of(source) its subject
  prepare(if_new)       what can be worked out before any request, once for each version of the context

Standard library only.
"""

from pull import Refusal


class ApiFinder:
    """The home that comes later. It answers nothing, and says so."""

    def __init__(self, address):
        self.address = address

    def _not_built(self, *_, **__):
        raise Refusal("finder_not_built", f"The setting `finder` names an address, {self.address}, but the finder behind "
                      "an API is not built yet, so nobody looked. Set `finder` to local.")

    offers = find = source_text = still_says = title_of = prepare = _not_built


def make(engine):
    """The finder the settings name."""
    home = engine.s["finder"]
    if home == "local":
        from local_finder import LocalFinder
        return LocalFinder(engine)
    if home.startswith(("http://", "https://")):
        return ApiFinder(home)
    raise Refusal("settings_missing", f"The setting `finder` is {home!r}: it is `local` or the address of an API.")
