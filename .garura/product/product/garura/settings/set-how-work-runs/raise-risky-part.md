# Feature: Give a risky part the standard checks at light

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
At light, a feature, a task or a defect that touches something risky gets the standard values for itself, while the rest of the run stays light.

## Context
- Who: the product, when it decides a run's settings [1].
- Depends on: none.
- Read first: bi-34; the capability's rules.
- Out of scope: the yes to risky work, asked whatever the switches say (C18).

## Expectation
- What the person sees and enters: nothing; the run's line names each part raised and why [2].
- When it is refused: never.
- What the product keeps: each risky part with its word, in the settings of a run [1].
- What it sends: nothing.
- Rules:
  - Risky means touching sign-in, permissions, secrets, money, deletion, or health or identity records; a name, a phone number or an email alone is not [1] [3].
  - A feature is read by its title, Intent, what it keeps and sends; a task by its block and its features; a defect by its report and its feature [1].
  - A part nothing describes counts as risky [1] [4].
- Acceptance criteria:
  - Given light and a feature that keeps a date of birth, when a run is decided, then that feature gets the standard values and its word is named [1] (proven by [5])
  - Given light and one risky task, when a review is decided, then that task gets 3 reviewers and the others 1 [1] (proven by [6])
  - Given standard or deep, when a run is decided, then nothing is raised [1] (proven by [7])
  - Must never: a risky part raises a setting of the whole run [8] (proven by [9])
  - Must never: a value the team set is raised [10] (proven by [11])
- Example: at light, the task "refund a cancelled visit" gets a separate test writer, while "list open days" is built in one session.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/depth.py:12-20
- [2] code: garura:core/components/commands/_shared/depth.py:309-310
- [3] code: garura:core/components/commands/_shared/depth.py:55-66
- [4] code: garura:core/components/commands/_shared/depth.py:335-345
- [5] test: garura:core/components/commands/_shared/test_depth.py:107-115
- [6] test: garura:core/components/commands/_shared/test_depth.py:129-137
- [7] test: garura:core/components/commands/_shared/test_depth.py:155-158
- [8] code: garura:core/components/commands/_shared/settings.py:49-50
- [9] test: garura:core/components/commands/_shared/test_settings.py:82-105
- [10] code: garura:core/config.yaml:49-52
- [11] test: garura:core/components/commands/_shared/test_settings.py:61-75
