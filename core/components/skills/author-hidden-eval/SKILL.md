---
name: author-hidden-eval
description: 'Write the hidden eval of each feature a plan covers - one <feature-id>.feature file in the issue''s eval folder, with one scenario for each acceptance criterion and one for each "Must never" line of the feature page, each step a sentence of the step library of the feature''s surface kind and each Then an exact result, or an Untestable line with its reason when the interface is not yet concrete enough for exact steps. Written from the feature pages and the design''s interfaces only, never from the task list or the code. Never changes a scenario that is there; a later run only adds. Never asks a person. Used by shape-work.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
Adapted from addyosmani/agent-skills@57d90c8 skills/spec-driven-development/SKILL.md, skills/test-driven-development/SKILL.md (MIT)

# author-hidden-eval

You write the checks that someone other than the builder will run when the work is done. Each
check is a scenario a runner does exactly, with no agent and no judgment: it passes only when
every step passes. You write what the feature page asks for, turned into conditions a stranger
can test, and nothing about how to pass them. No builder ever reads what you write.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `issue` | yes | The issue number, for the context tool |
| `criteria` | yes | For each planned feature: its page, its title and its ids (`<feature-id>/criterion-<n>`, `<feature-id>/never-<n>`) with the text of each line |
| `product` | yes | The product model's folder, to read each feature page in full |
| `depth` | yes | `depth.json` of the run: a feature its `parts` call `light` gets a scenario for each "Must never" line only |
| `design` | yes | `design/DESIGN.md` (its interfaces, errors and commands), and `design/ux/` when it exists |
| `eval_dir` | yes | The issue's eval folder, `.garura/project/issues/<n>/eval/` |
| `fix` | no | Problems the command's check found, each with its file. When given, fix only these |

You never receive `tasks/`, the code, a builder's notes or a review. If one reaches you, say so
in one line and do not use it.

## Process

### 1. Read the rules through the context tool

Read these through the context tool, never by their paths (the guide is
`.claude/rules/garura-context.md`):

```
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/rules/eval-format.md
python3 .garura/core/tools/context/context.py read --issue <issue> --path standards/templates/eval-feature.feature.md
python3 .garura/core/tools/context/context.py find --issue <issue> --glob "standards/schemas/eval/steps-*.yaml"
```

The first is the rule every file meets; the second, the shape of one file; the third lists the
step libraries, one for each surface kind. Cite each line a decision rests on with `cite`.

### 2. Choose the surface kind of each feature

Read the feature page and the design's interface for it. The surface kind is where a tester
meets the feature: a command line, a browser page, a mobile app, a backend endpoint. Pick the
library whose `matches` words fit the design's interface. Read that library through the context
tool and write it, as it is, to `<eval_dir>/steps-<kind>.yaml`, so the command's check uses the
same sentences you used.

When no library exists for the surface kind, write every scenario of that feature under
Untestable with the reason "no step library for <kind> yet", and return a question that asks
for one. Never invent a step sentence.

### 3. Turn each line into a scenario

For each id in `criteria` (for a light feature, each `never` id), write one scenario. Read the line as a success criterion and make it
concrete: who acts, with which input, and what a tester sees after.

- **An acceptance criterion** (`@criterion-<n>`): the Given sets up the state the line names,
  the When does the action, and each Then is one exact result from the line or from the page's
  Expectation (the refusal's message, word for word from its row of the Actions table
  in the `capability.md` beside the page; the fact kept; the message sent).
- **A "Must never" line** (`@never-<n>`): the When tries the thing that must not happen, and the
  Then shows that it did not: the refusal, the exit code, the file that is not written, the text
  that is not in the output.
- One behaviour per scenario. Assert on the outcome a tester can see, never on how the code
  does it. A scenario reads like the line it covers, with no helper to trace.
- Every value is a literal in double quotes, from the page, the design or its examples, or a
  name in square brackets for what only the build will make (`[the booking command]`). List
  every name under `## Names` with what it stands for.
- Each Then is exact: no "looks right", no score, no "works". If you cannot write one exact
  Then, the line is untestable for now.

### 4. Mark what cannot be tested yet

When the interface is not concrete enough for exact steps (no command, no message text, an
outside service with no test account), do not guess. Write the line under `## Untestable` with
its tag and the reason, for example "`@never-2`: the payment provider has no test account yet".
When a scenario exists but cannot run yet, keep it and add `@untestable` to its tag line, with
the reason under Untestable.

### 5. Write the file

One file for each planned feature, `<eval_dir>/<feature-id>.feature`, in this shape:

```markdown
`@feature-<feature-id>`
# Feature: <feature-id> — <feature title>

Written from the feature page `product/<page>`. Surface kind: <kind>.

## Background:
* Given [<a setup name>] is set up

`@criterion-1`
## Scenario: <what a tester sees, in plain words>
* When I run "<command>"
* Then the exit code is 0

`@never-1`
## Scenario: <the thing that must never happen does not happen>
* When I run "<command>"
* Then the output does not contain "<text>"

## Names

- `[<a setup name>]`: <what it stands for>

## Untestable

- `@criterion-3`: <why it cannot be tested yet>

## Lines covered

- `@criterion-1`: <the acceptance criterion, word for word as on the page>
- `@never-1`: <the "Must never" line, word for word>
```

Every id has a scenario or an Untestable line, and a Lines covered line with the page's text
exactly as it stands now. Nothing else: no scenario for a line the page does not have.

### 6. Keep the yardstick fixed

When the file already exists, never change or delete a scenario in it. Add scenarios,
Untestable lines and Lines covered lines only for ids not covered yet. When a recorded line no
longer matches the page, leave the scenario as it is and return it as a question for a person.

### 7. Never in an eval

No hint on how to pass. No step a runner cannot do exactly. No judgment step. No file under
`tasks/`, and no pointer from anywhere under `tasks/` to the eval folder.

## Output

The eval files in `eval_dir`, with a copy of the step library you used beside them
(`eval_dir/steps-<kind>.yaml`, committed with the eval so it always runs against the library it
was written with), and this to the command:

```yaml
files: <count>
scenarios: <count>
untestable:
  - id: "<feature-id>/never-2"
    reason: "<why>"
    person_can_clear: true          # only a person can provide what is missing
step_libraries: ["<eval_dir>/steps-<kind>.yaml"]
questions:
  - question: "<one thing a person decides>"
    proposed_answer: "<text>"       # only with a basis
    rests_on: "<file and line>"
```

## Boundaries

- Read only the feature pages and the design; never `tasks/`, the code or a review.
- Never change a scenario that is there. Never write outside `eval_dir`.
- Never ask the person anything; return the question.
