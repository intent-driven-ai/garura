# Self-Review Rules (base)

The scope-and-quality self-review a change runs before it is raised for review. The `review-work` command runs these
checks by script, `self_review.py`, so the same change gives the same list; they are written here so that a person can
read them, and so that whoever changes the script changes this page with it. A project's own copy of this page is not
read by the script.

The output is an informational checklist that travels in the PR. It is **not** the approve or reject verdict: that comes
from the reviewers `review-work` starts, who never see it. The self-review shows problems early; it does not block the
raise on its own. A check only a person can decide is marked for a person.

## Scope checks

- **Matches the issue.** The change implements the tracked issue and the tasks in
  `<specs>/todo.md`, and nothing beyond them: no unrelated edits riding along.
- **No scope creep.** Files touched map to the issue's intent; flag any that don't.
- **Reasonable size.** The change is small enough to review in one sitting, or its size
  is justified in the PR description.
- **No stray artifacts.** No commented-out blocks, debug prints, scratch files, or
  generated output committed by accident.

## Quality checks

- **Tests present.** Behavior changes carry tests, or the PR states why none are needed.
- **Commits are clean.** Conventional-commit format, each commit a coherent concern,
  each referencing the issue.
- **No secrets.** No credentials, tokens, keys, or other sensitive values in the diff.
- **Docs in step.** User-facing or interface changes update the docs/README they affect.
- **Nothing obviously broken.** No leftover TODOs blocking the change's own goal, no
  known-failing paths introduced.
