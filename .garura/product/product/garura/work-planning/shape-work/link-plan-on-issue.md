# Feature: Link the plan on the issue

Serves: bi-41   ·   Stage: confirmed - 2026-12-21

## Intent
Once the plan is approved, the issue gets one line that links to the plan on the work's branch, so anyone who opens the issue finds the plan, and a later run replaces the link rather than adding another.

## Context
- Who: the product, on its own, after the person's yes [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the issue's own words, which stay as they are.

## Expectation
- What the person sees and enters: nothing.
- When it is refused: none.
- What the product keeps: one line in the issue's body: "Plan:" and the link to the plan on the branch [2].
- What it sends: the changed body to the tracker; where the tracker cannot change a body, a comment with the link [2].
- Rules:
  - The link points to the plan on the work's branch, in the project's own host; without a known address, the plan's path and the branch's name [3].
  - A later run replaces its own line, so the body holds one link; an unchanged link changes nothing [2].
- Acceptance criteria:
  - Given an approved plan, when the issue is marked, then its body gets one line linking to the plan [2] (proven by [4])
  - Given a tracker that cannot change a body, when the issue is marked, then the link goes in a comment [2] (proven by [5])
  - Given an issue kept as a file, when it is marked, then its body names the plan and the branch [3] (proven by [6])
  - Must never: the body holds two links to the plan [2] (proven by [4])
  - Must never: the issue's own words are changed [2] (proven by [4])
- Example: issue #12's body ends with "Plan:" and a link to its plan on feature/12-patients-book-their-own-visits.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:108-110
- [2] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:181-197
- [3] code: garura:core/components/commands/shape-work/scripts/resolve_issue.py:170-178
- [4] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:145-157
- [5] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:159-163
- [6] test: garura:core/components/commands/shape-work/scripts/test_resolve_issue.py:324-346
