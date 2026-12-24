# Feature: See the yeses that no setting turns off

Recommended: R58, from a document

Serves: bi-32   ·   Stage: proposed

## Intent
One list names every yes that no setting turns off, each with why it is kept and where it is asked, so a team knows which stops its switches cannot remove [1] [2].

## Context
- Who: a person of the team who sets the switches; a person who approves [1].
- Depends on: A7, A54.
- Read first: bi-32; fn-set-command-stop; Q21.
- Out of scope: turning a stop off (fn-set-command-stop); the way past a stop (fn-keep-what-is-owed).

## Expectation
- What the person sees and enters: one list; for each yes, the stop, why it is kept and where it is asked [1].
- When it is refused: never.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - No setting, policy or agent turns off a yes on the list [2].
  - Today the yes to the approach of risky work and an answer from the web or a model are asked whatever the switch says (Q21) [3].
  - The yes to a repository's set-up command is on it too: it is asked before the first copy is made, because that line runs on the person's own machine (A54).
  - Whether a typed yes is a way past or a stop kept on purpose is not decided [1].
  - The merge's yes is not on the list: a project may turn it off (Q9).
- Acceptance criteria:
  - Given the yes to the approach of risky work, when the person reads the list, then it is there with why it is kept and where it is asked [1] [3]
  - Given a yes the list names, when every switch is off, then the yes is still asked [2] [3]
  - Given a repository with a set-up command, when the person reads the list, then the yes to it is there (A54)
  - Must never: a yes on the list is skipped because of a setting [2]
- Example: In a school's grading app, a lead reads the list before turning every switch off, and sees that the yes to risky work will still be asked.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:41
- [2] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/give-every-gate-a-way-past/capability.md:58
- [3] code: garura:core/components/commands/_shared/run_check.py:39-41
