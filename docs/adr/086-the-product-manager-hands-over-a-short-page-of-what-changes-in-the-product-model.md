# ADR 086 — The Product Manager Hands Over a Short Page of What Changes in the Product Model

**Status:** Accepted — amended in part by [ADR 087](087-the-page-to-approve-says-why-and-shows-every-changed-line-in-the-tree-of-the-product-model.md): §2, what the page holds
**Date:** 2026-12-30
**Level:** framework
**Decided by:** the product owner, who wrote the changes to the product manager's prompt and approved the new text · **Decided in:** #1277
**Amends:** ADR 085 — §1 and §2, for `/specify-product`: a new requirement no longer has an analysis in seven parts, and its page no longer quotes every rule that changed. The analysis of a fix stays as it is
**Affects:** the agents `product-manager` and `defect-analyst`; the skills `author-product-spec` and `author-change-analysis`; `/specify-product`; `/fix-work`, whose analyst starts from the lines of the model a bug breaks; `analysis.py`, `handoff.py`, `stop_page.py` and `places.py` in `commands/_shared/`
**ICE impact:** `/specify-product` S8, S18 and S33 say something new, S2 and S20 change; `/fix-work` S8 changes.
**Business intent check:** instance — business intent 38 and the capability "Analyse a change before it is built" speak of seven parts for a new requirement. Their pages change with the next run of `/specify-product`.
**Related:** ADR 075, ADR 079, ADR 085, #1249, #1262, #1271

## Context

The product owner decided six things about one command. The page to approve had 219 lines. One feature alone took 36 of them, and about 11 of those described how something already worked. Another part asked about something nobody had asked for.

The product owner's words: "a specify product is doing way more thatn its supposed to."

## Decision

### 1. The product manager understands before it writes

It says what is asked first: a new requirement, a bug, an enhancement or something else. Then it looks at the code, then at the product model and the issue, to find why it is needed and what was done before. The questions it met on the way are what an interview starts from.

### 2. It hands over once, and that is the page

A short analysis of what is asked, then what each business intent, capability and feature said and says now, then the questions only the person can settle. It quotes the lines that carry the decision. A script says how many more lines changed or went away on each page, shows in full each "Must never" that went away, and links the page. The yes covers all of them, and ends when one of them changes.

### 3. A bug changes nothing in the product model

The model already says what is right. The lines the bug breaks are kept with the issue, and the analyst of `/fix-work` starts from them.

### 4. What the person gave stays with the issue

It is kept word for word in the issue's `context/sources/`, and the model cites it there. Models that have a `sources/` folder keep it.

## Consequences

- A person reads less, and a page no longer shows every rule in full. The number of lines it does not quote, and the link, take the place of that.
- What was assumed is counted on the page. Each assumption stands in full on the page of the feature that rests on it.
- The page no longer names the tests that a new requirement will rewrite. Whoever plans or builds the work finds them.
- A script keeps what the person gave, under a free name, and keeps no file that looks like it holds a secret.

## Alternatives Considered

- **Keep the seven parts and ask for shorter ones**: the same questions would still be answered for every change, also where nobody needs the answer.
- **Quote nothing and only sum up**: a summary cannot be checked against the model by a script, which is how #1262 happened.
