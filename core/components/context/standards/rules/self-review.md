# Self-Review Rules (base)

The default scope-and-quality self-review a change runs before it is raised for
review. Every run of the `review-work` command gathers this file from the most specific place
that holds it (the project's own before Garura's), and hands the copy to
the skill that runs the self-review. The review is driven by these rules, never by
logic written into the command.

**Overrideable per project.** This is the generic base. A project that wants its own
checks drops a `self-review.md` at a more-specific standards level; the resolver
returns that project copy before this base. Keep project overrides as the same shape
(Scope + Quality check lists) so the self-review skill consumes them uniformly. The
base stays generic on purpose — project-specific and stack-specific judgment is added
at runtime by the analyzing skill on top of these rules.

The output is an informational checklist that travels in the PR. It is **not** the
approve or reject verdict: that comes from the fresh-eyes reviewers `review-work`
starts (`knowledge/review/code-review.md`). The self-review shows problems early; it
does not block the raise on its own.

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

## How `review-work` picks the file

1. When the run starts, its script gathers `standards/rules/self-review.md`.
2. The copy comes from the most specific tier that holds it: the issue's short-term
   context, then the project's Garura context, then Phoenix context.
3. `gather.json` in the run's folder names the tier and the version, and the checklist in the pull request
   names the tier, so a reader can see which rules the review used.
