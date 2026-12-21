# Feature: Write the approved lessons to the project's context

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
On the person's plain yes a script writes each context lesson where every later issue's lookup finds it; without that yes a lesson only waits as a context update, and nothing ever goes to Phoenix context.

## Context
- Who: the product, a script, on the person's yes [1].
- Depends on: none.
- Read first: Approve the lessons on one page.
- Out of scope: submitting a lesson to Phoenix context (C17).

## Expectation
- What the person sees and enters: in the reply, which pages the project's context now holds, and each lesson that still waits [2].
- When it is refused:
  - Write the lessons > the tool refuses one
- What the product keeps: for each lesson, its context update, the page it goes to, the page it supersedes and whether it was written [3].
- What it sends: nothing.
- Rules:
  - Each lesson becomes one context update of the project's tier, on its shelf, or over the page it supersedes so no twin is added [3] [4] (proven by [5] [6]).
  - The person's yes is recorded on the update as their approval, with their words, and the page is then written [7] (proven by [6]).
  - With the stop off nobody said yes: the update waits for a person and nothing is written [8] (proven by [9]).
  - A lesson already written is not proposed again [3] (proven by [10]).
- Acceptance criteria:
  - Given a plain yes, when written, then a later issue's lookup finds the lesson in the project's context [7] (proven by [6])
  - Given a lesson that supersedes a page, when written, then that page changes and no second page is added [4] (proven by [5])
  - Given lessons that fail their check, when proposed, then nothing is proposed [3] (proven by [11])
  - Must never: a page of the project's context is written without a plain yes [8] (proven by [9] [12])
  - Must never: anything is written to Phoenix context or Garura's own [1] (proven by [12])
- Example: Priya says yes; L1 is written on the project's review shelf, and the next issue's builder finds it.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:83-88
- [2] code: garura:core/components/commands/learn-work/SKILL.md:114-116
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:274-311
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:107-116
- [5] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:211-222
- [6] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:191-209
- [7] code: garura:core/components/commands/learn-work/scripts/lessons.py:262-271
- [8] code: garura:core/components/commands/learn-work/scripts/lessons.py:34-42
- [9] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:172-189
- [10] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:241-248
- [11] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:250-259
- [12] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:224-232
