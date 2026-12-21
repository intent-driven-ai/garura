# Feature: Decide an answer from outside on the person's word

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
The command that asked a person about an answer from outside approves or refuses it on their word, once, and an approved answer is written at once in its issue.

## Context
- Who: the command that showed the answer on its page; the person is named as the command was told [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: the page (C18); an update that is no answer (fn-decide-context-update).

## Expectation
- What the person sees and enters: each waiting answer; their yes, a change, or a no [3] [4].
- When it is refused:
  - Approve or refuse an answer > no such update
  - Approve or refuse an answer > no answer
  - Approve or refuse an answer > decided already
- What the product keeps: on the answer from outside, its state, who, when, and their words or reason [5].
- What it sends: the answer, approved or refused, with who and when [5].
- Rules:
  - Every waiting answer of the work is on the person's page, even with the stop off [3] [6].
  - A yes approves it; a change or a no refuses it [4].
  - An approval cut off before the writing shows as waiting, and the next yes only writes it [7] [8]; suspected defect D21: it cannot be refused [8] [9].
  - A refused answer is never given, kept or drafted into a rule [10].
- Acceptance criteria:
  - Given a waiting answer and a yes, when approved, then it is written in its issue with who and when [5] (proven by [11])
  - Given a no with a reason, when refused, then it is "refused" with that reason [5] (proven by [10])
  - Given a refused answer, when approved, then it is refused as decided already [9] (proven by [10])
  - Must never: an answer is decided with no one named [1] (proven by [12])
  - Must never: a refused answer reaches a role [10] (proven by [10])
- Example: The product owner types "yes" to issue 12's answer on customer data; it is written in issue 12.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:9-10
- [2] code: garura:core/components/commands/_shared/handoff.py:1324-1341
- [3] code: garura:core/components/commands/_shared/handoff.py:58-59
- [4] code: garura:core/components/commands/_shared/handoff.py:1338-1342
- [5] code: garura:core/tools/context/learning.py:85-95
- [6] code: garura:core/components/commands/_shared/handoff.py:703
- [7] code: garura:core/tools/context/learning.py:35
- [8] code: garura:core/tools/context/learning.py:88-91
- [9] code: garura:core/tools/context/updates.py:141-146
- [10] test: garura:core/tools/context/test_learning.py:321-329
- [11] test: garura:core/tools/context/test_learning.py:309-319
- [12] test: garura:core/tools/context/test_learning.py:335
