# Feature: Approve the screens on one page

Serves: bi-39   ·   Stage: proposed

## Intent
The person approves the screens once, on one page that says how to open them and holds every open question with its proposed answer.

## Context
- Who: a designer or a product owner, typing in the repository [1].
- Depends on: none.
- Read first: bi-4.
- Out of scope: the product model's own questions.

## Expectation
- What the person sees and enters: one page, whole [11]: what they approve, the main assumptions, every open question with its proposed answer, and how to open the screens [1]. They type yes, or say what to change [1].
- When it is refused:
  - Approve the screens > the reply decides nothing
- What the product keeps: the approval [1]; on yes, the date of approval on the design system, the page of screens and each flow, and each open question settled as proposed [2].
- What it sends: nothing.
- Rules:
  - A correction goes to a new UX designer, then the page again, with no new review [1].
  - When the stop for the person is off, it is skipped with no page [1] [3].
  - A question with no proposed answer or basis fails the check [4]; with no flow, the check skips the questions: suspected defect D2 [5].
  - A settled question keeps only its topic, what the product does and the date, as in the product model (Q3) [10]; today the code still keeps the whole question [2].
- Acceptance criteria:
  - Given the screens, when the page is made, then it says how to open them and holds every open question [1] (proven by [6])
  - Given an explicit yes, when it is recorded, then each open question is settled as proposed and the design system marked approved [2] (proven by [6])
  - Given a question with no proposed answer, when the check runs, then it fails [4] (proven by [7])
  - Must never: the UX designer asks the person before the page [8] (proven by [9])
  - Must never: the screens are approved without the person's yes while the stop is on [1] (not proven by a test)
- Example: a designer types "yes"; both open questions are settled as proposed.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-ux/SKILL.md:80-95
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:721-751
- [3] code: garura:core/config.yaml:155-158
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:385-393
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:619-621
- [6] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:143-155
- [7] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:305-311
- [8] code: garura:core/components/commands/design-ux/reference/run.yaml:24-25
- [9] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:157-165
- [10] person: Q3
- [11] person: statement-2026-12-28.md:2
