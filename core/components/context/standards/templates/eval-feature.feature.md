# Eval feature file template

The shape of one hidden eval file: one per feature, named `eval.<feature-id>.feature.md`, kept
where no builder reads it. It is Markdown with Gherkin (Cucumber's `.feature.md` form): a person
reads it as a Markdown page, and a Gherkin parser reads its keyword lines. It is never run by an
agent: each step is a sentence of the step library of the feature's surface kind
(`standards/schemas/eval/steps-<kind>.yaml`), which a runner does exactly. The rules are in
`standards/rules/eval-format.md`.

## When this applies

When one hidden eval file is written for one feature: its parts and their order.

## Shape

```markdown
`@feature-<feature id>`
# Feature: <feature id> — <feature title>

Written from the feature page `<path to the feature page>`. Surface kind: <kind>.

## Background:
* Given [<a setup name>] is set up

`@criterion-<n>`
## Scenario: <what a tester sees, in plain words>
* When I run "<command>"
* Then the exit code is 0
* And the file "<path>" exists

`@never-<n>`
## Scenario: <the thing that must never happen does not happen, in plain words>
* ...

## Names

- `[<a setup name>]`: <what it stands for>

## Untestable

- `@criterion-<n>`: <why it cannot be tested yet>

## Lines covered

- `@criterion-<n>`: <the acceptance criterion, word for word>
- `@never-<n>`: <the "Must never" line, word for word>
```
