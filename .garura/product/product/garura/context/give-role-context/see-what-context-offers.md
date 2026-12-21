# Feature: See what the context offers

Serves: bi-29   ·   Stage: confirmed - 2026-12-21

## Intent
Before it asks, a role or a person sees the kinds of context held and the subjects of each, with no page or place, so it knows what to ask for.

## Context
- Who: an agent at work, naming its role, or a person at a terminal (A5, A6) [1].
- Depends on: A5, A6.
- Read first: the capability's rules.
- Out of scope: the sections themselves (fn-ask-for-role-context).

## Expectation
- What the person sees and enters: the role, when there is one [1].
- When it is refused:
  - See what the context offers > a tier out of reach
- What the product keeps: the list of what the context offers, on the machine [2].
- What it sends: the five kinds, each with what it is about and its subjects, each saying whether it is from this issue, this project or Phoenix context; the kinds a role of that name usually needs first; the searches and the default; the version and when the list was made [1].
- Rules:
  - The five kinds are engineering practices, technical standards, domain knowledge, templates and the project's decisions [3].
  - The project's decisions offered are only the accepted ones; with no place set for decision records, the answer says none is listed [1] [4].
  - The list is made again when it is a day old; work under way keeps the list it began with [5].
  - No model runs [6].
- Acceptance criteria:
  - Given a role, when it asks what is offered, then it sees the five kinds with their subjects, its usual kinds first [1] (proven by [7])
  - Given an accepted decision of the project, when anyone asks, then it is offered under the project's decisions [4] (proven by [7])
  - Given a list a day old and a new page, when a person asks, then the new subject is offered, while work under way is not shown it [5] (proven by [5])
  - Must never: a page's path is offered [1] (proven by [7])
  - Must never: a decision record nobody accepted is offered [4] (not proven by a test)
- Example: The security auditor of issue 31 sees "Identity and claims" under technical standards, and "The service is written in Java 21" under the project's decisions.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/asking.py:214-223
- [2] code: garura:core/tools/context/library.py:16
- [3] code: garura:core/tools/context/library.py:31
- [4] code: garura:core/tools/context/library.py:271-288
- [5] test: garura:core/tools/context/test_finder.py:607-621
- [6] code: garura:core/tools/context/asking.py:5
- [7] test: garura:core/tools/context/test_finder.py:597-605
