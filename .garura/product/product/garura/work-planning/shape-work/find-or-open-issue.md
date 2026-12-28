# Feature: Find or open the work's one issue

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
The feature a person wants to work on gets exactly one issue, found or made once, so the same work is never tracked twice; the model and the design are never turned into the issue [11].

## Context
- Who: the tech lead or developer; the product asks the tracker, or keeps the issue as a file when there is none [1] [2].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the plan's detail.

## Expectation
- What the person sees and enters: an issue number, or a few words; with neither, the title and summary come from the product's own README [1] [3].
- When it is refused:
  - Find the issue > closed
  - Find the issue > missing
  - Find the issue > no match and no summary
  - Find the issue > two equal matches
- What the product keeps: the issue of the work [4].
- What it sends: one new issue, only when none was found [4].
- Rules:
  - The order: the number typed, else the branch's, else the best open title match sharing six tenths of its words, else one new issue [4].
  - A closed issue never matches a title [4].
  - Typed words that match no issue pass no summary, so nothing is created and the run stops: suspected defect D4 [1] [4] [5].
- Acceptance criteria:
  - Given a typed number, when the run starts, then that issue is read and nothing is created [4] (proven by [6])
  - Given a matching open title, when the run starts, then that issue is used [4] (proven by [7])
  - Given no match and a summary, when the run starts, then one issue is created whose one-paragraph body names where the plan is kept [4] (proven by [8])
  - Given two equal matches, when the run starts, then the person picks [4] (proven by [9])
  - Must never: a second issue is created for work that already has one [4] (proven by [6] [7])
  - Must never: a closed issue is used [4] (proven by [10])
- Example: "cancel visits online" matches open issue #14, "Patients cancel visits online", so it is used.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:28-37
- [2] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:324-346
- [3] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:107-117
- [4] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:141-167
- [5] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:111-115
- [6] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:68-73
- [7] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:88-92
- [8] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:99-109
- [9] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:117-122
- [10] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:82-97
- [11] document: answers-c4-2026-12-16.md:1
