# Feature: Name a group of issues yourself

Recommended: R83, from the person

Serves: bi-25   ·   Stage: proposed

## Intent
A person who sees that several issues are one piece of work says so in their own words, and it stays so [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14.
- Read first: Show the work to come in groups, by the capability it changes.
- Out of scope: starting the group (Hand a group of work to a session of its own).

## Expectation
- What the person sees and enters: in the chat, the issues and what they are together; then the group under those words, in Next and in Now [1].
- When it is refused: nothing is refused.
- What the product keeps: the group's title and its issues, in the orchestrator's list.
- What it sends: nothing.
- Rules:
  - The group stays whole, whatever its size and however many issues, and comes before the rule that a group holds at most 3 [1].
  - The person's words stand where the business intent would, also when the product model holds no such intent. I, C and F are red until it does [1].
- Acceptance criteria:
  - Given six issues, one of them large, when the person names them a group, then they show as one group under those words [1]
  - Given a model without such an intent, when the group shows, then its title shows and I, C and F are red [1]
  - Must never: a group the person named is split [1]
- Example: Ravi says "#31 to #36 are one: visits across clinics". They stand under those words, although no intent says so yet.

## Sources
- [1] document: statement-2026-12-24-named-group.md:1
