# Feature: Keep all of a run's evidence, or none, by one switch

Serves: bi-34   ·   Stage: confirmed - 2026-12-21

## Intent
A team turns evidence on or off once, for the whole project: on keeps all of it, a skipped stop included, and off keeps none, so nobody has to know which level writes what [1].

## Context
- Who: a team lead, who edits the project's settings of Garura (A9).
- Depends on: A9.
- Read first: bi-34; the capability's rules; fn-record-every-skipped-stop.
- Out of scope: what each command's run record holds (C19); the stop switches (C18).

## Expectation
- What the person sees and enters: one switch for the project, on or off [1].
- When it is refused:
  - Set the evidence switch > a value it does not know
- What the product keeps: with the switch on, every run's evidence, a skipped stop included; with it off, no evidence at all [1].
- What it sends: nothing; each run names the switch in its one line (fn-say-what-settings-do).
- Rules:
  - This is the person's decision; it is not built [1].
  - Today evidence has three levels, off, summary and full, set by the depth (off at light, summary at standard, full at deep) or by hand, and only full records a skipped stop [2] [3] [4].
  - The switch is for the whole project: no command and no depth turns it another way [1].
  - Off keeps nothing: a person's answers at the stops, the review and QA verdicts and the findings they accepted are not kept either (Q27) [1] [5].
- Acceptance criteria:
  - Given the switch on, when a run skips the stop of /review-work, then the run's evidence and the skipped stop are both kept [1]
  - Given the switch off, when a run closes, then no evidence of it is kept [1]
  - Must never: part of the evidence is kept while the switch is off, a person's answers and the verdicts included [1] [5]
  - Must never: the depth decides whether evidence is kept [1]
- Example: a shop's checkout team turns evidence on; at light, a run that skips /validate-work's stop keeps its record and the skip, as a run at deep would.

## Sources
- Checked against: garura e0a7c5a9204f7c21d3968107527265416d3b3f11
- [1] person: statement-2026-12-21-c20.md:1
- [2] code: garura:core/components/commands/_shared/settings.py:49
- [3] code: garura:core/config.yaml:83-86
- [4] code: garura:core/components/commands/_shared/run_check.py:1175-1183
- [5] person: statement-2026-12-21-last.md:2
