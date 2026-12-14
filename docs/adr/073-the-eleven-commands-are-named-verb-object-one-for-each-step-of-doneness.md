# ADR 073 — The Eleven Commands Are Named Verb-Object, One for Each Step of Doneness

**Status:** Accepted
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Amends:** ADR 066 — §4, the work plays: `start-work` and `commit-work` go, and `review-work` and `merge-work` keep their no-role verbs as commands · ADR 046 — §2's list of built-ins gains `ship` · ADR 030 — §2 and §3, where a change's plan lives and who writes it
**Affects:** `core/components/context/standards/rules/naming.yaml` (the `reserved` list; the meanings of `review` and `learn`); `core/components/context/standards/rules/naming.md` (the plays table); `docs/standards/harness-standard.md` ("Naming, in short" and the role table); `core/tools/lint-components/`; `tasks/plan.md` and `tasks/todo.md` as the home of a change's plan
**ICE impact:** none of its own — it names the commands; what each must do is in its own `reference/ice.md` (ADR 074).
**Business intent check:** none — names and steps of the work only; no business intent and no kind changes.
**Related:** ADR 072, ADR 074, ADR 046, ADR 066, ADR 071, #1084

## Context

ADR 072 cuts Garura to 11 commands. Each needs a name a person learns once, by the naming rules of ADR 046 and ADR 066: `<verb>-<object>`, the verb from `naming.yaml`, never exactly a built-in command of the coding tool.

The product owner works to a list of steps of doneness, from a scoped requirement to a signed-off release. The findings of 2026-12-12 proposed names such as `/land`, `/accept` and `/deploy`, which would need new verbs, and noted that `/design`, `/ship`, `/status`, `/plan`, `/review`, `/verify`, `/init` and `/help` are built-ins (`docs/evals/bakeoff/findings-2026-12-12.md`, §5). The names below use only verbs already in `naming.yaml`.

## Decision

### 1. The 11 commands

| Step of doneness | Command | Verb's role in `naming.yaml` |
|---|---|---|
| 1 Requirement scoped | `specify-product` | Specifier |
| 2 UX designed | `design-ux` | Designer |
| 3 Technical design, with the quality bar and ADRs | `design-tech` | Designer |
| 4 Stories ready | `shape-work` | Orchestrator |
| 5 Developed and unit-tested | `build-work` | Builder |
| Bugs, any time | `fix-work` | Builder |
| 6 Reviewed | `review-work` | no role |
| 6 Merged | `merge-work` | no role |
| 9 Validated: QA, performance, accessibility and security, each a lens | `validate-work` | Validator |
| 7 Knowledge updated, and 10 UAT recorded | `learn-work` | Specifier |
| Any time: where the work stands | `view-work` | Orchestrator |

Every verb is already in `naming.yaml`; no new verb is added. `ux` and `tech` are already allowed short words. No name is exactly a built-in.

### 1a. `merge-work` takes finished work all the way in

Set on 2026-12-13 by the product owner. `merge-work` commits what is left uncommitted and belongs to the work, reviews a commit that has no verdict the way `review-work` does it, and asks for one yes on one page, with the verdict, what nobody checked and the rollback plan. It fixes nothing: when the review asks for changes, it stops. `review-work` stays as its own command, for a review without a merge.

### 2. `ship-work` will do steps 8 and 11

Set on 2026-12-14 by the product owner. One command, `/ship-work <environment>`, will put merged work on a test environment (step 8, deployed) and in production (step 11, released). It is agreed and not built: #1098 (a person ships merged work to a test environment or to production with one command). Until it lands, no command does these two steps, and Garura has 11 commands; with it, 12.

The path it belongs to: `/build-work`, `/merge-work`, `/ship-work test`, `/validate-work`, the sign-off in `/learn-work`, `/ship-work production`. Production always waits for a person's yes, and no setting turns that off.

The verb `ship` takes the place of `release` in `naming.yaml`, with no role.

### 3. `ship` is a reserved name

Claude Code now has `/ship` as a built-in. It joins the `reserved` list in `naming.yaml`, so no Garura part is ever named exactly `ship`. A name may start with it, so `ship-work` is allowed.

### 4. A change's plan lives in `tasks/`

`shape-work` finds or creates the change's one issue and writes its plan to `tasks/plan.md` and its task list to `tasks/todo.md`. The commands keep both current as the work is done. This replaces the plan in the issue's short-term memory folder (`specs/plan.md`) and the `manage-plan` skill of ADR 030.

## Consequences

### Positive

- A person sees which step a command finishes from its name and the table.
- The linter already accepts every name; only `ship` is added to the reserved list.
- The plan sits in the repo where the team and every command can read it.

### Negative / Risks

- `review-work`, `merge-work`, `build-work`, `fix-work` and `validate-work` keep names of plays that did other things; old run records and ADRs use the same names with older meanings.
- `review` in `naming.yaml` means "raise the work for review", and `learn` means "read what happened in the run and correct the spec"; the new `review-work` also reviews, and `learn-work` also records UAT.

## Alternatives Considered

- **Short names (`/specify`, `/build`, `/fix`, `/land`)** — `/plan`, `/review` and `/ship` are built-ins, and a bare verb breaks the verb-object rule a client takes for their own harness.
- **New verbs (`land`, `accept`, `deploy`)** — each would need a new meaning in `naming.yaml`. `land-work` was considered for the step to `main` and `merge-work` was kept; `deploy` says less than `ship`, which covers a test environment and production.
- **Keep `start-work` and `commit-work`** — `shape-work` opens the issue and `build-work` commits task by task, so both would duplicate a step.

## For the Person Who Accepts This

### Two verb meanings no longer match their command

- **What and where:** `core/components/context/standards/rules/naming.yaml`, `play.verbs.review` ("Raise the work for review") and `play.verbs.learn` ("Read what happened in the run and correct the spec").
- **What is wrong, or worth knowing:** `review-work` now runs the review itself (fan-out to reviewers), and `learn-work` also records the product owner's UAT sign-off.
- **Why it matters:** the rule "one verb, one meaning" says the listed meaning is what the verb does; a reader of `naming.yaml` gets the old meaning.
- **What this decision does:** lists the rewording as work; it does not change the file now.
- **What you decide:** nothing beyond accepting the work item.

### Five verbs lose every play

- **What and where:** `naming.yaml`: `reshape`, `list`, `refactor` (roles) and `start`, `commit` (no role).
- **What is wrong, or worth knowing:** after ADR 072 no command uses them; ADR 071 already dropped `/refactor-work`.
- **Why it matters:** a verb with no part is harmless to the linter but tells a reader a role has work it does not have.
- **What this decision does:** nothing: they stay listed, because they do no harm and may be needed again.
- **What you decide:** nothing; settled on acceptance.

## Work This Creates

- Add `ship` to `reserved` in `naming.yaml`, and reword `review` and `learn`.
- Update the plays table in `naming.md` and "Naming, in short" in the harness standard.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §5
- `tasks/plan.md` ("The 11 commands")
- `core/components/context/standards/rules/naming.yaml`
