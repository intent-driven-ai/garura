# Feature: Append the changelog, never rewrite it

Serves: bi-23   ·   Stage: proposed

## Intent
Each changelog lesson becomes one line under its part of the unreleased changes, and a script proves no earlier line changed or went.

## Context
- Who: the product, a script, after the person's yes [1].
- Depends on: none.
- Read first: Approve the lessons on one page.
- Out of scope: releasing a version.

## Expectation
- What the person sees and enters: what the changelog now says [2].
- When it is refused:
  - Append the changelog > a rewrite
  - Append the changelog > changed since
  - Append the changelog > deleted
- What the product keeps: the changelog lines added, and those already there [3].
- What it sends: nothing.
- Rules:
  - The style is Keep a Changelog: each line "- <text> (<ref>)" under Added, Changed, Deprecated, Removed, Fixed or Security, inside the Unreleased part [3] [4].
  - A missing changelog is started with its header, save in a code repository [15]; a missing Unreleased part goes above the first version; a missing section goes in the standard order [3] (proven by [5] [6]).
  - A line already under Unreleased is skipped and named [3] (proven by [7]).
  - The file keeps its own line endings [8] (proven by [9]).
  - When either step refuses, the run stops and names the line; nobody edits the changelog by hand to make it pass [1].
- Acceptance criteria:
  - Given a changelog with released versions, when a line is added, then every old line is still there, in order [3] (proven by [10])
  - Given an added line, when verified against the last commit, then only lines were added [11] (proven by [12])
  - Given a line there, when added again, then it is skipped [3] (proven by [7])
  - Must never: an existing line is changed or removed [3] (proven by [13])
  - Must never: a trial run writes the file [3] (proven by [14])
  - Must never: a line is written in a code repository that keeps no changelog [15] (not proven by a test)
- Example: L4: "- Patients book a free time by themselves. (#42)".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:89-91
- [2] code: garura:core/components/commands/learn-work/SKILL.md:114-116
- [3] code: garura:core/components/commands/merge-work/scripts/changelog.py:22-27
- [4] document: garura:core/components/commands/learn-work/reference/ice.md:17
- [5] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:39-45
- [6] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:59-63
- [7] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:65-69
- [8] code: garura:core/components/commands/merge-work/scripts/changelog.py:122-134
- [9] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:124-136
- [10] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:47-57
- [11] code: garura:core/components/commands/merge-work/scripts/changelog.py:326-338
- [12] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:96-116
- [13] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:75-79
- [14] test: garura:core/components/commands/merge-work/scripts/test_changelog.py:118-121
- [15] person: statement-2026-12-25.md:19
