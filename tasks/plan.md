# Plan: Garura lite, the 11 commands (#1084)

Source: issue #1084 and the product owner's direction of 2026-12-12.
Branch: `feature/1084-garura-lite-eleven-commands`. One branch, one PR, merged to main at the end.

## What we are building

Garura becomes 11 commands, one for each step of the work, each a small skill
with real engineering practice behind it.
Garura's architecture stays underneath every command:

- IDSD: the product model holds business intents and features written as Intent / Context /
  Expectation, with DATA and Actions (the v4 model that won the blind tests).
- Each command has its own `ice.md` (what it must do and never do, with scenarios) and a
  hand-written `SKILL.md` of at most 150 lines, with its practice in worker skills of at most 250. A check confirms the skill still meets its
  `ice.md`. There is no compiler.
- Mechanical work is a script; judgment is a model.
- Sub-agents only where something must stay unseen: the fresh-eyes reviewer, the test writer,
  the reviewers and the verdict. Agents are written as personas with a "never receives" list.
- Context (renamed from memory): one agent, the context-gatherer, gathers the practice pages a run needs
  into the run's folder, and every other part reads those copies (ADR 039, section 3).
- One issue, one branch, one PR. `shape-work` finds or creates the issue; the detail lives in
  `tasks/plan.md` and `tasks/todo.md`, kept current as the work is done.
- Every decision cites what it rests on. Human-in-the-loop is a setting.

The heavier product-management version is removed. Git keeps it.

## The 11 commands

| Step of doneness | Command |
|---|---|
| 1 Requirement scoped | `specify-product` |
| 2 UX designed | `design-ux` |
| 3 Technical design (+ quality bar, ADRs) | `design-tech` |
| 4 Stories ready | `shape-work` |
| 5 Developed and unit-tested | `build-work` |
| bugs, any time | `fix-work` |
| 6 Reviewed | `review-work` |
| 6 Merged | `merge-work` |
| 9 Validated (QA, performance, accessibility, security lenses) | `validate-work` |
| 7, 10 Knowledge updated, UAT recorded | `learn-work` |
| any time | `view-work` |

Deploy and release are parked.

## Decisions taken without asking (recorded in ADRs)

- Every audit question from the planning session takes the proposed answer; the reference command set's design is
  the default and Garura's additions are kept where the tests backed them.
- Garura's own `.garura/` data (its product model and plans) stays; only components go.
- `install-garura` and `uninstall-garura` stay as admin tools, not commands.
- Nothing is written to the `phoenix-memory` repo; promoting the new context there is owed.
- Jira: no adapter in this change (it needs a Jira site and a person's yes for every write).

## Tests (the bar: meet or come close to the reference command set)

- `specify-product`, `design-ux`, `design-tech`, `shape-work`: blind judging against the reference
  command set's matching command on the clinic and tax briefs (`docs/evals/bakeoff/`).
- `build-work`: hidden acceptance tests (38 clinic tests, plus a tax suite) against the reference set's
  `/build auto`: pass rate, cost, time.
- `fix-work`: planted bugs with hidden tests, against the reference set's `/test`.
- `review-work`, `validate-work`: planted defects; how many each finds, against the reference set's `/review`,
  `/a11y` and `/webperf`.
- `merge-work`, `learn-work`, `view-work`: scenario checks in a scratch repo.
- End to end: need to merged code on both briefs, next to the reference set.

## Checkpoints

After tasks 3, 6, 9, 12 and 16 the work is checked (tests, linters, the issue's checklist) before
it goes on.
