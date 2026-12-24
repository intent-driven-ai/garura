# Feature: Show the work to come by the project's own rule

Recommended: R83, from the person

Serves: bi-25   ·   Stage: proposed

## Intent
A project changes how the panel groups and orders its work without changing Garura [1].

## Context
- Who: the team writes the rule; the panel reads it, for the person who runs the project's work [1] [2].
- Depends on: A14, A17.
- Read first: Show the work to come in groups, by the capability it changes; Show the groups of work in their order.
- Out of scope: making the work intelligence shelf, which #1198 does; this feature is built after #1198 has landed [1].

## Expectation
- What the person sees and enters: nothing to enter; on the panel, the rule used when it is not the project's own (Q35).
- When it is refused:
  - Order the work by the project's rule > the project has no such page
  - Order the work by the project's rule > the page cannot be understood
- What the product keeps: the rule of Next, a page of the project's own context [1].
- What it sends: nothing.
- Rules:
  - The rule is a page on the work intelligence shelf of the project's own context, and the panel reads it from there [1].
  - With no such page, or one that cannot be understood, the panel uses Garura's own rule, the one these pages state, and says which rule it used (Q35).
  - A project's page replaces Garura's rule whole; the two are never mixed (Q35).
- Acceptance criteria:
  - Given a project whose page puts the oldest work first, when Next shows, then the oldest group stands first [1]
  - Given a project that changes its page, when Next shows again, then the new rule holds and nothing of Garura was changed [1]
  - Given a project with no such page, when Next shows, then Garura's own rule gave the order and the panel says so (Q35)
  - Must never: a page that cannot be understood is followed in part (Q35)
  - Must never: the panel changes the project's page [3]
- Example: Ravi's clinic project writes that patient safety comes before all else. From then on its Next follows that page; his other project has none, and its panel names Garura's own rule.

## Sources
- [1] person: statement-2026-12-24-next.md:18
- [2] document: view-executor-definition-and-design.md:370-372
- [3] person: statement-2026-12-24-panels.md:1
