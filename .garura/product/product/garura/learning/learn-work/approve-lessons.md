# Feature: Approve the lessons on one page

Serves: bi-23, bi-24   ·   Stage: proposed

## Intent
The person sees, on one page and in full, what their yes writes where, and only a plain yes lets anything be written.

## Context
- Who: the person who typed /learn-work, by their typed reply [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the sign-off's own words, which only the person gives.

## Expectation
- What the person sees and enters: what the yes writes where, the lessons by place, the sign-off as it would be posted, what is owed, what QA did not check, each open question with its proposed answer, and links; they type yes, or what to change [1] [2].
- When it is refused:
  - Approve the lessons > not a plain yes
- What the product keeps: the person's words as typed, who and when, or that the stop was skipped [3] [4].
- What it sends: nothing.
- Rules:
  - A script makes the page, shown exactly as it is; every line stands on it whole, and the yes writes nothing it does not show [12] [5] (proven by [13]).
  - A run picked up again after its lessons were judged goes on to this page, and no agent makes them again [12] (proven by [14]).
  - Words that change a lesson go to the lessons analyst, and the page is made again [8].
  - With the stop off nobody is asked [9].
- Acceptance criteria:
  - Given lessons, an owed finding and a question, when the page is made, then it holds all of them [2] (proven by [6])
  - Given "sounds good" or "whatever you think", when the stop is on, then nothing is written [1] (proven by [7])
  - Given the stop off, when the run goes on, then the skip is recorded [9] (proven by [7])
  - Must never: anything is written to the project's context before a plain yes while the stop is on [10] (proven by [11])
  - Must never: the page is reworded before it is shown [1] (proven by [6])
- Example: the page lists L1 to the project's context; Priya types "yes".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/learn-work/SKILL.md:72-87
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:55-58
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:333-339
- [4] document: garura:core/components/commands/learn-work/reference/ice.md:44
- [5] code: garura:core/components/commands/learn-work/scripts/lessons.py:1316-1325
- [6] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:274-288
- [7] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:222-228
- [8] code: garura:core/components/skills/author-lessons/SKILL.md:139-142
- [9] code: garura:core/components/commands/learn-work/scripts/lessons.py:321-323
- [10] code: garura:core/components/commands/learn-work/scripts/lessons.py:346-357
- [11] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:540-545
- [12] person: statement-2026-12-28.md:2-9
- [13] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:652-663
- [14] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:709-726
