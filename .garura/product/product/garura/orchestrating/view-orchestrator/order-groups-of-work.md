# Feature: Show the groups of work in their order

Recommended: R83, from the person

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees first what can start now and hurts most [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A26, A29.
- Read first: the capability's rules.
- Out of scope: starting the work [7].

## Expectation
- What the person sees and enters: the groups in order; in the chat, the group to pin [3], or an issue's right harm or size [8].
- When it is refused: nothing is refused.
- What the product keeps: the order, how badly each issue hurts, and the pin, in the orchestrator's list [8].
- What it sends: nothing.
- Rules:
  - The first question that tells two groups apart decides [1].
  - First, can it start now: only when it shares no file with running work or a group above it, and all its issues can start [4].
  - Then its harm, worst first: it stops a person's work, breaks a promise, wastes time or money, annoys. Its worst issue counts [5].
  - Then its blast radius, its issues added up; the smaller goes first [6]. All equal, the older goes first [3].
  - Of two groups that would change the same file, the same order decides (harm, size, age); the other waits (Q36).
  - The issue's priority in the tracker does not count (Q28).
- Acceptance criteria:
  - Given two groups, one sharing a file with running work, when ordered, then the other stands first [4]
  - Given two groups that can start, when one stops a person's work and one annoys, then the first leads [5]
  - Given groups that differ only in size, when ordered, then the smaller stands first [6]
  - Given a group the person pinned, when Next shows, then it stands at the top [3]
  - Given an issue that annoys, when the person says it stops people, then it reads "stops" and its group moves up [8]
  - Must never: the session's judgment replaces the reporter's or the person's word [8]
  - Must never: a gap in the product model decides the order [3]
  - Must never: a group counts as able to start while one of its issues cannot [4]
- Example: Booking stops patients: first.

## Sources
- [1] person: statement-2026-12-24-next.md:10
- [2] document: view-executor-definition-and-design.md:370-372
- [3] person: statement-2026-12-24-next.md:14
- [4] person: statement-2026-12-24-next.md:11
- [5] person: statement-2026-12-24-next.md:12
- [6] person: statement-2026-12-24-next.md:13
- [7] person: statement-2026-12-24-panels.md:1
- [8] person: interview-2026-12-24.md:1
