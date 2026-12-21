# Feature: Ask for what the role's work needs

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
An agent says its role, its work and its project and gets the sections that fit, in their own words, never a page or a place.

## Context
- Who: an agent at work, naming its role (A5) [1].
- Depends on: A5.
- Read first: the capability's rules.
- Out of scope: how hard the finder looks (fn-choose-how-to-search); a request asked before (fn-answer-again-from-kept).

## Expectation
- What the person sees and enters: the role, the work and the project in plain words; the kinds wanted, of the five held; its questions, topics and facts [1].
- When it is refused:
  - Ask for what the role needs > the finder could not run
- What the product keeps: what a role was given, in the issue's short-term context [2].
- What it sends: what a role was given: each section with its id, subject, heading, text, kind, tier and version, and the questions nothing answered [3].
- Rules:
  - A question no section answers is named as unanswered, and so is work nothing fits [4].
  - What belongs to a technology the project has not taken on is left out, and the answer says so [4].
  - Each section names its tier, so a design resting on Phoenix context is known to need the person's approval (person: Q5) [3].
- Acceptance criteria:
  - Given a page that fits, when a role asks, then its section comes back word for word with its tier and version [3] (proven by [5])
  - Given two questions and a section that answers one, when the role asks, then the other is named as unanswered [4] (proven by [6])
  - Given work nothing fits, when the role asks, then nothing comes back and the work is unanswered [4] (proven by [6])
  - Must never: a page's path reaches the role [3] (proven by [5])
  - Must never: a section of a technology the project has not taken on is given [4] (proven by [7])
- Example: The tech lead of issue 12 asks how a sign-in token ends; it gets the "Tokens" section from Phoenix context, and its question on kiosk sessions back as unanswered.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:172-177
- [2] code: garura:core/tools/context/asking.py:18-20
- [3] code: garura:core/tools/context/asking.py:125-153
- [4] code: garura:core/tools/context/local_finder.py:23-29
- [5] test: garura:core/tools/context/test_finder.py:185-192
- [6] test: garura:core/tools/context/test_finder.py:216-226
- [7] test: garura:core/tools/context/test_finder.py:228-232
