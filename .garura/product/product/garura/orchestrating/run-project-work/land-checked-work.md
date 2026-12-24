# Feature: Land ready work, whatever still waits

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
The session that did the work lands it on the person's yes, and no other work's open question holds it up [1] [2].

## Context
- Who: the person, in the executor's session [1].
- Depends on: A14, A17, A33.
- Read first: Have finished work reviewed with fresh eyes; Ask once for what is particular to a project.
- Out of scope: how /merge-work merges; choosing the project's merge style.

## Expectation
- What the person sees and enters: that the work is ready; their yes; then that it landed [1].
- When it is refused:
  - Land ready work > no word and no standing yes
  - Land ready work > it is not ready
  - Land ready work > it is built on code that has not landed
  - Land ready work > the merge is refused
- What the product keeps: the list, without the landed work [3].
- What it sends: the pull request and its merge [2].
- Rules:
  - The order is a recommendation: ready work lands while work before it waits [2], unless it is built on that work's unmerged code [4].
  - When the base has moved, the executor brings it in and resolves the conflicts [2]; a fresh reviewer reads those [5].
  - /merge-work lands the work [6]. A standing yes does not skip its page, which only the project's setting turns off; it counts where work lands without /merge-work [7].
  - A group lands as one pull request, with a commit for each issue [8] (Q38). Every issue of it is closed (A33).
- Acceptance criteria:
  - Given ready work and no standing yes, when the person has said nothing, then it does not land and they are told it waits [1]
  - Given #17 waiting for an answer and #19 ready, when the person says yes to #19, then #19 lands [2]
  - Given a landed group of #17 and #19, when the merge is done, then both are closed [8]
  - Must never: work lands before its tests and reviews are through [1]
  - Must never: a standing yes for another kind of write lands work [9]
- Example: #17 waits for Ravi's answer. He says yes in the session of #19, and it lands.

## Sources
- [1] person: statement-2026-12-25-who-does-what.md:3
- [2] person: statement-2026-12-25-who-does-what.md:7
- [3] document: view-executor-definition-and-design.md:524
- [4] person: statement-2026-12-25-who-does-what.md:14
- [5] person: statement-2026-12-25-who-does-what.md:5
- [6] document: view-executor-definition-and-design.md:527-529
- [7] person: statement-2026-12-25-who-does-what.md:13
- [8] person: statement-2026-12-24-next.md:7
- [9] document: view-executor-definition-and-design.md:383-384
