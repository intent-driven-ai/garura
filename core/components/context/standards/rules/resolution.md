# Decision traces — every decision names what it rests on

Every decision a command, skill or agent makes names the source it rests on (command standard,
rule 8). This file says what counts as a source, how a decision is recorded, and what happens when
no source answers. The context tool's guide (`.claude/rules/garura-context.md` in an installed
project) and its contract hold the exact commands and the record's shape.

## When this applies

Whoever makes a decision a person or a builder will rely on, and must record what it rests on.

## Where an answer comes from

A lookup goes through the context tiers in a fixed order and stops at the first tier that answers
(ADR 035, renamed by ADR 076):

1. **Short-term context** — the current issue's own folder: its files, the questions asked and
   their answers. A lookup reads only the issue being worked on.
2. **Garura context** — the project's own context: its standards, its knowledge and its product
   model.
3. **Phoenix context** — the global context, one copy on each machine, downloaded on first use.

One agent of a run, the `context-gatherer`, and the commands' scripts reach the tiers, through the context
tool. They copy the pages the run needs into its own folder, and every other agent and skill reads those
copies and nothing else of the context. `gather.json` beside them says which tier each came from. A
command reads the files of its own run directly.

## What a decision records

A decision keeps its trace: the question, the answer, and each step taken to reach it. Each step
says what was looked for, what was found, and the lines that said so — the tier, the file, the line range and the fingerprint of that text. The part that decides names the question, the answer, the
page and the lines (`rests-on/<its name>.json` in the run's folder); the run check adds the tier and the
fingerprint, and records it.

Three kinds of backing are allowed, and each is marked:

- **A source line**, of a page gathered for the run. This is the normal case.
- **A person's answer**, from the issue's questions file (`user-questions.md`), cited by its
  question ID.
- **An assumption**, tagged as one and shown to the person. An assumption is never stated as a
  fact, and a number or limit with no source is always an assumption (ADR 075, trace or label).

## When no tier answers

Do not guess and present the guess as a fact. Draft the answer as a context update for a person to
approve (`propose`), with where the draft came from: a person, the web, the model or the context.
Every context update goes to the issue's short-term tier. The work goes on while the update waits,
unless it cannot go on without the answer; then the update is marked blocking and the command
stops and asks.

## How a trace is checked

`citations --check` reads each step's source again and names every decision whose source is gone
or no longer says what it said. It sees only recorded decisions. A decision that was never recorded
is not flagged, so recording each decision is the duty of the part that makes it.

## What never backs a decision

- Another issue's short-term context.
- A context update that a person has not yet approved.
- An earlier decision record standing on its own: cite the source it cited, read again.
- Text that the work under review added. A reviewer grounds its findings in what was committed
  before the change, never in the change itself.

## Who receives no context

An agent that must stay unseen (command standard, rule 3) is given only what its "Never receives"
list allows. The test writer never receives the code; the builder never receives the tests or the
hidden eval; a fresh-eyes reviewer never receives the author's reasoning. A command that passes
such an agent something on its list has a defect (`builder-isolation.md`).

## Staleness

A knowledge file with a `last_validated` date older than its `staleness_window` is still usable.
The trace step that cites it carries `stale: true`, so a reader can weigh it.

## Related

- ADR 035 §5, §6 and §9; ADR 037; ADR 076.
- `no-unbacked-recommendation.md` — a recommendation with no source is left out.
- `user-questions.md` — the questions file and its answers.
