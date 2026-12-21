# Feature: Land each approved tracker write once

Recommended: R69, from a document

Serves: bi-35   ·   Stage: confirmed - 2026-12-21

## Intent
The tracker writes a person approved land one at a time, each recorded as it is made, so a run again after a stop never makes an issue twice [1].

## Context
- Who: the product, for the person who approved the writes (A10) [1].
- Depends on: A10.
- Read first: bi-35; DATA.md, The record of approved tracker writes.
- Out of scope: what the writes are and who approves them (C4, C11).

## Expectation
- What the person sees and enters: nothing beyond their approval [1].
- When it is refused:
  - Reach the tracker > the host could not say or refused
- What the product keeps: the record of approved tracker writes [1].
- What it sends: each approved write to the tracker, once [1].
- Rules:
  - Each write is recorded as made before the next one starts [1].
  - A run again after a stop starts at the first write not yet made [1].
  - Garura did this once and dropped it [2].
- Acceptance criteria:
  - Given three approved writes and a stop after the second, when the run goes again, then only the third is made [1]
  - Given every write made, when the run goes again, then nothing is sent [1]
  - Must never: a run again makes an issue a second time [1]
  - Must never: a write nobody approved is made [1]
- Example: a session approves an epic and two stories; the tracker is down after the epic; the next run makes the two stories only.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/track-execution/capability.md:30
- [2] code: garura:core/components/plays/install-garura/scripts/rename-map.yaml:65
- [3] person: statement-2026-12-21-c21-recs.md:1
