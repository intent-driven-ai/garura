---
id: review/tests
title: "Reviewing tests"
conditions:
  recognises: "the PR changes automated tests"
  signals: ["**/{test,tests,__tests__,spec,e2e,integration,cypress,playwright}/**", "**/*.{test,spec}.*"]
provenance: "seeded:#443"
---

# Reviewing tests

## Topic
How to review automated tests — both the quality of the test code and whether the suite
actually passes.

## Recognise
The diff changes test files or test runners: the `test_*.py` scripts beside commands, skills and
tools in garura, and any `tests/` tree in a target repo. How a good test is written is in
`standards/rules/test-first.md`.

## Treatment
- **Reviewer:** the tool.
- **Layers:** Layer 1 — and **run the suite**.
- **Linter:** a coding-best-practice linter on the test code (clear assertions, no skipped/
  disabled tests sneaking in, no test that asserts nothing), plus the `pr.md` TEST-* rows via
  review-work's mechanical scan.
- **Run, don't just read:** execute the test suite and confirm it passes. A red suite is a
  **blocker** finding. Where a runnable suite exists for the touched code, running it is part
  of the review — not optional. If no runnable suite exists for this change, say so explicitly
  (do not silently treat "not run" as "passed").
- **Design-grounding:** no.
- **When a missing or weak test stops the merge:** only when an acceptance criterion or "Must never"
  line of a feature page has no test that would fail if that behaviour broke; the finding names the
  criterion. A test that could be stronger, one more edge, or a concurrency case that no page or design
  names is optional. Every suite can be made stronger, so a reviewer who blocks on that never finishes.

## Rationale
Reading a test tells you it looks reasonable; running it tells you the truth. The spec's
strongest test-category rule is "run, don't just read" — a suite that fails is the cheapest
blocker to catch and the most embarrassing to miss. Executing is the review.

## Provenance
seeded #443 — adapted from the PR Review Approach spec (category G).
