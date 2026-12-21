# Feature: Set how finished work lands on its base

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team chooses once how a merge lands, squash, merge or rebase, so every landing of the project looks the same.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in [1].
- Depends on: A9.
- Read first: bi-34.
- Out of scope: the merge itself and its rollback plan (C8).

## Expectation
- What the person sees and enters: squash, merge or rebase [1] [2].
- When it is refused: never.
- What the product keeps: the style, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - With no style, a style it does not know, or no settings at all, work lands as a squash [3] [4].
- Acceptance criteria:
  - Given the style rebase, when the settings are read, then the merge style is rebase [3] (proven by [5])
  - Given no settings, when the settings are read, then the merge style is squash [3] (proven by [6])
  - Given the style "octopus", when the settings are read, then the merge style is squash [3] (proven by [7])
  - Must never: a merge lands in a style other than squash, merge or rebase [3] [8] (proven by [7])
  - Must never: a style it does not know stops the merge [3] (proven by [7])
- Example: a team that keeps every commit of a branch sets the style to rebase; /merge-work lands its next pull request that way.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:168-169
- [2] document: garura:README.md:250
- [3] code: garura:core/components/commands/_shared/tracker.py:159-164
- [4] code: garura:core/components/commands/merge-work/scripts/merge_run.py:20-22
- [5] test: garura:core/components/commands/_shared/test_tracker.py:46-54
- [6] test: garura:core/components/commands/_shared/test_tracker.py:58-60
- [7] test: garura:core/components/commands/_shared/test_tracker.py:63-64
- [8] code: garura:core/components/commands/_shared/tracker.py:66
