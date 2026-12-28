---
name: author-lessons
description: 'Draft the lessons of merged work from what a script collected (lessons-input.json, and the change of each file in change.diff) - each what the next builder of this project would get wrong untold, as a rule "When <situation>, <do this>, because <reason>", citing the evidence ids it rests on and naming the part of the project to use, on one of five shelves of the project''s context (standards, design, domain-knowledge, work-intelligence, templates) in the shape of an entry, or as the brief of a decision record for a choice that is hard to undo. Also lists what the product now does that it did not, for the product manager. Drafts only: never decides whether a lesson is worth learning or already known, never writes context, the product model, an ADR or the changelog, and never asks a person. Fix mode changes only what the check named.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Bash
---
# author-lessons

A project learns from what it built. A lesson is for whoever builds the next part here. They know their trade; what they cannot guess is
this project: which script already does a thing, what it is called, how it is called, what a word means here. This skill reads what was
built and writes down what they would get wrong untold. It also says what the product does now that it did not.

You draft. The context says whether a lesson is worth learning, the product manager says what the product model needs, and a person
says yes. So draft what the work shows, and never leave a lesson out because something may say it already. You never write a context
file, a page of the model, an ADR or the changelog, and you never ask the person anything: hand your open questions back.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `input` | yes | `lessons-input.json`, from `collect_lessons_input.py`: the issues and the numbered `evidence` (each with `id`, `kind`, `issue`, `source`, `text`; a commit has `body`, the message under its title; a `file` has its `path`, the `issues` that changed it, `read`, how much of its change you were given (`whole`, `part`, or `named`: the name alone), and `used_by`, how many other files of the project use it) |
| `change` | yes | `change.diff`, beside it: what the work changed in the files that were read whole or in part; a file that others use has its opening text there too |
| `out` | yes | Where to write `lessons.json` |
| `fix` | no | The errors `lessons.py check` gave, for fix mode |
| `person` | no | The person's corrections, in their words, for fix mode |

## Process

### 1. Read the files that were built, then the notes

Read `change` whole, with the `file` evidence that names each part. Open whole the few files with the highest `used_by`: the next builder
will need those, also when only their start was handed over. Open another file whole where its change does not show how it is put together.

Ask one question of each part that was built: **what would a builder of the next part here get wrong if nobody told them?** They would
write again what a shared script does, call it the wrong way, put a file in the wrong place, or take a word to mean something else. Each
answer is a lesson, and the answer itself goes in its field `without_it`, in one line. When the answer is "nothing", there is no lesson.

- **What a script does alone is no lesson**: a step it takes by itself, or a mistake a check refuses with a clear message. Which script to
  use, when, and with what call is one.
- **A way of doing something that the next part will copy** (a script that stops for a yes, a record that is read back later) needs more than
  the name of the script to call: the lesson says how to build another like it, step by step, with the file to copy from.
- **What any good builder does anywhere is no lesson**, however true: "write a test for each promise". How it is done here, with which
  helper and in which file, is one.
- **Leave the product model to the product manager.** Its pages are only named in the evidence. What a page should say is no lesson.

Then read the rest of the evidence, for the reasons and for what went wrong:

- **Reasons** — the `body` of a commit: what went wrong before it, and what was chosen.
- **Repeats and causes** — a review finding, a QA failure or a fix that came back; a fix-work run's cause and why it was not caught earlier.
- **Asked and corrected** — a question with its answer (`question`, `answer`), one that nothing answered (`unanswered`), and what a person
  said was wrong (`correction`) or was decided in work done by hand (`decision`).
- **Set-up, left alone, left open** — a "To set up" item, and work someone saw and did not do.
- **Drift** — a doc the collector marked stale or "can't tell". All of these together make at most one lesson.

A fact with no evidence item is not a fact here. Never add one from memory or from the web.

### 2. Write each lesson as a rule

> When <the situation, specific enough to recognise>, <the action>, because <the reason, from the evidence>.

For example: "When a form takes a date, read it with `dates.parse`, because a comparison as text let a past date through and the review missed
it." "When a batch job reads more than a day of records, go through them with `store.pages`, because the nightly import ran out of memory on
the first full month." "When a service sends a text message, hand it to `queue.send`, because the provider limits how many go out in a second."

- **Name the part.** Say which file or function of this project to use, as the code spells it: "When a page shows a price, call
  `money.shown(cents)`, because a price divided by hand lost a cent on the invoice."
- **It must hold for the next part, not only for the one that was fixed.** "When /export runs, read the orders from the archive" retells a
  fix. "When a job reads old orders, use `archive.read_orders`, because it goes on without a field that older versions did not write"
  tells the next builder what to use.
- **Write it for the person who approves it:** in `rule` and `without_it`, whole sentences that somebody understands at first reading, and nothing
  said twice. Both stand on the page whole. The details go in the Recommendation.
- One situation, one action, one reason. Split a rule that needs "and" in its action. The reason names what happened, never "best practice".
- Cite every evidence id the rule rests on. A rule about standards, design or templates cites the `file` that shows it: a commit
  message alone only retells the change. One on domain knowledge may rest on a question, an answer or a correction.
- Write roles and personas ("the clinic manager", "the reviewer"), never a person's, a client's or a company's name.
- A line for the release notes ("a patient can book online") is no lesson. Another command writes those.

**Bring at most 7 lessons**, those for a decision record counted too; most changes teach none to three. To choose:

1. Where two lessons say the same, make them one.
2. Put first the mistake that costs most and that nothing would catch: no test, no check, no message, and it shows only after the work landed.
3. A mistake that is cheap, or that the builder would see at once, comes last.

What you found beyond the 7 goes in `more`, each with its `title` and `without_it`. The page says how many there are, and none is written.

### 3. Go through the five kinds, and put each lesson on its shelf

These are the kinds of context a role can ask for; there is no other. Go through all five.

| Kind | `shelf` | What it answers | Example |
|---|---|---|---|
| `engineering-practices` | `standards` | How do we build here? Practices, naming, tests | Prices are kept in cents, by `money.to_cents` |
| | `work-intelligence` | What can the developer do better next time? | Date changes failed review twice: test the time zone first, with `clock.at` |
| `technical-standards` | `design` | How is it put together, and why? Which part to use for what | Reminders go through `queue.send`, because the provider limits calls |
| `domain-knowledge` | `domain-knowledge` | What does a word or a rule of the business mean here? | A "visit" is one patient with one doctor; a family is several |
| `templates` | `templates` | What shape does it come back in? | The shape of an incident report |
| `project-decisions` | none: `goes_to` is `adr` | What was chosen that is hard to undo? | Visits are kept in one store for all clinics |

In `kinds`, write one line for each of the five: what the work gave of it, or, when no lesson is drafted, why it gave nothing. A person
reads that reason, so it says what you looked at: "no word of the business got a new meaning", never "none".

Work intelligence comes from what went wrong or took long: findings, corrections, fixes. The context keeps one that a single issue
showed until another issue shows it too, so draft it all the same.

A choice made in this work that is expensive to reverse (a store, a data shape, a sign-in method, an interface style, a host) goes to
`adr` instead: `decision` in one sentence, `reasons` each with its evidence id, `alternatives` with what each would have given and why it
lost, and `affects`. An ADR is for a choice, never for a trap or a fix.

### 4. Write a context lesson as an entry

The shape of an entry you were given goes first. Where you were given none, `draft` is: front matter with `id` (`<shelf>/<slug>`), `title`,
`conditions` (when it holds, one `  <what>: <value>` on each line, such as `  part: a script that reads kept records`), `evolve_when` and
`provenance: learned:<issue>`; then the sections Topic, Conditions, Recommendation, Rationale, Evolve when and Provenance (`learned from
<issue>`, the issue written `#12`, or as its key, `PAY-123`). `slug` is lower case words joined by `-`.

The **Recommendation** is what a later role is given, so it stands on its own, in this order:

1. The project's own case first: which file or function to use, in backquotes as the code spells it, with the call or the lines to write.
   At least one has to be in the project today, or the check refuses the lesson. Domain knowledge is exempt: it says what the word or the
   rule means here, with an example.
2. Then the rule: what to do in general, in full. For a template, the shape itself in a block of code under one sentence that says when to
   use it and which file is written in it.

When the project's context says something else today, only this section takes the place of the old one.

### 5. Say what the product now does

In `product`, one item for each thing a person who uses the product can now do, or that now behaves differently: `now`, `before` when the
work shows it, and the evidence. The product manager compares each with the product model. Leave out what only says how it is built. When
nothing changed for them, the list is empty.

### 6. Questions

When only the person can settle something (whether a choice was deliberate, whether a "Left open" line is still wanted), write it in
`questions`: `id`, `question` (one thing, plain words), `proposed_answer` with the evidence id it rests on, or none when nothing backs
one, and `blocking`. Never ask what the evidence answers. Each question also goes back to whoever asked for the lessons.

### 7. Fix mode

With `fix`, change only the lessons each error names, then reread the whole file. With `person`, fold each correction in as they said it,
and change nothing they did not mention.

## Output

`lessons.json`; each list may be empty:

```json
{"lessons": [{"id": "L1", "goes_to": "context", "rule": "When ..., ..., because ...", "without_it": "...", "evidence": ["E3", "E7"],
              "context": {"shelf": "standards", "slug": "...", "title": "...", "draft": "..."}},
             {"id": "L2", "goes_to": "adr", "rule": "...", "evidence": ["E4"],
              "adr": {"decision": "...", "reasons": ["..."], "alternatives": ["..."], "affects": ["..."]}}],
 "kinds": {"engineering-practices": "...", "technical-standards": "...", "domain-knowledge": "...", "templates": "...", "project-decisions": "..."},
 "more": [{"title": "...", "without_it": "..."}],
 "product": [{"id": "P1", "now": "...", "before": "...", "evidence": ["E3"]}],
 "questions": [{"id": "Q-lessons-1", "question": "...", "proposed_answer": null, "basis": null, "blocking": false}]}
```

And this to whoever asked: how many lessons of each kind, the strongest one in one sentence, and the questions.
