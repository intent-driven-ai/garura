# Feature: Ask before building an unclear task

Serves: bi-11   ·   Stage: confirmed - 2026-12-21

## Intent
A task that names no criterion or no feature page, or whose pages contradict each other or the design, stops before any test, and the person's answer reaches the agent as data.

## Context
- Who: the command asks; the agent that found it hands it back [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: a risky task, its own feature.

## Expectation
- What the person sees and enters: which task, what happened, what was tried, and each choice with a proposed answer and its basis; they answer [3].
- When it is refused:
  - Check the code > no test command
- What the product keeps: each question in the issue's questions before it is shown [3].
- What it sends: nothing.
- Rules:
  - A set-up task's Covers is no gap [1].
  - An agent that needs an answer writes its handoff first [2] (proven by [4]).
  - The answer reaches the agent as data, never the chat [2] (proven by [5]).
  - The task stays unticked and uncommitted [3].
- Acceptance criteria:
  - Given an agent that needs an answer, when it hands in, then its handoff is written and the command asks [2] (proven by [4])
  - Given the answer, when the agent goes on, then it gets the answer as data [2] (proven by [5])
  - Must never: a task with an open question is ticked [3] (not proven by a test)
  - Must never: the chat with the person reaches an agent [2] (proven by [5])
- Example: the booking page and the design disagree on how long a visit lasts; the run asks, and the builder goes on with the answer.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/build-work/SKILL.md:73-75
- [2] code: garura:core/components/commands/build-work/SKILL.md:48-56
- [3] code: garura:core/components/commands/build-work/SKILL.md:124-129
- [4] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:196-212
- [5] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:213-219
