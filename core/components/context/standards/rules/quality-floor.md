# Quality Floor

A project's quality bar is written down once, with numbers, in `<arch>/CONSTRAINTS.md` (`.garura/product/arch/CONSTRAINTS.md`).
Agents write more code than a person reads, so the judgement of "good enough to ship" moves out of
a person's head and into checks that run near the work. `design-tech` writes or updates the file;
`build-work` and `fix-work` run its fast checks; `review-work` guards it against being weakened;
`validate-work` runs its slow checks.

If `<arch>/CONSTRAINTS.md` is already in the project and nobody is changing it, read it and obey it.
Throwaway prototypes and spikes need only the floor.

## When this applies

Read this when code is written or changed and must not weaken the quality bar (a threshold, a skipped
test, a suppression, a stub, a new exception), when the bar is written or reviewed, or when a check of
the bar fails.

## The shape of CONSTRAINTS.md

```markdown
# Constraints

Last reviewed: <date> by <role>

## Floor (always enforced, no setup needed)
- Suppression comments may not be added (`@ts-ignore`, `eslint-disable`, `# noqa`, `# type: ignore`)
- Stubs may not be left unfinished (`throw new Error("Not implemented")`, an empty `catch {}`)
- A test is skipped or deleted only when the commit message says why
- Source code holds no secrets
- Nothing in this file is loosened to get a change through

Garura's floor guard, run by /build-work after each task and by /review-work on the whole change,
looks for the five weakening moves.

## Enforced
| Dimension | Rule | Checked by | Runs at |
|-----------|------|------------|---------|
| Types | no type errors at all | `<command>` | every edit |
| Coverage | changed lines at least 80% covered | `<command>` | task end, CI |
| Dependencies | nothing at high or above | `<command>` | CI |

## Measured, not yet enforced
| Metric | Today | Direction |
|--------|-------|-----------|
| Overall coverage | 62.4% | hold or rise |

## Exceptions
| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|
```

Every Enforced row names the command that gives the verdict. A number with no command is a wish, not
a constraint. Every number carries its reason, in the row or beside it: a threshold with no reason
is deleted by the next person it blocks. Garura's notes for the project, `.garura/CLAUDE.md`, get one line that tells every agent to read `<arch>/CONSTRAINTS.md` first; the project's own `CLAUDE.md` or `AGENTS.md` is never changed and never to loosen it just to get a change through.

## Detect before asking

Never ask what can be read. Before any question, find: the language and stack (dependency files), the
test runner and test command, the linters and their configs, today's coverage (from existing
reports, or one run of the suite), the CI files, and the agent harness. Report it in two lines, then
ask only what is left, by `user-questions.md`.

## Four questions, each with a default

1. Beyond the floor, which dimensions are enforced: coverage of new code, security scanning,
   performance budgets, accessibility, architecture boundaries? Default: coverage and security.
   Say what each costs (performance and accessibility need a running address; boundaries need a
   rules file).
2. When a check fails mid-task, does it block or warn? Default: block on the floor, warn on the rest
   for the first two weeks.
3. Are there target numbers, or should today's values be measured and held? Default: measure and
   hold (ratchets, below).
4. What is the slowest check tolerated before work is handed back? Default: about 90 seconds at task
   end, no limit in CI.

Stop at four. "I do not know" is a full answer: the default applies and is recorded as an assumption.
With the stop for a person turned off (command standard, rule 7), apply the floor and the defaults
and list the rest as open.

## Defaults when there is no number

| Constraint | Default | Why |
|------------|---------|-----|
| Coverage of changed lines | at least 80% | forces a test, yet a one-line config change still passes |
| Project coverage | today's value, never lower | needs no argument to adopt |
| Mutation score, if used | at least 60% at first | usual for a suite no one has mutated yet; 80% means mature |
| Dependency vulnerabilities | no finding at high severity or worse | lower levels are mostly noise |
| Page largest contentful paint | at most 2.5 s | the published "good" threshold |
| Page layout shift | at most 0.1 | the same |
| Accessibility | zero critical or serious violations | moderate and minor ones are often a matter of opinion |
| Exception lifetime | 90 days | time enough to plan the fix, yet short enough not to be forgotten |
| Ratchet tolerance | 0.5% | soaks up the wobble when an unrelated file shifts the number |

Use the tool the ecosystem already uses for each dimension (the type checker, the existing linter
config, the test runner's coverage, a known secret scanner and dependency scanner), never a checker
written from scratch. A scanner must report the rule and the place, never the secret's value.

## Where each check runs

| Stage | Command | What runs | Budget |
|-------|---------|-----------|--------|
| Each edit | `build-work`, `fix-work` | types, lint, secrets, the floor, on the changed files | a few seconds |
| Task end | `build-work`, `fix-work` | the task's own tests and the tests of the files it touched, the floor guard | about 90 s |
| Checkpoint and run end | `build-work` | the full suite, the build, every outside check on the change since the base branch | minutes |
| Review | `review-work` | everything, plus the guard below | minutes |
| Validation and CI | `validate-work` | the slow, external checks against a running build | as long as needed |

Check the diff and leave the rest of the repo alone: the change can move the coverage of its own lines. A
slow check in the edit loop gets switched off, and a switched-off gate is worse than none.

**Every outside check runs on the change since the base branch, never on the whole history.** Each
command in the Enforced table is written so it reads only what the branch changed. For a secret
scanner that is the branch's commits: `gitleaks git --log-opts="<base>..HEAD" --redact`, or
`gitleaks dir` on the changed files. A scan of the whole history (`gitleaks git .`) re-reads
commits no one on this branch wrote, takes minutes as the history grows, and finds the same old
results every time. Run a whole-history scan once, on purpose, when the bar is first set up.
`design-tech`'s check flags an Enforced row whose command scans the whole history.

**Cheap checks run on every task; slow ones run at a checkpoint.** `build-work` runs, for each
task, the task's own new tests, the tests of the files the task touched, and the floor guard (a
script that reads the diff). It runs the full test suite, the build and every outside check in
`<arch>/CONSTRAINTS.md` at each checkpoint and once more before the run ends. Place each check by what it
costs, as the table says; a check that costs minutes does not run after every small task.

Before a row counts as enforced, run its command twice: once on a change known to break the rule, once on a clean change as a control. The first run must fail and the second must pass. A scanner that errors out must fail too.

## The five weakening moves

An agent that hits a red check takes the cheapest road to green. At review, compare the diff with
the branch point and look for:

1. **The threshold moved** — a budget cut, a severity lowered, a check removed from a stage.
2. **A test got easier** — a skip added, a test file deleted, assertions removed from a test that
   stayed.
3. **A checker was silenced** — a new suppression comment, including ones that hide code from
   coverage, hide a surviving mutant, or hide a security finding.
4. **Work is left unfinished** — a stub that throws, a `catch` with an empty body that hides a failure, a TODO standing where code belongs.
5. **An exception was added** — an Exceptions row nobody talked about.

Tightening the bar is silent; loosening it is loud. Garura's floor guard reads the diff against the
merge base plus untracked files, and exits 0 when clean, 1 on a violation (block), 2 when it cannot run
(there is no merge base, or it is not a git repo). A 2 must never be read as a clean 0. If one commit both fixes a failing feature and edits `<arch>/CONSTRAINTS.md`, that is a Critical finding.

## At least one outside check

Rank each check by one question: can the agent make it pass with code that does not work?

- **External** — an accessibility engine built on WCAG, a vulnerability database, a real browser's
  measurements. The agent cannot argue with these.
- **Project** — the project's own lint rules and layer boundaries. A person owns the file.
- **Suite** — the project's own tests. The most useful, and the only circular one.

A bar made only of suite checks is worth less. Keep at least one external check in the Enforced
table.

## Ratchets

A target the codebase fails today gives a red build forever and a team that learns to ignore red.
Instead, record today's value in "Measured, not yet enforced" with its direction, and compare every
run with the recorded value. When the number improves, record the new value; when it drops, that
is the finding.

## Exceptions

Every exception has an ID, the rule, the path, the reason, an owner (a role) and an expiry date,
90 days by default and never more than a year. An expired exception is a finding.

A person may also accept a weakening that `review-work` found (`/review-work --accept <id> --reason
"<why>" --until <date>`). It needs an end date, at most a year away, and after that day the finding must
be fixed or accepted again.
