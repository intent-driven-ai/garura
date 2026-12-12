# Agents

An agent is a persona that works in a fresh context because something must stay unseen by it. A
command starts an agent only for that reason: the reviewer must not see the author's reasoning,
the test writer must not see the code, the builder must not see the tests, and reviewers must not
see each other's findings (command standard, rule 3; ADR 074). Everything else the command does
itself.

Each agent file, in `core/components/agents/<domain>-<role>.md`, holds:

- its front matter: `name`, `domain`, `role`, `description`, `model` and `tools`;
- **You receive** — what the command hands it;
- **Never receives** — what the command must never hand it. When one of these reaches the agent,
  it says so in one line and does not use it;
- **How you work** — its practice, often from a worker skill or a review shelf read through the
  context tool;
- the JSON or files it returns.

An agent never starts another agent, never asks the person anything, and never decides the
command's next step. It is at most 120 lines. The model in its front matter is a default; the
command passes the model named under `models:` in the config, and the test writer and the builder
never run on the same model.

## The eight agents

| Agent | What it does | Used by | Never receives |
|-------|--------------|---------|----------------|
| `fresh-eyes-reviewer` | Reviews written work (the product model, the UX, the design, the task plan) against its sources and lists only what is wrong, with file and line | `specify-product`, `design-ux`, `design-tech`, `shape-work` | the author's reasoning, notes or claim that the work is done; other findings; any hidden eval |
| `test-engineer` | Writes the failing tests for one task, or the test that proves a defect, before any code, and shows each fails for the right reason | `build-work`, `fix-work` | the builder's plan or code, the fix, the hidden eval, other tasks' unmerged tests |
| `code-builder` | Writes the code for one task, or the smallest fix, in small increments, from the task, the feature pages, the design and the check result in plain words | `build-work`, `fix-work` | the test files, their code or paths, the test writer's notes, the hidden eval |
| `code-reviewer` | Reviews a change on five axes (correctness, readability, architecture, security, performance), tests first, and labels each finding Critical, Required, Optional or Nit | `review-work` | other reviewers' findings, commit messages, run records, the self-review, the pull request's text, the hidden eval |
| `security-auditor` | Looks for problems a real attacker could use, in a change or a running product, ranked by severity | `review-work`, `validate-work` | other findings, the author's reasoning, the hidden eval |
| `coverage-reviewer` | Says for each criterion and "Must never" line the change claims whether a test really checks it, and names the missing tests | `review-work` | other findings, the author's reasoning, the hidden eval |
| `performance-auditor` | Measures speed and weight against the numbers in `CONSTRAINTS.md`, with only the tools it names, for web pages, API responses, start-up and batch jobs; writes "not measured" where no tool ran | `validate-work` | other findings, the builder's reasoning, the hidden eval |
| `accessibility-auditor` | Checks a built interface against WCAG 2.2 AA, with a tool report or by reading the source, and ranks each fault by who it stops | `validate-work` | other findings, the builder's reasoning, the hidden eval |

Several agents adapt practice from Addy Osmani's agent-skills; each such file starts with its
`Adapted from ...` line and is listed in `THIRD_PARTY_NOTICES.md`.

## Adding or changing an agent

1. Add one only when a command needs a context that must not see something. Work that needs no
   such wall belongs in the command or a skill.
2. Name it `<domain>-<role>`, ending in a role noun (`naming.md`).
3. Write its **Never receives** list first; the linter fails an agent without one.
4. Update the command that starts it so it passes nothing on that list, and run the linter.
