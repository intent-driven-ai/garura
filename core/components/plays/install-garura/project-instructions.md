# CLAUDE.md

This project uses Garura commands. These rules tell Claude Code how to run them here.

## How commands run

A command is a slash command (`/<command>`). It is a written procedure with its own intent
(what it must do, what it must never do, and how to check it). Claude Code reads it, follows it
step by step, hands domain work to agents through the Task tool, and the agents use skills to
do the work. A command keeps the plan and the task list of the change in `tasks/plan.md` and
`tasks/todo.md`, and its notes under the issue it works on, in the project's short-term
context (`stm.base-path` in `.garura/core/config.yaml`).

The 11 commands, one for each step of getting work to done:

- `/specify-product` scopes a requirement into a product specification.
- `/design-ux` designs how the product looks and behaves for the people who use it.
- `/design-tech` designs the technical solution, with the quality bar and the decisions behind it.
- `/shape-work` finds or opens the change's issue, and writes its plan and task list.
- `/build-work` builds the change task by task and unit-tests it.
- `/fix-work` finds the cause of a bug and fixes it.
- `/review-work` reviews the change and raises it as a pull request.
- `/merge-work` merges an approved pull request and cleans up its branch.
- `/validate-work` checks the change from outside it: quality, performance, accessibility and security.
- `/learn-work` updates the project's knowledge from what happened, and records the product owner's sign-off.
- `/view-work` shows where the work stands.

Rules for every command:

- **Agent-first.** Hand domain work to the agent the command names. Do not do it with tools
  directly when an agent covers it.
- **Agents gather context; skills do the work.** An agent puts the context a skill needs on
  disk, and the skill produces the result.
- **Explicit approvals.** At a checkpoint, never use `AskUserQuestion`. Show a short summary
  and wait for the person's typed reply.

## Context

Agents reach context only through the context tool (`.garura/core/tools/context/`), as its
guide says. Never read a context file by its path.

## Talking to the person

Lead with what the person works on: the product, the feature, the outcome. File paths, ids
and field names go after that, never in the first line.
