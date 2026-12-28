# Feature: Put the next command in the prompt for the person to send

Recommended: R80, from a document

Serves: bi-48   ·   Stage: proposed

## Intent
The person gets the next command ready to send, and only they send it [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: Show where each of the six phases stands; Show where an issue stands and which command comes next.
- Out of scope: running the command.

## Expectation
- What the person sees and enters: the line "Next: /design-ux #14" on the summary; opened, the command stands in the prompt box [3].
- When it is refused:
  - Put the next command in the prompt > the prompt holds text
- What the product keeps: nothing.
- What it sends: nothing; the person reads the command and presses Enter [4].
- Rules:
  - A need or a feature: /specify-product. A bug: /fix-work [5]. An approved spec with no design: /design-ux [6].
  - Until there is a plan, the panel names the command of the next phase; from then on, the one /view-work names (Q31).
- Acceptance criteria:
  - Given an empty prompt, when the person presses Enter on the next command, then it stands in the prompt and nothing is sent [7]
  - Given a prompt that holds text, when the person presses Enter on the next command, then the text stays as it was [8]
  - Must never: the panel starts a command [9]
  - Must never: the panel answers a question for the person [10] [9]
- Example: The spec of #14 is approved. Priya presses Enter on "Next: /design-ux #14", reads it in the prompt, and sends it herself.

## Sources
- [1] document: view-executor-definition-and-design.md:31-32
- [2] document: view-executor-definition-and-design.md:16-18
- [3] document: view-executor-definition-and-design.md:228-229
- [4] document: view-executor-definition-and-design.md:228
- [5] document: view-executor-definition-and-design.md:44-45
- [6] document: view-executor-definition-and-design.md:339
- [7] document: view-executor-definition-and-design.md:359-360
- [8] document: view-executor-definition-and-design.md:229
- [9] document: view-executor-definition-and-design.md:364
- [10] document: view-executor-definition-and-design.md:31
