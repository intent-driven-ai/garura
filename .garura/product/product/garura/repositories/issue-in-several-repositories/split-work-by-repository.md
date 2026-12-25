# Feature: Split an issue's work by repository

Recommended: R92, from the person

Serves: bi-37   ·   Stage: proposed

## Intent
One plan says which repository each piece of the work is in, and the person approves that split with the plan, on no page of its own [1].

## Context
- Who: a tech lead or a developer, who types /shape-work in the home (A10) [1].
- Depends on: A10, A48, A70.
- Read first: the capability's rules; fn-write-plan-every-command-reads; fn-approve-plan.
- Out of scope: the size and order of the tasks (C4); which repository an executor takes (fn-give-executor-own-copy).

## Expectation
- What the person sees and enters: on the page of the plan, which repository each part of the work is in; they type yes, or what to change [1].
- When it is refused:
  - Split the work by repository > one names none, where several are set
- What the product keeps: one plan, in the home; the repository of each task and checkpoint; the repositories the issue needs [1].
- What it sends: nothing.
- Rules:
  - A task works in one repository; work in two is two tasks [1].
  - A checkpoint names one repository too [1].
  - With one repository set, a task need not name it [1].
  - The issue's list of repositories is kept from the yes on (A48).
  - A defect needs no plan: its cause names the repository, and one that must be fixed in two gets one executor for each [2]. The first run names the other repository, and a developer starts it there with `--code` (A70).
- Acceptance criteria:
  - Given web-app and api set, when /shape-work plans the work, then each task and each checkpoint names one of them [1]
  - Given a plan with tasks in both, when the person says yes, then the issue needs both [1]
  - Given that plan, when its page is shown, then the person sees the split there and is asked once [1]
  - Given a defect that must be fixed in web-app and api, when it is fixed, then each has an executor of its own, and the issue needs both [2] (A48)
  - Must never: a task names two repositories [1]
  - Must never: one issue gets a plan for each repository [1]
- Example: PAY-140, "refund an order": tasks 1 and 2 are in api, task 3 is in web-app. Mia reads that on the plan's page and says yes.

## Sources
- [1] person: statement-2026-12-25.md:7
- [2] document: design-2026-12-24-code-apart.md:38-40
