# ADR 077 — Engineering Practice Is Kept as Context Pages in Garura's Own Words

**Status:** Proposed
**Date:** 2026-12-12
**Level:** framework
**Decided by:** — (proposed; the person who accepts it signs here) · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Affects:** `core/components/context/knowledge/` (the engineering practice pages); `core/components/context/standards/rules/` (the practice rules); the 11 command skills (ADR 073); the component linter (`core/tools/lint-components`)
**ICE impact:** Each command's `reference/ice.md` may name the practice it follows (for example test-first order in `build-work`); no existing ICE changes.
**Business intent check:** none — where engineering practice is kept and how it is checked; no business intent and no kind changes.
**Related:** ADR 072, ADR 073, ADR 074, ADR 076, #1084

## Context

In the bake-off of 2026-12-12 the reference command set (a published open-source set of coding commands) built code that passed 38 of 38 hidden acceptance tests for $4.50. Its lead on BUILD came from "technology, tasks and interfaces" (`docs/evals/bakeoff/findings-2026-12-12.md`, §2 and §6). Garura's compiled plays ranked last on BUILD. The findings list what to bring across: API contracts, test-first order, task sizing, simplification, ADR rigour, a quality floor, a doubt review and source-grounded stack choices (findings §4 "Change").

Engineering practice such as this is published and widely shared. It belongs to no one project, and Garura needs it in a form its commands, skills and agents can read.

## Decision

### 1. Practice lives in context pages; procedures live in skills

Stable rules and checklists (how to size a task, what an interface contract holds, what a reviewer looks at) go into context pages, as knowledge shelves or standards (ADR 076). Each command lists the pages it reads in the `context` block of its `reference/run.yaml`;
its run gathers them, and its skills and agents read the copies (ADR 039, section 3). Procedures, the steps a command or a skill takes, stay in the command and skill files.

### 2. The pages are written in Garura's own words

The practice draws on published engineering practice. Garura does not claim to have invented it. Every page is written in Garura's own words, rules and naming, and says nothing about where an idea first appeared.

### 3. Every practice page is asked for, and every page asked for exists

Each practice page must be named in the `context` block of at least one command, with the skill, agent or
command that reads it. Each page a block names must exist. The component linter checks both (the rules
`context-pages/unused-page` and `context-pages/no-such-page`), so a page nobody reads and a request for a
page that is not there each fail the check. A page about an architecture, a technology or a subject is
chosen by what the work is, so for those three shelves one entry for the whole shelf is enough. A few
pages are for the people who build Garura or for a script, and no run reads them; the linter names each
with who does.

### 4. When Garura's design and common practice disagree

Where the reference command set's design and Garura's conflict, the reference design is the default. A Garura addition is kept only where the bake-off backed it: the light product model (ADR 075), the fresh-eyes review, trace-or-label and supersede. The separate test writer and the hidden eval are on trial in the build test (`tasks/plan.md`, Tests) and stay only if that test backs them.

## Consequences

### Positive

- The commands start from engineering practice that built working code in the test, not from Garura's untested plays.
- A practice page nobody asks for cannot sit unread, and a command cannot ask for a page that is missing.

### Negative / Risks

- Practice changes over time. Garura's pages do not follow it by themselves; someone must compare and update them on purpose.
- Writing a page in Garura's own words can drop a detail that made the original practice work; the head-to-head tests in `tasks/plan.md` are the check.

## Alternatives Considered

- **Install the reference command set beside Garura and call it** — two sets of commands, with clashing names (`/plan`, `/review`, `/ship` are taken by the coding tool too), and no place for Garura's model or context rules.
- **Copy its files whole** — they would carry another project's naming and duplicate what context already holds.
- **Write the practice from nothing, ignoring published work** — the bake-off showed that the published practice works; starting from nothing throws that away.

## Work This Creates

- Write the engineering practice pages (task 3 of `tasks/todo.md`).
- Add the two linter checks: a practice page that nobody asks for, and a request for a page that does not exist.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §2, §4, §6
- `tasks/plan.md` ("The 11 commands", "Tests")
