# Feature: Draft what a worker learned as a rule

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
An agent that learned something while it worked saves it in one call as a draft rule with what it rests on; no other role learns of it, and the agent never submits it.

## Context
- Who: an agent at work, in the role its brief names [1].
- Depends on: A5.
- Read first: bi-30; the capability's rules.
- Out of scope: an approved answer (fn-word-answer-as-rule); submitting (fn-submit-rule-for-review).

## Expectation
- What the person sees and enters: the agent gives its role, title, when, do, because, its source (a finding, the web or the model), what it rests on, and each address for the web [2].
- When it is refused:
  - Draft what a worker learned > a part missing
  - Draft what a worker learned > names somebody
- What the product keeps: a rule offered to Phoenix context, drafted, with its role and what it rests on; one from the web or the model needs a person's yes to go on [3] [4].
- What it sends: the rule; the run's page tells the person the rules drafted and that nobody was given them [5].
- Rules:
  - A role may draft a rule, never submit one [1].
  - At most two rules a job [6].
  - Two roles that give one title keep a rule each [7].
- Acceptance criteria:
  - Given a finding of a review, when drafted, then it says "It was a finding of the work" and what it rests on [3] (proven by [8])
  - Given a rule from the web, when submitted with nobody named, then it is refused [4] (proven by [9])
  - Given three rules from one agent, when the run is checked, then it says at most two [6] (proven by [10])
  - Must never: another role is given the draft [3] (proven by [8])
  - Must never: one role sees another's rule of the same title [7] (proven by [11])
- Example: a code reviewer drafts "A code is limited": when sign-in is with a code, limit the tries, because a code can be guessed.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/handoff.py:1511-1514
- [2] code: garura:core/tools/context/learning.py:170-174
- [3] code: garura:core/tools/context/learning.py:186-188
- [4] code: garura:core/tools/context/learning.py:204
- [5] code: garura:core/components/commands/_shared/handoff.py:1531-1532
- [6] code: garura:core/components/commands/_shared/handoff.py:775-779
- [7] code: garura:core/tools/context/learning.py:197-201
- [8] test: garura:core/tools/context/test_learning.py:269-276
- [9] test: garura:core/tools/context/test_learning.py:278-285
- [10] test: garura:core/components/commands/_shared/test_handoff.py:352-357
- [11] test: garura:core/tools/context/test_learning.py:293-296
