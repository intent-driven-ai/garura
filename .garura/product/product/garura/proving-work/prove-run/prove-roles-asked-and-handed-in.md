# Feature: Prove each role asked what it must know and handed its work in

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
At the close, each agent is shown to have asked the context tool in its own role and handed its work in, and no work is shown written before a person settled what it rests on.

## Context
- Who: the command's check, at the close, where the roles collect their own context [1].
- Depends on: A8.
- Read first: bi-33; fn-take-agent-form.
- Out of scope: what the tool answers (C14); outside answers (C15); decisions (C16).

## Expectation
- What the person sees and enters: nothing until the close; the record says what each role was told and from where [2].
- When it is refused:
  - Check the run > something missing
- What the product keeps: what is missing and each leak, in the run check's result; what each role was told, by tier, in the run record [1] [2].
- What it sends: nothing beyond the close.
- Rules:
  - The command never calls the context tool; a role uses only its own commands, in its own role [3].
  - Work written before a person settled it, an outside answer approved with no page, or something taken by a setting while the stop is on, leaves the run incomplete [4].
  - Where a command still lists its pages, only the gatherer calls the tool [5].
- Acceptance criteria:
  - Given an agent that never asked, when the run is checked, then "the <role> never asked what it must know" is named [1] (proven by [6])
  - Given an agent that handed nothing in, when the run is checked, then "what the <role> hands in (<job>)" is named [1] (proven by [7])
  - Given an agent that asked in another role, when the run is checked, then it is a leak [3] (proven by [8])
  - Must never: work written before the person settled it goes unnamed [4] (proven by [9])
  - Must never: an outside answer counts as approved with no page the person saw [4] (proven by [10])
- Example: at a checkpoint the builder never asks; the close names "the code-builder never asked what it must know".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/handoff.py:1673-1704
- [2] code: garura:core/components/commands/_shared/handoff.py:1706-1723
- [3] code: garura:core/components/commands/_shared/handoff.py:1679-1694
- [4] code: garura:core/components/commands/_shared/handoff.py:1726-1748
- [5] code: garura:core/components/commands/_shared/run_check.py:1229-1245
- [6] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:127-136
- [7] test: garura:core/components/commands/build-work/scripts/test_run_manifest.py:138-145
- [8] test: garura:core/components/commands/_shared/test_handoff.py:831-843
- [9] test: garura:core/components/commands/_shared/test_handoff.py:851-857
- [10] test: garura:core/components/commands/_shared/test_handoff.py:858-867
