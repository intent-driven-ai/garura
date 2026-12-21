# Feature: Answer a request again from what the role was given

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
A role that asks again for the same work, or looks at what it holds, gets what it was already given at no cost, and only what is new is looked up.

## Context
- Who: an agent at work, naming its role (A5) [1].
- Depends on: A5.
- Read first: the capability's rules; fn-ask-for-role-context.
- Out of scope: what another role was given (fn-keep-roles-apart).

## Expectation
- What the person sees and enters: the role and the issue, to see what it holds; or the same request again, with new questions, kinds or topics [1] [2].
- When it is refused:
  - See what the role holds > it cannot be read
- What the product keeps: what a role was given, one entry added for each request that looked something up [3].
- What it sends: what a role was given for this work, each part once [3].
- Rules:
  - The same work, project, search and facts, with the project's accepted decisions unchanged, is answered from what was kept, and no model runs; spacing and letter case do not count [2].
  - Only a question, a kind or a topic not asked before is looked up [4].
  - When a person accepted a decision since, the request is looked up again [5].
- Acceptance criteria:
  - Given a request answered once, when the role asks it again, then the same sections come back and no model runs [2] (proven by [6])
  - Given an answered question and a new one, when the role asks both, then only the new one is looked up [4] (proven by [7])
  - Given a role that asked, when it looks at what it holds, then it sees what it was given, and another role sees nothing [1] (proven by [6])
  - Must never: a request already answered costs a second look while nothing it rests on changed [2] (proven by [6])
  - Must never: an answer kept before a person accepted a decision is given as if nothing changed [5] (proven by [8])
- Example: The builder of issue 12 asks again after a fresh start; its sections come back at once, and only its new question about refunds is looked up.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:203-206
- [2] code: garura:core/tools/context/asking.py:178-182
- [3] code: garura:core/tools/context/asking.py:190-200
- [4] code: garura:core/tools/context/asking.py:183-188
- [5] code: garura:core/tools/context/asking.py:108-112
- [6] test: garura:core/tools/context/test_finder.py:521-529
- [7] test: garura:core/tools/context/test_finder.py:531-536
- [8] test: garura:core/tools/context/test_finder.py:361-371
