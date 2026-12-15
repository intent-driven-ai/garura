# CLAUDE.md

This project uses Garura commands. These rules tell Claude Code how to run them here.

## How commands run

A command is a slash command (`/<command>`). It is a short written procedure with its own
intent (what it must do, what it must never do, and the scenarios that check it). Claude Code
reads it and follows it step by step. Everything a command writes sits under `.garura/`: the product model,
the screens and the technical design in `.garura/product/`, and for each issue its plan and task list, its run
records, its status, its context and its review in `.garura/project/issues/<n>/`. Where each one sits is set in
`places:` in `.garura/core/config.yaml`, and so is how much a run checks and writes down. A command never changes
this file; what it adds to these rules, such as the line that names the quality bar, goes into `.garura/CLAUDE.md`:

@.garura/CLAUDE.md

The 11 commands, one for each step of getting work to done:

- `/specify-product` scopes a requirement into a product specification.
- `/design-ux` designs how the product looks and behaves for the people who use it.
- `/design-tech` designs the technical solution, with the quality bar and the decisions behind it.
- `/shape-work` finds or opens the change's issue, and writes its plan and task list.
- `/build-work` builds the change task by task and unit-tests it.
- `/fix-work` finds the cause of a bug and fixes it.
- `/merge-work` takes the finished change to the base branch: it commits what is left, reviews it, waits for one yes, merges and cleans up.
- `/review-work` reviews the change and raises it as a pull request, without merging.
- `/validate-work` checks the change from outside it: quality, performance, accessibility and security.
- `/learn-work` updates the project's knowledge from what happened, and records the product owner's sign-off.
- `/view-work` shows where the work stands.

Rules for every command:

- **The command orchestrates; skills hold the practice.** Follow the command's steps in order.
  When a step names a skill, use that skill for the work.
- **Sub-agents only where something must stay unseen.** When a step names an agent (the test writer, the builder, a reviewer, the gatherer of the context), pass it exactly what the step lists and nothing on the
  agent's "Never receives" list.
- **Ask once, and wait for a plain yes.** Gather the questions, ask them together with a proposed
  answer each, and wait for the person's typed reply. "Sounds good" is not a yes. Each stop can be
  turned off in `human:` in `.garura/core/config.yaml`.

## Context

Each run gathers the practice pages it needs once. The command starts the `context-gatherer` agent, which
alone calls the context tool; a script copies the pages into the run's `pages/` folder, and every skill
and agent reads those copies. Never call the tool or read a context file anywhere else during a run. A
run that stops because a page is missing says which one, and where to put it.

## Talking to the person

Lead with what the person works on: the product, the feature, the outcome. File paths, ids
and field names go after that, never in the first line.
