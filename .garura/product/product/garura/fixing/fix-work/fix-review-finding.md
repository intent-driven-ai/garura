# Feature: Fix a review finding

Serves: bi-43   ·   Stage: confirmed - 2026-12-29

## Intent
The person's words name the review findings to fix, and each is fixed and committed by itself on the pull request's own branch, proved as its kind asks: wrong behaviour as a defect, a missing test by breaking the line it guards, a lowered quality bar by putting it back [1]. R94, approved and not built yet: findings fixed together have one analysis, one page and one yes [28].

## Context
- Who: a developer types /fix-work with ids, all, or words [2]; for a missing test the analyst names the line, the test writer writes the test and the product proves it [3]; the product puts a lowered bar back, and no agent starts [4].
- Depends on: A94, A95, A96, Q60.
- Read first: bi-43; the capability's rules; Approve the analysis on one page.
- Out of scope: the review and its verdict; how wrong behaviour is fixed, which Fix the defect with a test that fails first says; unfinished new code, which is fixed as wrong behaviour [4].

## Expectation
- What the person sees and enters:
  - The findings taken; for each, what was wrong, what holds now and how it was proved [2] [5].
  - R94, approved and not built yet: first one page with the one analysis of all the findings that are fixed together, by default, as for every fix [26] [28].
  - R94: Today for a missing test nothing, unless the rounds run out [3].
  - For a lowered bar that is fixed alone, with the fix's stop on, one page first; then what was put back [4] (Q60).
- When it is refused:
  - Fix a review finding > no pull request
  - Fix a review finding > unknown
  - Fix a review finding > fixed
  - Fix a review finding > accepted
  - Fix a review finding > wrong branch
  - Fix a review finding > not clean
  - Prove a guarding test > fails today
  - Prove a guarding test > stays green
  - Prove a guarding test > break does not run
  - Put the bar back > nothing of it
  - Put the bar back > still there
- What the product keeps: each finding's report in the reviewer's words, its kind and its start commit [6]; for a missing test, the three results and the break [7]; for a lowered bar, the files it may change, what was put back, the places left for a hand, what the guard still finds [8].
- What it sends: nothing.
- Rules:

  **Which findings are fixed**
  - The last verdict of the branch's pull request, else the issue's, is read [6].
  - "all", "fix it" or the issue's number mean every must-fix finding still open; words that fit no finding are a defect of its own; words that fit two are asked about [6] (proven by [9] [10] [11]).
  - The kind: bar when the floor guard found it, test when a test is missing or weak, else behaviour; the proof may change it [6] [12].
  - On another branch, a clean tree switches to it; no branch is cut and no issue filed [12].

  **One analysis for all of them**
  - R94, approved and not built yet: The findings that are fixed together are analysed first, in one analysis, and the person reads one page and says yes once [28].
  - R94, approved and not built yet: After the yes, each finding is fixed one after the other, and each gets its own commit [28].
  - R94: Today each finding is a run of its own, from its start to its commit, with its own analysis and its own stop [29].

  **A missing test**
  - The analysis names the criterion and one line of product code as it reads, with what it reads broken, and an empty scope [13] (proven by [14]).
  - The test writer writes it at every setting and is never told the line or the break [3].
  - It passes on the code and an unchanged copy, then fails on the broken one; the copy is deleted [7] (proven by [15] [16]).
  - Red today makes it wrong behaviour [3] (proven by [17]).
  - Any change to product code fails the scope [3] (proven by [18]).

  **A lowered quality bar**
  - "Before" is the commit the change started from [8].
  - A deleted test comes back whole; a changed line reads again as it did; a line taken out stands where it stood; a mark on its own line goes; nothing else changes [8] (proven by [19] [20] [21]).
  - Where git holds no line, that place is named and its mark is taken off by hand, then checked [4] [8] (proven by [22]).
  - The floor guard runs even when the quality guard is off [4].
  - Only the files named and the issue's folder may change; a suite that then fails stops the run, and nothing is put down again [4].
- Acceptance criteria:

  **Which findings are fixed**
  - Given "--finding F2,F1", when picked, then F2 and F1 are taken [6] (proven by [9])
  - Given a finding already fixed or accepted, when picked, then nothing starts [6] (proven by [23])
  - Given no open pull request, when an id is named, then it is refused [6] (proven by [24])
  - Must never: a finding is fixed off the pull request's own branch [6] (proven by [25])
  - Must never: a refused pick changes anything [6] (proven by [23])

  **A missing test**
  - Given a test that guards the line, when proved, then it is green on the code and red on the broken copy [7] (proven by [15])
  - Given a test that stays green on the broken copy, when proved, then it is refused [7] (proven by [16])
  - Given a test that fails today, when proved, then it is wrong behaviour [7] (proven by [17])
  - Must never: the break is made in the person's files [7] (proven by [15])
  - Must never: product code changes [3] (proven by [18])

  **A lowered quality bar**
  - Given a lowered threshold, when restored, then it reads as it did and the rest of the file stays [8] (proven by [19])
  - Given a deleted test, when restored, then it comes back [8] (proven by [20])
  - Given an exception added to the quality bar, when restored, then it goes [8] (proven by [21])
  - Must never: a line the change did not lower is changed [8] (proven by [19])
  - Must never: a mark on new code is called gone before the check passes [8] (proven by [22])

  **The yes to the analysis**
  - R94, approved and not built yet: Given default settings and findings that are fixed together, when their analysis is there, then the person reads it once and nothing is fixed before their yes [26] [28] (not proven by a test)
  - R94, approved and not built yet: Given a yes to the analysis of five findings, when they are fixed, then each of the five has its own commit [28] (not proven by a test)
  - Must never: R94, approved and not built yet: findings that are fixed together bring more than one analysis, one page or one yes [27] [28] (not proven by a test)
- Example: a developer types "all" for three findings, reads one page about the three and says yes once; three commits follow. F1 is a refund paid twice, fixed as a defect. For F2, no test says a refund is never more than was paid; the new one passes, and fails on the broken copy. For F3, coverage was lowered from 90 to 70, and it reads 90 again.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:10
- [2] code: garura:core/components/commands/fix-work/SKILL.md:37-41
- [3] code: garura:core/components/commands/fix-work/reference/findings.md:35-51
- [4] code: garura:core/components/commands/fix-work/reference/findings.md:55-66
- [5] code: garura:core/components/commands/fix-work/reference/findings.md:82-84
- [6] code: garura:core/components/commands/fix-work/scripts/findings.py:8-24
- [7] code: garura:core/components/commands/fix-work/scripts/guard_check.py:8-23
- [8] code: garura:core/components/commands/fix-work/scripts/restore_bar.py:7-24
- [9] test: garura:core/components/commands/fix-work/scripts/test_findings.py:121-127
- [10] test: garura:core/components/commands/fix-work/scripts/test_findings.py:128-131
- [11] test: garura:core/components/commands/fix-work/scripts/test_findings.py:163-167
- [12] code: garura:core/components/commands/fix-work/reference/findings.md:9-27
- [13] code: garura:core/components/commands/fix-work/scripts/check_analysis.py:27-31
- [14] test: garura:core/components/commands/fix-work/scripts/test_findings.py:234-250
- [15] test: garura:core/components/commands/fix-work/scripts/test_findings.py:211-215
- [16] test: garura:core/components/commands/fix-work/scripts/test_findings.py:216-220
- [17] test: garura:core/components/commands/fix-work/scripts/test_findings.py:221-225
- [18] test: garura:core/components/commands/fix-work/scripts/test_findings.py:251-262
- [19] test: garura:core/components/commands/fix-work/scripts/test_findings.py:281-289
- [20] test: garura:core/components/commands/fix-work/scripts/test_findings.py:301-305
- [21] test: garura:core/components/commands/fix-work/scripts/test_findings.py:321-329
- [22] test: garura:core/components/commands/fix-work/scripts/test_findings.py:330-341
- [23] test: garura:core/components/commands/fix-work/scripts/test_findings.py:141-155
- [24] test: garura:core/components/commands/fix-work/scripts/test_findings.py:156-162
- [25] test: garura:core/components/commands/fix-work/scripts/test_findings.py:132-140
- [26] person: statement-2026-12-29.md:19
- [27] person: statement-2026-12-29-corrections.md:6
- [28] person: statement-2026-12-29-corrections.md:7
- [29] code: garura:core/components/commands/fix-work/reference/findings.md:22-32
