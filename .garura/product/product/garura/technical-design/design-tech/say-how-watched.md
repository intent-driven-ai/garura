# Feature: Say how the running product is watched

Serves: bi-6   ·   Stage: confirmed - 2026-12-21

## Intent
The design says which questions someone running the product will ask and what answers each one, or why nothing of it runs, so the people who run it can see it work.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-6; the Actions tables.
- Out of scope: setting up the logs, measures or alerts, which builders do.

## Expectation
- What the person sees and enters: two to four questions, each taken from the product's actions and refusals, with the log, measure or alert that answers it by name; or one line, "Nothing to watch:" with why [1] [2].
- When it is refused: never.
- What the product keeps: the watching part of the technical design [1].
- What it sends: nothing.
- Rules:
  - A log says why one case failed, a measure how often or how slow, an alert fires on what people feel [1].
  - Nothing to watch is for a product where nothing runs, such as a library or a tool a person reads [1].
- Acceptance criteria:
  - Given no watching part, when the check runs, then it fails [3] (proven by [4])
  - Given "Nothing to watch" with no reason, when the check runs, then it fails [3] (proven by [4])
  - Given a question with nothing that answers it, when the check runs, then it fails [3] (proven by [4])
  - Must never: a log, measure or alert holds a secret or personal data [1] (not proven by a test)
  - Must never: more than four questions pass [3] (proven by [4])
- Example: "Why was a booking refused?" is answered by a log of each refusal with its code; "How slow is booking?" by a measure of each booking's time.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:48-51
- [2] document: garura:core/components/commands/design-tech/reference/ice.md:53
- [3] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:144-158
- [4] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:333-352
