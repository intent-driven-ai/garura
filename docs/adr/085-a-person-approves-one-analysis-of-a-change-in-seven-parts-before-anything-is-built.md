# ADR 085 — A Person Approves One Analysis of a Change, in Seven Parts, Before Anything Is Built

**Status:** Accepted — amended in part by [ADR 086](086-the-product-manager-hands-over-a-short-page-of-what-changes-in-the-product-model.md): §1 and §2, for /specify-product
**Date:** 2026-12-29
**Level:** framework
**Decided by:** the product owner, who approved the design and added the seventh part · **Decided in:** #1249 (with #1262)
**Amends:** ADR 078 — §Consequences, the page of `/fix-work` and the last page of `/specify-product` show the analysis in place of a summary and the assumptions that matter most; every fix waits for the yes, and `human.fix-work` is no longer read
**Affects:** `commands/_shared/analysis.py` (new), `stop_page.py`, `handoff.py`, `run_check.py` and `doubt.py` beside it; `/fix-work` and `/specify-product`; the skill `author-change-analysis`, which replaces `author-defect-analysis`; the agents `defect-analyst` and `product-manager`; `docs/standards/command-standard.md` (rule 14); `core/config.yaml`
**ICE impact:** `/fix-work` S8 and S16 change, S23 and S24 are new; `/specify-product` S5, S7, S10 and S18 change, S33 is new. None for the other commands.
**Business intent check:** instance — business intent 38 gains one proof, and one capability, "Analyse a change before it is built". No kind changes.
**Related:** ADR 079, ADR 080, #1130, #1168, #1175, #1233

## Context

Before something was built, a person saw a cause and a list of files, or a summary of the product, and could not judge from it whether the right thing was about to be built. The last page of `/specify-product` took its words from the README and the first three lines of the list of assumptions. In a product that had grown, both speak of its oldest part, so a person who approved the removal of users read about a plugin that reads slides (#1262).

That defect was itself brought in by two repairs of the same page (#1175 and #1130), and nobody had looked at what the one before had wanted. The product owner's words: "Approval should take the analysis from the underlying skill, and its job should be to show and take approval. It should not pick things from readme or assumptions." And on the history: "you also need to look at the code and the commits and issues (using tool) and check at which point was this bug introduced. then the 6 sections are not enough."

## Decision

### 1. One analysis, in seven parts

Expectations, Context, Where it came from, Changes to the intent, The approach, The blast radius, Assumptions, in this order, none limited in size. It opens with what the person approves.

A new requirement has all seven, because it changes what the product promises. A fix is quick: it works from the defect, the code, git and the issues, and has what is wrong and why, where it came from, what will change, the tests, and what the analyst assumed. Any other part stands in it only when that fix needs it (decided on 2026-12-30, after a first version asked for all seven on every fix).

One skill writes it for a fix and for a new requirement, used by the role that does the work already, so no agent is added.

### 2. The page only shows it

A script makes the page from the analysis and refuses one that says anything else. For a requirement it also refuses an analysis that leaves out a page of the model the run changed, names one it did not change, or quotes a rule the model does not hold. The yes is given to those words, and ends when one of them changes.

### 3. Two readers get a part each, cut by a script

The test writer gets what a person could see, the tests that were promised and those that may be rewritten. The builder gets the cause and what may change. Nobody writes these parts, so nothing can stand in them that does not stand in the analysis.

### 4. The history is asked with a tool

`analysis.py history` finds the commits that made a place what it is and reads their issues from the project's tracker. A commit that is not in the history is refused.

### 5. Every fix waits for the yes

The analysis of a fix is always shown to a person, and nothing is built before their yes. A new analysis asks again. No setting turns that off: `human.fix-work` is no longer read (decided on 2026-12-30).

## Consequences

- A person who types `/fix-work` is asked once for each fix. Several findings fixed together are one analysis, one page and one yes.
- `/specify-product` takes longer where there is code, because the product manager reads it. How much longer is not measured.
- The product manager reads commit messages and issues now, as data; before, they were kept from it.
- A command that starts work on an issue (#1233) can use the same analysis: the script knows no command by name but the one it is told.

## Alternatives Considered

- **Repair the summary and the choice of assumptions** — the page would go on guessing what the change was, as it did after two repairs.
- **An agent of its own for the analysis** — it would read everything a second time, and what it learned would have to be handed over.
- **Ask before the model is written, and again after** — two pages for one decision, and the first could not quote the rules, since they are not written yet.
