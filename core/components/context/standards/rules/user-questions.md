Adapted from addyosmani/agent-skills@57d90c8 skills/interview-me/SKILL.md (MIT)

# Questions a Command Asks a Person

Every question a command asks a person is a record. The command keeps it, with the answer, so the
question is not lost and is not asked again. This file says when to ask, how to judge the answer,
and where the question is kept. How each question is shown on screen is in the shared rule
`_shared/asking-a-person.md` that the install lays beside the skills.

Consumers: every command that shows a person something it inferred, and the skills that draft
those questions for it. A skill never asks a person anything itself; the command asks (command
standard, "What a command is").

The "want versus should want" check and the explicit-yes rule are adapted from
addyosmani/agent-skills@57d90c8 skills/interview-me/SKILL.md (MIT).

## When to ask

- **Ask once.** A command gathers every question that neither the sources nor the context answer,
  and asks them together, each with a proposed answer and what that answer rests on (command
  standard, rule 6). A proposed answer with nothing behind it is left out, by
  `no-unbacked-recommendation.md`.
- **Interview mode is the one exception.** When the input is too thin to name the user, the need
  and a measure of success, `specify-product` asks one question at a time, each with its own
  guess, until it can state the intent back.
- **On one page.** At a stop, the questions are part of the one page the person approves ("The page at
  a stop" in `_shared/asking-a-person.md`), and `_shared/stop_page.py` refuses a page that leaves an
  open question out.
- **Ask only what blocks the work.** A question whose answer would not change what the command
  writes is not asked. It becomes an assumption, tagged as one, and stays visible to the person.

## Want versus should want

The riskiest answer is the one that sounds like what a careful person is supposed to say, rather
than what this person wants. Listen for these signs:

- best-practice talk with no specifics ("it should be scalable", "clean architecture");
- deferring to habit ("the way most apps do it", "the standard approach");
- "I should probably…", "I think I'm supposed to…", "good practice says…";
- a buzzword in place of an outcome ("modern", "fast", "simple" with no number or example).

When you hear one, ask: "If you did not have to justify this to anyone, what would you want?"
Then write the answer as a specific outcome the person can check, for example "a clinic
manager sees tomorrow's bookings in under two seconds", "a shop owner gets an email when stock
falls below ten", "a loan officer can export a month of applications as one file".

## An explicit yes, not "whatever you think"

A command goes on only after an explicit yes. These replies are not a yes:

- **"Whatever you think is best."** The person is handing the choice back. Ask again with two
  concrete options and say what each one costs.
- **"Sounds good."** It is unclear. Ask whether there is anything they would change.
- **"Sure, let's go."** Often a polite way out. Ask the same follow-up.
- **Silence, then "let's start".** The person has stopped answering, not agreed. Say which
  questions are still open and ask whether you missed something.

When the person corrects an answer, fold the correction in and show the changed statement
again. A stop that a project has turned off in `.garura/core/config.yaml` (command standard,
rule 7) is not a yes either: the command records that the stop was skipped.

## Where a question is kept

Every question goes into the issue's short-term context, in
`.garura/project/issues/<issue>/context/grounding-questions.md`, with a unique ID and a place
for the answer. It stays there for every run of that issue. Another issue does not see it until
a person promotes it.

```yaml
- id: Q-<topic>-<sequence>          # unique, the same in every run
  asked_at: <ISO-8601 timestamp>
  topic: <short word, for example scale, scope, sign-in, cost>
  question: "<the question, in plain words>"
  source: "<which command and which step raised it>"
  proposed_answer: null | "<text>"  # only with a basis
  basis: null | {kind: model | context | person, ref: "<file and lines, or a question id>"}
  impact_if_unknown: "<what happens if the person does not answer>"
  blocking: true | false            # true: only the person can answer, and the run waits
  user_decision: null | in_scope | out_of_scope | deferred | replaced_with
  user_answer: null | "<free text>"
  resolved_at: null | <ISO-8601>
  resolved_by_run: null | <run id>
```

## How the file is kept

- **It only grows.** A new run adds questions. It never writes over old ones.
- **An answer is a fact.** A question with `user_decision` and `user_answer` from an earlier run
  is not asked again. The run uses the answer as a fact.
- **Match by the question, not by the ID alone.** A question counts as answered when its text
  (lower case, no punctuation, single spaces) matches an answered entry. A new question that
  reuses an ID already used for another question gets a new ID.
- **Open questions come back.** A `deferred` or unanswered question is shown again at the next
  stop for the person, until it is answered.
- **Two writers.** The command adds questions. The person answers them, in the reply or in the
  file. The command reads the answers on its next run.

## What goes in the file

- Numbers the run guessed: limits, quotas, scale, how long a link lasts.
- Scope decisions: is X in? is Y for later?
- Words to confirm: is this the right name for the thing?
- Choices of an outside service: which sign-in providers, which payment provider.

## What does not go in the file

- Who the person is, passwords or personal data.
- The run's own state: its status and run record have their own place (command standard,
  rule 9).
- The product model's own open questions: `specify-product` keeps those in the model's
  `QUESTIONS.md` (ADR 075).

## Enforced

A command writes each question to the file before it shows the question. A check that finds an
inference shown to the person with no matching question reports `uncaptured_inference`.
