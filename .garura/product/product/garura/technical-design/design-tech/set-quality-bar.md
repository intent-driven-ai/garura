# Feature: Set the quality bar

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
The project gets one quality bar, each enforced number backed by a real tool and the exact command that gives the verdict, and a bar already there is followed and left alone.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-8; Choose the stack.
- Out of scope: installing a tool; running the bar, which later steps do.

## Expectation
- What the person sees and enters: the floor that always holds; the enforced rows, each with its rule, why this number, the command and where it runs; what is measured and not yet enforced, with today's value and its direction; the exceptions, each with an owner and an expiry date. At most four questions come back, each with a guess and a default [1].
- When it is refused:
  - Set the quality bar > a bar is already there
- What the product keeps: the quality bar, with what to set up [1].
- What it sends: nothing.
- Rules:
  - What the repository has is read before anything is asked, and at least one enforced check comes from outside its own tests [1].
  - Every outside check runs on the change since the base branch, never on the whole history [2].
  - An exception expires after 90 days by default, never later than a year; its owner is a role [1].
  - The enforced rows are what later steps run when they build and check the work [3].
- Acceptance criteria:
  - Given an enforced row with no command, when the check runs, then it fails [4] (proven by [5])
  - Given an exception with no owner or expiry date, when the check runs, then it fails [4] (proven by [5])
  - Given a secret scan of the whole history, when the check runs, then it fails, and one of the change passes [2] (proven by [6])
  - Must never: a bar that is there is rewritten when nobody asked [1] (not proven by a test)
  - Must never: a number stands with no reason beside it [1] (not proven by a test)
- Example: the bar enforces the project's tests, adds a dependency scan of the change, and holds coverage at today's 62%.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-quality-floor/SKILL.md:27-166
- [2] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:80-89
- [3] code: garura:core/components/commands/_shared/constraints.py:1-6
- [4] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:479-506
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:461-476
- [6] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:477-494
