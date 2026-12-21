# Feature: Measure speed against the quality bar's numbers

Serves: bi-22   ·   Stage: confirmed - 2026-12-21

## Intent
A performance auditor measures each speed or size number the quality bar sets, with the command the bar names, and writes "not measured" wherever no tool ran.

## Context
- Who: a performance auditor, started fresh, who never saw the build [1] [2].
- Depends on: none.
- Read first: bi-22, Skip a lens it cannot check.
- Out of scope: the numbers themselves, which /design-tech sets.

## Expectation
- What the person sees and enters: a running address, when there is one [1].
- When it is refused:
  - Audit a lens > auditor stopped
- What the product keeps: the auditor's answer, as DATA.md names it [3].
- What it sends: nothing.
- Rules:
  - It covers every kind of work: web pages, API responses, start-up and setup, and batch jobs [4] [5].
  - Each number is measured with its own command, at least three times when a run takes under a minute; it never installs a tool or guesses, and a check with no address or no tool is "not measured", with why [2].
  - The lens fails when a measured check is over its budget or a measured finding is Critical or High; it passes when one was measured and none failed; with nothing measured it is skipped [6] (proven by [7] [8] [9]).
  - A finding read from the code, not measured, never fails the lens [6] (proven by [8]).
- Acceptance criteria:
  - Given a measured p95 of 340 ms against a budget of 200 ms, when judged, then the lens fails and says both numbers [6] (proven by [7])
  - Given a start-up of 0.2 s against 0.5 s, when judged, then the lens passes [6] (proven by [9])
  - Must never: a number no tool measured appears as a measurement [10] [2] [6] (proven by [8])
  - Must never: a finding of "potential impact" fails the lens [6] (proven by [8])
- Example: the bar asks "--help in under 0.5 s"; the auditor runs the bar's command three times, gets 0.2 s, and the lens passes.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/SKILL.md:67-75
- [2] code: garura:core/components/agents/performance-auditor.md:40-62
- [3] code: garura:core/components/commands/validate-work/scripts/lens_run.py:55-60
- [4] document: garura:core/components/commands/validate-work/reference/ice.md:15
- [5] code: garura:core/components/commands/validate-work/scripts/lens_plan.py:63-68
- [6] code: garura:core/components/commands/validate-work/scripts/verdict.py:88-101
- [7] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:45-50
- [8] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:52-58
- [9] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:60-62
- [10] document: garura:core/components/commands/validate-work/reference/ice.md:23
