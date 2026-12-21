# Feature: Scan the change for places worth a look

Serves: bi-16   ·   Stage: confirmed - 2026-12-21

## Intent
A script matches the change against the patterns of the review's rules and gives each match to the reviewers as a place to look, never as a finding by itself.

## Context
- Who: the product, before the reviewers start [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: judging a match, which a reviewer does.

## Expectation
- What the person sees and enters: under "Worth a look" in the comment, each rule whose matches no reviewer reported, at most ten, and a count of the ones the reviewers dismissed [2].
- When it is refused:
  - Hand over the change > no patterns
- What the product keeps: the scan's matches, grouped by rule, each with its severity and places [3].
- What it sends: nothing.
- Rules:
  - The patterns come from the context tool; when no tier holds them nothing is scanned, and that is an error, never a clean scan [3] (proven by [4]).
  - Pattern rules on words apply only to code, tests and settings; prose matches only a rule aimed at documents [5].
  - Lock, generated, minified and vendored files, decision records and run records get no match [5] (proven by [6]).
  - A match of the lowest severity is left out, and so is a lesser match on a file's path alone [3] (proven by [7]).
  - A match counts only when a reviewer reports the same place, with that reviewer's label [2] (proven by [8]).
- Acceptance criteria:
  - Given a match no reviewer reported, when the verdict is decided, then it is listed under "Worth a look" and blocks nothing [2] (proven by [7])
  - Given a match a reviewer dismissed, when the comment is written, then it is only counted [2] (proven by [9])
  - Must never: a match alone changes the verdict [2] (proven by [7])
  - Must never: two runs on the same change give different matches [5] (not proven by a test)
- Example: a new line building a query from request words matches a rule; the code reviewer reports it as Required, so it counts with that label.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:65-67
- [2] code: garura:core/components/commands/review-work/scripts/merge_findings.py:46-48
- [3] code: garura:core/components/commands/review-work/scripts/reviewer_inputs.py:40-45
- [4] test: garura:core/components/commands/review-work/scripts/test_reviewer_inputs.py:276-288
- [5] code: garura:core/components/commands/review-work/scripts/scan_taxonomy.py:5-24
- [6] test: garura:core/components/commands/review-work/scripts/test_scan_taxonomy.py:204-224
- [7] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:188-198
- [8] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:199-208
- [9] test: garura:core/components/commands/review-work/scripts/test_merge_findings.py:209-215
