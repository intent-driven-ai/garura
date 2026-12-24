# Feature: Show which parts of the model each piece of work has

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees at a glance whether the model holds the intent, the capability and the feature of a piece of work [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: the capability's rules.
- Out of scope: writing in an issue what it serves (Name in the issue what the work serves) [12]; putting the model right.

## Expectation
- What the person sees and enters: nothing to enter; three letters on each issue's line: I for intent, C for capability, F for feature, green when the model holds that part and red when it does not [1].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Intent, capability and feature there: three green. No feature: F red. The intent alone: C and F red. Nothing: all red [3].
  - When an issue names several features, F is green only when all of them are in the model [4].
  - What an issue serves is taken from the latest record: its plan, then the cause of its fix, then its approvals, then the line in the issue, such as "Serves: garura fn-check-lessons" [5] [11]. With none of these, the issue shows a gap [9].
- Acceptance criteria:
  - Given an issue whose features are all in the model, when it shows, then its I, C and F are green [6]
  - Given an issue that names a capability with no feature, when it shows, then I and C are green, F is red, and the work can go on [7]
  - Given an issue that names two features and the model holds one, when it shows, then F is red [4]
  - Must never: a red letter stops the work [8]
  - Must never: the panel guesses a part nothing written names [9] [10]
- Example: #15 names the capability of booking and no feature yet: I and C are green, F is red, and its session goes on.

## Sources
- [1] document: view-executor-definition-and-design.md:435-436
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:452-457
- [4] document: view-executor-definition-and-design.md:459-460
- [5] document: view-executor-definition-and-design.md:477
- [6] document: view-executor-definition-and-design.md:570-571
- [7] document: view-executor-definition-and-design.md:574
- [8] document: view-executor-definition-and-design.md:459
- [9] document: view-executor-definition-and-design.md:476
- [10] document: view-executor-definition-and-design.md:587
- [11] document: view-executor-definition-and-design.md:469
- [12] person: statement-2026-12-24-review.md:1
