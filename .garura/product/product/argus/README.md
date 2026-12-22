# Argus: answer what Garura asks, and see its agents at work

Argus lets a product owner answer Garura's stops from a phone or a laptop, and lets an orchestrator see the agents of every developer at work and assign them tracker issues. Garura does the work: Argus shows what Garura prepared, takes the person's answers and the orchestrator's assignments, and hands each answer back to the command that asked.

## Intents
- bi-1 — Answer Garura's stops away from the terminal: a product owner answers every product model card and decision record card from a phone or a laptop, without opening a file (statement-2026-12-15-i.md:3), a stop in under five minutes (A8).
- bi-2 — Every answer reaches the command that asked: the command asks Argus for the answers and reads them like a typed reply, with who and when, and never an answer to an older card.
- bi-3 — See how the agents of every developer work: an orchestrator sees, for each developer, how many agents work, on which issues, with which models and how many tokens, in the states Garura tracks.
- bi-4 — Assign tracker issues to developers' agents: an orchestrator assigns issues of the connected tracker to developers, and each developer's Argus agent takes the work assigned to them.

## Tree
- Answering Garura's stops (`answering/`)
  - Catch up on what waits: see what waits, approve a card, leave a card for later, reject a card with comments, type a change, undo the last swipe, answer by keyboard and screen reader
  - Answer the reviews, one card type at a time: Review 1 confirm the product model, Review 3 approve a decision record. Reviews 2 and 4 to 10 are dropped for later.
- Handing stops and answers between Garura and Argus (`handover/`)
  - Hand a stop over as cards: send a stop's cards, read the answers back
- Watching and directing the agents at work (`watching/`)
  - See the agents at work: report each agent's job, see each developer's agents at work
  - Assign work to developers' agents: assign a tracker issue to a developer, pre-approve an Argus agent for a new developer, register an Argus agent, approve a waiting Argus agent, take the work assigned to a developer

## Who uses it
- **The product owner**: the person who asked for the work and answers its reviews, on a phone or a laptop (issue-1085.md:5, statement-2026-12-15.md:1), known by the name set where Argus runs (A1).
- **The orchestrator**: assigns issues of the connected tracker to developers' agents in Argus, and watches how those agents do the work, like a control centre (statement-2026-12-15-b.md:1, statement-2026-12-15-c.md:1), known as A1 says.
- **The admin**: for example the team lead a new developer asks for access to Garura; pre-approves that developer's Argus agent and gets from Argus the prompt she gives them to install Garura and the agent (statement-2026-12-15-f.md:9, statement-2026-12-15-g.md:15), and approves the agents Argus does not know, which for now Argus does by itself (statement-2026-12-15-f.md:4-11), known as A1 says.
- **The developer**: runs Garura and its agents on a laptop (statement-2026-12-15.md:1), and has an Argus agent with its own ID, by which they are known (statement-2026-12-15-d.md:2, A15); setting it up is not Garura's job, and it is installed beside Garura, not inside it (statement-2026-12-15-g.md:3-4, statement-2026-12-15-h.md:3). They ask an agent to pick up the next work in their queue, and may ask their Argus agent what it got (statement-2026-12-15-d.md:1-2).
- **An Argus agent**: asks Argus to register it and gets its claims, one for each task it can do, at once when an admin pre-approved it, or once it is approved (statement-2026-12-15-e.md:1, statement-2026-12-15-f.md:3-5); asks with them for the work assigned to its developer, and keeps it in their queue with the other events it gets; it sends each agent's job to Argus, which is the agent's job and not Garura's (statement-2026-12-15-g.md:13); it sends and reads at the same time, so one never waits for the other (statement-2026-12-15-g.md:16); it works in the background, and no person acts there (statement-2026-12-15-c.md:1, statement-2026-12-15-d.md:2).
- **A Garura command**: sends each stop as cards to Argus, and asks for the answers; no person acts there (issue-1086.md:5, statement-2026-12-15.md:8).

## Rules for the whole product
- Garura does the work. Argus shows what Garura prepared and takes the person's answers; it never decides, writes or changes anything itself (issue-1085.md:30). The answers and the orchestrator's assignments are the only things Argus writes (issue-1086.md:11, statement-2026-12-15-c.md:1).
- A swipe counts exactly like a typed "yes": it is recorded with who, when and what they saw (issue-1085.md:31). What a swipe right accepts depends on what the card shows, and the card says it (statement-2026-12-15.md:2). A swipe left always leaves the card for later (statement-2026-12-15-b.md:1).
- Argus is built one card type at a time; for now it shows product model cards and decision record cards only (statement-2026-12-15-b.md:1).
- The terminal keeps working. Argus is another way to answer, never the only one (issue-1085.md:32).
- A person never has to open a file to know what they approve (issue-1085.md:5, 36).
- Argus runs as its own server at an address: installed on the person's machine, or at an Argus server whose address Garura's settings name (statement-2026-12-15.md:8, 10).
- Garura never sets up the Argus agent and never sends job events: both belong to the Argus agent (statement-2026-12-15-g.md:3, 13).
- Talk goes one way: Garura and its Argus agent send to Argus and ask it for what it keeps; Argus never sends anything to the machine Garura runs on (statement-2026-12-15.md:8, statement-2026-12-15-c.md:1).

## Decisions
- 2026-12-14: Reading and editing a command's promises beside its steps belongs to Argus later, and is not part of this work; nothing of it is written here (issue-1102.md:1-20).
- 2026-12-15: Argus runs as a server, locally or at an address in Garura's settings; this replaces "one machine with no server and no network" (issue-1086.md:13). Argus as a hosted service is later, and not part of this work (statement-2026-12-15.md:1, 8, 10).
- 2026-12-15: Argus keeps the answers until the command asks for them, in place of writing them to a file beside the cards (issue-1086.md:11, statement-2026-12-15.md:8).
- 2026-12-15: A swipe right accepts what the card shows. On a product model change with an open bug it accepts the change, bug and all (statement-2026-12-15.md:2). On a bug it approves it as a bug that needs fixing, in place of accepting it as it stands (statement-2026-12-15-b.md:1).
- 2026-12-15: Argus is built by card types: product model and decision record cards now; Reviews 2 and 4 to 10 are dropped for later, and Review 3 covers decision records only (statement-2026-12-15-b.md:1).
- 2026-12-15: Undo is a 30-second countdown that never stops the person going on; one click undoes, in place of five seconds (statement-2026-12-15-b.md:1).
- 2026-12-15: A swipe left always means "leave it for later"; a person who says no rejects the card with comments (statement-2026-12-15-b.md:1).
- 2026-12-15: Argus shows every agent at work and the jobs planned (statement-2026-12-15.md:7), as bi-3, for an orchestrator: per developer, the agents working, their issues, models and tokens, in the states Garura tracks (statement-2026-12-15-b.md:1).

- 2026-12-15: The orchestrator assigns work in Argus: she looks at the issues of the connected tracker and assigns them to developers' agents; each Garura user gets an Argus agent with claims to connect to Argus, and that is how work is shared out. This replaces "Argus shows and never assigns" (Q6) (statement-2026-12-15-c.md:1).
- 2026-12-15: Assumptions that the person's later decisions replaced are no longer listed (statement-2026-12-15-c.md:1).
- 2026-12-15: Assigned work does not start on its own: it waits in the developer's queue until they ask an agent to pick it up. Starting it on its own needs agents running in the cloud on their own, which do not exist now (Q7) (statement-2026-12-15-d.md:1).
- 2026-12-15: Whoever installs Garura gets an Argus agent with its own ID, which claims its rights from Argus in the background and keeps the events it gets, for its developer to ask about; this replaces "the person who runs Argus gives it" (Q8) (statement-2026-12-15-d.md:2).
- 2026-12-15: An Argus agent asks to register itself. Argus accepts an agent it knows and gives its claims; an agent it does not know waits with a handshake and access to its registration event queue, where its claims are once it is approved. This replaces "nobody says yes first" (Q9) (statement-2026-12-15-e.md:1).
- 2026-12-15: Each task an agent can do needs a claim; the claims now are: read the event queue, send the status of its current jobs, use the Argus tool (Q10) (statement-2026-12-15-f.md:3).
- 2026-12-15: An admin approves a waiting Argus agent, and for now Argus approves it automatically; this replaces "the orchestrator approves it" (Q11) (statement-2026-12-15-f.md:4).
- 2026-12-15: An admin can pre-approve an agent for a new developer, so Argus knows its ID and accepts it when it registers; this replaces "Argus knows an agent from an earlier approval" (Q12) (statement-2026-12-15-f.md:5-11).
- 2026-12-15: Setting up the Argus agent is not Garura's job, and sending job events belongs to the Argus agent, not to Garura; this replaces "installing Garura gives one" of Q8 and "Garura sends each job" (statement-2026-12-15-g.md:3, 13).
- 2026-12-15: The admin gets the install prompt from Argus (Q13) (statement-2026-12-15-g.md:15).
- 2026-12-15: The Argus agent is installed beside Garura, not built into it: Argus gives one script with the Garura version needed and the agent (Q15) (statement-2026-12-15-g.md:4, statement-2026-12-15-h.md:3). This means someone could run an Argus agent without Garura; the person finds that odd and leaves it to the technical design (statement-2026-12-15-h.md:3).
- 2026-12-15: The Argus agent has a queue of its own; it sends events and goes on reading at the same time (Q14) (statement-2026-12-15-g.md:16).

## Not asked for, may be needed
- Telling the product owner that new cards wait, when Argus is closed.
- A history of past answers to look back at.
- More than one person answering the stops of one project.
- How long a finished job stays in sight.
- Taking an assignment back, or moving it to another developer.
- Refusing an Argus agent that waits for approval.

## Open questions
None. Every question in `QUESTIONS.md` is settled.
