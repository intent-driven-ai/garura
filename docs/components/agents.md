# Agents

An agent is a persona that works in a fresh context because something must stay unseen by it, or, for
one of them, so that what it reads stays out of everyone else's way. A
command starts an agent only for that reason: the reviewer must not see the author's reasoning,
the test writer must not see the code, the builder must not see the tests, and reviewers must not
see each other's findings (command standard, rule 3; ADR 074). The one other reason is the gathering of
context (rule 4; ADR 039, section 3): the gatherer searches many pages, and only the few it chose reach
the others. Everything else the command does itself.

Each agent file, in `core/components/agents/<domain>-<role>.md`, holds:

- its front matter: `name`, `domain`, `role`, `description`, `model` and `tools`;
- **You receive** — what the command hands it;
- **Never receives** — what the command must never hand it. When one of these reaches the agent,
  it says so in one line and does not use it;
- **How you work** — its practice, often from a worker skill, and from the practice pages its brief lists;
- the JSON or files it returns.

An agent never starts another agent, never asks the person anything, and never decides the
command's next step. It is at most 120 lines. The model in its front matter is a default; the
command passes the model named under `models:` in the config, and the test writer and the builder
never run on the same model.

## The agents

| Agent | What it does | Used by | Never receives |
|-------|--------------|---------|----------------|
| `context-gatherer` | Chooses, from the command's list, the practice pages this work needs, and has them copied into the run's folder beside the ones a script already put there; runs on a small, fast model because it only searches and matches | every command that still lists its pages; not `design-tech`, `build-work` and `fix-work`, whose roles ask for what they must know | the hidden eval, the author's reasoning, run records, other agents' briefs and answers |
| `tech-lead` | Decides how a product is built and writes the technical design, the quality bar and the decision records; after work merged, finds what it can teach the project that the project's context does not say yet, and drafts it | `design-tech`, `learn-work` | the hidden eval, run records, the conversation, other agents' briefs and answers |
| `fresh-eyes-reviewer` | Reviews written work (the product model, the UX, the design, the task plan) against its sources and lists only what is wrong, with file and line; doubts the approach to risky work before its code is written | `specify-product`, `design-ux`, `design-tech`, `shape-work`, `build-work`, `fix-work` | the author's reasoning, notes, commit messages or claim that the work is done or right; other findings; any hidden eval |
| `defect-analyst` | Finds the cause of a reported defect (reproduce, locate, reduce, trace), names the feature and line it breaks and the scope of the fix, finds the commit and the issue it came from, writes the analysis a person approves, from which a script cuts the parts of the test writer and the builder, and for a risky fix the approach | `fix-work` | the hidden eval, run records, other agents' briefs and answers, the conversation, the test and the fix |
| `test-engineer` | Writes the failing tests for one task, or the test that proves a defect, before any code, and shows each fails for the right reason | `build-work`, `fix-work` | the builder's plan or code, the cause and scope of a defect, the fix, the hidden eval, other tasks' unmerged tests |
| `code-builder` | Writes the code for one task, or the smallest fix, in small increments, from the task, the feature pages, the design and the check result in plain words; the approach and the page of a risky task; at `checks.test-writer` `same`, the failing tests first and then the code (job `tests-and-code`) | `build-work`, `fix-work` | the test files, their code or paths (except in job `tests-and-code`), the test writer's notes, the hidden eval |
| `code-reviewer` | Reviews a change on five questions (correctness, readability, architecture, security, performance), tests first, and labels each finding Critical, Required, Optional or Nit | `review-work` | other reviewers' findings, commit messages, run records, the self-review, the pull request's text, the hidden eval |
| `security-auditor` | Looks for problems a real attacker could use, in a change or a running product, ranked by severity | `review-work`, `validate-work` | other findings, the author's reasoning, the hidden eval |
| `coverage-reviewer` | Says for each criterion and "Must never" line the change claims whether a test really checks it, and names the missing tests | `review-work` | other findings, the author's reasoning, the hidden eval |
| `performance-auditor` | Measures speed and weight against the numbers in `<arch>/CONSTRAINTS.md`, with only the tools it names, for web pages, API responses, start-up and batch jobs; writes "not measured" where no tool ran | `validate-work` | other findings, the builder's reasoning, the hidden eval |
| `accessibility-auditor` | Checks a built interface against WCAG 2.2 AA, with a tool report or by reading the source, and ranks each fault by who it stops | `validate-work` | other findings, the builder's reasoning, the hidden eval |

## Adding or changing an agent

1. Add one only when a command needs a context that must not see something. Work that needs no
   such wall belongs in the command or a skill.
2. Name it `<domain>-<role>`, ending in a role noun (`naming.md`).
3. Write its **Never receives** list first; the linter fails an agent without one.
4. Update the command that starts it so it passes nothing on that list, and run the linter.
