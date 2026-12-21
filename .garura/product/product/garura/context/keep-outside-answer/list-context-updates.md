# Feature: List the context updates by state

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A person or a script sees the context updates of every issue, oldest first, or only those in one state, and changes nothing.

## Context
- Who: a person at a terminal, or a command's script [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: deciding (fn-decide-context-update); deciding in a review tool (fn-decide-in-review-tool).

## Expectation
- What the person sees and enters: a state (waiting, approved, rejected or applied), or none for all [3].
- When it is refused: never.
- What the product keeps: nothing [3].
- What it sends: each context update with its id, issue, what is missing, target, draft, source, who asked and when, whether it blocks, and who decided, when and where [3] [4].
- Rules:
  - It lists the updates of every issue, by id, oldest first [5].
  - Whether an update blocks is shown; nothing holds the work for it, and the work goes on [4].
  - A command's script finds the answers from outside of its own issue and role this way [2].
- Acceptance criteria:
  - Given one waiting update that blocks and one decided, when the waiting are listed, then only the first is, marked as blocking [3] (proven by [6])
  - Given two updates, when all are listed, then both are, each with its own id [5] (proven by [6])
  - Must never: listing changes an update [3] (not proven by a test)
  - Must never: two updates share an id [5] (proven by [6])
- Example: The product owner lists the waiting updates and sees issue 12's answer on customer data, marked as blocking.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:5-10
- [2] code: garura:core/components/commands/_shared/handoff.py:227-237
- [3] code: garura:core/tools/context/updates.py:138-139
- [4] code: garura:core/tools/context/updates.py:126-133
- [5] code: garura:core/tools/context/updates.py:51-63
- [6] test: garura:core/tools/context/test_context.py:749-756
