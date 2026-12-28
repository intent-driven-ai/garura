# Feature: Review the design with fresh eyes

Serves: bi-40   ·   Stage: proposed

## Intent
A new reviewer, who never sees the tech lead's reasoning, compares the design, the quality bar and the records with the product model and names each place they part, by file and line.

## Context
- Who: the product, as a fresh-eyes reviewer, new each round [1].
- Depends on: none.
- Read first: bi-6; Check the design before anyone reads it.
- Out of scope: putting the findings right, which the tech lead does.

## Expectation
- What the person sees and enters: nothing; the findings go to the tech lead [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Rounds follow the fresh review setting: none when it is off, one at risky and once, two at twice; at light none, at standard one, at deep two [1] [2] [3].
  - The reviewer gets the design, the quality bar, the records the run changed and the product model, never what the tech lead handed in, the questions or a claim that the design is done [1].
  - It lists a product rule the design breaks or leaves out, an action with no interface or an interface no action needs, a refusal with no code, a choice with no source, an enforced row with no command, a thing with no storage, a part a product owner need not read, what is said twice, and a sentence nobody understands at first reading [4] [6].
- Acceptance criteria:
  - Given the command's text, when the review is briefed, then it names the review questions and gives nothing the tech lead handed in [1] (proven by [5])
  - Given findings, when the review ends, then the tech lead puts them right [1] (not proven by a test)
  - Must never: the reviewer is given the tech lead's reasoning or the questions [1] (proven by [5])
  - Must never: more rounds run than the setting says [3] (not proven by a test)
- Example: at standard, one reviewer finds a thing the model keeps with no storage; the tech lead adds its entry.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/design-tech/SKILL.md:67-74
- [2] code: garura:core/components/commands/_shared/settings.py:51
- [3] code: garura:core/components/commands/design-tech/reference/run.yaml:41-56
- [4] code: garura:core/components/commands/design-tech/reference/review-questions.md:1-7
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:530-538
- [6] person: statement-2026-12-28.md:5
