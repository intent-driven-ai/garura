# Feature: Draft a decision record for a hard-to-undo choice

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
After the person's yes, a new lessons analyst drafts one decision record for each lesson that names a hard-to-undo choice, and every record stays proposed until a person accepts it.

## Context
- Who: a new lessons analyst, started fresh for this job [1].
- Depends on: none.
- Read first: Approve the lessons on one page.
- Out of scope: accepting a record, which is the person's act (C3).

## Expectation
- What the person sees and enters: in the reply, each record that waits for them [2].
- When it is refused: never.
- What the product keeps: each decision record, proposed, in the project's folder of decision records, and the list of them for the run [3].
- What it sends: nothing.
- Rules:
  - The brief of each record comes from its lesson: the decision, the reasons, the alternatives and what it affects [4] [5].
  - With no lesson for a decision record, nobody starts [3].
  - Every record waits for a person's yes [6] [7].
- Acceptance criteria:
  - Given a lesson for a decision record and the person's yes, when the records are drafted, then one record is there, proposed [3] (proven by [8])
  - Given no lesson for a decision record, when the step runs, then no agent starts [3] (not proven by a test)
  - Must never: a record is written before the person's yes [1] [9] (proven by [8])
  - Must never: a record is marked accepted [7] (proven by [8])
- Example: L3 names the choice of one clock for every visit; after the yes, record 001 is drafted, proposed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:92-94
- [2] code: garura:core/components/commands/learn-work/SKILL.md:114-116
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:615-640
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:609-612
- [5] code: garura:core/components/commands/learn-work/scripts/lessons.py:173-179
- [6] person: Q6
- [7] code: garura:core/components/commands/learn-work/SKILL.md:132
- [8] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:155-163
- [9] document: garura:core/components/commands/learn-work/reference/ice.md:48
