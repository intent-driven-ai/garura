# Feature: Sign off despite the QA verdict

Serves: bi-24   ·   Stage: confirmed - 2026-12-21

## Intent
When QA did not pass, or never ran, the sign-off is recorded only when the person says they sign off despite that verdict, and the comment says so plainly.

## Context
- Who: the person who typed /learn-work with their sign-off [1].
- Depends on: Q11.
- Read first: Record the sign-off only on an explicit yes.
- Out of scope: running QA again or fixing what failed (/validate-work, /fix-work).

## Expectation
- What the person sees and enters: the question whether they sign off despite the verdict, naming it, and that /validate-work or /fix-work comes first otherwise; their answer [1].
- When it is refused:
  - Record the sign-off > verdict not a pass
- What the product keeps: the sign-off, with the verdict it was given despite [2].
- What it sends: the comment of the sign-off, with one more line: signed off despite the QA verdict, by the person's own choice [3].
- Rules:
  - The person must name the verdict they sign off despite; "none" when QA never ran [4] [5] (proven by [6]).
  - With no QA verdict the comment says validate-work has not run on this work (Q11) [3] (proven by [6]).
- Acceptance criteria:
  - Given a failed QA verdict, when the person signs off without naming it, then nothing is posted [4] (proven by [6])
  - Given a failed QA verdict, when the person signs off despite it, then the comment says so [3] (proven by [6])
  - Given no QA verdict, when the person signs off despite none, then the comment says QA has not run (Q11) [3] [4] (proven by [6])
  - Must never: a sign-off despite a verdict is recorded without the person's own words [7] (not proven by a test)
  - Must never: the comment hides that the verdict was not a pass [3] (proven by [6])
- Example: QA of #42 failed on one speed number; Priya says she signs off despite the failure, and the comment names it.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] code: garura:core/components/commands/learn-work/SKILL.md:69-70
- [2] code: garura:core/components/commands/learn-work/scripts/record_uat.py:217
- [3] code: garura:core/components/commands/learn-work/scripts/record_uat.py:118-127
- [4] code: garura:core/components/commands/learn-work/scripts/record_uat.py:191-198
- [5] code: garura:core/components/commands/learn-work/SKILL.md:100-102
- [6] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:150-161
- [7] code: garura:core/components/commands/learn-work/SKILL.md:139
