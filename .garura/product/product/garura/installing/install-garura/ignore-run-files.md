# Feature: Keep each run's own files out of the project's history

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
The install writes the ignore rules that keep each command's working folder, each run's status and each agent's brief out of the project's history, so the next command that wants a clean tree does not stop on them.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what a run records to keep, which stays in the project's history.

## Expectation
- What the person sees and enters: nothing to enter.
- When it is refused: nothing is refused.
- What the product keeps: the ignore rules in Garura's folder [1].
- What it sends: nothing.
- Rules:
  - Ignored: each issue's status and its older names, caches, each command's working folder, the agents' briefs, and a run's decisions with their lines [2].
  - The questions and answers and the lessons of an issue are kept [3] (proven by [4]).
  - Each install writes the rules again, so an older install gains the new folders [5] (proven by [6]).
  - A command that gains a working folder is added to the list [3] (proven by [7]).
- Acceptance criteria:
  - Given an install, when it ends, then each working folder is ignored and the questions and lessons are not [2] (proven by [4])
  - Given an older ignore file, when Garura is upgraded, then it is written again whole [5] (proven by [6])
  - Must never: the questions and answers of an issue are ignored [3] (proven by [4])
  - Must never: a working folder a command names is missing from the list [3] (proven by [7])
- Example: after /design-tech ran, its working folder is ignored, and /shape-work finds a clean tree.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/SKILL.md:60-61
- [2] code: garura:core/components/plays/install-garura/scripts/install.py:228-249
- [3] code: garura:core/components/plays/install-garura/scripts/install.py:207-214
- [4] test: garura:core/components/plays/install-garura/scripts/test_install.py:1152-1177
- [5] code: garura:installer/install.sh:355-359
- [6] test: garura:core/components/plays/install-garura/scripts/test_install.py:1583-1600
- [7] test: garura:core/components/plays/install-garura/scripts/test_install.py:1189-1200
