# Feature: Set which model does each job

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team names the model of each job, so judgment gets a strong model and the rest a cheaper one, while each command only holds the workflow.

## Context
- Who: a team lead, who edits the project's settings of Garura; no sign-in [1].
- Depends on: A9.
- Read first: bi-34.
- Out of scope: reviewers refused on the builder's model (C7); effort (fn-give-agent-effort); the model of any other part (fn-change-model-of-any-part).

## Expectation
- What the person sees and enters: a model for each step (ask, design, fix) of each role that thinks, and one each for the test writer, the builder, the reviewers and the second code reviewer [1] [2].
- When it is refused: never.
- What the product keeps: each job's model, in the project's settings of Garura [1].
- What it sends: nothing.
- Rules:
  - Any name is taken; a step of a role that thinks with none runs on opus [3].
  - Every command runs on sonnet, whatever the settings say [4].
  - An older config's think or writer model is kept, and nothing reads it; under Q23 this stands, and Garura's README is corrected [5] [9].
  - No single "thinking" model is read [5] [9].
  - Nothing refuses the test writer and the builder on one model (suspected defect D26) [1] [6].
- Acceptance criteria:
  - Given the delivery lead's design step on fable, when /shape-work's lead designs, then it runs on fable and its fix step on opus [3] (proven by [7])
  - Given an older config with think: opus, when a command starts, then nothing runs on it because of that line [5] (proven by [8])
  - Given any command, when it is laid, then it runs on sonnet [4] (proven by [7])
  - Must never: a step of a role that thinks runs with no model [3] (proven by [7])
  - Must never: a command's own session is told to run on a model the settings name [4] (proven by [8])
- Example: a team sets the product manager's ask step to sonnet; collecting what the model needs costs less, while writing the pages stays on opus.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:131-136
- [2] code: garura:core/config.yaml:137-154
- [3] code: garura:core/components/commands/_shared/handoff.py:458-467
- [4] code: garura:core/components/commands/_shared/run_check.py:465-467
- [5] code: garura:core/components/plays/install-garura/scripts/config_system.py:15-16
- [6] document: garura:README.md:246
- [7] test: garura:core/components/commands/_shared/test_settings.py:437-447
- [8] test: garura:core/components/commands/_shared/test_settings.py:427-435
- [9] person: statement-2026-12-21-c20.md:1
