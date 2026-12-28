# Feature: Name the test and build commands

Serves: bi-40   ·   Stage: proposed

## Intent
The design names the one command that runs the project's tests and the one that builds it, or says why there is no build, so every later step runs the same ones.

## Context
- Who: the product, as the tech lead [1].
- Depends on: A67.
- Read first: bi-6; Choose the stack.
- Out of scope: writing the tests, which the build step does.

## Expectation
- What the person sees and enters: the tests part of the design: the test command, the build command or "none" with why, and how the tests are spread: most check the rules fast, fewer the parts together, a few whole journeys [1].
- When it is refused: never.
- What the product keeps: the test command and the build command of the technical design [1].
- What it sends: nothing.
- Rules:
  - Each line the feature pages say must never happen becomes a test, and tests check outcomes, not calls [1].
  - With code repositories set, the design may give a repository a test and a build command of its own, and that one runs for it [6]; else the design's one (A67).
- Acceptance criteria:
  - Given a design with no test command, when the check runs, then it fails [2] (proven by [3])
  - Given a design with no build command line, when the check runs, then it fails [2] (proven by [4])
  - Given "Build command: none" with no reason, when the check runs, then it fails [2] (proven by [5])
  - Given a design that gives api a test command of its own, when api's tests run, then that command runs [6] (not proven by a test)
  - Must never: a design passes with neither command named [2] (proven by [3])
  - Must never: the build command is left out in silence [2] (proven by [4])
- Example: a tool a person runs on their machine has a test command and "Build command: none - nothing is compiled".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/skills/author-tech-design/SKILL.md:46-49
- [2] code: garura:core/components/commands/design-tech/scripts/check_tech_design.py:444-449
- [3] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:354-357
- [4] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:359-361
- [5] test: garura:core/components/commands/design-tech/scripts/test_check_tech_design.py:363-370
- [6] person: statement-2026-12-25.md:14
