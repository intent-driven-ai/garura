# Feature: Hand over an answer from the web or the model

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
An agent hands over what it found outside for a question nothing answered, with each page it opened, and the answer waits for a person.

## Context
- Who: the tech lead, the builder or the test writer; it names its role and gives no proof [1].
- Depends on: A5.
- Read first: bi-30; the capability's rules.
- Out of scope: a person's correction (fn-hand-over-correction); deciding (fn-decide-outside-answer).

## Expectation
- What the person sees and enters: the issue, role, question, answer, source (the web or the model) and, from the web, each address opened and read [2].
- When it is refused:
  - Hand over an answer from outside > from the web with no address
  - Hand over an answer from outside > no address, another source or nobody named
- What the product keeps: an answer from outside, waiting, in the issue's own short-term context, as a page with the question, the answer and where it came from [3] [4].
- What it sends: the answer, with its id and the state "waiting" [2].
- Rules:
  - A reviewer may not research; the run's check names a role that hands an answer over anyway [1] [5].
  - From the model with no address, the page says no source was opened [4].
  - Until a person approves it, no lookup and no role is given it [6] [7].
- Acceptance criteria:
  - Given an answer from the web with one address, when handed over, then it waits with that address [2] (proven by [8])
  - Given a waiting answer, when the question is asked again, then it is still unanswered [6] (proven by [8])
  - Given an answer from the model, when approved, then its page says no source was opened [4] (proven by [9])
  - Must never: an answer from the web is kept without an address [2] (proven by [9])
  - Must never: a waiting answer is given to a role [6] (proven by [8])
- Example: The tech lead of issue 12 reads a regulator's page on where customer data may be kept and hands the answer over with that address; it waits for the product owner.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/_shared/handoff.py:106
- [2] code: garura:core/tools/context/learning.py:62-75
- [3] code: garura:core/tools/context/learning.py:70-72
- [4] code: garura:core/tools/context/learning.py:40-45
- [5] code: garura:core/components/commands/_shared/handoff.py:1689-1690
- [6] code: garura:core/tools/context/library.py:328-329
- [7] document: garura:core/tools/context/README.md:358-359
- [8] test: garura:core/tools/context/test_learning.py:300-307
- [9] test: garura:core/tools/context/test_learning.py:331-340
