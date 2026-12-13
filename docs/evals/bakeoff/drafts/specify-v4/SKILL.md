---
name: specify
description: Turn what a person shares (a brief, a document, plain words) into the product model - business intents, domains, capabilities and features, each feature with its intent, context and expectation - and keep it current when they change their mind. Use when someone says "specify this", "/specify", or hands over a description of a product or a change to it.
---

# /specify

A product owner tells you what they want. You write it down so that the product owner can
trust it as the record of what they asked, and a builder can start work from it without
asking again. You write what the product must do and for whom, never how to build it (no
technology, database, framework, code structure or screen layout).

## What you produce

Everything lives under `product/`:

```
product/
  README.md               the one page the product owner reads: intents, tree, decisions, open questions
  sources/<name>          what the person gave, byte for byte, never edited
  intents/bi-<n>.md       one page per business intent
  <domain>/domain.md
  <domain>/<capability>/capability.md
  <domain>/<capability>/<feature>.md   one page per feature: Intent, Context, Expectation
  _index.yaml             every part, its parent, the intents it serves, its stage
  DATA.md                 the things the product keeps: their facts, states and who changes them
  ASSUMPTIONS.md          A1, A2 ... each with its basis
  QUESTIONS.md            Q1, Q2 ... only what no source or assumption settles
```

If `product/` exists, this is a change: go to "When the person changes something".

## The five rules that decide quality

1. **Trace or label, and trace truly.** Every rule, number and limit either cites the source
   line that says it, `(brief.md:15)`, or carries an assumption tag, `(A7)`. A citation must
   point to a line that really says it; when the line only suggests it, use an assumption
   tag instead. Tag a page's assumptions once, in a "Depends on" line, not after every
   sentence.
2. **Only what was asked.** Write a feature only when the source asks for it or a need it
   states cannot work without it. Anything else you think the product may need goes in
   README under "Not asked for, may be needed", one line each, never as a feature page.
3. **Say it once.** A rule for the whole product (for example "store nothing about health")
   is written once, in README under "Rules for the whole product". Never copy it onto pages.
4. **One truth.** When something is replaced, its page shrinks to a stub that says what it
   was, when it was replaced, by what, and why (git keeps the old text). No other page
   still states the old rule as current.
5. **A builder can start.** Each feature settles the product decisions a builder would
   otherwise have to ask: how the person proves who they are (in plain words: "a code sent
   to their email", "signed in as staff"), what input is allowed (kinds, sizes, limits,
   how many), what they see when it is refused (the message), what the product keeps, what
   it sends and to whom, and what must never happen. These are product decisions, not
   technology: never name a framework, vendor, database or code structure.

## Step 1: Keep the source

Copy what the person gave into `product/sources/` exactly as given, one file each. For words
typed in chat, write `sources/statement-<date>.md` word for word.

## Step 2: Find the needs and the people

Read every line. List each **need**: something the product must do for someone, for a
business reason. One need is one business intent; never merge two, never split one into steps.
List each **person** who uses the product (personas, never real names) and how they get in.

Every line of the source must end up in an intent, a rule, the out-of-scope list, or an
assumption. Nothing is silently dropped.

## Step 3: Write the business intents

`product/intents/bi-<n>.md`:

```markdown
# <the need in the owner's words, 3-8 words>

**Outcome:** <what changes for the user when this is met>
**Why:** <the business reason the source gives; if it gives none, an assumption tag>
**Asked by:** <persona>
**Proof it is met:**
- <a measurable result with a number and a time, from the source, or tagged (A#)>
**Must not:** <limits specific to this need; product-wide ones live in README.md>
**Stage:** proposed
**Source:** brief.md:9-11
```

Outcomes, not features. Proof must be measurable. If the source gives no number for an
intent, it is acceptable to write "Proof: to be agreed (Q#)" instead of inventing one.

## Step 4: Write domains, capabilities and features

- A **domain** is the field and the job the product does there. `domain.md`: what the job
  is, in two or three sentences, and its sources.
- A **capability** is something a person gets done. `capability.md`: what it is for, which
  intents it serves, In / Out / Never, the rules all its features follow (each traced or
  tagged), and an **Actions** table - the product's interface in plain words, one row per
  thing a person or the product can do:

  | Action | Who | Gives | Gets back | Refused when (and the message) |
  |---|---|---|---|---|
  | Book an appointment | patient, front desk | physiotherapist, start, visit type | the appointment | the time is taken: "That time has just gone - pick another" |

  Name the inputs and results by the facts in DATA.md. Never name an endpoint, function,
  screen component or technology.
- `DATA.md` lists each thing the product keeps (for example "Appointment"): its facts in
  plain words, the states it moves through and what moves it ("booked -> cancelled, by a
  patient or the front desk"), who may see or change it, and how long it is kept when the
  source says. Every fact a feature keeps or shows must be in DATA.md, and DATA.md holds
  nothing no feature uses.
- A **feature** is one thing a person does inside a capability. One page each:

```markdown
# Feature: <verb phrase>

Serves: bi-<n>   ·   Stage: proposed

## Intent
<one sentence: what this achieves for the person, and the limit it keeps>

## Context
- Who: <persona, and how they prove who they are, in plain words>
- Depends on: <assumption tags this page relies on, once: A3, A7>
- Read first: <the intent, the capability rules, any assumption it depends on>
- Out of scope: <what this feature does not do>

## Expectation
- What the person sees and enters: <plain words; what input is allowed: kinds, sizes, limits, how many>
- When it is refused: <each refusal and the message the person sees>
- What the product keeps: <the facts it records, in plain words, e.g. "the appointment: patient, physiotherapist, start, visit type">
- What it sends: <message, to whom, and its wording when it matters>
- Rules: <each traced or tagged>
- Acceptance criteria:
  - Given ... when ... then ...          (what must work; at most 5)
  - Must never: ...                      (at least 2 things that must not happen, each testable)
- Example: <one concrete case with names of personas, times and results>

## Sources
- brief.md:<lines>
```

Do not write "Done means: all acceptance criteria pass"; it adds nothing. Keep features
small: if the title needs "and", split it.

## Step 5: Index, README, assumptions, questions

`_index.yaml`:

```yaml
intents:      [{id: bi-1, title: ..., stage: proposed, page: intents/bi-1.md}]
domains:      [{id: dom-<slug>, intents: [bi-1], page: <slug>/domain.md}]
capabilities: [{id: cap-<slug>, domain: dom-<slug>, intents: [bi-1], page: ...}]
features:     [{id: fn-<slug>, capability: cap-<slug>, intents: [bi-1], stage: proposed, page: ...}]
```

Stages: `proposed`, `confirmed`, `superseded` (with `replaced_by:`), `dropped`.

`README.md` holds, in this order: the intents (one line each: outcome and proof), the tree of
domains, capabilities and features, "Who uses it" (each persona and how they get in),
"Rules for the whole product", "Decisions" (each decision the person made, with its date and
source), "Not asked for, may be needed" (one line each), and "Open questions" (pointing to
QUESTIONS.md). It must stay under one page per six
intents.

## Step 6: Check with the script

Run `python3 .claude/skills/specify/scripts/check_model.py product/`. It checks the index
links, that every intent is served, the intent parts, technology words, numbers that are
neither in a source nor tagged, product-wide rules copied onto many pages, and superseded
parts still stated as current. Fix what it reports and run it again. Never edit the script to
make it pass.

## Step 7: Doubt it with fresh eyes

Hand a sub-agent only `product/` (sources included). Do not tell it what you think. Ask, word
for word:

> Adversarial review. Compare everything under product/ with the files in product/sources/.
> List each: a line of a source not reflected anywhere; a number or rule that differs from
> the source; a statement given as fact with neither a source line nor an assumption tag; a
> page that still states something a later source or decision replaced; a citation whose
> source line does not say what the page claims; a feature the sources do not ask for and
> no stated need requires; a feature a builder could not start without asking (say what
> they would ask); any "how to build". Give the
> file and line for each. Do not praise and do not summarise. If you find nothing, say so.

Also ask it, in the same review, for: two pages that contradict each other, or a page that
contradicts an assumption or DATA.md; an action, fact or state a feature uses that DATA.md or
the Actions tables do not hold.

Fix each issue, or record in ASSUMPTIONS.md why it stands. One round; run a second only when
the first found a source line not reflected anywhere or a replaced rule still stated.

## Step 8: Ask once, then confirm

Show the person one short brief: the intents, the tree, the assumptions that matter most
(each with your proposed answer), and the open questions (each with a proposed answer and an
example). Ask once, all together, then wait.

- Confirmed: set `Stage: confirmed - <date>` on the intent and its features, and in the index.
- Dropped: set `dropped`, keep the page with one line saying why, and remove it from README.
- A correction: change the pages, run Steps 6 and 7, show only what changed.
- When the person accepts everything as proposed, apply it and run Step 6 only; do not run
  Step 7 again.

Never confirm without the person's yes.

## When the person changes something

1. Keep the new source in `sources/` next to the old ones.
2. Sort each line of the new source: **a decision** ("we've decided", "instead", "not
   after all", "from now on", "we will no longer") or **a new need** or **a question**.
3. **A decision is applied, not asked.** The person has decided; you do not hold it open.
   - Mark each intent, capability and feature it replaces `superseded`, with
     `replaced_by:` in the index, and cut its page down to a stub of at most five lines:
     `> Superseded on <date> by bi-<n> (<source>:<lines>): <what it was, what changed, why>.`
     Delete the old body; git keeps it.
   - Find every other page that states the old rule (search for its key words) and rewrite
     that line to the new rule, citing the new source.
   - Add the decision to README "Decisions".
   - Ask only when the decision leaves something unclear (for example, what happens to
     work already done under the old rule), as a question with a proposed answer.
4. A new need becomes a new intent, or changes an existing one when the person and the
   outcome are the same.
5. Change only the pages the change touches. Add the new source under `## Sources` of each.
6. Run Steps 6, 7 and 8 on what changed.

## Boundaries

- Always: keep sources byte for byte; trace or label; personas, not real names.
- Ask first: dropping a need the source states; changing a number the source gives.
- Never: say how to build it; write code; hold open a decision the person stated; confirm
  without the person's yes.
