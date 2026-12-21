# Feature: Show the project's lessons as the rules they would be

Serves: bi-30   ·   Stage: confirmed - 2026-12-21

## Intent
Before anything leaves the project, the person sees each lesson of the project's context as the rule it would be, with every name it holds, and nothing is submitted.

## Context
- Who: a tech lead who types /learn-work --promote-to-phx at a terminal in the project [1].
- Depends on: A6.
- Read first: bi-30; the capability's rules.
- Out of scope: writing a lesson (C10); the submission (fn-submit-chosen-lessons).

## Expectation
- What the person sees and enters: the lessons they name, or none for all; a lesson is a page of the project's context learned from merged work [1] [2].
- When it is refused:
  - Show the lessons as rules > a page that is no lesson
- What the product keeps: nothing [3].
- What it sends: each lesson as its rule (title, when, do, because) with its problems: each part it lacks, and each name of the project, a client or a person, mail address, path of this machine or issue number it holds; the person is asked once which go [3] [4].
- Rules:
  - The issue a lesson came from is left out of its rule [5].
  - With no lesson, the person is told so; a lesson with a problem waits until a person rewords its page [1].
- Acceptance criteria:
  - Given two lessons, one naming a client, when shown, then both show as rules and the name is the problem of one [4] (proven by [6])
  - Given a page that is no lesson, when named, then the lessons there are listed instead [2] (proven by [7])
  - Must never: showing changes Phoenix context [3] (proven by [6])
  - Must never: a rule shows the issue it came from [5] (not proven by a test)
- Example: a tech lead sees "Compare dates as dates, never as text" ready, and a lesson naming Blue Falcon with its problem.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/commands/learn-work/SKILL.md:118-121
- [2] code: garura:core/components/commands/learn-work/scripts/lessons.py:389-413
- [3] code: garura:core/components/commands/learn-work/scripts/lessons.py:414-425
- [4] code: garura:core/components/commands/learn-work/scripts/lessons.py:344-355
- [5] code: garura:core/components/commands/learn-work/scripts/lessons.py:381-386
- [6] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:286-295
- [7] test: garura:core/components/commands/learn-work/scripts/test_lessons.py:316-318
