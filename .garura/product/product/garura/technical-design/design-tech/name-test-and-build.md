# Feature: Name the test and build commands

Serves: bi-6   ·   Stage: confirmed - 2026-12-21

## Intent
The design names the one command that runs the project's tests and the one that builds it, or says why there is no build, so every later step runs the same ones.

## Context
- Who: the product, as the tech lead [1].
- Depends on: none.
- Read first: bi-6; Choose the stack.
- Out of scope: writing the tests, which the build step does.

## Expectation
- What the person sees and enters: the tests part of the design: the test command, the build command or "none" with why, and how the tests are spread: most check the rules fast, fewer the parts together, a few whole journeys [1].
- When it is refused: never.
- What the product keeps: the test command and the build command of the technical design [1].
- What it sends: nothing.
- Rules:
  - Each line the feature pages say must never happen becomes a test, and tests check outcomes, not calls [1].
- Acceptance criteria:
  - Given a design with no test command, when the check runs, then it fails [2] (proven by [3])
  - Given a design with no build command line, when the check runs, then it fails [2] (proven by [4])
  - Given "Build command: none" with no reason, when the check runs, then it fails [2] (proven by [5])
  - Must never: a design passes with neither command named [2] (proven by [3])
  - Must never: the build command is left out in silence [2] (proven by [4])
- Example: a tool a person runs on their machine has a test command and "Build command: none - nothing is compiled".

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:46-47
- [2] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:452-457
- [3] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:353-356
- [4] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:358-360
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:362-369
