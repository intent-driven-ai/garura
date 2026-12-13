#!/usr/bin/env python3
"""How long each thing a person must read may be, and the one way to say it is too long.

A limit is a number of words, counted as `wc -w` counts them: every run of characters between
spaces. Over the limit is a warning. Over 1.25 times the limit is an error. The page of a stop is
the exception: it is one page, so its limit is hard.

    judge("flow page", "flows/book.md", text, errors, warnings, "[size] ")

adds at most one line, to `errors` or to `warnings`. The checks of specify-product, design-ux,
design-tech and shape-work import it. Python 3, standard library only.
"""

LIMITS = {
    "stop page": 600,          # what a person reads before they answer a stop
    "feature page": 350,       # one thing a person does
    "flow page": 400,          # one journey on screen
    "design-system page": 450,
    "screens page": 900,       # every screen no flow page covers, a few lines each
    "assumption": 35,          # one line, its basis included
    "open question": 110,      # question, proposed answer, what it rests on, why, example
    "settled question": 40,    # one line: the question, the answer, when, the assumption
    "task": 110,               # one task block of the plan, the set-up task left out
    "ADR": 350,
    "DESIGN.md": 3000,         # the whole technical design
    "capability page": 500,    # its rules, boundary and Actions table
}
HARD = {"stop page"}
INSTEAD = {
    "stop page": "keep what the person decides and link to the rest",
    "feature page": "leave each refusal's message in the Actions table, say a rule of the whole capability "
                    "once on its page, and split a page that holds two things a person does",
    "flow page": "name the refusal's Actions row, say what every screen shares once in DESIGN-SYSTEM.md, "
                 "and split a flow that holds two journeys",
    "design-system page": "keep the tokens and the shared states; a table holds them shorter than prose",
    "screens page": "a row for each screen; what two screens share is said once above the table",
    "assumption": "one line and its basis; split it when it holds two assumptions",
    "open question": "one thing to decide, one sentence for each part",
    "settled question": "one line: the question, the answer, the date and the assumption; git keeps the rest",
    "task": "point to the feature page, the flow and the section of the design; never repeat them",
    "ADR": "the decision, its reasons and why each alternative lost",
    "DESIGN.md": "one table row for each interface and choice, and link to the ADRs and the product pages",
    "capability page": "the rules, the boundary and the Actions table; what one action does is on its feature page",
}


def count(text):
    return len((text or "").split())


def judge(kind, name, text, errors, warnings, tag=""):
    """Add one line when the text is too long; return its number of words."""
    n, limit = count(text), LIMITS[kind]
    if n <= limit:
        return n
    line = "%s%s is %d words; %s %s is at most %d: %s" % (
        tag, name, n, "an" if kind[0] in "aeioA" else "a", kind, limit, INSTEAD[kind])
    (errors if kind in HARD or n > limit * 1.25 else warnings).append(line)
    return n
