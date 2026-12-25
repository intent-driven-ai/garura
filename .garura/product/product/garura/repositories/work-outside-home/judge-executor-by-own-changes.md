# Feature: Judge an executor by its own changes

Recommended: R88, from the person

Serves: bi-37   ·   Stage: confirmed - 2026-12-24

## Intent
Each run is judged only by its own changes, so nobody is blamed for another's work [1].

## Context
- Who: the product, checking a developer's run (A10) [2].
- Depends on: A10, A39, A41, A46, A47, Q46.
- Read first: the capability's rules; fn-give-executor-own-copy.
- Out of scope: whether the changes are good (/review-work).

## Expectation
- What the person sees and enters: only the files of a change that is not the work's [3].
- When it is refused:
  - Check an executor's changes > changes this work did not make
  - Commit to the team's code > it holds Garura's files
- What the product keeps: a run's uncommitted changes (DATA.md) [4].
- What it sends: a line for each change in the home its agents did not make, also by hand: named, not blamed [2].
- Rules:
  - In the code, a check reads only the executor's own copy [2].
  - In the home, a run answers for its own records in the issue's folder and what its agents wrote [2] (A46).
  - What one issue's executors share, such as the plan, is only added to or ticked, one writer at a time (A46).
  - A run commits only its own records, on the home's current branch; a home with no git keeps files (A47).
  - One run at a time changes a product's model [2] (Q46).
  - With the code apart, the install lets background sessions write in the home: one line in the coding tool's settings, said, not asked, the one exception to fn-lay-guardrails [2] (A41).
- Acceptance criteria:
  - Given two executors, of one issue or two, when one is checked, then its result leaves out the other's changes and records [1] (A46)
  - Given another run or a person wrote in the home, when this run is checked, then it passes, naming that change [2]
  - Given a file in the copy this work did not change, when checked, then the run stops and names it [3]
  - Must never: a run fails for another executor's change [1] [2]
  - Must never: a Garura file is in the team's code history [5]
- Example: PAY-130's run writes notes in the home while PAY-123 is fixed; PAY-123's check names them and passes.

## Sources
- [1] document: design-2026-12-24-code-apart.md:9
- [2] document: design-2026-12-24-code-apart.md:74-77
- [3] document: design-2026-12-24-code-apart.md:71
- [4] document: design-2026-12-24-code-apart.md:36
- [5] document: design-2026-12-24-code-apart.md:86-102
