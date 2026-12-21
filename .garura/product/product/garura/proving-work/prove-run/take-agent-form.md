# Feature: Take an agent's work only as one thin form that fits

Serves: bi-33   ·   Stage: confirmed - 2026-12-21

## Intent
Each agent hands its work back as one short form of a fixed shape, and only a form that fits is taken, so the next step gets files and that form, never the agent's chat.

## Context
- Who: an agent at work, at the end of its step [1].
- Depends on: none.
- Read first: bi-33.
- Out of scope: what the next step does with it, and asking a person (C18).

## Expectation
- What the person sees and enters: nothing.
- When it is refused:
  - Hand in an agent's work > it does not fit
- What the product keeps: a form an agent hands in, with the files changed since its brief [2].
- What it sends: "Taken. Stop here, and answer with the one word: done." [2].
- Rules:
  - A form holds at most 500 words; a reviewer's or an auditor's 1500 [3].
  - An agent that stops in the middle of its job first writes its handoff, at most 500 words [4].
  - Every problem is named at once, and the refused form is kept, so a correction is a small edit [5].
- Acceptance criteria:
  - Given a form of 504 words, when it is handed in, then it is refused with "has 504 words, and at most 500" [3] (proven by [6])
  - Given a refused form corrected in its kept file, when it is handed in again, then it is taken [5] (proven by [7])
  - Given a form taken, when it is read, then it names the files the agent changed [2] (proven by [8])
  - Must never: an agent stops in the middle of its job without its handoff [4] (proven by [9])
  - Must never: a field outside the fixed shape is taken [3] (proven by [10])
- Example: the tech lead hands in 620 words; the reply names the count, and the corrected form of 480 words is taken.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/_shared/handoff.py:36-39
- [2] code: garura:core/components/commands/_shared/handoff.py:888-895
- [3] code: garura:core/components/commands/_shared/handoff-schema.json:1-9
- [4] code: garura:core/components/commands/_shared/handoff.py:826-834
- [5] code: garura:core/components/commands/_shared/handoff.py:883-887
- [6] test: garura:core/components/commands/_shared/test_handoff.py:130-134
- [7] test: garura:core/components/commands/_shared/test_handoff.py:136-145
- [8] test: garura:core/components/commands/_shared/test_handoff.py:176-181
- [9] test: garura:core/components/commands/_shared/test_handoff.py:600-607
- [10] test: garura:core/components/commands/_shared/test_handoff.py:122-129
