# Feature: Name in the issue what the work serves

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
An issue says which features it serves, on the person's yes, so the panel can show its place in the model [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A17.
- Read first: Show which parts of the model each piece of work has.
- Out of scope: changing the model; an issue a command files.

## Expectation
- What the person sees and enters: in the chat, the issue and the features proposed for it; their yes, or the right ones [1] [2].
- When it is refused:
  - Name what an issue serves > no yes
- What the product keeps: nothing beside the line in the issue.
- What it sends: one line in the issue, such as "Serves: garura fn-check-lessons" [3].
- Rules:
  - It proposes when it takes an issue in or files one, and only parts the model holds [2] [4].
  - With no feature yet, the line names the capability or the intent the work belongs to [3].
  - Issues without the line are shown once as one list, with one yes for all of it [5].
  - A line that is there is not written again; when the plan names other features, the plan counts [6].
- Acceptance criteria:
  - Given an issue that names nothing, when the person says yes to the proposed feature, then the issue holds the line and its F shows as the model has it [2]
  - Given the same issue and no answer, when the panel shows, then it shows a gap [2]
  - Given work with no feature in the model, when its capability is agreed, then the line names the capability [3]
  - Must never: a line is written before the person's yes [1]
  - Must never: the line names a part that is not in the model [4]
- Example: Ravi takes in #24, "The day list prints twice". The session proposes the feature that prints the day list; he says yes, and the issue gains its one line.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:475-476
- [3] document: view-executor-definition-and-design.md:469
- [4] document: view-executor-definition-and-design.md:587
- [5] document: view-executor-definition-and-design.md:487-488
- [6] document: view-executor-definition-and-design.md:477-478
