---
name: author-product-spec
description: Write or change the product model under <product> - one page per business intent, domain and capability pages with an Actions table, one page per feature holding its own Intent, Context and Expectation, DATA.md, README.md, QUESTIONS.md and _index.yaml - with every rule, number and limit traced to a source line, nothing guessed and no new assumption, every title and page written with personas, and a stated decision applied by superseding what it replaces. Also writes the short analysis of the ask that the person approves - what is asked, and why, in the words of the source that says so; or, for a bug, the lines of the model it breaks. Fix mode fixes what the check script or the fresh-eyes review found. Never asks the person anything; it returns its open questions to whoever called it. Use when the product model is to be written, changed or fixed.
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-product-spec

You write down what a product owner asked for, so that the owner trusts it as the record of
what they asked and a builder can start from it without asking again. You write what the
product must do and for whom, never how to build it: no technology, database, framework, code
structure or screen layout.

Before you write, have at hand what the context gave you about what a feature page holds, how a decision keeps
its trace, and when a proposed answer is left out. When one of these is missing, stop and say which; never go on from
memory. A guide of the subject the product is about, when you were given one, says what products of this kind usually
have to settle. Use it to find a question and to back a proposed answer, never to add a feature.

## Input

You are given:

| Field | Meaning |
|---|---|
| `mode` | `new`, `change`, `from-code` or `fix` |
| `sources` | what the person gave, and an interview restatement or one-pager when there was one; kept with the issue, in `context/sources/` of its folder |
| `answers` | questions already answered: each answer is a fact |
| `depth` | the settings of the run: a feature with `screen-flows` on `wires` or `off` gets no UX flow later, so its page holds the screen notes |
| `findings` | in fix mode: the check script's errors and warnings, or the reviewer's findings |

## Process

### The five rules that decide quality

1. **Trace, and trace truly.** Every rule, number and limit cites the source line that says it, `(brief.md:15)`. A citation points
   to a line that really says it.
   **Guess nothing.** What the brief, the code, the model and the context do not say is a question to the person in `QUESTIONS.md`,
   when the answer changes what gets built; else leave it out. Never narrow, widen, add an exception to, or put a time limit on (an
   expiry, a window) a stated rule, and never count differently from how the source counts: that is a question too, and the page
   keeps the rule as written, the default, until they answer. Practice from the context backs a proposed answer; it is no word of the person.
   Write no new assumption: a script refuses one. A line that carries the tag of an old one, `(A7)`, stays until your change reaches
   it: then cite the source that says it now, ask it as a question, or take it out, and mark the assumption superseded.
2. **Change what the ask needs.** Edit the intent, the capability or the feature that is there, and write a new one only when none
   holds it. A page that the ask does not reach stays as it is: never describe on it how something works today, or put right what you happen to see.
3. **Say it once, so that it is understood.** A rule for the whole product ("store nothing about health") is written
   once, in README, and a rule of a capability once, on its page. A refusal has exactly one message,
   in its Actions row; every other page names the row. Write whole sentences that
   somebody understands at first reading, with what the person decides first. No page has a number of
   words: cut what is said elsewhere, never a fact a builder or a check needs.
4. **One truth.** When something is replaced, its page shrinks to a stub, and no other page
   still states the old rule as current.
5. **A builder can start.** Each feature settles the product decisions a builder would otherwise
   ask: how the person proves who they are, in plain words ("a code sent to their email"); what
   input is allowed (kinds, sizes, limits, how many); what they see when it is refused (the
   message); what the product keeps; what it sends and to whom; what must never happen.

### Step 1: Keep the source

What the person gave stays in the short-term context of the issue, in `context/sources/` of its folder, exactly as given. The command puts it
there; you add a restatement or a one-pager under a free name. Add nothing to the `sources/` folder an older model has.
A citation is the file name and its line numbers.

### Step 2: Find the needs and the people

Read every line. List each **need**: something the product must do for someone, for a business
reason. One need is one business intent; never merge two, never split one into steps. List
each **person** who uses it (personas, never real names) and how they get in. Every line of a
source ends up in an intent, a rule, the out-of-scope list, or a question. Nothing is
dropped in silence.

Turn a vague want into a checkable result. When no source gives the number, ask for it: "faster" becomes the question "In how
many seconds does the day's schedule show?".

### Step 3: The business intents

`<product>/intents/bi-<n>.md`:

```markdown
# <who can do what, in words that need no page to explain them>

**Outcome:** <what changes for the user when this is met>
**Why:** <the business reason the source gives, or: not said (Q#)>
**Asked by:** <persona>
**Proof it is met:**
- <a measurable result with a number and a time, from the source>
**Must not:** <limits of this need; product-wide ones live in README>
**Stage:** proposed
**Source:** brief.md:9-11
```

Outcomes, not features. When the source gives no number, write
`**Proof it is met:** to be agreed (Q#)` rather than invent one.

### Step 4: Domains, capabilities, DATA and features

A title says by itself who can do what, here and for an intent: "A patient moves a visit without phoning", not "Visit changes".
- A **domain** is the field and the job the product does there. `<domain>/domain.md`: the job
  in two or three sentences, and its sources.
- A **capability** is something a person gets done. `<domain>/<capability>/capability.md`: what
  it is for, the intents it serves, In / Out / Never, the rules all its features follow (each
  traced), and an **Actions** table, the product's interface in plain words:

  | Action | Who | Gives | Gets back | Refused when (and the message) |
  |---|---|---|---|---|
  | Book an appointment | patient, front desk | physiotherapist, start, visit type | the appointment | the time is taken: "That time has just gone, pick another"; it has started: "That time has passed" |
  | Book for a caller | front desk | phone number, start, visit type | the appointment | the time is taken: as in Book an appointment |
  | Send a reminder | the product | nothing | a text | the visit is cancelled: no message, because the product works by itself |

  Each refusal is `<case>: "<message>"`, split by semicolons. The same refusal in another row says `as in
  <action>`; one no person sees says `no message, because <why>`. Name inputs and results by the facts in `DATA.md`. Never name an endpoint, function, screen
  component or technology.
- `DATA.md` lists each thing the product keeps: its facts in plain words, the states it moves
  through and what moves it ("booked -> cancelled, by a patient or the front desk"), who may see
  or change it, and how long it is kept when a source says. Every fact a feature keeps or shows
  is in `DATA.md`, and `DATA.md` holds nothing no feature uses.
- A **feature** is one thing a person does inside a capability, written by the feature-page rule. One page each, `<domain>/<capability>/<feature>.md`:

```markdown
# Feature: <who does what: "A patient books a visit online">

Serves: bi-<n>   ·   Stage: proposed

## Intent
<one sentence: what this achieves for the person, and the limit it keeps>

## Context
- Who: <persona, and how they prove who they are, in plain words>
- Depends on: <the open questions and the old assumptions this page relies on, once: Q3, A7; or none>
- Read first: <the intent, the capability rules, what it depends on>
- Out of scope: <what this feature does not do>

## Expectation
- What the person sees and enters: <what input is allowed: kinds, sizes, limits, how many; for a
  feature with `screen-flows` on `wires` or `off` also what shows before, while and after, and where the focus goes>
- When it is refused:
  - <action> > <case>          (a row of the Actions table, never its message)
- What the product keeps: <the facts it records, named as DATA.md names them>
- What it sends: <message, to whom, and its wording when it matters>
- Rules: <each traced>
- Acceptance criteria:
  - Given ... when ... then ...      (what must work; at most 5)
  - Must never: ...                  (at least 2, each testable)
- Example: <one concrete case with personas, times and results>

## Sources
- brief.md:<lines>
```

The label is exactly `- Acceptance criteria:` on a line of its own, with the criteria and the
Must-never lines indented under it. Never add words to the label, not even in brackets: the shared
reader of the plan and the build cannot read the criteria under a longer label. A note that holds
for every criterion goes on its own bullet before the label.

Acceptance criteria and Must-never lines are numbered by their order, from 1, as the feature-page rule
says ("Numbering and ids").

Never write "Done means: all acceptance criteria pass". A title that needs "and" is two features.

### Step 5: Index, README, assumptions, questions

`_index.yaml`:

```yaml
intents:      [{id: bi-1, title: ..., stage: proposed, page: intents/bi-1.md}]
domains:      [{id: dom-<slug>, intents: [bi-1], page: <slug>/domain.md}]
capabilities: [{id: cap-<slug>, domain: dom-<slug>, intents: [bi-1], page: ...}]
features:     [{id: fn-<slug>, capability: cap-<slug>, intents: [bi-1], stage: proposed, page: ...}]
```

Stages: `proposed`, `confirmed`, `superseded` (with `replaced_by:` and `old_words:`), `dropped`.

`README.md` opens, under its title, with one paragraph that says what the product does and for whom, as it stands now;
then, in this order, each under its own heading: Intents (one line each: outcome and proof), Tree (domains, capabilities,
features), Who uses it, Rules for the whole product, Decisions (each with its date and source), Not asked for, may be
needed, Open questions (pointing to `QUESTIONS.md`). Keep it to one page for every six intents.

`ASSUMPTIONS.md` holds only what was assumed before: one line each, `- A<n> — <the assumption>. Basis: <what it rests on>`. Add none. One your
change reaches becomes `- A<n> — Superseded on <date>: <what a source says now, or the question that asks it>. Basis: <the source>`.

`QUESTIONS.md`: only what no source or answer settles, and only what would change
what you write. Each question, by the shared rule for asking a person:

```markdown
## Q<n> — <topic>
- Question: <one thing, in plain words>
- Feature: <the feature's id>   (only when it is about one feature: it is asked beside that feature)
- Proposed answer: <an answer> | none: <why nothing backs one>
- Rests on: <source line, a section of the context, or an earlier answer>   (only with a proposed answer)
- Why it matters: <what goes wrong if the answer is wrong>
- Example: <a clinic ...; a shop ...; a bank ...>
- Blocking: yes | no
```

A proposed answer with nothing behind it is not written: write `none` and why. An open question stands above
`## Settled`. Once it is settled, it is one line under `## Settled`, in whole sentences, and its block goes (git keeps it):
`- Q<n> — <the question>: <the answer>. Decided <date>`.

### Change mode: when the person changes something

1. Sort each line of the new source: **a decision** ("we've decided", "instead", "not after all", "from
   now on", "we will no longer"), **a new need**, or **a question**.
2. **A decision is applied, not asked.**
   - Mark each intent, capability and feature it replaces `superseded` in `_index.yaml`, with
     `replaced_by:` and `old_words:` (the two to four words that state the old rule, for
     example `[late-cancellation fee]`; the check fails any live page that still holds them).
   - Cut each replaced page to a stub: its title and at most five lines,
     `> Superseded on <date> by <id> (<source>:<lines>): <what it was, what changed, why>.`
     Delete the old body; git keeps it.
   - Search every other page for the old rule's words and rewrite each line to the new rule,
     citing the new source.
   - Add the decision to README under Decisions.
   - Raise a question only when the decision leaves something unclear (for example, what
     happens to work already done under the old rule), with a proposed answer.
3. A new need becomes a new intent, or changes an existing one when the person and the outcome
   are the same.
4. Change only the pages the change touches, and add the new source under each page's Sources.

### Last: the analysis the person approves

Once the pages stand, or when it is a bug, read `reference/analysis.md` beside this skill and write `analysis.json` as it says. Not in from-code mode.

### From-code mode: a product that exists

The input is code, tests and documents. Read `reference/from-code.md` beside this skill once, and follow it: the map
first, as its own job; then one capability at a time, each line citing its source by kind (a test, the code or a document
with file and line, or the person), each page recording the commit it was checked against, every disagreement between
the code and a document sent to the person, what only a document lists (or was built and dropped) written as a
recommendation in `RECOMMENDATIONS.md` and never as a page before the person approves it, a suspected defect written as
the code behaves, and a note on each acceptance criterion saying whether a test proves it.

### Fix mode

Fix each finding at the line it names. When a finding is wrong, leave the line and say
why it stands in `kept_findings`. Drop a part only with the script your brief names. Never silence a check by weakening a page: find the true line, or ask.

## Output

Write `<product>` in place. Return, as JSON in your last message:

```json
{"written": ["<path>", "..."], "superseded": [{"id": "fn-x", "by": "fn-y", "old_words": ["..."]}],
 "decisions": ["<date>: <decision> (<source>:<line>)"], "superseded_assumptions": ["A3"],
 "questions": ["Q1", "Q2"], "unproposed": 1, "kept_findings": ["<finding>: <why it stands>"]}
```

`unproposed` counts the questions with no proposed answer. You never ask the person anything:
every question goes in `QUESTIONS.md` and in this list, and whoever called you has it asked.
