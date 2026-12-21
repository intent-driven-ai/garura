# Feature: Let the project's rubric say when a verdict stands without a person

Recommended: R23, from a document

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
The project's rubric says what counts as a pass and whether the verdict of the rule may stand without asking a person [1] [2].

## Context
- Who: the team sets the rubric once for the project; a person who is not the builder decides when it asks for one [2] [3].
- Depends on: none.
- Read first: bi-16; Decide the verdict by rule; Show the verdict to the person before it is posted.
- Out of scope: merging, which waits for a person's yes in /merge-work [4].

## Expectation
- What the person sees and enters: when the rubric asks a person, the verdict, and their decision [3].
- When it is refused: never.
- What the product keeps: the review rubric, and in each verdict who decided it; when a person's decision differs from the rule's, both, with each finding left open [3].
- What it sends: nothing.
- Rules:
  - What counts as a pass comes from the project's rubric [1].
  - A verdict that stands by the rule is recorded as the rule's, never as a person's [3].
  - Today the person's stop only shows the verdict before it is posted, and the verdict is posted either way [5].
- Acceptance criteria:
  - Given a rubric that lets the verdict stand, when the verdict is decided, then it stands with no person asked and is recorded as the rule's [1] [3]
  - Given a rubric that asks a person, when the verdict is decided, then a person who is not the builder decides it [3]
  - Given a person's decision that differs from the rule's, when it is kept, then both are kept with each finding left open [3]
  - Must never: a verdict stands without a person when the rubric asks for one [1]
  - Must never: a verdict that stood by the rule is recorded as a person's [3]
- Example: a hospital's rubric asks a person for any security finding; a shop's lets the rule's verdict stand.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: statement-2026-12-17-c7.md:7
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:8
- [3] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:9
- [4] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:10
- [5] code: garura:core/components/commands/review-work/SKILL.md:105-110
