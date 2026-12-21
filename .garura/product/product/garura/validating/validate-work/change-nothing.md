# Feature: Leave the work as it was found

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
A run changes no code, test, eval, product model, screens or design, and a change it finds at its end stops it.

## Context
- Who: the product [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the issue's own folder, where the run writes its records.

## Expectation
- What the person sees and enters: each file that changed, when one did [2].
- When it is refused:
  - Close the run > a file changed
- What the product keeps: the commit and the state of the tree at the start, to compare at the end [1].
- What it sends: nothing.
- Rules:
  - At the end, the commit and every file outside the issue's folder must be as at the start [2].
  - A change found is never undone by hand; the run names it and stops [2].
  - The eval and the project's own tests run on fresh copies, never in the project [3] [4] (proven by [5] [6]).
  - An auditor writes a tool's output only to a folder outside the project [7].
- Acceptance criteria:
  - Given a scenario that writes a file, when the eval runs, then the project holds no new file [3] (proven by [5])
  - Given the project's own suite writes a file, when it runs, then the project is as it was [4] (proven by [6])
  - Must never: a run ends as done after a file of the code, the eval, the model, the screens or the design changed [8] [2] (not proven by a test)
  - Must never: the run undoes a change it found [2] (not proven by a test)
- Example: an auditor's tool leaves a report in the project; the run names that file and stops.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:30-31
- [2] code: garura:core/components/commands/validate-work/SKILL.md:113-114
- [3] code: garura:core/components/commands/validate-work/scripts/run_eval.py:299-313
- [4] code: garura:core/components/commands/validate-work/scripts/own_tests.py:49-57
- [5] test: garura:core/components/commands/validate-work/scripts/test_run_eval.py:218-223
- [6] test: garura:core/components/commands/validate-work/scripts/test_own_tests.py:33-42
- [7] code: garura:core/components/commands/validate-work/reference/audit-request.md:1-2
- [8] document: garura:core/components/commands/validate-work/reference/ice.md:27
