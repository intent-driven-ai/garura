# Feature: Show the work of now under the business intent it serves

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees what is worked on by what it is for, in the model's present words [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A32, A36.
- Read first: Show which parts of the model each piece of work has.
- Out of scope: its colours.

## Expectation
- What the person sees and enters: nothing to enter; under "Now", each business intent with the issues that serve it side by side, and below an issue what waits on it [3].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Now holds the project's other sessions at work, read from them, not from the list [16].
  - An issue stands under the intent its features serve [8]; one that names nothing the model holds, under "No business intent" [4].
  - Where code repositories are set, its repository stands beside it [17].
  - One that serves two intents stands under the intent of its home [5] [14].
  - Each part is looked up in today's model, in every product of the repository [6].
  - What waits on an issue is its child, and moves up by itself once that has landed [7]; until then it says which and why [15].
- Acceptance criteria:
  - Given two issues that serve one intent, when they show, then both stand side by side under it [9]
  - Given two products with a bi-1, when an issue of the second shows, then its title is the second's intent [10]
  - Given work that waits for other work, when the other has landed, then it moves up by itself [11]
  - Must never: the panel shows an intent, a capability or a feature that nothing written names [12]
  - Must never: a part that was dropped from the model counts as there [13]
- Example: "Patients book without calling" stands in cyan; under it #14 and #15.

## Sources
- [1] document: view-executor-definition-and-design.md:420-421
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:420-422
- [4] document: view-executor-definition-and-design.md:457
- [5] document: view-executor-definition-and-design.md:484-485
- [6] document: view-executor-definition-and-design.md:482-483
- [7] document: view-executor-definition-and-design.md:421-422
- [8] document: view-executor-definition-and-design.md:570-571
- [9] document: view-executor-definition-and-design.md:576-577
- [10] document: view-executor-definition-and-design.md:581-582
- [11] document: view-executor-definition-and-design.md:568
- [12] document: view-executor-definition-and-design.md:587
- [13] document: view-executor-definition-and-design.md:483
- [14] person: statement-2026-12-24-next.md:6
- [15] person: statement-2026-12-25-who-does-what.md:14
- [16] person: statement-2026-12-24-parts.md:1
- [17] person: statement-2026-12-25.md:17
