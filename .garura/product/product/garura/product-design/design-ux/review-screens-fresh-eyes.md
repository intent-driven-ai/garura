# Feature: Review the screens with fresh eyes

Serves: bi-39   ·   Stage: proposed

## Intent
A new reviewer, who never sees the designer's reasoning, compares the sources of the screens with the product model and names each place they part, by file and line.

## Context
- Who: the product, as a fresh-eyes reviewer, new each round [1].
- Depends on: none.
- Read first: bi-5; Design a flow for every live feature.
- Out of scope: putting the findings right, which a new UX designer does.

## Expectation
- What the person sees and enters: nothing; the findings go to a new UX designer [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Rounds follow the fresh review setting: none when it is off or no flow is drawn, one at risky and once, two at twice; at light none, at standard one, at deep two [1] [2] [3].
  - The reviewer gets the sources of the screens and the model, never the drawn pages, what the designer handed in, or a claim that the work is done [1].
  - It lists a live feature no flow covers, a screen that breaks a rule, a refusal not named or worded again, a state that shows nothing, a missing part of the floor, a link to the wrong screen, a screen nobody can reach or leave, a fact the model does not hold, what is said twice, and a sentence nobody understands at first reading [6]; it never praises or sums up [4].
- Acceptance criteria:
  - Given the depths light, standard and deep, when a run starts, then it sets no, one and two rounds [2] (proven by [5])
  - Given findings, when the review ends, then a new UX designer puts them right [1] (not proven by a test)
  - Must never: the reviewer is given what the designer handed in [1] (not proven by a test)
  - Must never: more rounds run than the setting says [3] (not proven by a test)
- Example: at standard, one reviewer finds a Cancel screen that nobody can reach; a new UX designer adds the link.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-ux/SKILL.md:70-78
- [2] code: garura:core/components/commands/_shared/settings.py:51
- [3] code: garura:core/components/commands/design-ux/reference/run.yaml:61-78
- [4] code: garura:core/components/commands/design-ux/reference/review-questions.md:1-12
- [5] test: garura:core/components/commands/design-ux/scripts/test_run_manifest.py:177-183
- [6] person: statement-2026-12-28.md:5
