# Context

Context is what an agent decides from: Garura's engineering practice and standards, the project's
own knowledge, and the working notes of the issue at hand.

## The three tiers

| Tier | What it holds | Where it lives |
|------|---------------|----------------|
| **Short-term** | The current issue's own folder: its questions and answers, working files, context updates waiting for a person, and decision records | `.garura/project/issues/<n>/` |
| **Project** | What this project knows: what was promoted into it, and the product model of the product the work is on | `.garura/core/context/`, then `<product>` |
| **Phoenix** | The global context and the only home of practice pages, shared by every project on the machine | one copy per machine, `~/.phoenix/core/context`, downloaded by the tool the first time a command needs it, and brought up to date by an install and whenever a page a command must have is not in it |

A lookup goes short-term, then project, then Phoenix, and stops at the first tier that answers; the
answer names that tier. A lookup reads only the issue being worked, never another issue's folder.
A new project starts with an empty project tier, so its lookups go up to Phoenix context. When Phoenix
context cannot be reached, a lookup that needs it fails with `tier_missing` and says why: nothing stands in
for it, and the command that needed it stops.

## The context tool

In a run of a command, only the `context-gatherer` agent and the commands' scripts call the context tool;
every other part reads the copies they make (below). Its source
is `core/tools/context/`; the install lays it in `.garura/core/tools/context/` with its settings,
and lays its guide (`core/tools/context/GUIDE.md`) as `.claude/rules/garura-context.md`, which Claude
Code loads for every session and every sub-agent.

| Tool command | What it does |
|--------------|--------------|
| `health` | Says which tiers it can reach |
| `find`, `search`, `read` | Find files by name, search their text, read lines with a fingerprint |
| `gather` | Copies whole pages into the issue's folder for one run, with a list of where each came from, and names each page no tier holds |
| `propose` | Drafts a context update for something no tier answers |
| `updates`, `decide`, `apply` | List waiting updates; a person approves or rejects one; an approved one is written |
| `cite`, `citations` | Record what a decision rested on; `citations --check` names every decision whose source changed |

Work on an issue that no command ran leaves its notes too: `keep_note.py` writes a question with its answer to
`context/grounding-questions.md`, and each decision, correction and open point to `evidence/by-hand-<time>.md`. A person's
corrections of the product, the screens or the design are kept in `context/corrections/<command>.md`, and committed.

Three rules hold everywhere:

- **Every write goes to short-term context.** A person's answer to a question goes there too.
  Moving anything up to project or Phoenix context is a promotion a person makes on purpose.
- **No answer without a source.** When no tier answers, an agent drafts a context update and a
  person approves it before anyone decides from it.
- **Every decision keeps its trace:** the question, the answer, and the context lines it rests on. A skill
  names the lines; at `evidence: full` the run check records them, and lists them in the run record.

A command reads the files of its own run directly (its product pages, its `<specs>` files); that is
not a context lookup.

## How a run gets its pages

1. **The list.** Each command names the practice pages it reads in the `context` block of its
   `reference/run.yaml`: the ones it must have, with who reads each and why, and the ones it may have, with
   when.
2. **The must pages.** `run_check.py start` has the tool copy them to
   `.garura/project/issues/<n>/context/<command>/pages/`, under the same path they have in context. When
   no tier holds one, the command stops and names it, with what to do.
3. **The rest.** The command starts the `context-gatherer` agent once. It reads what the work is, looks
   through the tool, and adds the pages of the list that this work needs: the guide of the product's
   subject, the page for the stack, the observability page when the change adds something that runs.
4. **Reading.** A skill reads `<pages>/<path>`. An agent reads the copies its brief lists, which are the
   ones marked for it. Nobody else looks in the context.
5. **The proof.** `gather.json`, beside the pages folder, says the tier, the version and the fingerprint of each copy. At
   the end, unless `evidence` is `off`, the run check finds a page that is missing or was changed, finds anyone else who called the tool, and
   writes into the run record how many pages were opened, by whom, and which nobody opened.

The install names each must page that is in no tier yet, so a person can put it there before the first run.
The linter fails a list that gives a page to a part that does not exist, and a part that reads a page no list
gives it.

## Where the practice pages live

Garura carries no practice pages: its source has none, and its install lays none on the machine. They live
only in Phoenix context, a repository of their own, and change there when a person approves the change. A
folder an older install laid at `~/.garura/core/context/` is left as it is and never read.

Phoenix context holds these shelves:

| Folder | What it holds | Index |
|--------|---------------|-------|
| `knowledge/architecture/` | Which architecture fits which product conditions, and the practice file on interface contracts | `knowledge/_index.md` |
| `knowledge/technology/` | Stack choices and the conditions they fit, UX patterns and the accessibility floor, and the practice file on source grounding | `knowledge/_index.md` |
| `knowledge/review/` | How each kind of change is reviewed, and the review lenses: code review, simplification, doubt review, debugging, security, performance, accessibility, observability | `knowledge/review/_index.md` |
| `standards/rules/` | One file per rule: naming, asking a person, decision traces, the feature page, who sees what, the eval format, task sizing, test first, increments, the quality floor, commits, git, pull requests, self-review | `standards/rules/_index.md` |
| `standards/schemas/` | The shape of machine-read files: the PR findings and the eval step libraries | `standards/schemas/_index.md` |
| `standards/templates/` | The shape of files people read: ADRs, commit messages, the hidden eval file | `standards/templates/_index.md` |

## How context grows

`/learn-work` turns what merged work taught into lessons, and the tool's `judge` says which are worth learning: new, out
of date, already said here or in Phoenix context, seen on one issue only, or no lesson. It compares each lesson with the
project's context, with Phoenix context, and with the project's accepted decision records and written standards, such as
`docs/adr/` and `docs/standards/`: what one of those says is already said, and a lesson against one is new and says so.
When it cannot judge one lesson, it says `not-judged` of that one with the reason, and the others keep their verdicts.
The product model is not compared, because what the product does is no lesson. The lessons stand on five shelves:
`standards`, `design`, `domain-knowledge`, `work-intelligence` (practices, which wait until a second issue shows them) and
`templates`. The person reads of each what is learned, why it is this kind and why the project should learn it. Their plain yes at its stop is
the promotion: the context tool writes each approved lesson, with the code to follow, to project context, in
`core/context/<shelf>/<slug>.md`, where every later issue's lookup finds it, and an outdated section there is replaced
while the rest of its page stays.
`/learn-work --promote-to-phx` takes lessons already in project context and submits each to Phoenix
context as a draft its reviewer accepts or refuses, only when it names no project, client or person.
No command writes Phoenix context.
