# Feature: Say what each kind of work item means

Recommended: R73, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
Each kind of work item Garura files has one agreed meaning, shown to a team when it sets up its project, so everyone files work the same way [1].

## Context
- Who: a team lead, setting up the project (A9) [1].
- Depends on: A9.
- Read first: bi-35; fn-open-issue-with-kind.
- Out of scope: which kind a piece of work is given (C4, C6).

## Expectation
- What the person sees and enters: each kind with its meaning, when the project is set up [1].
- When it is refused: never.
- What the product keeps: the meaning of each kind of work item [1].
- What it sends: nothing.
- Rules:
  - One meaning for each kind [1].
  - Today no part says what each kind means [2].
- Acceptance criteria:
  - Given a team setting up its project, when the set-up runs, then each kind is shown with its meaning [1]
  - Given a kind Garura files, when a person looks it up, then it has exactly one meaning [1]
  - Must never: a kind Garura files has no meaning written [1]
  - Must never: one kind has two meanings [1]
- Example: at set-up a team reads that a Spike is time-boxed research with no code to merge.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:35
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:43
- [3] person: statement-2026-12-21-c21-recs.md:1
