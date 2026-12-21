# Feature: Refuse a rule that names the project, a person or a client

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
A rule that names the project, a person or a client, or lacks when, do or because, is refused when drafted and again when submitted.

## Context
- Who: whoever drafts or submits a rule: a person, a script or an agent [1] [2].
- Depends on: none.
- Read first: bi-30; the capability's rules.
- Out of scope: a client nobody named anywhere.

## Expectation
- What the person sees and enters: only the draft or the submission [1].
- When it is refused:
  - Word an approved answer as a rule > lacks a part
  - Word an approved answer as a rule > names somebody
- What the product keeps: nothing; a refused draft is not kept [3].
- What it sends: the refusal, with the first name found [4].
- Rules:
  - The names: those the settings give, the project's folder and repository address, who wrote in it, who approved an answer, who says yes, and each name the model saw while wording [5] [6] [2].
  - A name matches across spaces, dashes and case; one ordinary word such as "app" is not looked for; a family name alone matches only with its capital, not where a sentence opens; a mail address or its company domain matches [7].
  - A country, a law, a standard and a public authority may be named [6].
- Acceptance criteria:
  - Given a draft holding the client, a person, their family name, their mail or the repository's name, when drafted, then it is refused [4] (proven by [8])
  - Given a name only the model saw, when drafted, then it is refused naming it [6] (proven by [8])
  - Given no when, do or because, when drafted, then it is refused naming the part [4] (proven by [9])
  - Given a name that came in after the draft, when submitted, then it is refused [2] (proven by [10])
  - Must never: a refused draft is listed [3] (proven by [8])
  - Must never: a rule holding a known name reaches the reviewer [2] (proven by [10])
- Example: "Do what Siddiq says." is refused, naming Siddiq.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/learning.py:196
- [2] code: garura:core/tools/context/learning.py:222
- [3] code: garura:core/tools/context/learning.py:204-205
- [4] code: garura:core/tools/context/rules.py:164-172
- [5] code: garura:core/tools/context/rules.py:133-146
- [6] code: garura:core/tools/context/rules.py:51-52
- [7] code: garura:core/tools/context/rules.py:149-161
- [8] test: garura:core/tools/context/test_learning.py:384-396
- [9] test: garura:core/tools/context/test_learning.py:398-403
- [10] test: garura:core/tools/context/test_learning.py:488-491
