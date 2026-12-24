# Feature: List what comes next as a tree of intents

Recommended: R81, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees the work to come in its order, by what it is for, and why it stands there [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A26.
- Read first: the capability's rules; Show the groups of work in their order.
- Out of scope: Now; how the order is worked out.

## Expectation
- What the person sees and enters: in the chat, the issue to put in Next [6]; "Next, in order" with its count [3], and under it the tree [1].
- When it is refused: nothing is refused.
- What the product keeps: the issues the person put in Next, in the orchestrator's list [6].
- What it sends: nothing.
- Rules:
  - The intents are numbered, with an empty line between. Under each stands the capability with why it stands there, then its issues with I, C and F [1].
  - An intent stands where its best group stands [1].
  - Why it stands there: how badly it hurts, its size [6], what it waits for [1].
  - The numbered intents are cyan, fading from strong to soft [5] [7].
  - The capability is white; why it stands there and its issues are grey; I, C and F stay green and red [1].
  - It shows which rule gave the order when that is not the project's own (Q35).
- Acceptance criteria:
  - Given two intents, when Next shows, then they are numbered, with an empty line between [1]
  - Given a group that waits for #15, when Next shows, then its line says so [1]
  - Given three intents, when Next shows, then the first is the strongest cyan and the third the softest [5]
  - Given #24 under Reported lately, when the person says "put #24 in Next", then it stands in Next under its capability [6]
  - Must never: an issue enters Next without the person's word [6]
  - Must never: an issue in Next has a state's colour; it is grey [1] [7]
  - Must never: the panel starts a group [4]
- Example: "1. Patients book without calling" in cyan; under it "Book a visit: stops, small, after #15"; under that, #17 and #19.

## Sources
- [1] person: statement-2026-12-24-next.md:16
- [2] document: view-executor-definition-and-design.md:370-372
- [3] document: view-executor-definition-and-design.md:407-410
- [4] person: statement-2026-12-24-panels.md:1
- [5] person: statement-2026-12-24-next-colour.md:1
- [6] person: interview-2026-12-24.md:1
- [7] document: statement-2026-12-24-colours.md:1
