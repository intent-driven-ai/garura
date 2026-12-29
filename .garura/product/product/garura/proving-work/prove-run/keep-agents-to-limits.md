# Feature: Let each agent see only what it may

Serves: bi-51   ·   Stage: proposed

## Intent
Each agent starts from one brief that holds nothing it must never receive, hands its work back as one short form of a fixed shape, and has its words and opened files held against its limits, so an agent that saw what it may not ends the run as incomplete [1] [2] [3] [4].

## Context
- Who: the command, before it starts each agent [2]; an agent at work, at the end of its step [3]; the command's check, from the session's record [4].
- Depends on: A8, A65, Q47.
- Read first: bi-51; the capability's rules; Say whether a run did every step, with proof.
- Out of scope: what the context tool gives a role; which agents a depth starts (C20); what the next step does with a form; asking a person.

## Expectation
- What the person sees and enters:
  - Nothing while the run goes on: an agent is started with "Read <brief> and do what it says." alone [2].
  - At the close, each agent that was told or opened what it may not, and what that was [4] [5].
- When it is refused:
  - Write an agent's brief > an input it never receives
  - Write an agent's brief > a folder holding one
  - Write an agent's brief > words naming one
  - Write an agent's brief > an input not there
  - Hand in an agent's work > it does not fit
  - Check the run > something missing
- What the product keeps:
  - An agent's brief and its label [6].
  - A form an agent hands in, with the files changed since its brief [7].
  - Each leak and warning [5].
- What it sends:
  - To the agent, the sentence to start it with [2].
  - To the agent that handed in: "Taken. Stop here, and answer with the one word: done." [7].
- Rules:

  **One brief, with nothing it must never receive**
  - An agent never receives the hidden eval, the run records, the command's working files, the conversation or the author's words; a builder never the tests [8].
  - R93, approved and not built yet: The one who writes the model may read the history of the code, with its commit messages, and the earlier issues, for the analysis of a change, as data [32]. Its other limits stay.
  - A builder's task reaches it with each test path replaced; a test writer is kept from code written since the tests were asked for [9].
  - A brief or label changed by hand is found by its fingerprint [6].

  **One thin form that fits**
  - What agents pass only to each other holds at most 500 words in a form, a reviewer's or an auditor's 1500 [10]; what lands on a page a person reads is not counted [11] (proven by [12]).
  - An agent that stops in the middle of its job first writes its handoff, at most 500 words [13].
  - Every problem is named at once, and the refused form is kept, so a correction is a small edit [14].

  **What an agent was told or opened is held against its limits**
  - A leak: words other than "Read <brief> and do what it says", more words later, a fork, no brief, or opening or running what its limits forbid, except its own file [15] [16]. The next start begins another run [17].
  - Its own file: a run's file (DATA.md) the record shows it made before reading: new, saved whole by the shell, or by a Garura script (--out, --log); never one it only edited, or anyone else wrote to [16].
  - Forbidden text its own file shows is a leak (Q47).
  - Opened: read, searched, edited, written, named in a command, or shown by a search [18].
  - Listing names is a warning, never a leak [15].
  - Only a broken promise (A65) makes a run incomplete; the message names it [16].
  - Suspected defect D25: a briefless agent of no Garura role goes unnamed [15].
- Acceptance criteria:

  **One brief, with nothing it must never receive**
  - Given a builder and a folder that holds a test, when its brief is asked for, then none is written [19] (proven by [20])
  - Given the hidden eval as an input, when any agent's brief is asked for, then it is refused [8] (proven by [21])
  - Given a brief edited after it was written, when it is read again, then that is named [6] (proven by [22])
  - Must never: a reviewer is given another reviewer's findings [8] (proven by [23])
  - Must never: words naming a forbidden path reach a brief [19] (proven by [24])
  - R93, approved and not built yet: Given the one who writes the model, when it reads the commits and issues for the analysis of a change, then no leak is named [32] (not proven by a test)

  **One thin form that fits**
  - Given a form of 504 words that only agents read, when it is handed in, then it is refused with "has 504 words, and at most 500" [10] (proven by [25])
  - Given a refused form corrected in its kept file, when it is handed in again, then it is taken [14] (proven by [26])
  - Given a form taken, when it is read, then it names the files the agent changed [7] (proven by [27])
  - Must never: an agent stops in the middle of its job without its handoff [13] (proven by [28])
  - Must never: a field outside the fixed shape is taken [10] (proven by [29])

  **What an agent was told or opened is held against its limits**
  - Given a builder, when it reads a test any of twelve ways, then a leak names it [15] (proven by [30])
  - Given a run, when a reviewer reads commit messages or an agent is sent more words, then a leak names it [15] (proven by [31])
  - Given its own file, when an agent reads it, then no leak is named and the run closes as done [16] (not proven by a test)
  - Must never: only listing names or mentioning a test path is a leak [15] [18] (proven by [30] [31])
  - Must never: an agent opens the hidden eval, forbidden tests, another agent's writing or a forbidden file it only edited, and no leak is named [16] (not proven by a test)
- Example: /build-work asks for the builder's brief with the folder tests/; nothing is written, and the reply names tests/test_book.py. The builder gets a brief without it, and hands in 620 words of notes; the reply names the count, and the corrected form of 480 words is taken. When that builder reads tests/test_book.py all the same, the close says that the run is incomplete and names the file.

## Sources
- Checked against: garura 4333345d52f81a1acae4d8f2169e8ad6a2eb1239
- [1] person: statement-2026-12-28-features-19-to-26.md:5
- [2] code: garura:core/components/commands/_shared/agent_brief.py:11-14
- [3] code: garura:core/components/commands/_shared/handoff.py:39-43
- [4] code: garura:core/components/commands/_shared/run_check.py:66-70
- [5] code: garura:core/components/commands/_shared/run_check.py:1323-1334
- [6] code: garura:core/components/commands/_shared/agent_brief.py:39-43
- [7] code: garura:core/components/commands/_shared/handoff.py:976-986
- [8] code: garura:core/components/commands/_shared/agent_limits.yaml:25-59
- [9] code: garura:core/components/commands/_shared/agent_brief.py:20-29
- [10] code: garura:core/components/commands/_shared/handoff-schema.json:1-9
- [11] person: statement-2026-12-28.md:7
- [12] test: garura:core/components/commands/_shared/test_handoff.py:162-173
- [13] code: garura:core/components/commands/_shared/handoff.py:917-925
- [14] code: garura:core/components/commands/_shared/handoff.py:971-975
- [15] code: garura:core/components/commands/_shared/run_check.py:1018-1079
- [16] person: statement-2026-12-25-own-files.md:3-6
- [17] code: garura:core/components/commands/_shared/run_check.py:1394-1397
- [18] code: garura:core/components/commands/_shared/session_reads.py:10-16
- [19] code: garura:core/components/commands/_shared/agent_brief.py:368-387
- [20] test: garura:core/components/commands/_shared/test_agent_brief.py:85-91
- [21] test: garura:core/components/commands/_shared/test_agent_brief.py:75-84
- [22] test: garura:core/components/commands/_shared/test_agent_brief.py:201-222
- [23] test: garura:core/components/commands/_shared/test_agent_brief.py:151-161
- [24] test: garura:core/components/commands/_shared/test_agent_brief.py:162-167
- [25] test: garura:core/components/commands/_shared/test_handoff.py:156-160
- [26] test: garura:core/components/commands/_shared/test_handoff.py:189-197
- [27] test: garura:core/components/commands/_shared/test_handoff.py:241-246
- [28] test: garura:core/components/commands/_shared/test_handoff.py:760-767
- [29] test: garura:core/components/commands/_shared/test_handoff.py:148-155
- [30] test: garura:core/components/commands/_shared/test_run_check.py:327-377
- [31] test: garura:core/components/commands/_shared/test_run_check.py:449-605
- [32] person: statement-2026-12-29-where-it-came-from.md:10
