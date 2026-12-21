# Feature: Keep each auditor apart from the eval and the others

Serves: bi-10, bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
The auditors work at once, each in a fresh context, read-only, and none sees the hidden eval, another auditor's findings or the builder's reasoning.

## Context
- Who: the product starts the auditors; each auditor works alone [1].
- Depends on: none.
- Read first: bi-10, bi-22.
- Out of scope: what each auditor checks.

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Audit a lens > auditor stopped
- What the product keeps: each auditor's answer, with the time it was handed in [2].
- What it sends: nothing.
- Rules:
  - All auditors start in one message and are never woken again; the verdict waits for all of them [1].
  - Each is never given the eval, the issue's evidence, its other working files, its checkpoints, its review, another lens's findings or the builder's reasoning [3] [4] (proven by [5]).
  - Each asks the context for what its role must know and hands its work in itself; an auditor that handed nothing in stops the run from closing [6] [7] (proven by [8]).
  - An auditor that stopped leaves its lens incomplete, and the person is told why [2] (proven by [9]).
- Acceptance criteria:
  - Given a plan with three auditors, when it is written, then no auditor's list of what it gets holds the eval or another lens's answer [3] (proven by [5])
  - Given an auditor that stopped, when the answers are read, then its lens is incomplete [2] (proven by [9])
  - Given an auditor that handed nothing in, when the run is checked, then it cannot close as done [6] [7] (proven by [8])
  - Must never: an auditor is given the hidden eval [4] (proven by [5])
  - Must never: an auditor sees another auditor's findings [4] (proven by [5])
- Example: the security auditor stops because no address was given; security reads incomplete, and speed and accessibility are judged as they came in.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:67-69
- [2] code: garura:core/components/commands/validate-work/scripts/lens_run.py:63-80
- [3] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:115-116
- [4] code: garura:core/components/commands/validate-work/SKILL.md:80-82
- [5] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:153-165
- [6] document: garura:core/components/commands/validate-work/reference/ice.md:59
- [7] code: garura:core/components/commands/validate-work/reference/run.yaml:1-7
- [8] test: garura:core/components/commands/validate-work/scripts/test_run_manifest.py:37-50
- [9] test: garura:core/components/commands/validate-work/scripts/test_lens_run.py:67-74
