# Feature: Prepare Phoenix context in the background

Serves: bi-26   ·   Stage: confirmed - 2026-12-21

## Intent
Once Phoenix context is on the machine, the install starts preparing it in the background, once for each version of it, and does not wait.

## Context
- Who: the product, for the person who installs [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: what the context tool prepares, which is the context tool's work.

## Expectation
- What the person sees and enters: "Phoenix context is being prepared in the background, once for each version of it: a few minutes of a small model, about five cents." and how to turn it off in the context tool's settings [1].
- When it is refused: nothing is refused.
- What the product keeps: nothing of its own.
- What it sends: nothing.
- Rules:
  - It does not start when Phoenix context is not on the machine, when the check failed, or when a person turned it off [1] (proven by [2]).
  - Nothing needs it: a run works without it [1].
- Acceptance criteria:
  - Given Phoenix context on the machine and nothing turned off, when Garura is installed, then preparing starts and the line says so [1] (proven by [2])
  - Given it turned off, when Garura is installed, then nothing starts [1] (proven by [2])
  - Must never: the install waits for it to finish [1] (not proven by a test)
  - Must never: it starts after a failed check [1] (proven by [2])
- Example: Priya installs on a machine that has Phoenix context; the install ends at once, and the preparing runs on for a few minutes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/install-garura/scripts/context_system.py:305-319
- [2] test: garura:core/components/plays/install-garura/scripts/test_install.py:348-355
