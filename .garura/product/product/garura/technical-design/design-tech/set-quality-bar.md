# Feature: Set the quality bar

Serves: bi-40   ·   Stage: confirmed - 2026-12-28

## Intent
The project gets one quality bar, each enforced number backed by a real tool and the exact command that gives the verdict, and a bar already there is followed and left alone [1].

## Context
- Who: the product, as the tech lead [2].
- Depends on: none.
- Read first: bi-40; Design how the product is built.
- Out of scope: installing a tool; running the bar, which later steps do.

## Expectation
- What the person sees and enters: the floor that always holds; the enforced rows, each with its rule, why this number, the command and where it runs; what is measured and not yet enforced, with today's value and its direction; the exceptions, each with an owner and an expiry date. At most four questions come back, each with a guess and a default [2].
- When it is refused:
  - Set the quality bar > a bar is already there
- What the product keeps: the quality bar, with what to set up [2].
- What it sends: nothing.
- Rules:
  - What the repository has is read before anything is asked, and at least one enforced check comes from outside its own tests [2].
  - Every outside check runs on the change since the base branch, never on the whole history [3].
  - An exception expires after 90 days by default, never later than a year; its owner is a role [2].
  - The enforced rows are what later steps run when they build and check the work [4].
- Acceptance criteria:
  - Given an enforced row with no command, when the check runs, then it fails [5] (proven by [6])
  - Given an exception with no owner or expiry date, when the check runs, then it fails [5] (proven by [6])
  - Given a secret scan of the whole history, when the check runs, then it fails, and one of the change passes [3] (proven by [7])
  - Must never: a bar that is there is rewritten when nobody asked [2] (not proven by a test)
  - Must never: a number stands with no reason beside it [2] (not proven by a test)
- Example: the bar enforces the project's tests, adds a dependency scan of the change, and holds coverage at today's 62%.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:7
- [2] code: garura:core/components/skills/author-quality-floor/SKILL.md:27-166
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:80-89
- [4] code: garura:core/components/commands/_shared/constraints.py:1-6
- [5] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:479-506
- [6] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:461-476
- [7] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:477-494
