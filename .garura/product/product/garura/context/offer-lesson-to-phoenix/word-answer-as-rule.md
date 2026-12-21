# Feature: Word an approved answer as a rule

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
An approved answer, or a person's correction, becomes a draft rule other projects could use, saying how it came about and never who said it.

## Context
- Who: a person or a script at a terminal in the project [1].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: approving the answer (C15); the check for names (fn-refuse-rule-that-names).

## Expectation
- What the person sees and enters: the approved answer; or its title, when, do and because, with what it decides and the subjects it points to [1] [2].
- When it is refused:
  - Word an approved answer as a rule > not approved
- What the product keeps: a rule offered to Phoenix context, drafted, with the answer it was made of [3].
- What it sends: the rule, and what its wording cost [3].
- Rules:
  - When a part is not given, a model words the rule from the question, the answer and its source, adding no fact, number or advice; with all four given, no model runs [2] [4].
  - How it came about says the web, a model with no source opened, or a person's correction, the day, and each address [5].
  - A subject it points to must be one Phoenix context holds [6].
- Acceptance criteria:
  - Given an approved answer from the web, when worded, then the rule says a person approved it and holds the address, not the approver's name [5] (proven by [7])
  - Given an answer still waiting, when worded, then it is refused and no model runs [1] (proven by [8])
  - Given every part, when drafted, then no model runs [2] (proven by [9])
  - Must never: a lookup is given a draft [10] (proven by [11])
  - Must never: a correction's rule names who corrected it [5] (proven by [12])
- Example: an approved answer "keep customer data inside the country" becomes "Customer data stays in the country", when the industry is banking.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:77-82
- [2] code: garura:core/tools/context/learning.py:181-182
- [3] code: garura:core/tools/context/learning.py:204-207
- [4] code: garura:core/tools/context/rules.py:40-46
- [5] code: garura:core/tools/context/learning.py:183-189
- [6] code: garura:core/tools/context/learning.py:190-195
- [7] test: garura:core/tools/context/test_learning.py:366-372
- [8] test: garura:core/tools/context/test_learning.py:374-377
- [9] test: garura:core/tools/context/test_learning.py:379-382
- [10] code: garura:core/tools/context/learning.py:18-19
- [11] test: garura:core/tools/context/test_learning.py:408-413
- [12] test: garura:core/tools/context/test_learning.py:244-251
