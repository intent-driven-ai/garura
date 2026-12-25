# Feature: Record the sign-off only on an explicit yes

Serves: bi-24   ·   Stage: confirmed - 2026-12-21

## Intent
The sign-off goes on the issue as one comment, only when the person's words are an explicit yes that says what they checked.

## Context
- Who: the person who typed /learn-work with their sign-off, by their name in the repository's settings or the one they give [1].
- Depends on: none.
- Read first: bi-24.
- Out of scope: a verdict that is no pass (Sign off despite the QA verdict); several repositories (fn-rest-sign-off-on-worst-verdict).

## Expectation
- What the person sees and enters: their words, such as "signed off: I booked a visit", and what they checked; the comment, on the page, before it is posted [1] [2].
- When it is refused:
  - Record the sign-off > no sign-off
  - Record the sign-off > a hedge
  - Record the sign-off > a no
  - Record the sign-off > nothing checked
  - Record the sign-off > no one
  - Record the sign-off > tracker refused
- What the product keeps: the sign-off, as DATA.md names it [3].
- What it sends: one comment on the issue, as the sign-off holds it [4].
- Rules:
  - A hedge such as "sounds good" or "lgtm", or a "not", is no sign-off [5] (proven by [6]).
  - What was checked is given, or is at least three words after the sign-off [7].
  - It rests on the newest QA verdict, from its run, else its comment [8] (proven by [9]).
  - The same words a second time post nothing [3] (proven by [10]).
- Acceptance criteria:
  - Given a sign-off on a passed QA verdict, when recorded, then one comment holds who, when, what, the words and the verdict [3] (proven by [11])
  - Given a verdict that did not check the hidden tests, when recorded, then the comment says so [4] (proven by [12])
  - Must never: "sounds good" or "whatever you think" is recorded [5] (proven by [13])
  - Must never: a sign-off is recorded without what was checked [3] (proven by [14])
- Example: Priya signs off #42, "booked and cancelled a visit"; the comment rests on the QA pass.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:50-63
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:566-571
- [3] code: garura:core/components/commands/learn-work/scripts/record_uat.py:157-197
- [4] code: garura:core/components/commands/learn-work/scripts/record_uat.py:104-118
- [5] code: garura:core/components/commands/learn-work/scripts/record_uat.py:48-75
- [6] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:42-46
- [7] code: garura:core/components/commands/learn-work/scripts/record_uat.py:78-82
- [8] code: garura:core/components/commands/learn-work/scripts/record_uat.py:85-101
- [9] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:112-133
- [10] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:162-169
- [11] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:71-84
- [12] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:86-99
- [13] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:135-142
- [14] test: garura:core/components/commands/learn-work/scripts/test_record_uat.py:144-147
