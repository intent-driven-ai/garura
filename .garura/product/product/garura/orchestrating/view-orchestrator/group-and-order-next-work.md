# Feature: Group and order the work that comes next

Recommended: R83, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
A person sees the work to come in small groups that belong together, in the order that puts first what can start now and hurts most, and each group says what it is for and why it stands there [1] [2] [3] [4].

## Context
- Who: the person who runs the project's work, at the coding tool in the project, in the session where they typed /view-orchestrator [5] [6]; the team, which may write a rule of its own for the project [7].
- Depends on: A14, A17, A26, A27, A28, A29, Q28, Q35, Q36.
- Read first: bi-49; the capability's rules; Show all of a project's work in one panel.
- Out of scope: Now, but for the words a named group carries there; starting a group (Hand work to sessions and follow it until it lands) [8] [9]; making the work intelligence shelf, which #1198 does: reading the project's own rule is built after #1198 has landed [7].

## Expectation
- What the person sees and enters:
  - "Next, in order" with its count [10]; under it the numbered intents, the capability of each group with why it stands there, and the issues of the group [2].
  - In the chat: the issue to put in Next [11]; the group to pin [12]; an issue's right harm or size [11]; issues that are one piece of work, with the words for what they are together [6].
  - The rule that gave the order, when it is not the project's own (Q35).
- When it is refused:
  - Order the work by the project's rule > the project has no such page
  - Order the work by the project's rule > the page cannot be understood
- What the product keeps:
  - In the orchestrator's list: the issues the person put in Next [11]; each issue's home, its blast radius and its group (A26); how badly each issue hurts, the order and the pin [11]; the title of a group the person named, and its issues.
  - The rule of Next, a page of the project's own context, when the team wrote one [7].
- What it sends: nothing.
- Rules:

  **Next, as a tree of intents (R81)**
  - The intents are numbered, with an empty line between. Under each stands the capability with why it stands there, then its issues with I, C and F [2].
  - An intent stands where its best group stands [2].
  - Why it stands there: how badly it hurts, its size [11], what it waits for [2].
  - The numbered intents are cyan, fading from strong to soft [13] [14].
  - The capability is white; why it stands there and its issues are grey; I, C and F stay green and red [2].

  **Which issues are one group (R83)**
  - Each issue has one home: the capability whose features it changes most, and the intent those features serve [15].
  - Issues with the same intent and the same capability are one group [16].
  - A group holds at most 3 issues [17].
  - An issue with a large blast radius, how much of the code it will change, always stands alone [17] [18].
  - A group is work for one session, with one design, one pull request and a commit for each issue [16]. The panel shows the group; it starts on the person's word [8].

  **A group the person names (R83)**
  - The group stays whole, whatever its size and however many issues, and comes before the rule that a group holds at most 3 [6].
  - The group shows under the person's words in Next, and in Now too once it has started [6].
  - Those words stand where the business intent would, also when the product model holds no such intent. I, C and F are red until it does [6].

  **The order of the groups (R83)**
  - The first question that tells two groups apart decides [4].
  - First, can it start now: only when none of its issues is built on code that has not landed [19].
  - Then its harm, worst first: it stops a person's work, breaks a promise, wastes time or money, annoys. Its worst issue counts [20].
  - Then its blast radius, its issues added up; the smaller goes first [18]. All equal, the older goes first [12].
  - Two groups that would change the same file keep this order, and neither waits for the other [21] (Q36).
  - The issue's priority in the tracker does not count (Q28).

  **The project's own rule (R83)**
  - A project's own rule says how the panel groups its work as well as how it orders it, and changing it changes nothing of Garura [7].
  - The rule is a page on the work intelligence shelf of the project's own context, and the panel reads it from there [7].
  - With no such page, or one that cannot be understood, the panel uses Garura's own rule, the one this page states, and says which rule it used (Q35).
  - A project's page replaces Garura's rule whole; the two are never mixed (Q35).
- Acceptance criteria:

  **Next, as a tree of intents (R81)**
  - Given two intents, when Next shows, then they are numbered, with an empty line between [2]
  - Given a group that waits for #15, when Next shows, then its line says so [2]
  - Given three intents, when Next shows, then the first is the strongest cyan and the third the softest [13]
  - Given #24 under Reported lately, when the person says "put #24 in Next", then it stands in Next under its capability [11]
  - Must never: an issue enters Next without the person's word [11]
  - Must never: an issue in Next has a state's colour; it is grey [2] [14]
  - Must never: the panel starts a group [9]

  **Which issues are one group (R83)**
  - Given two issues that change the same capability for the same intent, when Next shows, then they stand as one group [16]
  - Given an issue that changes two features of one capability and one of another, when it shows, then its home is the first capability [15]
  - Given four issues of one home, when they show, then no group holds more than 3 [17]
  - Must never: an issue with a large blast radius shares a group [17]
  - Must never: an issue stands in two groups [15]

  **A group the person names (R83)**
  - Given six issues, one of them large, when the person names them a group, then they show as one group under those words, in Next and in Now [6]
  - Given a model without such an intent, when the group shows, then its title shows and I, C and F are red [6]
  - Must never: a group the person named is split [6]

  **The order of the groups (R83)**
  - Given two groups, one built on code that has not landed, when ordered, then the other stands first [19]
  - Given two groups that can start, when one stops a person's work and one annoys, then the first leads [20]
  - Given groups that differ only in size, when ordered, then the smaller stands first [18]
  - Given a group the person pinned, when Next shows, then it stands at the top [12]
  - Given an issue that annoys, when the person says it stops people, then it reads "stops" and its group moves up [11]
  - Must never: the session's judgment replaces the reporter's or the person's word [11]
  - Must never: a gap in the product model decides the order [12]
  - Must never: a group counts as able to start while one of its issues cannot [22]

  **The project's own rule (R83)**
  - Given a project whose page puts the oldest work first, when Next shows, then the oldest group stands first [7]
  - Given a project that changes its page, when Next shows again, then the new rule holds and nothing of Garura was changed [7]
  - Given a project with no such page, when Next shows, then Garura's own rule gave the order and the panel says so (Q35)
  - Must never: a page that cannot be understood is followed in part (Q35)
  - Must never: the panel changes the project's page [9]
- Example: Ravi says "put #24 in Next". "1. Patients book without calling" stands in cyan; under it "Book a visit: stops, small, after #15", and under that #17, "A default clinic", and #19, "Show the clinic's address", as one group; #20 rewrites how every visit is kept and stands alone. He says "#31 to #36 are one: visits across clinics", and they stand under those words, although no intent says so yet. His clinic project writes that patient safety comes before all else, and its Next follows that page; his other project has none, and its panel names Garura's own rule.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:9
- [2] person: statement-2026-12-24-next.md:16
- [3] person: statement-2026-12-24-next.md:3
- [4] person: statement-2026-12-24-next.md:10
- [5] document: view-executor-definition-and-design.md:370-372
- [6] document: statement-2026-12-24-named-group.md:1
- [7] person: statement-2026-12-24-next.md:18
- [8] person: statement-2026-12-24-review.md:1
- [9] person: statement-2026-12-24-panels.md:1
- [10] document: view-executor-definition-and-design.md:407-410
- [11] person: interview-2026-12-24.md:1
- [12] person: statement-2026-12-24-next.md:14
- [13] person: statement-2026-12-24-next-colour.md:1
- [14] document: statement-2026-12-24-colours.md:1
- [15] person: statement-2026-12-24-next.md:6
- [16] person: statement-2026-12-24-next.md:7
- [17] person: statement-2026-12-24-next.md:8
- [18] person: statement-2026-12-24-next.md:13
- [19] person: statement-2026-12-25-who-does-what.md:14
- [20] person: statement-2026-12-24-next.md:12
- [21] person: statement-2026-12-25-who-does-what.md:12
- [22] person: statement-2026-12-24-next.md:11
