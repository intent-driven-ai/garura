# Feature: Submit the chosen lessons on one plain yes

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
On one plain yes, each chosen lesson that names nobody goes to Phoenix context's reviewer, and the person learns what went and what was refused.

## Context
- Who: the tech lead who saw the lessons, answering once; their name is given as who said yes [1].
- Depends on: A6.
- Read first: bi-30; fn-show-lessons-as-rules.
- Out of scope: what the reviewer decides (fn-follow-rule-state).

## Expectation
- What the person sees and enters: their reply as typed, and the lessons they name, or none for all shown [1] [2].
- When it is refused:
  - Submit the chosen lessons > no plain yes, or nobody named
  - Submit the chosen lessons > a lesson that names somebody
  - Submit the chosen lessons > a lesson that lacks a part
  - Submit a rule > the repository refuses or is out of reach
- What the product keeps: each lesson that went, as a rule offered to Phoenix context, submitted [3].
- What it sends: each lesson that went, with its link; each refused, with why [3].
- Rules:
  - Only a plain yes counts, never "sounds good" [2].
  - A lesson goes as a finding of merged work a person approved into the project's context [4].
  - One lesson refused does not stop the others [3].
  - Suspected defect D23: a lesson already submitted shows as ready, and on the yes is refused as gone already [3] [5]. The person confirmed it is a real problem: a lesson the person says yes to must not be refused [8].
- Acceptance criteria:
  - Given two lessons, one naming a client, when the person says "yes", then the other is submitted and the one naming a client is refused [3] (proven by [6])
  - Given "sounds good", or nobody named, when run, then no rule is drafted [2] (proven by [7])
  - Must never: anything is written into Phoenix context itself [1] (proven by [6])
  - Must never: a lesson that names somebody is submitted [3] (proven by [6])
- Example: the tech lead answers "yes"; "Compare dates as dates, never as text" goes with its link, and the lesson naming Blue Falcon is refused.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:124-126
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:426-427
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:428-444
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:320-321
- [5] code: garura:core/tools/context/learning.py:202-203
- [6] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:297-306
- [7] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:308-315
- [8] person: statement-2026-12-17-c17.md:1
