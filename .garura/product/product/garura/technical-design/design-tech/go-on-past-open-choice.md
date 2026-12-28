# Feature: Go on past a missing architecture choice

Recommended: R7, from a document

Serves: bi-40   ·   Stage: confirmed - 2026-12-21

## Intent
A choice of the architecture that nobody has made yet never stops the work: the design is made from what the context tool gives back, and the open choice is named.

## Context
- Who: the product, as the tech lead [2].
- Depends on: A1.
- Read first: bi-6; Approve the design on one page.
- Out of scope: making the choice, which a person does; whether the design then needs the person's yes, which Approve the design on one page says.

## Expectation
- What the person sees and enters: nothing before the design is written; the open choice, named where the work stands, and what the work followed instead [1] [2].
- When it is refused: never.
- What the product keeps: the open choice, named; where each part of the design came from: the issue's own context, the project's context, Phoenix context, or beyond it (the web, the model) [1] [2].
- What it sends: nothing.
- Rules:
  - Nothing stops for a missing architecture choice: no page asks the person before the design is written [2].
  - When a technical design is needed, the tech lead asks the context tool for what it needs and designs from what comes back [2].
  - The architecture can evolve, and nothing blocks on it [1].
  - Where the architecture and the context are silent, the work follows the code that is there (A1).
- Acceptance criteria:
  - Given an architecture choice nobody has made, when the design is needed, then it is written from what the context tool gives back, with no page asking first [2]
  - Given an architecture choice nobody has made, when the design is read, then the choice stands named as open [1]
  - Must never: work waits because an architecture choice is missing [1] [2]
  - Must never: an open choice is passed over without being named [1]
- Example: no choice of where the product runs has been made and no context names one; the design goes on from what the code already uses, with nobody asked first, and names the hosting choice as open.

## Sources
- Checked against: garura 9c45a0c0e03f24f7faf6215a27dd4cef09a76266
- [1] history: garura:a6d0b21f:.garura/product/product-os/software-delivery-planning/design-technology-architecture/capability.md:4
- [2] document: answers-c4-q5-2026-12-16.md:1
