# Feature: Check security on the code or the running product

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
A security auditor looks for problems an attacker could really use, in the code or on the running product, against the bar and the "Must never" lines of the feature pages.

## Context
- Who: a security auditor, started fresh, who never saw the build [1] [2].
- Depends on: none.
- Read first: bi-22, the "Must never" lines of the feature pages.
- Out of scope: the review of one change's lines (/review-work).

## Expectation
- What the person sees and enters: a running address, when there is one [1].
- When it is refused:
  - Audit a lens > auditor stopped
- What the product keeps: the auditor's answer, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - With a running address it checks the running product; without, the code [4] (proven by [5]).
  - It runs the security tools the bar names, such as a dependency or secret scanner, when they are installed [6] (proven by [5]).
  - It is given the product model, for its "Must never" lines; one about stored data is a hard rule [7] [8].
  - It checks input, who may do what, data and secrets, dependencies and setup, outside services and, when present, AI features [8].
  - The lens fails on a Critical or High finding not marked potential impact; else it passes [9] (proven by [10]).
- Acceptance criteria:
  - Given an address, when planned, then the lens runs on the running product [4] (proven by [5])
  - Given a confirmed High finding, when judged, then the lens fails [9] (proven by [10])
  - Must never: the lens fails on a finding marked potential impact alone [9] (not proven by a test)
  - Must never: a missing test is reported as a security finding [11] (not proven by a test)
- Example: the dependency scanner the bar names finds a package with a known high weakness; the auditor confirms it is reachable, and the lens fails.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:67-75
- [2] code: garura:core/components/agents/security-auditor.md:17-36
- [3] code: garura:core/components/commands/validate-work/scripts/lens_run.py:55-60
- [4] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:159-161
- [5] test: garura:core/components/commands/validate-work/scripts/test_lens_plan.py:145-149
- [6] code: garura:core/components/agents/security-auditor.md:53-54
- [7] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:162-164
- [8] code: garura:core/components/agents/security-auditor.md:38-51
- [9] code: garura:core/components/commands/validate-work/scripts/verdict.py:75-77
- [10] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:64-70
- [11] code: garura:core/components/agents/security-auditor.md:71-73
