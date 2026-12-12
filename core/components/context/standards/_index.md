# Standards

Rules, YAML schemas and output templates that say how work is done and what its outputs look like.
Agents and skills read them through the context tool when they need to know: **"What are the
rules, what is the shape, what is the output template?"**

## Contents

| Path | Purpose | See |
|------|---------|-----|
| `rules/` | One file per rule: naming, asking a person, decision traces, who sees what, the feature page, engineering practice (test first, increments, task sizing, the quality floor), and the operational rules for commits, git, pull requests and self-review. | `rules/_index.md` |
| `schemas/` | YAML schemas that fix the shape of a machine-read file: the PR findings, and the step libraries of the hidden eval. | `schemas/_index.md` |
| `templates/` | Output shapes for files people read: ADRs, GitHub issues, commit messages, pull request bodies, the hidden eval file. | `templates/_index.md` |

## Layout principle

- **rules/** = how a file or a piece of work must be done, and what is checked
- **schemas/** = the YAML shape a machine reads (a contract)
- **templates/** = what the finished output looks like to a person

One idea can appear in all three. The hidden eval has rules (`rules/eval-format.md`), a schema for
its steps (`schemas/eval/steps-command-line.yaml`) and a template (`templates/eval-feature.feature.md`).
A commit has a rule file (`rules/commits.md`) and a template (`templates/commit-message.md`), and no
schema.

## When to add here

A file belongs under `standards/` when:

- it states rules that agents must follow (`rules/`);
- it fixes the YAML shape of a file a machine reads (`schemas/`);
- it fixes the shape of an output a person reads (`templates/`);
- an adopting team would change it to match its own conventions.

The command standard itself (`docs/standards/command-standard.md`) says how a command is built; it
is a Garura design document, not context, and is not installed.

## Related

- `knowledge/` — what is true and what has worked (learnings and practice), not what is allowed.
- `tools/` — how each code host's commands map to the platform adapter's verbs.
