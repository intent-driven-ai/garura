# Feature: Approve the plan on one page

Serves: bi-41   ·   Stage: confirmed - 2026-12-28

## Intent
The tech lead or developer approves the plan from one page that holds what the plan delivers, which task comes first and why, and every open question with its proposed answer, so they say yes once, knowing what they say yes to; where the project's review setting asks for it, which light does not, a reviewer who did not write the plan has first named what is wrong in it [1].

## Context
- Who: the tech lead or developer who started the run [2]; a fresh-eyes reviewer, a new one each round, and a new delivery lead who fixes what it finds [3].
- Depends on: none.
- Read first: bi-41; the capability's rules.
- Out of scope: the hidden eval itself, which no reviewer sees and the page never shows.

## Expectation
- What the person sees and enters:
  - Nothing of the review; its findings go to a new delivery lead [3].
  - One page, whole [4], shown exactly as it is: what the plan delivers, the riskiest task and why it comes first, the assumptions that matter most, every open question with its proposed answer (the eval engineer's among them), and links to the plan and the task list; they type yes, or what to change [2] [5].
- When it is refused:
  - Approve the plan > the reply decides nothing
- What the product keeps: the reviewer's findings, each with its file and line [6]; the approval of the plan: their words as typed, who and when [2].
- What it sends: the findings, to one new delivery lead [3].
- Rules:

  **The review with fresh eyes**
  - The reviewer looks for: a criterion no task covers; a task too big for one session or with more than three criteria; a task with no check, or a check that cannot fail; a dependency cycle, or a task before what it needs; a task that changes what no feature asks for; a tool to set up that no early task installs; what is said twice; a sentence nobody understands at first reading [6] [7].
  - Rounds follow the depth: none at light, one at standard, two at deep, unless the person's setting says otherwise; at "risky", one round of the risky features and what they touch [3] [8].
  - After the fixes, the plan's check runs again [3].

  **The yes**
  - "Sounds good" or "whatever you think" is not a yes; Garura asks again [2].
  - A change goes to a new delivery lead, the eval only gains scenarios, and the page is shown again [2].
  - With the person's stop off, nobody is asked and the proposed answers stand [2].
  - On the yes, only the plan, the task list, the eval and the run's records are committed on the branch [9].
- Acceptance criteria:

  **The review with fresh eyes**
  - Given the standard depth, when the plan is checked, then one reviewer reads it [3] (proven by [10])
  - Given the deep depth, when the plan is checked, then two reviewers read it, each new [3] (proven by [10])
  - Must never: the reviewer gets the hidden eval [3] (proven by [11] [12])
  - Must never: the reviewer gets what the delivery lead handed in, or a claim that the plan is done [3] (proven by [11])

  **The yes**
  - Given a finished plan, when the page is made, then it holds the eval engineer's question [2] (proven by [5])
  - Given a change the person asks for, when it is sent, then one new delivery lead gets it [2] (proven by [5])
  - Given the stop on, when the plan is ready, then the person is asked once [2] (proven by [13])
  - Must never: "sounds good" is taken for a yes [2] (proven by [13])
  - Must never: the delivery lead is given the eval engineer's question [2] (proven by [5])
- Example: the reviewer finds that the booking task's check only says "it works", and a new delivery lead names the test command instead. The page then says the reminder task comes first because the text provider is unproven, and asks whether a person may book for someone else, proposing no.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:8
- [2] code: garura:core/components/commands/shape-work/SKILL.md:94-108
- [3] code: garura:core/components/commands/shape-work/SKILL.md:76-84
- [4] person: statement-2026-12-28.md:2
- [5] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:223-240
- [6] code: garura:core/components/commands/shape-work/reference/review-questions.md:1-7
- [7] person: statement-2026-12-28.md:5
- [8] document: garura:core/components/commands/shape-work/reference/ice.md:54
- [9] code: garura:core/components/commands/shape-work/SKILL.md:120-121
- [10] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:177-188
- [11] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:681-688
- [12] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:213-221
- [13] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:689-697
