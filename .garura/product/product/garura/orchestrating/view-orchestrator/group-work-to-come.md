# Feature: Show the work to come in groups, by the capability it changes

Recommended: R83, from the person

Serves: bi-25   ·   Stage: proposed

## Intent
A person sees which small things belong together, because each thing done apart costs them attention [1].

## Context
- Who: the person who runs the project's work, at the coding tool in the project [2].
- Depends on: A14, A26, A27, A28.
- Read first: Show which parts of the model each piece of work has.
- Out of scope: starting a group (Hand a group of work to a session of its own) [8]; the order of the groups.

## Expectation
- What the person sees and enters: the issues of a group under one capability in Next [3]; to enter, only a group of their own, said in the chat [9].
- When it is refused: nothing is refused.
- What the product keeps: each issue's home, its blast radius and its group, in the orchestrator's list (A26).
- What it sends: nothing.
- Rules:
  - Each issue has one home: the capability whose features it changes most, and the intent those features serve [4].
  - Issues with the same intent and the same capability are one group [5].
  - A group holds at most 3 issues [6].
  - An issue with a large blast radius, how much of the code it will change, always stands alone [6] [7].
  - A group the person names themselves stays whole, whatever its size and however many issues. It carries their words as its title, also when the model holds no such intent; its I, C and F are red until the model does [9].
  - A group is work for one session, with one design, one pull request and a commit for each issue [5]. The panel shows the group; it starts on the person's word [8].
- Acceptance criteria:
  - Given two issues that change the same capability for the same intent, when Next shows, then they stand as one group [5]
  - Given an issue that changes two features of one capability and one of another, when it shows, then its home is the first capability [4]
  - Given four issues of one home, when they show, then no group holds more than 3 [6]
  - Given a group of six the person named, when Next shows, then it stands whole under their words [9]
  - Must never: an issue with a large blast radius shares a group the person did not name [6] [9]
  - Must never: an issue stands in two groups [4]
- Example: #17, "A default clinic", and #19, "Show the clinic's address", both change booking a visit for patients who book without calling. They show as one group; #20 rewrites how every visit is kept and stands alone.

## Sources
- [1] person: statement-2026-12-24-next.md:3
- [2] document: view-executor-definition-and-design.md:370-372
- [3] person: statement-2026-12-24-next.md:16
- [4] person: statement-2026-12-24-next.md:6
- [5] person: statement-2026-12-24-next.md:7
- [6] person: statement-2026-12-24-next.md:8
- [7] person: statement-2026-12-24-next.md:13
- [8] person: statement-2026-12-24-review.md:1
- [9] document: statement-2026-12-24-named-group.md:1
