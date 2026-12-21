# Feature: Approve the lessons on one page

Serves: bi-23, bi-24   ·   Stage: confirmed - 2026-12-21

## Intent
The person sees, on one page of at most 600 words, what their yes writes where, and only a plain yes lets anything be written.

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
  - A script makes the page, shown exactly as it is; lessons that do not fit are named [1] [5] (proven by [6]).
  - "Sounds good" or "whatever you think" is no yes [1] (proven by [7]).
  - Words that change a lesson go to the lessons analyst, and the page is made again [8].
  - With the stop off nobody is asked, and the skip is recorded [9] (proven by [7]).
- Acceptance criteria:
  - Given lessons, an owed finding and a question, when the page is made, then it holds them in at most 600 words [2] (proven by [6])
  - Given "sounds good", when the stop is on, then nothing is written [1] (proven by [7])
  - Given the stop off, when the run goes on, then the skip is recorded [9] (proven by [7])
  - Must never: anything is written to the project's context before a plain yes while the stop is on [10] (proven by [11])
  - Must never: the page is reworded before it is shown [1] (proven by [6])
- Example: the page lists L1 to the project's context and one changelog line; Priya types "yes".

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:65-79
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:48-51
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:205-211
- [4] document: garura:core/components/commands/learn-work/reference/ice.md:51
- [5] code: garura:core/components/commands/learn-work/scripts/lessons.py:597-606
- [6] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:142-153
- [7] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:120-126
- [8] code: garura:core/components/skills/author-lessons/SKILL.md:123-126
- [9] code: garura:core/components/commands/learn-work/scripts/lessons.py:196-198
- [10] code: garura:core/components/commands/learn-work/scripts/lessons.py:214-225
- [11] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:234-239
