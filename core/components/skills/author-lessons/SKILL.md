---
name: author-lessons
description: 'Find what merged work can teach a project that its context does not say yet, and draft it, from what a script collected (lessons-input.json, and the change of each file in change.diff) and what the project''s context says already - each lesson what the next builder of this project would get wrong untold, as a rule "When <situation>, <do this>, because <reason>", citing the evidence ids it rests on, naming the part of the project to use and the lines of code to follow, with three points for the person who approves it (the learning, why it is this kind, why the project should learn it), on one of five shelves of the project''s context (standards, design, domain-knowledge, work-intelligence, templates) in the shape of an entry, or as the brief of a decision record for a choice that is hard to undo. What the product does is no lesson. What the project says already is no lesson either. Checks that each lesson is in the right category. Drafts only: never writes context, the product model, an ADR or the changelog, and never asks a person. Fix mode changes only what the check named.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Bash
---
# author-lessons

A project learns from what it built. A lesson is for whoever builds the next part here. They know their trade; what they cannot guess is
this project: which script already does a thing, what it is called, how it is called, what a word means here. This skill reads what was
built and writes down what they would get wrong untold, each with the code of this project to follow, and says it to the person who has to approve it. A lesson is anything the project's
context can store: a pattern, a guideline, a standard, a practice, a design, the meaning of a word, a template. Few lessons, or none, is a good result.

It goes wrong in two ways: the work holds something to learn and you do not find it, or you put what you found in the wrong category. So look
for the gaps between what the work shows and what the project's context says, and check the category of each lesson before you hand in.

You draft. The context says once more whether a lesson is worth learning, and a person says yes. You never write a context file, a page of the product model, an ADR or the changelog,
and you never ask the person anything: hand your open questions back.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `input` | yes | `lessons-input.json`, from `collect_lessons_input.py`: the issues and the numbered `evidence` (each with `id`, `kind`, `issue`, `source`, `text`; a `file` has its `path`, the `issues` that changed it, `read`, how much of its change you were given (`whole`, `part`, or `named`: the name alone), and `used_by`, how many other files of the project use it) |
| `change` | yes | `change.diff`, beside it: what the work changed in the files that were read whole or in part; a file that others use has its opening text there too |
| `held` | yes | What the project's context says already about each part the work made or changed, as the one who loads this skill was told. May be empty |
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
- **What the product does is no lesson**, such as what it means that a stop is turned off. Leave the product model alone: do not read it, and
  propose nothing for it.

Then read the rest of the evidence, the short-term context of the issue, for the reasons and for what went wrong:

- **Reasons** — what the person gave with the issue (`given`), and a decision record or a page of the design that changed (a `file`): what was
  chosen, and why. One kept with the issue is a `record`.
- **Repeats and causes** — a fix that came back; a fix-work run's cause and why it was not caught earlier.
- **Asked and corrected** — a question with its answer (`question`, `answer`), one that nothing answered (`unanswered`), and what a person
  said was wrong (`correction`) or was decided in work done by hand (`decision`).
- **Set-up, left alone, left open** — a "To set up" item, and work someone saw and did not do.

A `commit` only says which code landed: a lesson never rests on commits alone. A README or a page of the docs is no source, and is not
among the facts. What somebody wrote on a pull request, and a verdict on the work, are none either. A fact with no evidence item is not a fact
here. Never add one from memory or from the web.

### 2. Find the gaps

Hold each answer of step 1 against `held`, one by one.

- **The project says it already**, in whatever words, also more widely: it is no lesson. Work that follows a pattern the project knows teaches
  nothing, and that is a good result.
- **It says part of it**, and the rest would change what the next builder does: the rest is the lesson.
- **It says something that is no longer so**: that is a lesson, and it takes the place of the old words.
- **It says nothing of it**: that is a lesson. A new function that follows a new standard or a new pattern is one, also when only one place uses it
  so far. Before you leave one out, say in one line to yourself where the project says it. When you cannot, draft it.
- **It means nothing to the person who typed the command**: when you cannot say in plain words what the project does from now on and what goes
  wrong without it, leave it out.

Only what this project says counts. What Phoenix context or a good builder's experience says, this project has not learned yet.

### 3. Write each lesson as a rule

> When <the situation, specific enough to recognise>, <the action>, because <the reason, from the evidence>.

For example: "When a form takes a date, read it with `dates.parse`, because a comparison as text let a past date through and no test caught
it." "When a batch job reads more than a day of records, go through them with `store.pages`, because the nightly import ran out of memory on
the first full month." "When a service sends a text message, hand it to `queue.send`, because the provider limits how many go out in a second."

- **Name the part.** Say which file or function of this project to use, as the code spells it: "When a page shows a price, call
  `money.shown(cents)`, because a price divided by hand lost a cent on the invoice."
- **It must hold for the next part, not only for the one that was fixed.** "When /export runs, read the orders from the archive" retells a
  fix. "When a job reads old orders, use `archive.read_orders`, because it goes on without a field that older versions did not write"
  tells the next builder what to use.
- **Write it for the builder, and so that it can be compared with what is known already.** The person who approves the lesson reads the three points of step 4 instead.
- One situation, one action, one reason. Split a rule that needs "and" in its action. The reason names what happened, never "best practice".
- Cite every evidence id the rule rests on. A rule about standards, design or templates cites the `file` that shows it. One on domain
  knowledge may rest on a question, an answer or a correction.
- Write roles and personas ("the clinic manager", "the reviewer"), never a person's, a client's or a company's name.
- A line for the release notes ("a patient can book online") is no lesson. Another command writes those.

### 4. Say it to the person who approves it

The person reads three things of each lesson, one for a decision record too, and nothing else: no rule, no code, no story of what happened.
They know the product and did not see the code. Write each so that they understand it at first reading, without opening a file.

1. **`learning`**: what the project does from now on, in one or two short sentences and at most 160 characters. It is the heading on the page
   and the title of the lesson in the context, so name the thing a later builder will search for. No reason, no number of an issue.
2. **`why_kind`**: why it is this kind (step 7) and why it is not the kind somebody could take it for.
3. **`without_it`**: why the project should learn it: what the next builder here does by themselves, and what goes wrong then.

For example, of three projects:

> **learning:** When a script needs to know whether a review still counts, it calls `is_fresh`. It does not compare the commits itself.
> **why_kind:** It says which part of this project answers that question. It is no standard, because only this project has that part.
> **without_it:** An agent would compare the two commits by itself. It would then ask for a new review although no code had changed.

> **learning:** Dates are stored and sent as year, month and day, such as 2026-12-31.
> **why_kind:** Software everywhere agrees on this way to write a date (ISO 8601), and this shop follows it. It is no practice, because it stays the same whoever works here.
> **without_it:** The next form would send 03/04, and the warehouse would read April as March.

> **learning:** A "visit" is one patient with one doctor. A family that comes together has several visits.
> **why_kind:** It says what a word means in this clinic. It is no design, because no part of the product was chosen.
> **without_it:** The next builder would book a family as one visit, and the second child would have no time with the doctor.

Wrong: "Compare a sub-agent's changes with a list, as `what_changed` does, because a feature nobody had approved was confirmed." It squeezes three
thoughts into one line, uses a name the reader does not know, and tells what happened once in place of what the project does from now on.
Before you hand in, read the three points again as somebody who has not seen the code. Rewrite what they would have to decode.

### 5. Hold the code to follow

Each lesson has `code`, one for a decision record and one on domain knowledge too: the specific part of this project that later work has to follow, a
standard, a practice, a design or an architecture as it stands in a file. An agent may have written it; it is a lesson all the same, because from now on
others have to follow it.

- `file` is its path from the project's root. When the code is in a repository of its own, from that repository's root. It is never a file of
  Garura's own or a page of the product model.
- `text` is the lines, copied word for word, whole lines with the space before them. The check looks for them in that file, and refuses a lesson
  whose lines are not there. It also refuses a file that may hold a secret, and a character a person cannot see: take other code then.
- Take the few lines that show it: the call, the shape, the check that must be there. A whole file shows nothing.
- It is written with the lesson, under its Recommendation, and the page only links it. Do not repeat it in the draft.

### 6. Choose

**Bring at most 7 lessons**, those for a decision record counted too; most changes teach none to three. To choose:

1. Where two lessons say the same, make them one.
2. Put first the mistake that costs most and that nothing would catch: no test, no check, no message, and it shows only after the work landed.
3. A mistake that is cheap, or that the builder would see at once, comes last.

What you found beyond the 7 goes in `more`, each with its `title` and `without_it`. The page says how many there are, and none is written.

### 7. Go through the six categories, and put each lesson in the right one

There is no other. The kind decides where the lesson is kept. Go through all six.

| Kind | Kept on the `shelf` | What it is | Example |
|---|---|---|---|
| A standard | `standards` | What an industry or a domain agrees to do in the same way, and this project follows: coding, naming, a date format | Dates are written as 2026-12-31 |
| A practice | `work-intelligence` | What a developer can do. It changes with the people and the work on the project | Date changes were fixed twice: test the time zone first, with `clock.at` |
| A design | `design` | How this project is put together, and why: which part to use for what | Reminders go through `queue.send`, because the provider limits calls |
| The meaning of a word | `domain-knowledge` | What a word or a rule of the business means here | A "visit" is one patient with one doctor; a family is several |
| A template | `templates` | The shape something comes back in | The shape of an incident report |
| An architecture decision | none: `goes_to` is `adr` | What was chosen that is hard to undo | Visits are kept in one store for all clinics |

A rule that only this project follows is no standard, also when every part of the project follows it: which function to call is a design,
also when a fix taught it.
A standard that every good builder follows untold is no lesson; one is, when a builder could have taken another one.

In `kinds`, write one line for each of the six, named by its shelf, and `decision` for the last: what the work gave of it, or, when no lesson
is drafted, why it gave nothing. A person reads that reason, so it says what you looked at: "no word of the business got a new meaning", never "none".

A practice comes from what went wrong or took long: corrections, fixes. One issue that shows it is enough.

**Check the category of each lesson before you hand in.** Read its `why_kind` beside the table and ask: would this sentence also be true of
another row? When it would, you have not said yet why it is this kind: find the row that fits best, put the lesson there and say why. A lesson in
the wrong category is as wrong as one you missed, because the next builder looks for it elsewhere.

A choice made in this work that is expensive to reverse (a store, a data shape, a sign-in method, an interface style, a host) goes to
`adr` instead: `decision` in one sentence, `reasons` each with its evidence id, `alternatives` with what each would have given and why it
lost, and `affects`. An ADR is for a choice, never for a trap or a fix.

### 8. Write a context lesson as an entry

The shape of an entry you were given goes first. Where you were given none, `draft` is: front matter with `id` (`<shelf>/<slug>`),
`conditions` (when it holds, one `  <what>: <value>` on each line, such as `  part: a script that reads kept records`), `evolve_when` and
`provenance: learned:<issue>`; then the sections Topic, Conditions, Recommendation, Rationale, Evolve when and Provenance (`learned from
<issue>`, the issue written `#12`, or as its key, `PAY-123`). `slug` is lower case words joined by `-`. A script writes `learning` as the title and the first heading, so leave both out.

The **Recommendation** is what a later role is given, so it stands on its own, in this order:

1. The project's own case first: which file or function to use, in backquotes as the code spells it, and how. The lines of `code` are put under
   the Recommendation by the script that writes it.
   At least one has to be in the project today, or the check refuses the lesson. Domain knowledge is exempt: it says what the word or the
   rule means here, with an example.
2. Then the rule: what to do in general, in full. For a template, the shape itself in a block of code under one sentence that says when to
   use it and which file is written in it.

When the project's context says something else today, only this section takes the place of the old one.

### 9. Questions

When only the person can settle something (whether a choice was deliberate, whether a "Left open" line is still wanted), write it in
`questions`: `id`, `question` (one thing, plain words), `proposed_answer` with the evidence id it rests on, or none when nothing backs
one, and `blocking`. Never ask what the evidence answers. Each question also goes back to whoever asked for the lessons.

### 10. Fix mode

With `fix`, change only the lessons each error names, then reread the whole file. With `person`, fold each correction in as they said it,
and change nothing they did not mention.

## Output

`lessons.json`; each list may be empty:

```json
{"lessons": [{"id": "L1", "goes_to": "context", "learning": "...", "why_kind": "...", "without_it": "...",
              "rule": "When ..., ..., because ...", "evidence": ["E3", "E7"],
              "code": {"file": "app/dates.py", "text": "def parse(text):\n    return date.fromisoformat(text.strip())"},
              "context": {"shelf": "standards", "slug": "...", "draft": "..."}},
             {"id": "L2", "goes_to": "adr", "learning": "...", "why_kind": "...", "without_it": "...", "rule": "...", "evidence": ["E4"], "code": {"file": "...", "text": "..."},
              "adr": {"decision": "...", "reasons": ["..."], "alternatives": ["..."], "affects": ["..."]}}],
 "kinds": {"standards": "...", "work-intelligence": "...", "design": "...", "domain-knowledge": "...", "templates": "...", "decision": "..."},
 "more": [{"title": "...", "without_it": "..."}],
 "questions": [{"id": "Q-lessons-1", "question": "...", "proposed_answer": null, "basis": null, "blocking": false}]}
```

And this to whoever asked: how many lessons of each kind, the strongest one in one sentence, and the questions.
