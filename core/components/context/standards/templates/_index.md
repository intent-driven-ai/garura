# Templates

Output shapes for files people read. A skill or command that writes such a file fills the matching
template instead of inventing its own layout. Agents and skills read them through the context tool
when they need to know: **"What does the output look like?"**

## Contents

| Path | Description | Consumers |
|------|-------------|-----------|
| `adr.md` | The one decision-record template: its core fields, the Markdown shape for `docs/adr/`, and the rules (an accepted ADR is never edited; forward pointers both ways; an ADR never changes a person's business intent) | `design-tech`, `author-decision` and its `adr.py lint` |
| `github-issue.md` | The GitHub issue body and how its fields are filled | `track-issue`, `shape-work` |
| `commit-message.md` | `<type>(<scope>): <subject>`, the field rules, with the quality rules in `rules/commits.md` | `commit-files`, `build-work`, `fix-work` |
| `pr-body.md` | The pull request body: summary, quality checklist, verification evidence, eval results when there are any | `open-pr`, `assess-pr`, `review-work` |
| `eval-feature.feature.md` | One hidden eval file per feature: Markdown with Gherkin, a tag per scenario naming the acceptance criterion or "Must never" line it covers, steps from the step library, Names, Untestable and Lines covered; rules in `rules/eval-format.md` | the command that writes the hidden eval, `validate-work` |

## Scope notes

- **`pr-findings.yaml`** is a YAML contract with field rules, so it sits in `schemas/`, not here.

## When to add here

A file belongs in `templates/` when:

- it fixes the shape of an output a person reads;
- at least one skill or command fills it;
- it answers "what does this look like, and which field goes where?"

It does not belong here when it decides which outputs to make (a command's job), sets rules for the
content (`rules/`), or is a YAML contract (`schemas/`).
