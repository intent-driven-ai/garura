# ADR 072 — Garura Is One Edition of Eleven Commands, and the Heavier Product-Management Version Is Removed

**Status:** Accepted
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Supersedes:** ADR 023 (in full) · ADR 024 (in full) · ADR 028 (in full) · ADR 029 (in full) · ADR 032 (in full) · ADR 041 (in full) · ADR 043 (in full) · ADR 044 (in full) · ADR 045 (in full) · ADR 052 (in full) · ADR 056 (in full) · ADR 058 (in full) · ADR 059 (in full) · ADR 060 (in full) · ADR 061 (in full) · ADR 062 (in full) · ADR 063 (in full) · ADR 064 (in full) · ADR 068 (in full) · ADR 069 (in full) · ADR 048 (in part — §1, §2, §3 and §5: the plan as the thread, slices, epics and stories, the epic record) · ADR 065 (in part — §1, the two model-index skills, and §2, deleting a plan)
**Amends:** ADR 066 — §3, loops: no loop is kept · ADR 055 — §5, the named source-only parts: of the plays and skills it lists, only `install-garura` and `uninstall-garura` remain
**Affects:** every play in `core/components/plays/` except `install-garura` and `uninstall-garura`; `core/components/loops/` (the loop `loop-product-spec` and `_shared/loop-run.md`); the skills and agents only those plays use; `core/components/plays/_shared/play-close.md`; `core/tools/plan/`, `core/tools/rebuild-eval/`, `core/tools/lint-play/`; `docs/components/plays.md`, `docs/components/loops.md`; `docs/standards/harness-standard.md` (principles 1, 7 and 8); `CLAUDE.md` (Play Pipeline Rules, Work Tracking)
**ICE impact:** The ICE of every removed play and loop (each `reference/ice.md`) goes with it; git keeps them. The 11 commands get new ICE files (ADR 074). No product ICE changes.
**Business intent check:** none — no person's business intent changes, and the Business Intent kind is settled in ADR 075, not here. Garura's own intent pages under `.garura/product/` stay as data.
**Related:** ADR 073, ADR 074, ADR 075, ADR 076, ADR 077, ADR 051, ADR 053, ADR 071, #1084

## Context

On 2026-12-11 and 2026-12-12 the product owner ran a measured bake-off. Two briefs from different fields, a physiotherapy clinic and an accounting firm, each followed by a change that reverses an earlier decision, went through three systems: Garura's compiled specify plays, the published reference commands (`/spec`, `/plan`, `/build`), and a hand-written IDSD skill. Two blind judges ranked every output for TRUST (can a product owner trust it as the record of what was asked) and BUILD (can a coding agent build from it).

Garura's plays came last on TRUST and BUILD in every judgment, at $10.60 to $10.86 per brief (`docs/evals/bakeoff/findings-2026-12-12.md`, §1). In a full build run, Garura's chain (specify, design-slice, shape-plan, design-eval, build-work) spent about $53 over about 153 minutes and built nothing: an unconfirmed duplicate business intent blocked `/shape-plan`, Phoenix memory older than the installed plays halted `/design-eval`, and landing the intent pages closed the intent issue early (findings §4, defect 5; the final cost and time were reported in #1084 after the findings file was written, which holds the part-way figure of $30.31 and 85 minutes in §6). The reference build passed 38 of 38 hidden acceptance tests for $4.50 in about 12.5 minutes. The hand-written IDSD v4 skill with a light design step ranked first on BUILD in 4 of 4 judgments and first or second on TRUST.

The heavy chain of plays, loops, slices, plans and epics is the part that cost the most and delivered the least.

## Decision

### 1. One edition, 11 commands

Garura is one edition of 11 commands, one for each step of the work (named in ADR 073). There is no "full edition" now. A product-management step (plans, tracker linking, drift checks) is added later only where a real project shows the need, each through its own ADR.

### 2. The heavier version is removed

Every play, loop, and skill or agent that only those plays use is deleted from `core/components/`. This includes the shaping chain (`design-slice`, `shape-plan`, `design-eval`, `reshape-plan`), the plan views (`view-plan`, `list-plans`, `list-issues`), the specify plays, the design-lens plays, `validate-slice`, `validate-uat`, `release-increment`, `learn-outcomes`, `start-work`, `commit-work`, `design-adr`, `specify-ontology`, the compiler plays (ADR 074) and the loop `loop-product-spec`. Git keeps them; nothing is archived in the tree (as ADR 050 did for the intent-epic pipeline). The plays named `build-work`, `fix-work`, `review-work`, `merge-work` and `validate-work` are rewritten from scratch as commands (ADR 074), not kept as they are.

### 3. Two admin tools stay

`install-garura` and `uninstall-garura` stay as admin tools for putting Garura into a project and taking it out. They are not among the 11 commands.

### 4. Garura's own data stays

Garura's `.garura/` data (its product model, intent pages and plan files) stays as data. Nothing reads the plan files once the plan plays are gone; they are kept as history.

### 5. One issue, one branch, one pull request

Work is tracked as one issue, one branch and one pull request off `main`. Plan branches (`plan/<id>/base`), epics, Feature issues and slices go with the plays that made them.

## Consequences

### Positive

- The framework a person learns shrinks from 36 plays and a loop to 11 commands.
- The parts that blocked the build run (duplicate-intent gate, memory-version halt, early issue close) are gone with the plays that held them.
- Each command can be tested head to head against its match in the reference command set (`tasks/plan.md`, Tests).

### Negative / Risks

- Traceability from a business intent through a plan to an epic goes. A team that needs it waits for a later ADR.
- Many older ADRs now describe parts that no longer exist; a reader must follow the forward pointers.
- The removal touches docs, the linter's source-only list and `CLAUDE.md`; a missed reference leaves a dead pointer.

## Alternatives Considered

- **Keep a full edition beside the lite one** — two editions double the upkeep, and the bake-off gave no evidence that the heavy parts earn their cost.
- **Repair the heavy chain's defects and rerun** — the eight defects in findings §4 sit in the chain's design (gates, cascades, per-play memory reads), not in single lines.
- **Archive the removed parts in the tree** — ADR 050 already chose deletion over archive; git keeps them.

## For the Person Who Accepts This

### The build-run figures are not yet in the findings file

- **What and where:** `docs/evals/bakeoff/findings-2026-12-12.md`, §6 "Not finished".
- **What is wrong, or worth knowing:** §6 says Garura's build was "still running" at $30.31 and 85 minutes. The final $53 over 153 minutes with nothing built is stated in #1084, not in the file.
- **Why it matters:** this ADR's main evidence for removal rests partly on the final figure; a later reader of the file sees only the part-way one.
- **What this decision does:** nothing — it cites both and says which is where.
- **What you decide:** whether the findings file gets a closing line with the final build figures.

### /design-adr goes; recording ADRs moves into design-tech

- **What and where:** the play `core/components/plays/design-adr/` and the skill `author-decision` with its `scripts/adr.py`.
- **What is wrong, or worth knowing:** `/design-adr` is not one of the 11 commands. `tasks/plan.md` gives ADRs to `design-tech` (step 3, "Technical design (+ quality bar, ADRs)").
- **Why it matters:** these six ADRs were written with `adr.py`; if the script is deleted with the play, the next ADR has no linter.
- **What this decision does:** assumes `adr.py` is kept as a script `design-tech` calls; the `/design-adr` play itself goes.
- **What you decide:** confirm that `adr.py` stays.

### Both points are settled

- **What and where:** the two points above.
- **What is wrong, or worth knowing:** nothing is left open.
- **Why it matters:** a later reader should not look for an answer that was given.
- **What this decision does:** the findings file now holds the final figures, and `adr.py` was kept with the `author-decision` skill.
- **What you decide:** nothing.

## Work This Creates

- Delete the parts in §2 and every reference to them (task 2 of `tasks/todo.md`).
- Rewrite `docs/standards/harness-standard.md` principles 1, 7 and 8, `CLAUDE.md`'s Play Pipeline Rules and Work Tracking, and `docs/components/`.
- Write the forward pointers on every ADR listed above, after acceptance.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §1, §4, §6
- `tasks/plan.md`, `tasks/todo.md`
- #1084
