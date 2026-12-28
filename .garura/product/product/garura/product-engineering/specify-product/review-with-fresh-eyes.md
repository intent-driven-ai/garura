# Feature: Review the model with fresh eyes

Serves: bi-1, bi-3   ·   Stage: proposed

## Intent
A reviewer who never saw how the model was made compares it with its sources and lists only what is wrong, and a new author puts it right.

## Context
- Who: the product, as the project's review setting says [1].
- Depends on: none.
- Read first: Check the model before anyone reads it.
- Out of scope: the owner's own reading, at the last page.

## Expectation
- What the person sees and enters: nothing; the findings go to a new author [1].
- When it is refused:
  - nothing is refused
- What the product keeps: the reviewer's findings, in the run's folder [2].
- What it sends: the model, its sources and the review questions to the reviewer [1] [3].
- Rules:
  - No round at off, one at risky and once, two at twice [1].
  - It also lists what is said twice, and each sentence nobody understands at first reading [3] [9].
  - From code, the reviewer also gets each cited line as it read at the commit its page records [1] [4].
- Acceptance criteria:
  - Given a run at the light depth, when the model passes its check, then no review runs [1] (proven by [5])
  - Given a model from code, when the review starts, then the cited lines are quoted as they read at each page's commit [4] (proven by [6])
  - Given findings, when the review ends, then a new author puts them right [1] (not proven by a test)
  - Must never: the reviewer receives what the author handed in, or its reasoning [1] [7] (proven by [8])
  - Must never: the reviewer receives another reviewer's findings [7] (not proven by a test)
- Example: a reviewer finds a page that names a fee the brief never mentions; a new author moves it to "Not asked for, may be needed".

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/specify-product/SKILL.md:100-109
- [2] code: garura:core/components/commands/specify-product/reference/run.yaml:61-76
- [3] code: garura:core/components/commands/specify-product/reference/review-questions.md:1-10
- [4] code: garura:core/components/commands/specify-product/scripts/from_code.py:1148-1171
- [5] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:255-262
- [6] test: garura:core/components/commands/specify-product/scripts/test_from_code.py:874-888
- [7] code: garura:core/components/agents/fresh-eyes-reviewer.md:32-36
- [8] test: garura:core/components/commands/specify-product/scripts/test_run_manifest.py:225-233
- [9] person: statement-2026-12-28.md:5
