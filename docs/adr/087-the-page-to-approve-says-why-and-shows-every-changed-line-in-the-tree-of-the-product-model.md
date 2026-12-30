# ADR 087 — The Page to Approve Says Why, and Shows Every Changed Line in the Tree of the Product Model

**Status:** Accepted
**Date:** 2026-12-30
**Level:** framework
**Decided by:** the product owner, who said yes to the design with its four answers · **Decided in:** #1282
**Amends:** ADR 086 — §2: the page no longer quotes the lines that carry the decision and counts the others, no longer sorts them under three headings, and no longer counts what was assumed
**Affects:** the agent `product-manager`; the skill `author-product-spec`; `/specify-product`; `model_tree.py`, `analysis.py`, `handoff.py` and `stop_page.py` in `commands/_shared/`. The page of `/fix-work` and the pages of a model written from code stay as they are
**ICE impact:** `/specify-product` S1, S12, S18 and S33 say something new.
**Business intent check:** instance — business intent 38, "Agree what the product must do".
**Related:** ADR 085, ADR 086, #1271, #1277, #1280

## Context

The product owner could not decide on the page of #1271. It told them what had changed since they last looked, and not why the change was needed. It listed the changes under three headings, so nobody saw which feature belongs to which capability. It counted 84 lines without showing them, and four things were assumed, of which it gave only the number.

The product owner's words: "what you should show is why is this needed; and if you cant find that out, then call it so", and "you are not supposed to take guesses".

## Decision

### 1. The page says why, from a source

The product manager names the source of the reason and quotes its words. A script checks that the source holds them. When no source gives a reason, the page says "Nothing says why this is needed."

### 2. A script finds every changed line and shows it in one tree

It compares the model as it was when the run started with the model as it is. Each line stands under its business intent, its capability and its feature, as it was and as it is. A part that serves several intents stands once, under the first. Lines of any other page stand below the tree. What was and what is gone is red. A long line is cut to the words that changed.

### 3. Nothing new is assumed

The check refuses a new assumption, from a brief and from code. What no source says, and changes what gets built, is a question. An assumption from before stays until a change reaches it: then a source backs it, the person is asked, or it goes.

### 4. A page that is shown again marks what changed

The person's words stand once above the tree. Each line that is not as they saw it is marked "after your correction", and a change that was undone "taken back".

## Consequences

- The page is longer when a change is large, and the yes covers only what the person could read.
- The product manager can leave no line out, and has no list of changes to keep right. A line it rewords for its looks stands on the page too.
- A person gets more questions.
- The reason is only as good as its source: the script checks the words, not whether they are a good reason. The person reads both.

## Alternatives Considered

- **Keep a short page and count the other lines**: the person approves lines they did not read.
- **Let the product manager pick and place the lines**: it left some out, and a check then had to find that.
- **Turn the old assumptions into questions at once**: the person would answer 91 questions that no work needs now.
