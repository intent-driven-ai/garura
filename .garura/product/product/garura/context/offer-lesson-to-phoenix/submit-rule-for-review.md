# Feature: Submit a rule to Phoenix context's reviewer

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A drafted rule goes to Phoenix context's reviewer as one request to look at it; the project never writes or merges into Phoenix context.

## Context
- Who: a person or a script, as /learn-work does on a yes [1] [2].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: what the reviewer decides (fn-follow-rule-state).

## Expectation
- What the person sees and enters: the rule, and who said yes, needed for one from the web or the model [3].
- When it is refused:
  - Submit a rule > not a draft
  - Submit a rule > from the web or the model with no yes
  - Submit a rule > the repository refuses or is out of reach
- What the product keeps: the rule, submitted, with its link; for one from the web or the model, the day a person approved it, never who [3] [4].
- What it sends: one request to the settings' repository: the rule, how it came about, and "Merge it to approve it. Close it to refuse it, and say why in a comment" [4] [5].
- Rules:
  - A code host gets one request to review, in the tool's name, never a person's [5].
  - A rule Phoenix context already holds by name is refused; a request that cannot be opened is taken back and the rule stays a draft [6].
  - Suspected defect D22: the request says a person approved even a worker's finding [4]; the person decided it names nobody, as Phoenix context's owner reviews every rule [11].
- Acceptance criteria:
  - Given a draft, when submitted to a plain repository, then it is submitted and Phoenix context's main version does not move [5] (proven by [7])
  - Given a rule Phoenix context holds, when submitted, then nothing is made [6] (proven by [9])
  - Given a repository out of reach, when submitted, then it stays a draft [6] (proven by [10])
  - Must never: the project merges its own rule [5] (proven by [8])
  - Must never: a submitted rule is submitted again [3] (proven by [7])
- Example: "Customer data stays in the country" reaches the reviewer.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:30
- [2] code: garura:core/components/commands/learn-work/SKILL.md:124-126
- [3] code: garura:core/tools/context/learning.py:210-221
- [4] code: garura:core/tools/context/learning.py:223-228
- [5] code: garura:core/tools/context/submissions.py:10-15
- [6] code: garura:core/tools/context/submissions.py:73-92
- [7] test: garura:core/tools/context/test_learning.py:432-442
- [8] test: garura:core/tools/context/test_learning.py:527-535
- [9] test: garura:core/tools/context/test_learning.py:483-486
- [10] test: garura:core/tools/context/test_learning.py:554-560
- [11] person: statement-2026-12-17-c17.md:1
