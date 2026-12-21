# Feature: See what became of each rule

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A person sees every rule the project wants to pass on and what the reviewer did with it, and an approved rule reaches the next piece of work of every project.

## Context
- Who: a person or a script at a terminal in the project; the reviewer decides outside it [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: how a lookup reads an approved rule (C14).

## Expectation
- What the person sees and enters: nothing to enter [1].
- When it is refused: never.
- What the product keeps: each submitted rule's new state, and the reviewer's reason [1].
- What it sends: every rule of this project with its state, link and reason; a note for each whose state could not be read [1].
- Rules:
  - A merged request is approved; a closed one is refused with the reviewer's last comment, else with no reason [3].
  - When the host does not answer, the last known state stays, with a note [1].
  - An approved rule counts from its merge; the machine that read the approval has it at its next piece of work, every other within a day [4] [2].
  - A refused rule may be drafted and submitted again [5].
- Acceptance criteria:
  - Given a request closed with a comment, when followed, then the rule is refused with that comment [3] (proven by [6])
  - Given a merged rule, when followed, then it is approved and another project is given it [3] (proven by [7])
  - Given a line of work taken away, when followed, then it is refused, and can be drafted and submitted again [5] (proven by [8])
  - Given a host that does not answer, when followed, then the state stays and a note says so [1] (proven by [9])
  - Must never: one project's list shows a rule another project submitted [1] (proven by [7])
  - Must never: a lookup is given a rule not yet merged [10] (proven by [11])
- Example: the reviewer closes "Customer data stays in the country" with "Too narrow."; the tech lead sees it refused, with that reason.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:232-246
- [2] document: garura:core/tools/context/README.md:367-368
- [3] code: garura:core/tools/context/submissions.py:106-124
- [4] code: garura:core/tools/context/learning.py:243-244
- [5] code: garura:core/tools/context/learning.py:202-204
- [6] test: garura:core/tools/context/test_learning.py:527-535
- [7] test: garura:core/tools/context/test_learning.py:456-463
- [8] test: garura:core/tools/context/test_learning.py:475-481
- [9] test: garura:core/tools/context/test_learning.py:545-552
- [10] code: garura:core/tools/context/learning.py:18-19
- [11] test: garura:core/tools/context/test_learning.py:439-441
