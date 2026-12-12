# ADR 077 — Engineering Practice Is Adapted From agent-skills Under Its MIT Licence, With a Notice on Every Adapted File

**Status:** Proposed
**Date:** 2026-12-12
**Level:** framework
**Decided by:** — (proposed; the person who accepts it signs here) · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Affects:** `core/components/memory/knowledge/` (new engineering shelves); `core/components/memory/standards/` (new rules); the 11 command skills (ADR 073); `THIRD_PARTY_NOTICES.md` (new, at the repo root); `README.md` (a pointer to the notices)
**ICE impact:** Each command's `reference/ice.md` may name the adapted practice it follows (for example test-first order in `build-work`); no existing ICE changes.
**Business intent check:** none — where engineering practice comes from and how it is credited; no business intent and no kind changes.
**Related:** ADR 072, ADR 073, ADR 074, ADR 076, #1084

## Context

In the bake-off of 2026-12-12 the agent-skills project (`addyosmani/agent-skills`, MIT licence) built code that passed 38 of 38 hidden acceptance tests for $4.50, and its lead on BUILD came from "technology, tasks and interfaces" (`docs/evals/bakeoff/findings-2026-12-12.md`, §2 and §6). Garura's compiled plays ranked last on BUILD. The findings list what to bring across: API contracts, test-first order, task sizing, simplification, ADR rigour, a quality floor, a doubt review and source-grounded stack choices (findings §4 "Change"). `tasks/plan.md` maps each of the 11 commands to the agent-skills commands and skills it follows.

That project is under the MIT licence, which lets Garura copy and adapt it on one condition: the copyright notice and the permission notice go with every copy or substantial part. Garura's own licence is the GNU GPL version 3 (`LICENSE`).

## Decision

### 1. Which commit

Practice is adapted from `addyosmani/agent-skills` at commit `57d90c8`. A later commit is adopted only by a new change that names it.

### 2. Where each kind of practice goes

Stable rules (for example how to size a task or what an interface contract holds) go into context, as knowledge shelves or standards (ADR 076). Procedures (the steps a command takes) go into the command skills. Nothing is copied wholesale: each adapted file is rewritten to Garura's words, rules and naming.

### 3. Every adapted file says where it came from

Each adapted file carries the line `Adapted from addyosmani/agent-skills@57d90c8 <path> (MIT)`, where `<path>` is the source file in that project.

### 4. The licence text is kept once

`THIRD_PARTY_NOTICES.md` at the repo root holds the full MIT licence text with its copyright line, "Copyright (c) 2025 Addy Osmani", and lists every adapted file.

### 5. When the two disagree

Where the agent-skills design and Garura's conflict, the agent-skills design is the default. A Garura addition is kept only where the bake-off backed it: the light product model (ADR 075), the fresh-eyes review, trace-or-label and supersede. The separate test writer and the hidden eval are on trial in the build test (`tasks/plan.md`, Tests) and stay only if that test backs them.

## Consequences

### Positive

- The commands start from engineering practice that built working code in the test, not from Garura's untested plays.
- A reader of any adapted file can find its source and licence.

### Negative / Risks

- When the source project changes, Garura's copies do not follow; someone must compare and adopt a new commit on purpose.
- Rewriting to Garura's words can drop a detail that made the original work; the head-to-head tests in `tasks/plan.md` are the check.

## Alternatives Considered

- **Install agent-skills beside Garura and call it** — two sets of commands, with clashing names (`/plan`, `/review`, `/ship` are taken by the coding tool too), and no place for Garura's model or context rules.
- **Copy the files whole** — they would carry another project's naming and duplicate what context already holds.
- **Write the practice from scratch** — the bake-off showed the published practice works; rewriting it from nothing throws that away.

## For the Person Who Accepts This

### MIT-licensed material inside a GPL-3.0 project

- **What and where:** `LICENSE` at the repo root (GNU GPL version 3) and the new `THIRD_PARTY_NOTICES.md`.
- **What is wrong, or worth knowing:** MIT is listed as compatible with the GPL by the Free Software Foundation (https://www.gnu.org/licenses/license-list.html#Expat — not fetched in this run, so not confirmed here). The MIT notice must still travel with the adapted parts.
- **Why it matters:** a missing notice breaks the one condition of the MIT licence for anyone who copies Garura.
- **What this decision does:** puts the notice on every adapted file and the full text in `THIRD_PARTY_NOTICES.md`.
- **What you decide:** nothing, unless the project wants legal review before release.

## Work This Creates

- Write `THIRD_PARTY_NOTICES.md` and the engineering shelves (task 3 of `tasks/todo.md`).
- Add the adapted-from line to every adapted file as each command is written (tasks 4 to 14).

## References

- https://github.com/addyosmani/agent-skills (commit `57d90c8`)
- `docs/evals/bakeoff/findings-2026-12-12.md` §2, §4, §6
- `tasks/plan.md` ("The 11 commands", "Tests")
