# Feature: See every agent decision with its trace in a review tool

Recommended: R55, from a document

Serves: bi-31   ·   Stage: confirmed - 2026-12-21

## Intent
A person sees every decision an agent made, each with its trace, in the review tool's section of agent decisions [1] [2].

## Context
- Who: a person who reviews what the agents decided [1].
- Depends on: A6.
- Read first: bi-31; the capability's rules; fn-list-decisions.
- Out of scope: the review tool's other sections; listing decisions at a terminal (fn-list-decisions) [3] [4].

## Expectation
- What the person sees and enters: a section named Agent decisions; each decision with its steps in order; each step's lines in their place, with up to three lines before and after, the part the agent used marked [1] [2] [5].
- When it is refused:
  - List an issue's decisions > a line not whole
- What the product keeps: nothing [1].
- What it sends: nothing.
- Rules:
  - The section is named Agent decisions, because "evidence" already names a command's run records [1].
  - The review tool has five sections: intents, the product, decision records, context and agent decisions [3].
  - Until the review tool is there, a person lists decisions at a terminal, as today [4].
  - Today no review tool is built; the trace already keeps the lines around each source [5].
- Acceptance criteria:
  - Given an issue with decisions of two commands, when the person opens Agent decisions, then both show, each with its steps in order [1] [2]
  - Given a step that read lines 40 to 42 of a page, when the person opens it, then lines 37 to 45 show with lines 40 to 42 marked [2] [5]
  - Must never: a decision shows only one source when its trace holds more steps [2]
  - Must never: opening the section changes a decision record [1]
- Example: In a shop's checkout app, a tech lead opens "How do shoppers sign in?" and reads its four steps, each with the lines used marked.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:docs/adr/037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md:52
- [2] document: garura:docs/adr/037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md:33-35
- [3] document: garura:docs/adr/037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md:48
- [4] document: garura:docs/adr/037-agent-decisions-keep-a-trace-and-the-review-tool-has-five-sections.md:54
- [5] code: garura:core/tools/context/citations.py:28
