# Feature: Put the model right after work landed

Recommended: R82, from a document

Serves: bi-23   ·   Stage: proposed

## Intent
After work landed ahead of the product model, the person has the model say what the product does now, on their yes [1].

## Context
- Who: the person who types /learn-work [2].
- Depends on: A14, A22.
- Read first: bi-23; List what landed and the model does not say yet.
- Out of scope: the panels, which only show the drift [3].

## Expectation
- What the person sees and enters: /learn-work; then what the model does not say yet about the merged work, on the command's one page beside the lessons, and their yes [1] (A22).
- When it is refused:
  - Put the model right > no yes
- What the product keeps: the changed or added parts of the model [4].
- What it sends: nothing.
- Rules:
  - /learn-work finds what the model does not say yet, a missing part or a page that is out of date [5] [1].
  - The model is put right only on the person's yes [6] [4]. In a project that turned the stop off nobody is asked, so the model stays as it is and the lines stay in Drift [6].
  - Today /learn-work writes lessons, decision records and changelog lines, and cannot change the model; until it can, /specify-product puts the model right [3].
- Acceptance criteria:
  - Given merged work whose feature is not in the model, when the person types /learn-work and says yes, then the model holds the feature [1]
  - Given merged work that made a page untrue, when the person says yes, then the page says what the product does now [5] [4]
  - Given a project that turned the stop off, when /learn-work runs, then the model stays as it was [6]
  - Must never: the model changes before the person's yes [6]
  - Must never: a no changes a page [6]
- Example: #22 landed and a page still says two reminders are sent. Ravi types /learn-work, sees the one page, says yes, and it says one reminder.

## Sources
- [1] document: view-executor-definition-and-design.md:508-509
- [2] document: view-executor-definition-and-design.md:508
- [3] document: view-executor-definition-and-design.md:511-512
- [4] document: view-executor-definition-and-design.md:509
- [5] document: view-executor-definition-and-design.md:497
- [6] document: view-executor-definition-and-design.md:501-502
