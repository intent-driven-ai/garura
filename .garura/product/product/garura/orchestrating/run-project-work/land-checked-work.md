# Feature: Land checked work when the person's word allows it

Recommended: R84, from the person

Serves: bi-36   ·   Stage: proposed

## Intent
The session that runs the work owns the merge, and lands checked work on the person's word or their standing yes [1].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [1].
- Depends on: A14, A17, A33.
- Read first: Check what a worker hands back before calling it done; Ask once for what is particular to a project.
- Out of scope: how /merge-work merges; choosing the project's merge style.

## Expectation
- What the person sees and enters: in the chat, that the work is checked; their word, such as "land #17"; then that it landed and what follows [1].
- When it is refused:
  - Land checked work > no word and no standing yes
  - Land checked work > it is not checked
  - Land checked work > the merge is refused
- What the product keeps: the list, without the landed work [4].
- What it sends: the merge, by /merge-work [2].
- Rules:
  - /merge-work lands the work [2], and its own stop holds as the project set it (Q30).
  - A group lands as one pull request, with a commit for each issue [3] (Q38). Every issue of it is closed (A33).
  - What follows a merge: clean up, update the list [4], name the next command of the Validate and Run phases, and do what the project's notes add [1].
  - Work with no plan lands the way the project's notes say, until the review and the merge take it (#1155) [2].
- Acceptance criteria:
  - Given checked work and no standing yes, when the person has said nothing, then it does not land and they are told it waits [1]
  - Given checked work and a standing yes to merge, when the check passes, then it lands and the person is told [1]
  - Given a landed group of #17 and #19, when the merge is done, then both are closed [3] and stand under Done lately [6]
  - Must never: work lands before its check has passed [1]
  - Must never: a standing yes for another kind of write lands work [5]
- Example: Ravi reads that #17 and #19 are checked and says "land them". They land, and the group that waited for them moves up.

## Sources
- [1] person: statement-2026-12-24-review.md:1
- [2] document: view-executor-definition-and-design.md:527-529
- [3] person: statement-2026-12-24-next.md:7
- [4] document: view-executor-definition-and-design.md:524
- [5] document: view-executor-definition-and-design.md:383-384
- [6] person: statement-2026-12-24-parts.md:1
