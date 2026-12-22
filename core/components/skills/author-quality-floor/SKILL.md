---
name: author-quality-floor
description: 'Write the project''s quality bar as CONSTRAINTS.md in the architecture folder, with numbers a machine checks: it detects what the repository already has (stack, test runner and command, linters, coverage today, CI, agent harness) before it proposes anything; writes the Floor, the Enforced table (each row with its rule, a real tool, the exact command that gives the verdict and where it runs), the Measured-not-yet-enforced table (today''s value and its direction) and the Exceptions table (owner and expiry), with a reason beside every number and at least one outside check; lists the five weakening moves that review guards against; and hands back at most four questions, each with its guess and a default, so they are asked once. Reads an existing CONSTRAINTS.md and leaves it alone unless asked to change it. Never asks a person and never installs a tool.'
user-invocable: false
model: opus
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---
# author-quality-floor

Agents write more code than a person reads, so "good enough to ship" has to live in checks
that run near the work, with numbers someone chose. This skill writes that bar down once, in
`<arch>/CONSTRAINTS.md`, where `build-work`, `fix-work`, `review-work` and
`validate-work` read it. It never asks a person: it hands its questions back.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `detected` | yes | What a script found in the repository: dependency files, test command, linters, CI |
| `stack` | yes | The design's stack and test command |
| `has_url` | yes | Whether the product will have a running address to test (a web app does; a library or command-line tool does not) |
| `answers` | no | The person's answers to the questions of an earlier pass, by question number |
| `change` | no | True when the person asked to change an existing `<arch>/CONSTRAINTS.md` |

## Process

### 1. Start from what you know

This skill says how the bar is written. What you were given to know about a quality bar holds the defaults with their reasons,
where each check runs, the moves that weaken a bar, and how a ratchet and an exception work: use its numbers and its
reasons, and where it differs from this skill it goes first. When you were given nothing on it, go on with what this skill
says, and name it under `notes`.

### 2. An existing bar wins

When `<arch>/CONSTRAINTS.md` exists and `change` is not true, read it, follow it, and return with no
questions. Never rewrite a bar nobody asked to change.

### 3. Detect before asking

Never ask what can be read. From `detected` and the repository, find the language and stack, the
test runner and its command, the linters and their config files, today's coverage (from an
existing report, or one run of the test command when the project has code and the run is
quick), the CI files and the agent harness. Write what you found in two lines, for
example:

```
Found: TypeScript 5.6 and Node 22 (package.json), Vitest with `npm test`, ESLint config, GitHub Actions CI.
Coverage today: 62.4% of lines (coverage/coverage-summary.json); no security scanner yet.
```

### 4. Draft the four questions, each with a guess and a default

Ask only what is still open after step 3, and never more than these four:

1. **Which dimensions beyond the floor are enforced:** coverage of new code, security scanning,
   performance budgets, accessibility, architecture boundaries? Guess from the product (a form
   that takes input from people needs security scanning). Default: coverage and security. Say
   what each costs: performance and accessibility need a running address; boundaries need a
   rules file.
2. **When a check fails mid-task, does it block or warn?** Default: block on the floor, warn on
   the rest for the first two weeks.
3. **Are there target numbers, or are today's values measured and held?** Default: measure and
   hold (a ratchet).
4. **What is the slowest check tolerated before work is handed back?** Default: about 90 seconds
   at task end, no limit in CI.

Drop a question whose answer the repository or the product already gives. "I do not know" is a
full answer: the default applies, recorded as an assumption. Write the file with the defaults
now; when `answers` arrive, apply them and write it again.

### 5. Pick a real tool for each dimension

Use the tool the ecosystem already uses, and the project's own config when it has one; never a
checker written from scratch. For example: the type checker (`tsc --noEmit`, `mypy .`), the
existing linter (`eslint .`, `biome check`, `ruff check`), the test runner's coverage
(`vitest run --coverage`, `pytest --cov`), Semgrep for code scanning, gitleaks with `--redact`
for secrets, on the branch's commits only (it must report the rule and the place, never the secret), osv-scanner for
dependencies, axe-core for accessibility, Lighthouse for page speed, size-limit for bundles,
dependency-cruiser for boundaries, Stryker for assertion quality. Accessibility and performance
need a running address: if `has_url` is false, say so and leave the dimension out; never make up a check that cannot run.

Keep at least one outside check in the Enforced table (an accessibility engine, a vulnerability
database, a real browser's measurements): a bar made only of the project's own tests is
circular.

### 6. Place each check by its cost and the depth

The tests and the floor guard run per task, and the build at every checkpoint, at every depth. Each other check runs
at the moment its kind and the depth give it:

| What | light | standard | deep |
|---|---|---|---|
| types, lint, secrets, on the change | run end | checkpoint | every task |
| security scan, coverage of new code | run end | checkpoint | every task |
| against a running build (accessibility, performance) | CI | CI | every task |

Write the moment in the row's "Runs at" cell, one per depth, from `every task`, `checkpoint`, `run end`, `review` and
`CI`: `light: run end; standard: checkpoint; deep: every task`. A cell with no depth labels (`CI`) holds at every
depth. /build-work runs a row only when its moment is due, and leaves a `review` or `CI` row out and names it.

```markdown
| Secrets | none in the change | a leaked key costs a rotation | `gitleaks git --log-opts="<base>..HEAD" --redact` | light: run end; standard: checkpoint; deep: every task |
| Accessibility | 0 serious axe findings | WCAG 2.2 AA | `npx pa11y-ci` | CI |
```

Scope every outside check to the change since the base branch, never to the whole history. Write
each command so it reads only the branch's work: for a secret scanner, the branch's commits
(`gitleaks git --log-opts="<base>..HEAD" --redact`), never `gitleaks git .`. A check
flags a row that scans the whole history. A slow check in the edit loop gets switched off,
and a switched-off gate is worse than none.

### 7. Write <arch>/CONSTRAINTS.md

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
looks for the five weakening moves: a threshold moved down; a test made easier
(a skip, a deleted test, assertions removed); a checker silenced (a new suppression, including
ones that hide code from coverage or a security finding); unfinished work (a stub, an empty
catch, a TODO where code belongs); a new exception nobody discussed. Tightening the bar is
silent; loosening it is loud.

## Enforced
| Dimension | Rule | Why this number | Checked by | Runs at |
|-----------|------|-----------------|------------|---------|

## Measured, not yet enforced
| Metric | Today | Direction |
|--------|-------|-----------|

## Exceptions
| ID | Rule | Path | Reason | Owner | Expires |
|----|------|------|--------|-------|---------|

## To set up
- <tool>: `<install command>`; prove it before it bites: a known violation fails, a clean control passes
```

Rules for the content:

- Every Enforced row names the exact command that gives the verdict, in backticks. A number with
  no command is a wish: move it to Measured or drop it.
- Name the guard only as the Floor section above does: "Garura's floor guard, run by /build-work
  after each task and by /review-work on the whole change". Never give it a file path or a script
  name, and never say it "is already here": it is part of Garura, and a person who reads the
  project's files cannot find it there.
- Every number carries its reason (from the defaults you were given, or the person's answer). A
  threshold with no reason is deleted by the next person it blocks.
- A target the code fails today becomes a ratchet: today's value in Measured, with its
  direction ("must not fall").
- Every exception has an ID, the rule, the path, the reason, an owner (a role, never a name) and
  an expiry date, 90 days by default and never more than a year.
- Never install a tool here. Each tool not yet in the project goes under `## To set up` with its
  install command; the first task of `shape-work` installs it and proves the row. For a tool
  already installed, run its command once on the current tree and record what it reports.

## Output

`<arch>/CONSTRAINTS.md`, and these to go on with:

```yaml
constraints: <arch>/CONSTRAINTS.md
found: [<the two lines of step 3>]
enforced: [{dimension: <name>, command: <command>, runs_at: {light: run end, standard: checkpoint, deep: every task},
           outside: true | false}]
to_set_up: [{tool: <name>, install: <command>}]
dropped: [{dimension: <name>, why: <for example no running address>}]
questions:                        # at most four
  - question: <one thing, in plain words>
    guess: <your best guess and what it rests on>
    default: <what applies if the person does not know>
```

## Constraints

- Never more than four questions, each with a guess and a default.
- Never weaken an existing `<arch>/CONSTRAINTS.md`, and never change it unless asked.
- Never ask a person anything; never install a tool; never write a secret's value anywhere.
