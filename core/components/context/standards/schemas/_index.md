# Schemas

YAML schemas that fix the shape of files a machine reads. A skill that writes such a file follows
its schema, and a check uses the schema as its source of truth. A run gathers the ones its command lists, and its agents and skills read the copies to know: **"What does a valid file of this kind look like?"**

## Contents

| Path | Description | Consumers |
|------|-------------|-----------|
| `pr-findings.yaml` | The `findings.yaml` that review-work's mechanical scan writes: meta fields, the findings list (standard ID, severity, file, line, evidence), counts, sort order and rejection rules | `check-pr-quality`, `review-work` |
| `eval/steps-<kind>.yaml` | The step library of one surface kind for the hidden eval: every sentence a step may use, each an exact action or check a runner does with no agent. `eval/steps-command-line.yaml` is the first | the command that writes the hidden eval, `validate-work` |

The product model has no schema here. Its shape (README, intents, domains, capabilities with an
Actions table, feature pages, `DATA.md`, `_index.yaml`) lives in the `specify-product` command and
its check script (ADR 075); `rules/feature-page.md` says what a good feature page holds.

## When to add here

A file belongs in `schemas/` when:

- it fixes the YAML shape of a file a skill writes;
- a check uses it as the source of truth for that shape;
- every reader follows it without exception.

It does not belong here when it states rules about content (`rules/`), is an output for people
(`templates/`), or is prose.

## Schema discipline

- A schema is authoritative. A skill never adds a field the schema does not name.
- A schema change breaks its check, so the check changes in the same commit.
- A schema ends with a comment block saying what a check must enforce.
