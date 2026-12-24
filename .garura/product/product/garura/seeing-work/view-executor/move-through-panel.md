# Feature: Move through the panel by keyboard or click

Recommended: R80, from a document

Serves: bi-25   ·   Stage: proposed

## Intent
A person opens a phase, then a task, and comes back, keeping their place [1].

## Context
- Who: the person whose session does the work, at the coding tool in the project [2].
- Depends on: A14.
- Read first: Show where each of the six phases stands.
- Out of scope: the look of each level, which the screens settle.

## Expectation
- What the person sees and enters: the list of several issues; the summary; a phase with its tasks by state; a task with its state and since when, who does it, what it waits for, its question with the proposed answer, what shows it is done [1].
- When it is refused: nothing is refused.
- What the product keeps: nothing.
- What it sends: nothing.
- Rules:
  - Up and down move between lines; Enter or a click opens one; Left, Backspace or Esc goes back one level; Esc on the first level gives the keyboard back to the prompt and leaves the panel open [4]. With several issues their list is the first level [11].
  - The panel takes the keyboard when it opens, and again on a click or the coding tool's own key; typed text goes to the prompt [5].
  - The keys work while the agent works; a question of the coding tool's own has them first [6].
  - When the work moves on, the panel stays and its top line says so [7].
- Acceptance criteria:
  - Given the summary, when the person presses Enter on a phase, then its tasks show, and Enter on a task shows it [8]
  - Given the list of issues, when the person presses Enter on one, then its phases show [11]
  - Given an open task, when the person presses Left, Backspace or Esc, then it goes back one level [8]
  - Given a person inside a phase, when the work moves on, then the panel stays and its top line says so [10]
  - Must never: the panel moves the person to another phase or level on its own [7]
  - Must never: typed text goes to the panel [5]
- Example: Priya opens Spec, then "Your yes to the model", and presses Esc twice to be back.

## Sources
- [1] document: view-executor-definition-and-design.md:210-216
- [2] document: view-executor-definition-and-design.md:16-18
- [4] document: view-executor-definition-and-design.md:218-223
- [5] document: view-executor-definition-and-design.md:231-232
- [6] document: view-executor-definition-and-design.md:234
- [7] document: view-executor-definition-and-design.md:233
- [8] document: view-executor-definition-and-design.md:356-357
- [10] document: view-executor-definition-and-design.md:358
- [11] person: interview-2026-12-24.md:1
