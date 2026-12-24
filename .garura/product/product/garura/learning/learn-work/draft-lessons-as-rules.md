# Feature: Draft each lesson as a rule with its evidence

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
A lessons analyst turns the evidence into lessons a future run would follow, each citing what it rests on and sorted into one place; it writes none of them there.

## Context
- Who: the lessons analyst, an agent started fresh [1].
- Depends on: Q12.
- Read first: the capability's rules.
- Out of scope: writing a lesson to its place.

## Expectation
- What the person sees and enters: nothing until the page [1].
- When it is refused: never.
- What the product keeps: the lessons, as DATA.md names them [2].
- What it sends: nothing.
- Rules:
  - A context or decision-record lesson is a rule, "When <situation>, <do this>, because <reason>"; a changelog line is one line a user understands [2] [3] [4].
  - A lesson is about the design, the UX or the ways of working, learned from the code, the tests and what happened [13].
  - One place each: the project's context for a rule later work follows, a decision record for a hard-to-undo choice with none, the changelog for what a user notices [3].
  - It reconciles each context lesson with what the context gave it: the same rule is dropped, a contradicted page superseded [5].
  - Roles, never names; a one-off is left out, with why; what only the person settles is a question with its proposed answer [6] [7].
- Acceptance criteria:
  - Given a context page the evidence contradicts, when drafted, then the lesson supersedes it [5] (not proven by a test)
  - Given a full run, when it closes, then it shows what the lessons analyst asked and which tier answered [8] [1] (proven by [9])
  - Must never: the lessons analyst writes a context page, a record or a changelog line [10] (not proven by a test)
  - Must never: a lesson cites a fact the collection lacks [11] (proven by [12])
- Example: L1: "When a form takes a date, parse it before comparing it, because a text comparison let a past date through", citing E4 and E9.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:43-48
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:19-24
- [3] code: garura:core/components/skills/author-lessons/SKILL.md:71-82
- [4] document: garura:core/components/commands/learn-work/reference/ice.md:12
- [5] code: garura:core/components/skills/author-lessons/SKILL.md:103-113
- [6] code: garura:core/components/skills/author-lessons/SKILL.md:61-67
- [7] code: garura:core/components/skills/author-lessons/SKILL.md:115-121
- [8] document: garura:core/components/commands/learn-work/reference/ice.md:50
- [9] test: garura:core/components/commands/learn-work/scripts/test_run_manifest.py:108-118
- [10] code: garura:core/components/skills/author-lessons/SKILL.md:15-17
- [11] code: garura:core/components/commands/learn-work/scripts/lessons.py:136-141
- [12] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:76-85
- [13] person: statement-2026-12-17-c10.md:1
