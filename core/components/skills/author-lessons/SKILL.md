---
name: author-lessons
description: 'Draft the lessons of merged work from the evidence learn-work collected (lessons-input.json) - each a rule a future run would follow, "When <situation>, <do this>, because <reason>", citing the evidence ids it rests on - and sort each one into the project''s context (a shelf entry in the context template, proposed for a person to approve), an ADR (a brief for the author-decision skill, a decision that is hard to undo and has no record yet) or the changelog (one line a user of the product notices). Reconciles each context lesson with what the project''s context already says, through the context tool, so a lesson repeats nothing and names what it supersedes. Drafts only: never writes context, an ADR or the changelog, and never asks a person. Fix mode changes only what the check named. Used by learn-work.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Bash
---
Adapted from addyosmani/agent-skills@57d90c8 skills/documentation-and-adrs/SKILL.md (MIT)

# author-lessons

Work that merged taught the team something: a review finding that came up twice, a tool that had
to be set up by hand, a bug whose cause will come back, a choice that will be argued again in six
months. This skill writes each of those down where the next person or agent will find it, and
nothing else. Document decisions and their reasons, not what the code already shows.

You draft; the command decides with the person what is kept. You never write a context file, an
ADR or the changelog yourself, and you never ask the person anything: hand your open questions
back.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue the run works on, for the context tool |
| `input` | yes | `lessons-input.json`, from `collect_lessons_input.py`: the issues, the pull requests, the changed files and the numbered `evidence` (each with `id`, `kind`, `issue`, `source`, `text`) |
| `out` | yes | Where to write `lessons.json` |
| `fix` | no | The errors `lessons.py check` gave, for fix mode |
| `person` | no | The person's corrections, in their words, for fix mode |

## Process

### 1. Read the evidence, every item

Read `input` whole. Group the evidence by what it shows:

- **Repeats** — the same review finding, QA failure or fix on more than one task or pull request.
- **Causes** — a fix-work run's cause, the test that proved it, and why it was not caught earlier.
- **Set-up** — a "To set up" item of `CONSTRAINTS.md`, and whether the first task installed it.
- **Left alone** — the "Noticed but not touching" and "Left open" lines: work someone saw and did
  not do.
- **Choices** — a commit or a finding that shows a choice that is expensive to reverse (a store,
  a data shape, a sign-in method, an interface style, a host) made in this work.
- **Shipped** — what a user of the product can now do, or what changed for them, from the commit
  subjects, the tasks and the pull request titles.
- **Drift** — a doc the collector marked stale or "can't tell".

A fact with no evidence item is not a fact here. Never add one from memory or from the web.

### 2. Write each lesson as a rule

A lesson is one rule a future run would follow:

> When <the situation, specific enough to recognise>, <the action>, because <the reason, from the
> evidence>.

For example: "When a form takes a date, parse it before comparing it, because a text comparison
let a past date through and the review missed it." "When a task adds a linter, prove it fails on
a known violation first, because the floor guard flagged a check that could never fail." "When a
batch job reads more than a day of records, page through them, because the nightly import ran out
of memory on the first full month."

- One situation, one action, one reason. Split a rule that needs "and" in its action.
- The reason names what happened, never "best practice".
- Cite every evidence id the rule rests on, in `evidence`. A rule with no evidence is dropped.
- Write roles and personas ("the clinic manager", "the reviewer"), never a person's name, and
  never a client's or company's name.
- A one-off with no chance of coming back is not a lesson. Leave it out and say why in
  `left_out`.

### 3. Sort each lesson

Each lesson goes to exactly one place, `goes_to`:

| Place | When | What you write |
|---|---|---|
| `context` | A rule that holds for later work on this project: a trap, a set-up step, a review finding that repeats, a doc that drifts | `context`: `shelf`, `slug`, `title`, `draft` |
| `adr` | A choice made in this work that is expensive to reverse and has no ADR yet | `adr`: `decision`, `reasons`, `alternatives`, `affects` |
| `changelog` | What a user of the product notices: something added, changed, deprecated, removed, fixed, or a security fix | `changelog`: `section`, `text`, `ref` |

A shipped change still needs no rule: for a `changelog` item the `rule` is optional, and the
`text` is one line in the product's words that a user understands ("A patient can book a visit
online"), never a file or a function. `section` is one of Added, Changed, Deprecated, Removed,
Fixed, Security. `ref` is the issue or pull request (`#42`).

An ADR brief is what the `author-decision` skill needs: the decision in one sentence; the reasons,
each with its evidence id; each alternative with what it would have given and why it lost; and
the files, interfaces and checks it affects. An ADR is for a choice, never for a trap or a fix.

### 4. Write a context lesson as a shelf entry

Read the entry template through the context tool, never by its path (the guide is
`.claude/rules/garura-context.md`):

```
python3 .garura/core/tools/context/context.py find --issue <issue> --glob "knowledge/_TEMPLATE.md"
python3 .garura/core/tools/context/context.py read --issue <issue> --tier <answered_by> --path knowledge/_TEMPLATE.md
```

The `draft` follows it: front matter with `id` (`<shelf without knowledge/>/<slug>`), `title`,
`conditions` (the situation, as facets), `evolve_when` and `provenance: learned:<issue>`; then
the sections Topic, Conditions, Recommendation (the action), Rationale (the reason and the
evidence, in words: "the review of #42 found ..."), Evolve when, and Provenance (`learned from
#<issue>`). `shelf` is the shelf it belongs on (`knowledge/technology`, `knowledge/architecture`,
`knowledge/review`, or `standards/rules` for a rule every command must follow). `slug` is lower
case words joined by `-`.

The shelf is the project's own context. Never write a path in Garura's own components or in the
global context: a person promotes a lesson there, later, on purpose.

### 5. Reconcile with what the context already says

Before you keep a context lesson, search for what the project's context already holds on it:

```
python3 .garura/core/tools/context/context.py search --issue <issue> --pattern "<two or three key words>" --ignore-case
```

- It already says the same: drop the lesson and name the entry in `left_out`.
- It says something the evidence now contradicts: keep the lesson, add `supersedes` with the
  entry's tier and path, and say in Rationale what changed.
- An answer with `"ok": false` or `tier_missing`: say so in `questions`; never treat it as
  "nothing found".

### 6. Questions

When only the person can settle something (whether a choice was deliberate, whether a "Left
open" line is still wanted), write it in `questions`: `id`, `question` (one thing, plain words),
`proposed_answer` with the evidence id it rests on, or none when nothing backs one, and
`blocking`. Never ask what the evidence answers.

### 7. Fix mode

With `fix`, change only the lessons each error names, then reread the whole file. With
`person`, fold each correction in as they said it, and change nothing they did not mention.

## Output

`lessons.json`:

```json
{"lessons": [{"id": "L1", "issue": 42, "goes_to": "context",
              "rule": "When ..., ..., because ...", "evidence": ["E3", "E7"],
              "context": {"shelf": "knowledge/technology", "slug": "...", "title": "...", "draft": "..."},
              "supersedes": null}],
 "left_out": [{"what": "...", "why": "..."}],
 "questions": [{"id": "Q-lessons-1", "question": "...", "proposed_answer": null, "basis": null, "blocking": false}]}
```

And this to the command: how many lessons for each place, the strongest one in one sentence, what
was left out and why, and the questions.
