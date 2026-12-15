# Builder Isolation

Who may see what while work is built and checked. The rule is short: **the builder cannot teach to
a test it cannot see.** A builder that sees the scenarios it will be judged by writes toward the
test, not toward the goal. Command standard rule 3 sets which agents work apart; this file says
what each one is given and why.

Consumers: `build-work`, `fix-work`, `review-work`, `validate-work`, and every agent with a "Never
receives" list.

## When this applies

Read this when tests and code are written by two different agents (a test writer and a builder), when a
reviewer or an auditor must judge work it did not write, or when a hidden eval must stay unseen. Where one
builder writes both the tests and the code, only the part about the hidden eval holds.

## The three parts of an intent

A command's `reference/ice.md` (ADR 074) holds its intent in three parts. A feature page
(`feature-page.md`, ADR 075) holds the same ideas more briefly: one Intent sentence with its limit,
and "Must never" lines in its Expectation.

- **Goal** — one sentence. It passes the two-implementations test: if you described two quite
  different implementations, both would still meet the goal. If only one would, the goal holds a
  method, not an intent; rewrite it.
- **Limits** — qualities the outcome must have, in business words: boundaries, rules, what an
  acceptable result looks like. Never a method, never an agent or skill name, never a step.
- **Fails if** — states of the finished work that a checker can see. Each is something found in
  the result, not an event during the work.

Scenarios and recoveries are not part of the intent. They belong to the Expectation.

## Who receives what

| Who | Receives | Never receives |
|-----|----------|----------------|
| Test writer | the feature page's goal, limits and Expectation; the interfaces (`interface-contracts.md`) | the code, the builder's reasoning |
| Builder | the goal, the limits, the context, the failing tests' names and how to run them | the test files' contents, the hidden eval, the scenarios' exact checks |
| Fresh-eyes reviewer | the change, and what it must meet | the author's reasoning, the other reviewers' findings |
| Validator | the hidden eval and the running product | the builder's reasoning, the review findings |

The builder may run the tests and read their pass or fail result. Whether a builder sees the test
files at all is on trial in the build bake-off (ADR 077 §5); until that test decides, the stricter
column above holds.

## The hidden eval

A hidden eval is written from a feature page's acceptance criteria and "Must never" lines
(`feature-page.md`), and kept where no builder reads it. It runs with no agent: each step is an
exact action or check (`eval-format.md`). It is the check by someone other than the doer.

## Limit or fails-if: the deciding test

Ask of any item: *"Would knowing this change how the builder writes the code?"*

- **Yes** → it is a **limit**. The builder receives it.
- **No** → it is a **fails-if**. The checker looks for it after the work exists; the builder does
  not need it.

**Example — "Unit test coverage stays above 90%."** Would the builder write better code knowing
the number? Only by gaming it: tests that assert nothing, branches avoided. Coverage checks the
finished work, so it is a fails-if.

**Example — "Never call a deprecated endpoint of the payment provider."** Knowing this, the builder
picks a current endpoint. It shapes choices while building, so it is a limit.

**Example — "A patient's diagnosis never appears in a reminder text."** The builder must know it
to choose what the text holds: a limit. A checker also looks for it afterwards: a fails-if. An
item can be both; give the builder the limit and keep the exact check hidden.

## A stop for a person

Whether a person approves the Expectation before it is used is a setting under `human:` in
`.garura/core/config.yaml` (command standard, rule 7). With the stop off, the command records that
it was skipped. In either case, nothing uses an Expectation that is still marked proposed.

## Provenance

- Originating issue: #388.
- Command standard, rule 3 (ADR 074 §4).
