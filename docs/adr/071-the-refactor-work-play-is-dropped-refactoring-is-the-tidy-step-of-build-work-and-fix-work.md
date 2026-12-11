# ADR 071 — The /refactor-work Play Is Dropped; Refactoring Is the Tidy Step of /build-work and /fix-work

**Status:** Accepted
**Date:** 2026-12-11
**Level:** framework
**Decided by:** the product owner · **Decided in:** #1078 (drop the /refactor-work play), the session of 2026-12-11
**Affects:** `core/components/plays/refactor-work/` (deleted in its own change under #1078, after this ADR is accepted and merged); `core/config.yaml` (line 224, the gate switch `refactor-work: off`); `core/components/memory/standards/rules/pipeline-next.md` (line 70, the Next-line entry, and line 68's heading "Defect and refactor lanes"); `core/components/memory/standards/rules/pipeline-position.md` (line 12, the list of plays with position `both`); `core/components/memory/standards/rules/rename-map.yaml` (lines 22 and 56: `refactor` and `refactor-code` map to `null`); `core/components/memory/standards/rules/play-patterns.md` (lines 24–26, the evidence for the one-commit-at-a-time pattern); the stale notes of `core/components/skills/derive-blast-radius/`, `scan-test-harness/`, `scan-test-surface/` and `check-generated-tests/`; `core/components/skills/author-regression-test/` (its last caller goes); `docs/components/plays.md` (line 360); `docs/philosophy/garura-reference-implementation.md` (line 108 and the agent tables at lines 222, 223, 226, 229, 382, 396 and 400)
**ICE impact:** The ICE of `/refactor-work` (`core/components/plays/refactor-work/reference/ice.md`) goes with the play. No other play's goal, limit, failure condition or scenario changes: `/build-work`'s Step 9 Tidy and `/fix-work`'s Step 7 Tidy, with their checks that every test still passes after the tidy, stay as they are. No product ICE changes: BI-3's capabilities already hold refactoring as that tidy step, and a play is not a node of the product model.
**Business intent check:** none — no business intent changes. BI-3 asks for building and fixing code test first, each "then tidy it", and asks for no standalone refactor play; no page in `.garura/product/product-os/intents/` names the play, and the Business Intent kind does not change.
**Related:** ADR 051, ADR 053, ADR 023, ADR 066, ADR 059, #1078, #1074, #1076, #855

## Context

`/refactor-work` improves a named piece of code without changing what it does. It pins the current behaviour with tests, shows a refactor plan, refactors, and proves that the tests pass before and after. It is marked stale: its own note says it "waits for a rebuild on test skills that are not stale (#855)". It still calls `author-regression-test`, a skill that #1076 retired.

Today `/build-work` (#1074) and `/fix-work` (#1076) were rebuilt for BI-3, the business intent that takes work from design to code. Both now end with a tidy step: the builder improves how the code is written, never what it does, and a check proves that every test still passes after the tidy.

BI-3 has no refactor capability. Its capability pages hold refactoring as that tidy step, in the product owner's words: "then you refactor if needed" (`build-work-test-first/capability.md`, lines 9 and 92; `fix-defects-test-first/capability.md`, line 10). The same page says the old standalone tidy play is stale (`build-work-test-first/capability.md`, line 33).

So the play waits for a rebuild that no business intent asks for. Garura's rule for this case is in `CLAUDE.md`: a play whose job is gone is dropped, with an ADR, as ADR 051 did for `/next`.

No older ADR is superseded or amended. ADR 023 gives refactoring no lane of its own in its decision, ADR 053 §4 does not list this play among the stale plays it keeps, and ADR 066 §1 keeps the verb `refactor` for the Builder role, which this decision does not change.

## For the Person Who Accepts This

### Five stale skills lose the last play that would ever call them

- **What and where:** `core/components/skills/derive-blast-radius/`, `scan-test-harness/`, `scan-test-surface/` and `check-generated-tests/` (each `SKILL.md`, line 8), and `core/components/skills/author-regression-test/` (lines 8–9).
- **What is wrong, or worth knowing:** four of them carry a note that waits for this play's rebuild. `derive-blast-radius` "waits for the rebuild of the test skills of /refactor-work (#855)"; `scan-test-harness` "waits for the rebuild of /refactor-work and /build-work (#855)"; `scan-test-surface` and `check-generated-tests` "waits for the rebuild of /refactor-work (#855)". `/build-work` was rebuilt in #1074 without `scan-test-harness`. `author-regression-test` was retired by #1076, and `/refactor-work` (its `SKILL.md`, lines 50 and 146) is the only play left that names it; the stale `author-fix-design` and `author-rca` still mention it in their text.
- **Why it matters:** once the play is deleted, these five skills wait for a rebuild that no plan holds. A maintainer who reads their notes would think a refactor play is coming back, and the install keeps laying skills that nothing runs.
- **What this decision does:** nothing to the skills themselves. It records that they have no caller once the play goes; the brief does not ask to delete them.
- **What you decide:** decided by the product owner on 2026-12-11 — the five skills are deleted with the play, in the same #1078 change.

### The BI-3 model pages still name the old play, and one says the fix has no tidy

- **What and where:** pages of the product model under `.garura/product/product-os/software-delivery-planning/`: `build-work-test-first/capability.md` (lines 33 and 114), `build-work-test-first/fn-build-code-to-pass/feature.md` (lines 32, 126 and 127), `fix-defects-test-first/capability.md` (line 123), `fix-defects-test-first/fn-fix-defect-code/feature.md` (lines 30 and 94) and `fix-defects-test-first/fn-understand-defect/feature.md` (lines 82 and 83).
- **What is wrong, or worth knowing:** these pages name the play by its old name, `/refactor-code`, and cite files under `core/components/plays/refactor-code/`, which #1044 renamed to `refactor-work` and which this decision deletes. `fn-fix-defect-code/feature.md` line 30 says "There is no tidy. The old play that tidies code, /refactor-code, is stale." Since #1076, `/fix-work` has a tidy step (Step 7), and the capability page above that feature (`fix-defects-test-first/capability.md`, line 10) already says "Then the tidy".
- **Why it matters:** an agent that reads the feature page to build or check the fix work reads that the fix has no tidy. That contradicts the feature's own capability and the play. The cited paths lead to no file.
- **What this decision does:** nothing. Model pages are written through the `product-os-keeper` agent and a page skill, not by an ADR. These lines are notes of what was found on the way, and git keeps the cited files.
- **What you decide:** decided by the product owner on 2026-12-11 — the pages are corrected in a separate change, through `product-os-keeper` and a page skill, starting with the "There is no tidy" line.

### The verb refactor stays in the Builder role with no play using it

- **What and where:** `core/components/memory/standards/rules/naming.md` line 40 and `naming.yaml` lines 9 and 21; ADR 066 §1, the roles table ("Builder | build, fix, refactor").
- **What is wrong, or worth knowing:** after the drop, `build` and `fix` each name a play (`/build-work`, `/fix-work`, `/build-play`, `/fix-play`), and `refactor` names none. `naming.yaml` line 21 still defines it: "Builder. Improve code without changing what it does."
- **Why it matters:** a verb with no play does not trouble the linter, but a reader of the naming rules may look for a refactor play that is not there.
- **What this decision does:** keeps the verb, so that a standalone refactor capability built later through `/specify-capabilities` can name its play with it.
- **What you decide:** nothing, unless you want the verb taken out of the Builder role now.

## Decision

### 1. Drop `/refactor-work`

The play, its ICE, its scripts and its stop condition are deleted. The deletion is its own change under #1078, made after this ADR is accepted and merged. Git keeps the history.

### 2. Refactoring is the tidy step inside `/build-work` and `/fix-work`

Code is tidied as the last building step of the play that wrote or fixed it, and the check proves that every test still passes after the tidy. No play of its own does it.

### 3. A standalone tidy of existing code starts as a capability

If a person ever wants to tidy code that no build or fix is touching, that need starts as a capability through `/specify-capabilities`. A play is then built from that capability's ICE. It is not this play brought back.

### 4. What else changes with the deletion

- The five skills that lose their last caller are deleted in the same change: `derive-blast-radius`, `scan-test-harness`, `scan-test-surface`, `check-generated-tests` and `author-regression-test`.
- The gate switch `refactor-work` leaves `core/config.yaml`.
- The Next-line entry for `refactor-work` leaves `pipeline-next.md`, and the play leaves the position list in `pipeline-position.md`.
- In `rename-map.yaml`, the old names `refactor` and `refactor-code` map to `null`, as ADR 059 did for the removed knowledge plays, so the old-name check still reports them and the install lays nothing for them.
- The rows and lines that name the play leave `docs/components/plays.md` and `docs/philosophy/garura-reference-implementation.md`, and `play-patterns.md` gets another source for its evidence, or a note that the play was dropped.

## Consequences

### Positive

- Tidying has one home in each lane, inside the play that wrote or fixed the code, with a check that runs every test after it.
- The source no longer holds a stale play that names a retired skill and suggests work no plan holds.
- The pattern stays the same as for `/next` (ADR 051): a play whose job is gone is deleted, not rebuilt.

### Negative / Risks

- No play tidies code that no build or fix is touching. Until a refactor capability exists, that work has no play.
- The play's checks that a refactor kept behaviour (`check_behavior_preserved.py`, `check_refactor_scope.py`) and its characterization-test step leave the source. A later refactor play would rebuild them from its own ICE; git holds the old ones.
- Five stale skills have no caller left, and model pages still cite the deleted play (see For the Person Who Accepts This).

## Alternatives Considered

- **Rebuild `/refactor-work` for BI-3, like `/build-work` and `/fix-work`** — no capability or business intent asks for it, so the play would have nothing to be compiled from, and it would do again what the tidy steps already do.
- **Keep it stale as it is** — it stays in the source and in its review lists, names a retired skill, and keeps suggesting work that is not planned.
- **Add a standalone refactor capability to the model first, then rebuild the play** — lost for now: the product owner chose to drop it. This stays open as a future capability through `/specify-capabilities` if the need appears.

## Work This Creates

- #1078, in its own change after acceptance: delete `core/components/plays/refactor-work/` and change the files in the Affects list.
- #1078, in the same change: delete the five skills that lose their last caller — `derive-blast-radius`, `scan-test-harness`, `scan-test-surface`, `check-generated-tests` and `author-regression-test`.
- A separate issue: correct the BI-3 model pages that still name `/refactor-code`, starting with `fn-fix-defect-code/feature.md` line 30 ("There is no tidy").
- If it is ever wanted: a standalone refactor capability through `/specify-capabilities`, and a new play built from its ICE.

## References

- `.garura/product/product-os/software-delivery-planning/build-work-test-first/capability.md` — lines 9, 33 and 92
- `.garura/product/product-os/software-delivery-planning/fix-defects-test-first/capability.md` — line 10
- `core/components/plays/refactor-work/SKILL.md` — lines 6–7 (stale), 50 and 146 (calls `author-regression-test`)
- `CLAUDE.md`, Play Pipeline Rules — "A play that served only a flow that is gone is dropped, with an ADR (ADR 051, /next)."
- ADR 051 — the `/next` play is dropped; the plan is the work list
