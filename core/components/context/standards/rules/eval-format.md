# Eval format rules

The rules of a hidden eval: a check of one feature that runs with no agent and no score, written
from the feature's page and kept where no builder reads it (`builder-isolation.md`). It is the check
by someone other than the doer. Whether a hidden eval stays in Garura is on trial in the build
bake-off (ADR 077 §5); these rules hold while it is used.

## When this applies

When the hidden eval of a feature is written or checked: what it covers, how a step is worded, and what
cannot be tested yet.

The shape of one eval file is `templates/eval-feature.feature.md`. Each step is a sentence from the
step library of the feature's surface kind (`schemas/eval/steps-<kind>.yaml`).

## What it covers

- One eval file per feature. Its Gherkin `Feature:` is the feature, by its id and title.
- A scenario for each acceptance criterion in the feature page's Expectation (`feature-page.md`).
- A scenario for each "Must never" line, which shows that the thing does not happen.
- Nothing else: no scenario for a feature that was not asked for.

## Each scenario

- One tag line above each `## Scenario:`, in backticks, naming what it covers: `@criterion-<n>`
  for the n-th acceptance criterion (counted from 1), `@never-<n>` for the n-th "Must never"
  line. A scenario may carry more than one tag.
- Each step starts with `* ` and is a sentence of the step library, with Given, When, Then, And or
  But. A value is a literal in double quotes, or a name in square brackets for something only the
  build will make (`[the booking page]`). Each name is listed under `## Names` with what it
  stands for, so the runner can map it.
- Each Then is an exact result a tester can see. There is no score: a scenario passes only when
  every step passes, and the eval passes only when every scenario passes.
- A runner does each step exactly, with no agent and no judgment.

## What it also lists

- `## Untestable` — one line per acceptance criterion or "Must never" line with no scenario, with
  its tag and the reason (for example, it needs a payment provider's test account that does not
  exist yet).
- `## Lines covered` — one line per tag, holding the exact text of the page line as it stood when
  the scenario was written.

## A fixed yardstick

- A later run never changes or deletes a scenario that is there. It only adds scenarios, Untestable
  lines and Lines covered lines for what is not covered yet.
- A later run compares each recorded line with the feature page now. When a line moved, changed or
  went away, it names each affected scenario for a person and leaves the scenario as it is. The
  person decides whether it still fits.
- When a stated decision supersedes a feature (ADR 075 §5), its eval file keeps its scenarios and
  its first tag line gains `@superseded`.

## Never in an eval

- No score and no judgment step ("the page looks right").
- No step a runner cannot do exactly.
- No text that tells a builder how to pass: an eval holds checks, never hints.
