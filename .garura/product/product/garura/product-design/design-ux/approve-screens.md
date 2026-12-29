# Feature: Approve the screens on one page

Serves: bi-39   ·   Stage: confirmed - 2026-12-28

## Intent
The person approves the screens once, on one page that says how to open them and holds every open question with its proposed answer; where the project's review setting asks for it, which light does not, a new reviewer who never sees the designer's reasoning has first compared the screens with the product model [1].

## Context
- Who: a designer or a product owner, typing in the repository [2]; a fresh-eyes reviewer, new each round [3].
- Depends on: none.
- Read first: bi-39; the rules of Design the screens and flows.
- Out of scope: the product model's own questions.

## Expectation
- What the person sees and enters:
  - Nothing of the review; its findings go to a new UX designer [3].
  - One page, whole [4]: what they approve, the main assumptions, every open question with its proposed answer, and how to open the screens [2]. They type yes, or say what to change [2].
- When it is refused:
  - Approve the screens > the reply decides nothing
- What the product keeps: the approval [2]; on yes, the date of approval on the design system, the page of screens and each flow, and each open question settled as proposed [5].
- What it sends: nothing.
- Rules:

  **The review with fresh eyes**
  - Rounds follow the fresh review setting: none when it is off or no flow is drawn, one at risky and once, two at twice; at light none, at standard one, at deep two [3] [6] [7].
  - The reviewer gets the sources of the screens and the model, never the drawn pages, what the designer handed in, or a claim that the work is done [3].
  - It lists a live feature no flow covers, a screen that breaks a rule, a refusal not named or worded again, a state that shows nothing, a missing part of the floor, a link to the wrong screen, a screen nobody can reach or leave, a fact the model does not hold, what is said twice, and a sentence nobody understands at first reading [8]; it never praises or sums up [9].

  **The yes**
  - A correction goes to a new UX designer, then the page again, with no new review [2].
  - When the stop for the person is off, it is skipped with no page [2] [10].
  - A question with no proposed answer or basis fails the check [11]; with no flow, the check skips the questions: suspected defect D2 [12].
  - A settled question keeps only its topic, what the product does and the date, as in the product model (Q3) [13]; today the code still keeps the whole question [5].
- Acceptance criteria:

  **The review with fresh eyes**
  - Given the depths light, standard and deep, when a run starts, then it sets no, one and two rounds [6] (proven by [14])
  - Given findings, when the review ends, then a new UX designer puts them right [3] (not proven by a test)
  - Must never: the reviewer is given what the designer handed in [3] (not proven by a test)
  - Must never: more rounds run than the setting says [7] (not proven by a test)

  **The yes**
  - Given the screens, when the page is made, then it says how to open them and holds every open question [2] (proven by [15])
  - Given an explicit yes, when it is recorded, then each open question is settled as proposed and the design system marked approved [5] (proven by [15])
  - Given a question with no proposed answer, when the check runs, then it fails [11] (proven by [16])
  - Must never: the UX designer asks the person before the page [17] (proven by [18])
  - Must never: the screens are approved without the person's yes while the stop is on [2] (not proven by a test)
- Example: at standard, one reviewer finds a Cancel screen that nobody can reach, and a new UX designer adds the link. The designer then types "yes", and both open questions are settled as proposed.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:6
- [2] code: garura:core/components/commands/design-ux/SKILL.md:80-95
- [3] code: garura:core/components/commands/design-ux/SKILL.md:70-78
- [4] person: statement-2026-12-28.md:2
- [5] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:721-751
- [6] code: garura:core/components/commands/_shared/settings.py:51
- [7] code: garura:core/components/commands/design-ux/reference/run.yaml:61-78
- [8] person: statement-2026-12-28.md:5
- [9] code: garura:core/components/commands/design-ux/reference/review-questions.md:1-12
- [10] code: garura:core/config.yaml:155-158
- [11] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:385-393
- [12] code: garura:core/components/commands/design-ux/scripts/check_ux_design.py:619-621
- [13] person: Q3
- [14] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:177-183
- [15] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:143-155
- [16] test: garura:core/components/commands/design-ux/scripts/test_check_ux_design.py:305-311
- [17] code: garura:core/components/commands/design-ux/reference/run.yaml:24-25
- [18] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:157-165
