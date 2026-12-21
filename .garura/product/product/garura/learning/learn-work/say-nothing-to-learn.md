# Feature: Say plainly when there is nothing to learn from

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
A run with nothing merged and no run record says so in one sentence, starts no lessons analyst and closes with its record.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Collect what happened in the merged work.
- Out of scope: a run that has something to learn from.

## Expectation
- What the person sees and enters: the plain sentence, and nothing to approve [1] [2].
- When it is refused:
  - Learn from the work > nothing to learn from
- What the product keeps: the collection, marked empty, and the run's record [3] [2].
- What it sends: nothing.
- Rules:
  - Empty means no merged pull request and no run record of the issues collected [3] (proven by [4]).
  - With something merged and no run record, the run goes on and says in one line that what the builders left alone or left open is not there to learn from [5] [6] (proven by [7]).
- Acceptance criteria:
  - Given an issue with no merged pull request and no run record, when collected, then the answer is empty with its sentence [3] (proven by [4])
  - Given an empty collection, when the run starts, then no lessons analyst starts and the run closes with its record [2] (proven by [8])
  - Must never: a lesson is drafted from an empty collection [2] (proven by [8])
  - Must never: an empty collection asks the person anything [2] (not proven by a test)
- Example: Priya types /learn-work #51 before its pull request merged; the reply says nothing was found to learn from for #51.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:40-41
- [2] code: garura:core/components/commands/learn-work/reference/run.yaml:28-45
- [3] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:347-351
- [4] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:205-211
- [5] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:334-336
- [6] person: Q5
- [7] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:136-148
- [8] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:134-140
