# Feature: Write the hidden eval of each planned feature

Serves: bi-41   ·   Stage: confirmed - 2026-12-28

## Intent
Before any code exists, each planned feature gets an eval of its every line, written only from the feature pages and the design and kept from everyone who builds, so the work is judged by what was asked and nobody builds to pass the checks [1].

## Context
- Who: the eval engineer, after the plan passed its check and its review [2]; the product keeps the eval apart, on its own, at each check and each brief [3] [4]. For what is approved and not built: a person approves the steps the eval engineer proposes for a new kind of surface (R10) [5] [6].
- Depends on: none.
- Read first: bi-41; the capability's rules.
- Out of scope: running the eval, which a later command does; catching a builder who reads the eval while building, which is the building capability's own.

## Expectation
- What the person sees and enters:
  - The eval engineer's questions on the last page, never a scenario [2] [7].
  - R10, approved and not built yet: a context update holding a new step library, or new sentences for one that exists; they approve or reject it [5] [6].
- When it is refused:
  - Write the hidden eval > its check still fails
  - Shape the work > the plan still fails its check
- What the product keeps: the hidden eval of a feature [8], in the issue's evidence folder, apart from the plan [9]. R10, approved and not built yet: the step library of a kind of surface, once approved [5] [6].
- What it sends: nothing.
- Rules:

  **What an eval holds**
  - Each line has a tagged scenario or an Untestable line with its reason; each scenario has a Then; each bracketed name is listed [8].
  - Each step is a sentence of the library copied beside the eval; with none copied, no step is checked: suspected defect D6 [8] [10].
  - Off at light, risky features too, and the reply says so; at "must-never", only those lines need one [7] [8].
  - A later run only adds [8].

  **Who may see it**
  - The eval engineer gets the planned features' ids, never the plan [7] [11].
  - An eval file, a pointer to the eval folder or a scenario inside the plan's folder fails the check [9].
  - A brief that hands the eval to the planner or a reviewer, or the plan to the eval engineer, is refused [4].
  - No run record names an eval file [3].

  **A step library for a new kind of surface**
  - R10, approved and not built yet: A step library is the fixed list of sentences an eval step may use on one kind of surface [6].
  - R10, approved and not built yet: Each sentence is one exact action or check and says what a runner does for it; what only the build makes is a name in square brackets [12].
  - R10, approved and not built yet: Steps come from the project's context and code first, then wider context; research counts only after a person approves it [6].
  - R10, approved and not built yet: No eval uses a sentence before a person approves it [6].
  - R10: Today such a feature is written as Untestable, with a question asking for a library [13].
- Acceptance criteria:

  **What an eval holds**
  - Given a planned feature with no eval, when the check runs, then it fails [8] (proven by [14])
  - Given a line with no scenario and no Untestable line, when the check runs, then it fails [8] (proven by [15])
  - Given a step outside the library copied beside it, when the check runs, then it fails [8] (proven by [16])
  - Given the light depth, when the eval step starts, then no eval is written [7] (proven by [17])
  - Must never: an Untestable line without its reason [8] (proven by [18])
  - Must never: a changed page line fails the eval; it is named [8] (proven by [19])

  **Who may see it**
  - Given an eval file inside the plan's folder, when the check runs, then it fails [9] (proven by [20])
  - Given a plan that points to the eval, when the check runs, then it fails [9] (proven by [21])
  - Given a brief for the eval engineer that names the plan, when it is written, then it is refused [4] (proven by [22])
  - Must never: the delivery lead is given the eval [4] (proven by [22])
  - Must never: the plan's check reads the eval [9] (proven by [23])

  **A step library for a new kind of surface**
  - R10, approved and not built yet: Given a feature on a browser page and no browser library, when the library is added, then a context update holds its sentences, each with what a runner does [5] [12] (not proven by a test)
  - R10, approved and not built yet: Given an approved library, when the eval of a feature on that surface is written, then its scenarios use the library's sentences [6] (not proven by a test)
  - Must never: R10, approved and not built yet: an eval uses a sentence no person approved [6] (not proven by a test)
  - Must never: R10, approved and not built yet: a sentence leaves the runner a choice [12] (not proven by a test)
- Example: the reminder's "Must never" line is Untestable until a text provider's test account exists. A plan that says "see evidence/eval/fn-book.feature" fails, and the line is named.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features.md:8
- [2] code: garura:core/components/commands/shape-work/SKILL.md:86-92
- [3] code: garura:core/components/commands/shape-work/SKILL.md:119-130
- [4] code: garura:core/components/commands/_shared/agent_limits.yaml:85-89
- [5] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/capability.md:14
- [6] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:5-9
- [7] code: garura:core/components/commands/shape-work/scripts/hidden_eval.py:96-108
- [8] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:447-498
- [9] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:501-512
- [10] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:754-770
- [11] code: garura:core/components/commands/shape-work/scripts/hidden_eval.py:1-20
- [12] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/write-work-evals/fn-add-eval-steps/feature.md:23-25
- [13] code: garura:core/components/skills/author-hidden-eval/SKILL.md:44-46
- [14] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:482-485
- [15] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:486-490
- [16] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:496-500
- [17] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:205-211
- [18] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:491-495
- [19] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:509-514
- [20] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:515-518
- [21] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:519-523
- [22] test: garura:core/components/commands/shape-work/scripts/test_run_manifest.py:213-221
- [23] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:741-753
