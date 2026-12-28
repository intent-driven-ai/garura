# Feature: Set up a project's work the first time

Recommended: R84, from the person

Serves: bi-49   ·   Stage: confirmed - 2026-12-28

## Intent
The first time a person runs a project's work, the session proposes an order for it, brings the whole way of running work with it, and asks once for what only this project knows, so work can start at once and nothing is asked again [1] [2].

## Context
- Who: the person who runs the project's work, in the session where they typed /view-orchestrator [2].
- Depends on: A14, A17, A18, A26, A35, Q35.
- Read first: bi-49; the capability's rules; Show all of a project's work in one panel; Group and order the work that comes next; Hand work to sessions and follow it until it lands.
- Out of scope: starting any of the work; the steps inside a Garura command, and the settings of Garura's commands.

## Expectation
- What the person sees and enters:
  - /view-orchestrator; then, in the chat, the issues proposed for Next, in order and each with why; then their yes, or what they change [2].
  - In the chat, at that first set-up, the checks found in the project and the kinds of write that may be done without asking; then their answer [2] [3].
  - Asked how work is run here, the session names the steps every piece of work goes through.
- When it is refused:
  - Set up a project's work > no session is at work and no issue is open
- What the product keeps:
  - The new list and notes of the project [4]; in the notes, the project's checks and each standing yes in the person's own words [2] [5].
  - Nothing for the way of working, which is part of Garura, laid with the panel [2].
- What it sends: nothing.
- Rules:

  **The order proposed for Next**
  - The first time is when the project has no list yet [4]. It reads the project, its open sessions, its branches and its open issues [2].
  - It fills Next alone, and Later where the person says so. Now, Reported lately and Done lately show before it and without it [6].
  - The order it proposes is the one of the project's rule for Next, else Garura's own (Q35).
  - Until the yes, the proposed issues stand under Reported lately [7]. The yes puts them in Next [2].

  **Garura's way of running work, in any project**
  - Each piece of work goes the same way, and each step waits for the person where the step says so [2]:
    1. One group of issues has one session of its own, with a brief.
    2. The worker shows its design, and builds nothing before the person's typed yes [8].
    3. The worker uses Garura's own command for each phase [2].
    4. The worker tests its work, starts reviewers who did not make it, and puts right what they find [9] [10].
    5. The worker lands it on the person's word, does what follows a merge and closes its issues [9].
  - A project's notes add to these steps; without notes the steps hold whole [2].

  **What is particular to the project**
  - Garura's way of working is never asked about, and the person teaches it nothing [2].
  - It looks in the project first, and asks only what it did not find there [2] [3].
  - A standing yes covers the one kind of write the person named, such as a push, and no other [5]. The brief of each session quotes it, because that session does the write [9].
  - With no answer there is no standing yes, so each write waits for the person's word [5].
  - The person changes a check, or takes a standing yes back, by saying so in the chat (A35).
- Acceptance criteria:

  **The order proposed for Next**
  - Given a project with two sessions at work and five open issues, when /view-orchestrator is typed for the first time, then both sessions stand in Now by themselves [6] and an order for Next is proposed [2]
  - Given that proposal, when the person says yes, then those issues stand in Next in that order [2]
  - Given that proposal, when the person says "yes, but not #24", then #24 stays under Reported lately [7]
  - Must never: an issue enters Next before the person's yes [2]
  - Must never: the set-up starts a piece of work or writes in an issue [2]

  **Garura's way of running work, in any project**
  - Given a project Garura was installed in today, with no notes, when the person has a group started, then it gets its own session and a brief, as in any other project [2]
  - Given a worker whose design is shown, when the person has not said yes, then nothing is built [8]
  - Given a phase that a Garura command does, when the worker reaches it, then it uses that command [2]
  - Must never: the session that runs the work changes the project's code or pages [11], or tests, reviews or merges [9]
  - Must never: a Garura command is changed so that this works [2]

  **What is particular to the project**
  - Given a project whose own pages name its checks, when it is set up, then the person is shown them and is not asked to write them [3]
  - Given an answer in the notes, when a later session runs the work, then it is not asked again [2]
  - Given a standing yes to push, when work is ready to merge, then the merge still waits for the person's word [5]
  - Must never: a standing yes is written down that the person did not give in words [5]
  - Must never: the notes are written into the repository [12]
- Example: Ravi types /view-orchestrator in the clinic's project for the first time. Now shows #14 and #15, and the chat proposes #17 with #19, then #20. He says yes, and Next holds them. Asked which writes need no question, he says "push without asking, but ask me before every merge": the notes quote him, and from then on pushes go through and each merge waits for his word. When he installs Garura in the pharmacy's project and says "start #3", #3 gets a session and a brief as at the clinic, and its worker shows the design first.

## Sources
- [1] person: statement-2026-12-28-features-19-to-26.md:10
- [2] person: statement-2026-12-24-review.md:1
- [3] document: view-executor-definition-and-design.md:518-519
- [4] document: view-executor-definition-and-design.md:533-535
- [5] document: view-executor-definition-and-design.md:383-384
- [6] person: statement-2026-12-24-parts.md:1
- [7] person: interview-2026-12-24.md:1
- [8] document: view-executor-definition-and-design.md:521-525
- [9] person: statement-2026-12-25-who-does-what.md:3
- [10] person: statement-2026-12-25-who-does-what.md:5
- [11] document: view-executor-definition-and-design.md:382
- [12] document: view-executor-definition-and-design.md:533-534
