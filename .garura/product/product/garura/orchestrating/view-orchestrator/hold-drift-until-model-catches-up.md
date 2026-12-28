# Feature: List what landed and the model does not say yet

Recommended: R81, from a document

Serves: bi-49   ·   Stage: proposed

## Intent
Work that landed ahead of the model stays in sight until the model has caught up [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [13].
- Depends on: A14, A38.
- Read first: Show which parts of the model each piece of work has; Update the project context and the product model on a person's yes.
- Out of scope: changing the model.

## Expectation
- What the person sees and enters: nothing to enter; under "Drift", in red, each piece and what is missing or out of date [3] [4].
- When it is refused: nothing is refused.
- What the product keeps: in the orchestrator's list, each page noted, and the landed work still in Drift [14].
- What it sends: nothing.
- Rules:
  - A missing part: the panel shows the line by itself when work with a gap lands [2]. It needs no list [15].
  - A page out of date: when work lands, the session reads the pages of the features it names, and notes in its list each one the work made untrue [14].
  - The line leaves by itself: when every named part is in the model, or when each noted page was changed after the landing [5].
  - The script that names pages whose cited lines moved is no source for this list [6].
  - Until /learn-work puts the model right, /specify-product does [7].
- Acceptance criteria:
  - Given work whose feature is not in the model, when it lands, then it stands in Drift by itself [8]
  - Given a line for a missing feature, when the model gains it, then it leaves by itself [9]
  - Given a line for a page out of date, when that page is changed after the landing, then it leaves by itself [10]
  - Must never: anyone takes a line out by hand [11]
  - Must never: drift stops other work [12]
- Example: #22 landed and one feature page still says two reminders are sent. Drift names the page; once the page says one, the line is gone.

## Sources
- [1] document: view-executor-definition-and-design.md:492-493
- [2] document: view-executor-definition-and-design.md:498
- [3] document: view-executor-definition-and-design.md:402-405
- [4] document: view-executor-definition-and-design.md:440
- [5] document: view-executor-definition-and-design.md:499
- [6] document: view-executor-definition-and-design.md:505-506
- [7] document: view-executor-definition-and-design.md:511-512
- [8] document: view-executor-definition-and-design.md:583
- [9] document: view-executor-definition-and-design.md:584
- [10] document: view-executor-definition-and-design.md:585-586
- [11] document: view-executor-definition-and-design.md:501-502
- [12] document: view-executor-definition-and-design.md:492
- [13] document: view-executor-definition-and-design.md:370-372
- [14] person: statement-2026-12-24-review.md:1
- [15] person: statement-2026-12-24-parts.md:1
