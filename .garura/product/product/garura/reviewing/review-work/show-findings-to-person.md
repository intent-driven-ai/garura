# Feature: Show the findings to a person for their review

Serves: bi-44   ·   Stage: confirmed - 2026-12-28

## Intent
The findings of a review are shown to a person, who decides for each whether it is fixed or the work goes on with their reason kept; Garura never accepts a finding by itself [1] [2] (A81).

## Context
- Who: a developer or a tech lead [3]; the name kept with a decision is the one git knows [4] [5]. For what is approved and not built: for a finding that keeps coming back, the product owner or the person they name (R22) [6]; for what the rubric asks a person, one who is not the builder, and the team sets the rubric once for the project (R23) [7] [8].
- Depends on: A81.
- Read first: bi-44; the capability's rules; Review the work with agents who did not write it, and give one verdict by rule.
- Out of scope: fixing a finding; changing the verdict, which no person or command does by hand; merging, which waits for a person's yes in /merge-work [9].

## Expectation
- What the person sees and enters:
  - Not delivered yet: every review shows its findings to a person. Today /review-work does not stop for a person by default; its page shows only where the project turned the stop on, and also then the verdict is posted whatever the person answers [10] [3] [11].
  - One page, whole [12]: what they approve, the verdict and why, every finding the comment will post, the worst first [13], what nobody looked at, what changed since last time, every open question in full, and links to the comment and every finding; they type their answer [14] [15].
  - To let the work go on, they type /review-work --accept and --reason: the ids of the newest review's must-fix findings, or all; the reason; for a weakened bar, the day it ends, after today and at most a year away [4] [5] (proven by [16]).
  - R22, approved and not built yet: a finding that keeps coming back, with each round's verdicts [6].
  - R23, approved and not built yet: when the rubric asks a person, the verdict, and their decision [8].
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
- What the product keeps:
  - The person's words at the page as typed, who and when [3].
  - Their decision to go on: the pull request, who, when, why, until when, and each finding, which blocks no longer but stays owed [5].
  - R22, approved and not built yet: the rounds of each finding, and each round's verdict [6] [17].
  - R23, approved and not built yet: the review rubric, and in each verdict who decided it; when a person's decision differs from the rule's, both, with each finding left open [8].
- What it sends:
  - Their decision to go on, as one comment on the pull request; the same text goes in the issue's record of accepted findings, committed alone on the pull request's branch and pushed [5] (proven by [18]).
  - R22, approved and not built yet: the finding and each round's verdicts, to the person [6].
- Rules:

  **What the person is shown**
  - Garura never accepts a finding by itself: a person who has seen it decides whether it is fixed or the work goes on, with their reason kept [1] [2] (A81).
  - A script writes the page from the verdict; a check reads it, and it is shown exactly as it is [3] [14] (proven by [19]).
  - What nobody looked at names a guard that was off, the light depth's single reviewer, and the promised behaviours no test guards [14].

  **When the work goes on with a finding**
  - "ok", "yes", "fine" or "lgtm" alone is no reason [20].
  - A decision to go on with a finding is not recorded twice [5] (proven by [21]).
  - It stands no longer once its end day has passed [22].

  **A finding that keeps coming back**
  - R22, approved and not built yet: A round is one change to the code and one run of the review or the check [6].
  - R22, approved and not built yet: How many rounds come before a person decides is a project setting [23].
  - R22: Today nothing counts rounds, or sends a finding that keeps coming back to a person [24].

  **When the project's rubric lets a verdict stand without a person**
  - R23, approved and not built yet: What counts as a pass comes from the project's rubric [25].
  - R23, approved and not built yet: A verdict that stands by the rule is recorded as the rule's, never as a person's [8].
  - R23: Today nothing reads a rubric, and the person's answer at the stop does not change the verdict [3].
- Acceptance criteria:

  **What the person is shown**
  - Given a verdict, when the page is written, then the page check passes it [14] (proven by [19])
  - Given the stop off, when the run goes on, then the verdict is posted with no page [3] (not proven by a test)
  - Given a verdict with six findings, when the page is written, then it names all six [13] (proven by [26])
  - Must never: a page is written by hand [3] (not proven by a test)
  - Must never: the page merges anything [14] (not proven by a test)

  **When the work goes on with a finding**
  - Given F1 and a person's reason, when they let the work go on, then their decision is on the pull request and in the committed record [5] (proven by [18])
  - Given a weakened bar and an end day, when they let the work go on, then that is kept until that day [5] (proven by [16])
  - Must never: a refused decision to go on writes anything [5] (proven by [27])
  - Must never: a decision to go on is recorded that no person made in their own words [4] (proven by [28])
  - Must never: a decision to go on counts for another repository than its request's [29] (not proven by a test)

  **A finding that keeps coming back**
  - R22, approved and not built yet: Given the same finding back after the rounds the project allows, when the verdict is given, then the finding goes to a person with each round's verdicts [30] [6] (not proven by a test)
  - R22, approved and not built yet: Given a finding back before the rounds are used up, when the verdict is given, then it goes back to whoever can fix it [23] (not proven by a test)
  - Must never: R22, approved and not built yet: a finding goes round again to the developer once the rounds are used up [23] (not proven by a test)
  - Must never: R22, approved and not built yet: the number of rounds is fixed by the product rather than set by the project [23] (not proven by a test)

  **When the project's rubric lets a verdict stand without a person**
  - R23, approved and not built yet: Given a rubric that lets the verdict stand, when the verdict is decided, then it stands with no person asked and is recorded as the rule's [25] [8] (not proven by a test)
  - R23, approved and not built yet: Given a rubric that asks a person, when the verdict is decided, then a person who is not the builder decides it [8] (not proven by a test)
  - R23, approved and not built yet: Given a person's decision that differs from the rule's, when it is kept, then both are kept with each finding left open [8] (not proven by a test)
  - Must never: R23, approved and not built yet: a verdict stands without a person when the rubric asks for one [25] (not proven by a test)
  - Must never: R23, approved and not built yet: a verdict that stood by the rule is recorded as a person's [8] (not proven by a test)
- Example: the page says "The reviewers ask for changes: 2 problems must be fixed" and lists F1 and F2. The developer has F1 fixed, and for F2 types "--accept F2 --reason 'the export is rebuilt next sprint'"; the work goes on, and F2 stays owed.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:11
- [2] person: statement-2026-12-28-features.md:12
- [3] code: garura:core/components/commands/review-work/SKILL.md:105-110
- [4] code: garura:core/components/commands/review-work/SKILL.md:136-144
- [5] code: garura:core/components/commands/_shared/accept_findings.py:9-21
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:12
- [7] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:8
- [8] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:9
- [9] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-send-code-findings/feature.md:10
- [10] person: statement-2026-12-28-features.md:13
- [11] code: garura:core/config.yaml:163
- [12] person: statement-2026-12-28.md:2
- [13] person: statement-2026-12-28.md:11
- [14] code: garura:core/components/commands/review-work/scripts/review_run.py:133-163
- [15] document: garura:core/components/commands/review-work/reference/ice.md:55
- [16] test: garura:core/components/commands/_shared/test_accept_findings.py:110-118
- [17] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:35
- [18] test: garura:core/components/commands/_shared/test_accept_findings.py:73-85
- [19] test: garura:core/components/commands/review-work/scripts/test_review_run.py:108-118
- [20] code: garura:core/components/commands/_shared/accept_findings.py:49-50
- [21] test: garura:core/components/commands/_shared/test_accept_findings.py:93-97
- [22] code: garura:core/components/commands/_shared/review_record.py:145-147
- [23] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:36-37
- [24] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/fn-recheck-code/feature.md:18
- [25] person: statement-2026-12-17-c7.md:7
- [26] test: garura:core/components/commands/review-work/scripts/test_review_run.py:120-132
- [27] test: garura:core/components/commands/_shared/test_accept_findings.py:98-109
- [28] test: garura:core/components/commands/review-work/scripts/test_run_manifest.py:36-40
- [29] person: statement-2026-12-25.md:18
- [30] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/check-code-against-standards/capability.md:20
