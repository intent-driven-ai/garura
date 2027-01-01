# Skills

A skill holds the practice for one piece of work, such as writing failing tests, cutting tasks or
writing an ADR. A person never types a skill (`user-invocable: false`); a command or an agent uses
it. A skill never asks the person anything: it hands its open questions back to the command, and
the command asks (command standard, "What a command is").

Each skill lives in `core/components/skills/<verb>-<object>/`: its `SKILL.md` (at most 250 lines)
and, when it has mechanical work, `scripts/` with a test for each script. A skill reads
Garura's rules and practice as the copies gathered for the run: the command gives it the folder as
`pages`, and it looks nowhere else. When a choice rests on a line of a page, the skill names the line in
`rests-on/<skill>.json`, and the run check records it; only a run with `evidence: full` asks for this.

## Writing skills

| Skill | What it writes | Used by |
|-------|----------------|---------|
| `author-product-spec` | The product model under `<product>`: business intents, domains, capabilities with Actions tables, feature pages with Intent, Context and Expectation, `DATA.md`, questions and `_index.yaml`, every rule traced to its source and nothing guessed, every title and page written with personas; and the short analysis of what was asked, from which a script makes the page a person approves | `specify-product` |
| `propose-intent-options` | For a raw idea: a "How might we" statement and 5 to 8 variations, then 2 or 3 directions, then a one-pager | `specify-product` (refine mode) |
| `author-ux-design` | The source of each flow, with each screen's four states and the accessibility floor, from which a script draws the pages; the page of screens drawn in text; the design-system page; or the one page that says there is no screen | `design-ux` |
| `author-tech-design` | `<arch>/DESIGN.md`: stack with sources, structure, storage, one interface per action, error codes, retries, tests, what someone running it will ask and what answers it, and risks | `design-tech` |
| `author-quality-floor` | `<arch>/CONSTRAINTS.md`, after detecting what the repository already has | `design-tech` |
| `author-decision` | One ADR from the ADR template, always as proposed; its `scripts/adr.py` numbers, lints, accepts, adds forward pointers, retires a record superseded in full and rebuilds the register | `design-tech`, `learn-work` |
| `author-task-plan` | `<specs>/plan.md` and `<specs>/todo.md`: small vertical tasks, riskiest first, checkpoints, every criterion covered | `shape-work` |
| `author-hidden-eval` | One hidden eval file per planned feature, each step a sentence of the step library | `shape-work` |
| `author-failing-tests` | The tests for one task (task mode) or for one defect (defect mode), each seen to fail for the right reason; or the missing test of code that is right (guard mode), which a script proves by breaking the line it guards in a copy | `test-engineer`, for `build-work` and `fix-work` |
| `author-code` | The code for one task (build mode), a simplification that changes no behaviour (tidy mode), or the smallest fix (fix mode) | `code-builder`, for `build-work` and `fix-work` |
| `author-change-analysis` | The analysis of a fix, with the root cause found first and only the parts the fix needs: the tests that will show it landed, where it came from, the approach and every assumption, and when needed the context, the intent and the blast radius. Scripts make the page a person approves, and the test writer's and the builder's part, from it | `defect-analyst`, for `fix-work` |
| `author-lessons` | The lessons of merged work that the project's context does not say yet, found by holding the files that were built against what it says: what the next builder here would get wrong untold, each "When X, do Y, because Z" with its evidence, the part of the project to use and the lines of code to follow, with three points for the person who approves it: the learning, why it is this kind and why the project should learn it; in the right one of six categories: on one of the five shelves of project context, or as the brief of an ADR. What the product does is no lesson | `learn-work` |

## Git and tracker skills

| Skill | What it does | Used by |
|-------|--------------|---------|
| `commit-files` | Stages exactly the files of each group the command decided and makes one conventional commit per group; never `git add -A`, never pushes | `build-work`, `fix-work`, `review-work`, `merge-work`, `validate-work`, `learn-work` |
| `cut-branch` | Cuts one branch for an issue, optionally in its own worktree; never force-pushes or moves an existing branch | `shape-work`, `fix-work` |
| `open-pr` | Pushes the branch and opens its one pull request, or updates the open one | `review-work` |

## Shared file

`skills/_shared/asking-a-person.md` is the rule for how a command shows a question to a person: an
opening of two or three sentences, then each question with a proposed answer and what it rests on.
The install lays it at `.claude/skills/_shared/asking-a-person.md`. It is not context.

## Adding or changing a skill

1. Name it `<verb>-<object>` with a skill verb (`naming.md`).
2. Keep it to the practice; the order of steps and the questions to the person belong in the
   command.
3. Give each script a test, and run the linter from the repository root.
