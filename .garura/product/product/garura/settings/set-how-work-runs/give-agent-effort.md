# Feature: Give each agent the effort its job needs

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
Each agent starts at an effort: a reviewer or an auditor at the one the depth or the team sets, every other agent at the one its own file names, so thinking is spent where a run needs it.

## Context
- Who: the product, when it writes an agent's brief [1].
- Depends on: none.
- Read first: bi-34; the capability's rules.
- Out of scope: the model an agent runs on (fn-set-model-per-job); recording the effort a step ran on (R60).

## Expectation
- What the person sees and enters: nothing; the team may set reviewer-thinking to low, medium or high [2].
- When it is refused:
  - Set a check > a value it does not know
- What the product keeps: the effort beside the agent's brief [1].
- What it sends: when the coding agent's session forces another effort, a note that names the session's effort and the one it replaces [1].
- Rules:
  - The reviewers are the fresh-eyes reviewer, the code reviewer, and the security, coverage, accessibility and performance auditors [3].
  - A reviewer that reads only the risky parts, or doubts a risky approach, thinks as hard as the risky parts ask for [1] [4].
  - Every other agent works at the effort its own file names [1].
- Acceptance criteria:
  - Given the depth light, standard or deep, when a code reviewer's brief is written, then its effort is low, medium or high [2] (proven by [5])
  - Given reviewer-thinking set to high at light, when a code reviewer's brief is written, then its effort is high [2] (proven by [5])
  - Given the session forces another effort, when a brief is written, then the note names both [1] (proven by [6])
  - Must never: an agent is started with no effort [1] (proven by [7])
  - Must never: an agent that reviews nothing takes its effort from the depth [4] (proven by [7])
- Example: at light with fresh-review on risky, the fresh-eyes reviewer reads the one feature that takes payments at medium effort, not low.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/agent_brief.py:434-439
- [2] code: garura:core/config.yaml:74-76
- [3] code: garura:core/components/commands/_shared/depth.py:121-122
- [4] code: garura:core/components/commands/_shared/depth.py:374-379
- [5] test: garura:core/components/commands/_shared/test_settings.py:197-202
- [6] test: garura:core/components/commands/_shared/test_settings.py:204-206
- [7] test: garura:core/components/commands/_shared/test_settings.py:188-195
