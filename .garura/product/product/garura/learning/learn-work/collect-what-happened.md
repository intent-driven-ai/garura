# Feature: Collect what happened in the merged work

Serves: bi-23   ·   Stage: confirmed - 2026-12-21

## Intent
A script gathers the merged work's code, tests and facts as numbered evidence for lessons, running no test and writing nothing to the tracker.

## Context
- Who: a script, started by the person who types /learn-work [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: naming drifted docs; drafting lessons.

## Expectation
- What the person sees and enters: an issue's number, else pull requests as a list or range (17,18-20), else the branch's issue; each problem is shown [1].
- When it is refused:
  - Learn from the work > no issue on the base
  - Collect what happened > not a repository
  - Collect what happened > not merged
  - Collect what happened > merge commit missing
- What the product keeps: the evidence of merged work, as DATA.md names it [2].
- What it sends: nothing [3].
- Rules:
  - An issue's merged pull requests come from the tracker, else its status files, else its run records [4] (proven by [5] [6]).
  - It reads the code and the tests the merged work changed, and runs no test [14]; today it collects the commits' subjects, not their code [2].
  - It collects every kind of evidence DATA.md names [2] [7] (proven by [8]).
  - A verdict counts only from someone who may write to the repository [9] (proven by [10]).
- Acceptance criteria:
  - Given an issue with a merged pull request, when collected, then its commits, tasks, verdicts and approvals are numbered evidence [2] (proven by [8])
  - Given a range holding an open pull request, when collected, then it is named and left out [11] (proven by [12])
  - Given a tracker that cannot list pull requests, when collected, then the status files answer [4] (proven by [6])
  - Must never: a verdict of someone who may not write to the repository becomes evidence [9] (proven by [10])
  - Must never: anything is written to the tracker [3] (proven by [13])
  - Must never: a test is run [14] (not proven by a test)
- Example: /learn-work #42 runs; #57's review becomes E4.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:27-33
- [2] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:13-31
- [3] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:30-31
- [4] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:98-126
- [5] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:213-219
- [6] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:221-225
- [7] document: garura:core/components/commands/learn-work/reference/ice.md:43
- [8] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:157-176
- [9] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:160-162
- [10] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:150-155
- [11] code: garura:core/components/commands/learn-work/scripts/collect_lessons_input.py:143-145
- [12] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:191-196
- [13] test: garura:core/components/commands/learn-work/scripts/test_collect_lessons_input.py:234-238
- [14] person: statement-2026-12-17-c10.md:1
