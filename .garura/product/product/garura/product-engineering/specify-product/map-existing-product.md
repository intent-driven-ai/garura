# Feature: Map what an existing product does

Serves: bi-38   ·   Stage: confirmed - 2026-12-21

## Intent
Before any page is written, the owner approves a map of what a user or another system can reach today, each entry citing its code.

## Context
- Who: a product owner, naming the repositories and documents to read [1].
- Depends on: none.
- Read first: bi-3.
- Out of scope: writing each capability, its own feature.

## Expectation
- What the person sees and enters: one page: each capability in their words, who it is for, its ways in and tests, what was left out and why, and a link to the whole map [2]. They type yes, "leave out" a capability, or what is wrong [1].
- When it is refused:
  - Map a product that exists > the check still fails after its one round of fixes
  - Answer a page > a capability the map does not hold
- What the product keeps: the map, with the commit read of each repository; the owner's words, who and when [3] [4].
- What it sends: nothing.
- Rules:
  - A way in is a screen, route, interface, event, timed job, command, public function or pipeline input; a call between services is evidence, never a capability [4].
  - A capability that spans services is one entry that cites each [4].
- Acceptance criteria:
  - Given a map that holds its shape, when it is checked, then it is drawn in full and counts the tests of each capability [4] (proven by [5])
  - Given an entry whose way in is a call between services, when it is checked, then it is refused [4] (proven by [6])
  - Given a map whose page the page check refuses, when that happens first, then the map goes back to an author once [7] (proven by [8])
  - Must never: a feature page is written before the owner approves the map [7] (proven by [9])
  - Must never: one capability stands as two entries [4] (proven by [10])
- Example: a shop's checkout and its payment job are one capability, placing an order, citing both.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:61-82
- [2] code: garura:core/components/commands/specify-product/scripts/from_code.py:510-548
- [3] code: garura:core/components/commands/specify-product/scripts/from_code.py:1001-1010
- [4] code: garura:core/components/commands/specify-product/scripts/from_code.py:446-507
- [5] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:416-422
- [6] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:430-435
- [7] code: garura:core/components/commands/specify-product/scripts/from_code.py:881-907
- [8] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:757-777
- [9] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:503-528
- [10] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:446-451
