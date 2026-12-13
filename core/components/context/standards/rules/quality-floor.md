Adapted from addyosmani/agent-skills@57d90c8 skills/constraint-driven-development/SKILL.md, skills/constraint-driven-development/references/floor-guard.md (MIT)

# Quality Floor

A project's quality bar is written down once, with numbers, in `CONSTRAINTS.md` at the repo root.
Agents write more code than a person reads, so the judgement of "good enough to ship" moves out of
a person's head and into checks that run near the work. `design-tech` writes or updates the file;
`build-work` and `fix-work` run its fast checks; `review-work` guards it against being weakened;
`validate-work` runs its slow checks.

When the project already has a `CONSTRAINTS.md` and no one is changing it, read it and follow it.
Throwaway prototypes and spikes need only the floor.

## The shape of CONSTRAINTS.md

```markdown
# Constraints

Last reviewed: <date> by <role>

## Floor (always enforced, no setup needed)
- No new suppression comments (`@ts-ignore`, `eslint-disable`, `# noqa`, `# type: ignore`)
- No unfinished stubs (`throw new Error("Not implemented")`, an empty `catch {}`)
- No skipped or deleted tests without a reason in the commit message
- No secrets in source
- This file is not weakened to make a change pass

Garura's floor guard, run by /build-work after each task and by /review-work on the whole change,
looks for the five weakening moves.

## Enforced
| Dimension | Rule | Checked by | Runs at |
|-----------|------|------------|---------|
| Types | zero type errors | `<command>` | every edit |
| Coverage | changed lines at least 80% covered | `<command>` | task end, CI |
| Dependencies | nothing at high or above | `<command>` | CI |

## Measured, not yet enforced
| Metric | Today | Direction |
|--------|-------|-----------|
| Project coverage | 62.4% | must not fall |

## Exceptions
| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|
```

Every Enforced row names the command that gives the verdict. A number with no command is a wish, not
a constraint. Every number carries its reason, in the row or beside it: a threshold with no reason
is deleted by the next person it blocks. The project's `CLAUDE.md` or `AGENTS.md` gets one line:
"Read CONSTRAINTS.md before writing code. Do not weaken it to make a change pass."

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
| Coverage of changed lines | at least 80% | forces a test, still allows a config line |
| Project coverage | today's value, must not fall | needs no argument to adopt |
| Mutation score, if used | at least 60% to start | typical for a suite never mutated; 80% is mature |
| Dependency vulnerabilities | nothing at high or above | lower levels are mostly noise |
| Page largest contentful paint | at most 2.5 s | the published "good" threshold |
| Page layout shift | at most 0.1 | the same |
| Accessibility | zero critical or serious violations | moderate and minor are often debatable |
| Exception lifetime | 90 days | long enough to plan the fix, short enough to remember |
| Ratchet tolerance | 0.5% | absorbs drift when an unrelated file moves the number |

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

Check the diff, not the whole repo: coverage of changed lines is a number the change can move. A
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
`CONSTRAINTS.md` at each checkpoint and once more before the run ends. Place each check by what it
costs, as the table says; a check that costs minutes does not run after every small task.

Before calling a row enforced, run its command against a known violation and a clean control: the
violation fails, the control passes, and a scanner error also fails.

## The five weakening moves

An agent that hits a red check takes the cheapest road to green. At review, compare the diff with
the branch point and look for:

1. **The threshold moved** — a budget lowered, a severity dropped, a check taken out of a stage.
2. **A test got easier** — a skip added, a test file deleted, assertions removed from a test that
   stayed.
3. **A checker was silenced** — a new suppression comment, including ones that hide code from
   coverage, hide a surviving mutant, or hide a security finding.
4. **Work is unfinished** — a stub that throws, an empty `catch` that hides a failure, a TODO where
   the code should be.
5. **An exception appeared** — a new Exceptions row no one discussed.

Tightening the bar is silent; loosening it is loud. Garura's floor guard reads the diff against the
merge base plus untracked files, and exits 0 when clean, 1 on a violation (block), 2 when it cannot run
(no merge base, not a git repo). Never let a 2 read as a 0. `CONSTRAINTS.md` changed in the same
commit as the feature that was failing is a Critical finding.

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
