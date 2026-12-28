# Feature: Write the model from a brief

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
A product owner's brief becomes a product model they recognise as what they asked, with no page saying how to build it.

## Context
- Who: a product owner, or someone acting for one, at the keyboard [1].
- Depends on: none.
- Read first: bi-1, the capability's rules.
- Out of scope: interviewing, refining and changing, each its own feature.

## Expectation
- What the person sees and enters: a brief, a document or plain words; typed words are kept word for word [2].
- When it is refused:
  - Specify a product > the check still fails after its one round of fixes
- What the product keeps: each source byte for byte; intents, domains, capabilities, features, DATA, assumptions and questions, all proposed [3] [4].
- What it sends: nothing until the last page.
- Rules:
  - A feature no source asks for goes under "Not asked for, may be needed" in the README [4] [5].
  - An assumption never narrows, widens, time-limits or adds an exception to a stated rule: that is a question [4] [5].
- Acceptance criteria:
  - Given a brief, when the model is written, then it holds intents, features with Intent, Context and Expectation, DATA and an Actions table [5] (proven by [6])
  - Given a citation past the end of its source, when the check runs, then it fails [5] (proven by [7])
  - Given an assumption that time-limits a stated rule, when the check runs, then it warns [5] (proven by [8])
  - Must never: a page names a technology, a framework, a vendor or a database [5] (proven by [9])
  - Must never: a proposed answer stands with nothing it rests on [5] (proven by [10])
- Example: a clinic owner types two paragraphs on booking; the cancellation limit cites the brief's line that states it.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] document: garura:core/components/commands/specify-product/reference/ice.md:23
- [2] code: garura:core/components/commands/specify-product/SKILL.md:30-33
- [3] code: garura:core/components/skills/author-product-spec/SKILL.md:59-62
- [4] code: garura:core/components/commands/specify-product/reference/run.yaml:10-14
- [5] code: garura:core/components/commands/specify-product/scripts/check_product_model.py:17-55
- [6] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:198-202
- [7] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:433-435
- [8] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:475-478
- [9] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:416-423
- [10] test: garura:core/components/commands/specify-product/scripts/test_check_product_model.py:512-515
