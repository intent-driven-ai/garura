# Feature: Split every task until it is an execution unit

Recommended: R15, from the person

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
/shape-work keeps splitting until every task is an execution unit, one that passes every test at once, so no builder gets a task too large to finish [1].

## Context
- Who: the delivery lead plans; the product checks the plan [1].
- Depends on: none.
- Read first: bi-9; Keep each task small.
- Out of scope: the order of the tasks.

## Expectation
- What the person sees and enters: nothing new [1].
- When it is refused:
  - Shape the work > the plan still fails its check
- What the product keeps: each task's size and its estimated hours [1].
- What it sends: nothing.
- Rules:
  - An execution unit is size M or smaller (at most five files), about two hours of agent work or less, with no "and" in its title, at most three acceptance criteria and one part only [1].
  - Any one reason splits a task: a two-file task of more than two hours is split [1].
  - An L task is refused, as an XL task is [1].
  - The size letter is checked against the files listed [1].
  - The check refuses, never warns, and the splitting goes on until every task is one [1].
- Acceptance criteria:
  - Given an L task, when the plan is checked, then it is refused [1]
  - Given a two-file task of three hours, when the plan is checked, then it is refused [1]
  - Given an S task listing four files, when the plan is checked, then it is refused [1]
  - Must never: a task with no estimated hours passes [1]
  - Must never: a task over a limit passes with a warning only [1]
- Example: "Book a visit", size M, three files, four hours, becomes "Choose a time" and "Confirm the booking", about two hours each.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: answers-c4-c5-2026-12-17.md:1
