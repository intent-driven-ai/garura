# Feature: Approve the screens on one page

Serves: bi-4   ·   Stage: confirmed - 2026-12-21

## Intent
The person approves the screens once, on one short page that says how to open them and holds every open question with its proposed answer.

## Context
- Who: a designer or a product owner, typing in the repository [1].
- Depends on: none.
- Read first: bi-4.
- Out of scope: the product model's own questions.

## Expectation
- What the person sees and enters: one page: what they approve, the main assumptions, every open question with its proposed answer, and how to open the screens [1]. They type yes, or say what to change [1].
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
  - Given the screens, when the page is made, then it is at most 600 words, says how to open them and holds every open question [1] (proven by [6])
  - Given an explicit yes, when it is recorded, then each open question is settled as proposed and the design system marked approved [2] (proven by [6])
  - Given a question with no proposed answer, when the check runs, then it fails [4] (proven by [7])
  - Must never: the UX designer asks the person before the page [8] (proven by [9])
  - Must never: the screens are approved without the person's yes while the stop is on [1] (not proven by a test)
- Example: a designer types "yes"; both open questions are settled as proposed.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/commands/design-ux/SKILL.md:79-94
- [2] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:740-770
- [3] code: garura:core/config.yaml:117-120
- [4] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:393-410
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:636-638
- [6] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:143-155
- [7] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:305-311
- [8] code: garura:core/components/commands/design-ux/reference/run.yaml:24-25
- [9] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:157-165
- [10] person: Q3
