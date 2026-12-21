# Feature: Post the verdict as one comment

Serves: bi-21   ·   Stage: confirmed - 2026-12-21

## Intent
The verdict goes up as one comment where the work is discussed: the branch's open pull request, else the issue, so merged work gets it on its issue.

## Context
- Who: the product, a script [1].
- Depends on: none.
- Read first: Approve the verdict before it is posted.
- Out of scope: merging or closing anything.

## Expectation
- What the person sees and enters: the comment, on the pull request or the issue; when nothing could be posted, the verdict in the reply and the reason [1] [2].
- When it is refused:
  - Post the verdict > host silent
  - Post the verdict > nowhere
  - Post the verdict > refused
- What the product keeps: where it was posted, or why it was not, in the run's working files; the whole verdict in the issue's status [1] [3].
- What it sends: one comment, on the open pull request of the branch, else on the filed issue [1].
- Rules:
  - The comment is the script's text, never rewritten [4].
  - It goes through the project's tracker, GitHub or GitLab, by the same verbs as every command [5] (proven by [6] [7]).
  - When the host does not say whether a pull request is open, nothing is posted [1] (proven by [8]).
- Acceptance criteria:
  - Given an open pull request for the branch, when posted, then one comment goes on it and nothing else is sent [1] (proven by [6])
  - Given merged work on the base, when posted, then the comment goes on the issue [1] (proven by [7])
  - Given no pull request and no filed issue, when posted, then nothing is posted and the reason is given [1] (proven by [9])
  - Must never: a second comment is posted for one verdict [10] [1] (proven by [6])
  - Must never: the comment is posted when the host gave no answer about the pull request [1] (proven by [8])
- Example: #42 merged yesterday; Priya types /validate-work #42 on the base, and the verdict goes on issue #42.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/validate-work/scripts/verdict.py:263-288
- [2] code: garura:core/components/commands/validate-work/SKILL.md:108-109
- [3] code: garura:core/components/commands/validate-work/scripts/verdict.py:353-354
- [4] code: garura:core/components/commands/validate-work/SKILL.md:96
- [5] code: garura:core/components/commands/validate-work/scripts/verdict.py:224-246
- [6] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:255-261
- [7] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:263-267
- [8] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:269-274
- [9] test: garura:core/components/commands/validate-work/scripts/test_verdict.py:276-279
- [10] document: garura:core/components/commands/validate-work/reference/ice.md:51
