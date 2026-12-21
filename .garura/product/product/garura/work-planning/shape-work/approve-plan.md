# Feature: Approve the plan on one page

Serves: bi-9, bi-10   ·   Stage: confirmed - 2026-12-21

## Intent
The tech lead or developer approves the plan from one short page that holds what the plan delivers, which task comes first and why, and every open question with its proposed answer, so they say yes once, knowing what they say yes to.

## Context
- Who: the tech lead or developer who started the run [1].
- Depends on: none.
- Read first: the capability's rules.
- Out of scope: the hidden eval itself, which the page never shows.

## Expectation
- What the person sees and enters: one page of at most 600 words, shown exactly as it is: what the plan delivers, the riskiest task and why it comes first, the assumptions that matter most, every open question with its proposed answer (the eval engineer's among them), and links to the plan and the task list; they type yes, or what to change [1] [2].
- When it is refused:
  - Approve the plan > the reply decides nothing
- What the product keeps: the approval of the plan: their words as typed, who and when [1].
- What it sends: nothing.
- Rules:
  - "Sounds good" or "whatever you think" is not a yes; Garura asks again [1].
  - A change goes to a new delivery lead, the eval only gains scenarios, and the page is shown again [1].
  - With the person's stop off, nobody is asked and the proposed answers stand [1].
  - On the yes, only the plan, the task list, the eval and the run's records are committed on the branch [3].
- Acceptance criteria:
  - Given a finished plan, when the page is made, then it holds the eval engineer's question and stays under 600 words [1] (proven by [2])
  - Given a change the person asks for, when it is sent, then one new delivery lead gets it [1] (proven by [2])
  - Given the stop on, when the plan is ready, then the person is asked once [1] (proven by [4])
  - Must never: "sounds good" is taken for a yes [1] (proven by [4])
  - Must never: the delivery lead is given the eval engineer's question [1] (proven by [2])
- Example: the page says the reminder task comes first because the text provider is unproven, and asks whether a person may book for someone else, proposing no.

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] code: garura:core/components/commands/shape-work/SKILL.md:92-106
- [2] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:222-239
- [3] code: garura:core/components/commands/shape-work/SKILL.md:117-118
- [4] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:657-665
