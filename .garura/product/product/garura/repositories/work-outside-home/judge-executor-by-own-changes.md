# Feature: Judge an executor by its own changes

Recommended: R83, from the person

Serves: bi-36   ·   Stage: confirmed - 2026-12-24

## Intent
Each run is judged only by its own changes, so nobody is blamed for another's work [1].

## Context
- Who: the product, checking a developer's run (A10) [2].
- Depends on: A10, A14, A16, A21, A22, Q28.
- Read first: the capability's rules; fn-give-executor-own-copy.
- Out of scope: whether the changes are good (/review-work).

## Expectation
- What the person sees and enters: only the files of a change that is not the work's [3].
- When it is refused:
  - Check an executor's changes > changes this work did not make
  - Commit to the team's code > it holds Garura's files
- What the product keeps: the changes a run left uncommitted (DATA.md) [4].
- What it sends: a line for each change in the home its agents did not make, also by hand: named, not blamed [2].
- Rules:
  - In the code, each check looks only at the executor's own copy [2].
  - In the home, a run answers for its own records in the issue's folder and what its agents wrote [2] (A21).
  - What executors of one issue share, such as the plan, is only added to or ticked, one writer at a time (A21).
  - A run commits only its own records, on the branch the home is on; a home with no git keeps files (A22).
  - One run at a time changes a product's model [2] (Q28).
  - With the code apart, the install lets background sessions write in the home: one line in the coding tool's settings, said, not asked, the one exception to fn-lay-guardrails [2] (A16).
- Acceptance criteria:
  - Given two executors, of one issue or of two, when one is checked, then the other's changes and records are not in its result [1] (A21)
  - Given another run or a person wrote in the home, when this run is checked, then that change is named and the run passes [2]
  - Given a file in the copy this work did not change, when checked, then the run stops and names it [3]
  - Must never: a run fails for what another executor changed [1] [2]
  - Must never: a file of Garura is in the history of the team's code [5]
- Example: PAY-130's run writes notes in the home while PAY-123 is fixed; PAY-123's check names them and passes.

## Sources
- [1] document: design-2026-12-24-code-apart.md:9
- [2] document: design-2026-12-24-code-apart.md:74-77
- [3] document: design-2026-12-24-code-apart.md:71
- [4] document: design-2026-12-24-code-apart.md:36
- [5] document: design-2026-12-24-code-apart.md:86-102
