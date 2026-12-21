# Feature: Check the design before anyone reads it

Serves: bi-6, bi-7, bi-8   ·   Stage: confirmed - 2026-12-21

## Intent
Each time the design is written, a script names every problem at once and one new tech lead puts them right, so nobody reviews a design that breaks its rules or that a product owner cannot read in about twenty minutes.

## Context
- Who: the product, on its own, after each pass of the tech lead [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the fresh-eyes review, its own feature.

## Expectation
- What the person sees and enters: nothing while it passes; when it still fails after its round, what fails [2].
- When it is refused:
  - Design the build > the check still fails after its one round of fixes
- What the product keeps: the check's answer, in the run's folder [3].
- What it sends: every problem, at once, to one new tech lead [1] [2].
- Rules:
  - The design is never over 350 lines; interfaces are one table for each capability, and every other choice one line of the decisions [3] [4].
  - Every record the design links is there and proposed or accepted [3].
  - It checks at once what the other features of this capability write [3].
- Acceptance criteria:
  - Given a complete design, when the check runs, then it passes [3] (proven by [5])
  - Given a design over 350 lines, when the check runs, then it fails [3] (proven by [6])
  - Given a linked record missing or not proposed, when the check runs, then it fails [3] (proven by [7])
  - Given the check still failing after one round, when the tech lead ends, then the run stops and shows what fails [2] (proven by [8])
  - Must never: a second round of fixes in one run [2] (proven by [8])
  - Must never: a file of the product model changes in the run [3] (proven by [9])
- Example: a design with no retry for one action and an exception with no owner gets both named at once; one new tech lead fixes both.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-tech/SKILL.md:59-64
- [2] code: garura:core/components/commands/_shared/handoff.py:1242-1260
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:1-46
- [4] code: garura:core/components/skills/author-tech-design/SKILL.md:36-37
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:235-248
- [6] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:396-403
- [7] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:326-332
- [8] test: garura:core/components/commands/design-tech/scripts/test_run_manifest.py:45-53
- [9] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:483-490
