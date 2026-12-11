# Decision brief (#1078)

Shape: markdown (a framework decision), in docs/adr/.

## Decision

Drop the /refactor-work play. Delete its folder in its own change under #1078, after this ADR is accepted and merged.
Refactoring is the tidy step inside /build-work and /fix-work, not a play of its own. A standalone tidy of existing
code, if it is ever wanted, starts as a capability through /specify-capabilities, not as this play.

## Why now

/build-work (#1074) and /fix-work (#1076) were rebuilt today for BI-3 (Design → Code), and both now end with a tidy
step whose check proves every test still passes after it. BI-3 has no refactor capability: its capability pages hold
refactoring as that tidy step — "then you refactor if needed" (build-work-test-first/capability.md, lines 9 and 92;
fix-defects-test-first/capability.md, line 10) — and say the old standalone tidy play is stale (build-work-test-first/
capability.md, line 33). /refactor-work is marked stale, waits for a rebuild no business intent asks for, and still
names author-regression-test, which #1076 retired. CLAUDE.md says a play whose job is gone is dropped, with an ADR,
as ADR 051 did for /next.

## Options considered

- Rebuild /refactor-work for BI-3, like /build-work and /fix-work. Lost: no capability or business intent asks for
  it, so the play would have nothing to be compiled from; and it would do again what the tidy steps already do.
- Keep it stale as it is. Lost: it stays in the source and its review lists, names a retired skill, and keeps
  suggesting work that is not planned.
- Add a standalone refactor capability to the model first, then rebuild the play. Lost for now: the product owner
  chose to drop it; this stays open as a future capability through /specify-capabilities if the need appears.

## Decided by

the product owner

## Decided in

#1078, on 2026-12-11 ("drop it with an ADR"), after the reading of BI-3 in this session.
