#!/usr/bin/env python3
"""
finder.py — the finder: a request goes in, the sections that fit it come out.

This is the one seam between the context tool and the logic that finds (#1108, principle 13). The finder has two
homes, and one setting, `finder`, says which is used:

  local                 the logic runs on this machine, over the context folders (local_finder.py)
  an http(s) address    the logic runs on a server, behind an API. Not built yet: it says so, plainly

Both answer the same questions, and nothing above this file knows which one answered:

  offers()              the kinds of context held and the subjects of each
  find(request)         request: {issue, role, work, project, want: [kind], questions: [text], search: full, shortlist or quick, topics: [text], facts: {technology, industry, region, size}}
                        answer: {rules, sections, conflicts, choices, unanswered, missing_facts, notes, cost}, and degraded: {from, reason} when the model
                        could not run and the quick search answered instead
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

SEARCHES = {  # what a caller is told of each (offers); a name says what it gives and not how it is built
    "full": "A model looks over everything that is held and picks what this work needs, also what your words do not name. It answers in some seconds and costs about "
            "one cent, and eight for the first one in an hour.",
    "shortlist": "A search by words first makes a short list from your work, your questions and your topics; then a model picks from that list. It leaves out what is for another "
                 "technology, region or industry, and says so. Name your topics: what no word leads to is not on the list. It takes as long as full and costs two to three cents, also when "
                 "the context grows: it is for a context that is too large to look over whole.",
    "quick": "The first sections of that short list, the best first, in less than a second and for nothing. No model judges whether they hold for this work or answer a question, so you "
             "judge that yourself. Good for one clear subject that you can name.",
}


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
