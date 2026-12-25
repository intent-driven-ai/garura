# Feature: Accept a finding as it is, kept as owed

Serves: bi-17   ·   Stage: proposed

## Intent
A person who goes on with a must-fix finding gives their reason, and it blocks no longer but stays owed.

## Context
- Who: a developer or a tech lead types /review-work --accept and --reason; the name is the one git knows [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: fixing the finding.

## Expectation
- What the person sees and enters: the ids of the newest review's must-fix findings, or all; the reason; for a weakened bar, the day it ends, after today and at most a year away [2] (proven by [3]).
- When it is refused:
  - Accept a finding > no ids
  - Accept a finding > no reason
  - Accept a finding > unknown
  - Accept a finding > not must-fix
  - Accept a finding > no review
  - Accept a finding > no end date
  - Accept a finding > bad date
  - Accept a finding > wrong branch
  - Accept a finding > nobody
- What the product keeps: the acceptance: the pull request, who, when, why, until when, and each finding [2].
- What it sends: one comment on the pull request; the same text goes in the issue's record of accepted findings, committed alone on the pull request's branch and pushed [2] (proven by [4]).
- Rules:
  - "ok", "yes", "fine" or "lgtm" alone is no reason [5].
  - A finding already accepted is not recorded twice [2] (proven by [6]).
  - An acceptance past its end day stands no longer [7].
- Acceptance criteria:
  - Given F1 and a reason, when accepted, then the acceptance is on the pull request and in the committed record [2] (proven by [4])
  - Given a weakened bar and an end day, when accepted, then it is kept until that day [2] (proven by [3])
  - Must never: a refused acceptance writes anything [2] (proven by [8])
  - Must never: an acceptance is recorded that no person made in their own words [1] (proven by [9])
  - Must never: an acceptance counts for another repository than its request's [10] (not proven by a test)
- Example: "--accept F2 --reason 'the export is rebuilt next sprint'"; F2 is owed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/review-work/SKILL.md:136-144
- [2] code: garura:core/components/commands/_shared/accept_findings.py:9-21
- [3] test: garura:core/components/commands/_shared/test_accept_findings.py:103-111
- [4] test: garura:core/components/commands/_shared/test_accept_findings.py:72-85
- [5] code: garura:core/components/commands/_shared/accept_findings.py:46-47
- [6] test: garura:core/components/commands/_shared/test_accept_findings.py:86-90
- [7] code: garura:core/components/commands/_shared/review_record.py:142-144
- [8] test: garura:core/components/commands/_shared/test_accept_findings.py:91-102
- [9] test: garura:core/components/commands/review-work/scripts/test_run_manifest.py:36-40
- [10] person: statement-2026-12-25.md:18
