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
| `author-product-spec` | The product model under `product/`: sources, business intents, domains, capabilities with Actions tables, feature pages with Intent, Context and Expectation, `DATA.md`, assumptions, questions and `_index.yaml`, every rule traced or labelled | `specify-product` |
| `propose-intent-options` | For a raw idea: a "How might we" statement and 5 to 8 variations, then 2 or 3 directions, then a one-pager | `specify-product` (refine mode) |
| `author-ux-design` | The flows, each screen's four states, the design-system page and the accessibility floor; or the one page that says there is no screen | `design-ux` |
| `author-tech-design` | `design/DESIGN.md`: stack with sources, structure, storage, one interface per action, error codes, retries, tests, what someone running it will ask and what answers it, and risks | `design-tech` |
| `author-quality-floor` | `CONSTRAINTS.md`, after detecting what the repository already has | `design-tech` |
| `author-decision` | One ADR from the ADR template, always as proposed; its `scripts/adr.py` numbers, lints, accepts, adds forward pointers and rebuilds the index | `design-tech`, `learn-work` |
| `author-task-plan` | `tasks/plan.md` and `tasks/todo.md`: small vertical tasks, riskiest first, checkpoints, every criterion covered | `shape-work` |
| `author-hidden-eval` | One hidden eval file per planned feature, each step a sentence of the step library | `shape-work` |
| `author-failing-tests` | The tests for one task (task mode) or for one defect (defect mode), each seen to fail for the right reason; or the missing test of code that is right (guard mode), which a script proves by breaking the line it guards in a copy | `test-engineer`, for `build-work` and `fix-work` |
| `author-code` | The code for one task (build mode), a simplification that changes no behaviour (tidy mode), or the smallest fix (fix mode) | `code-builder`, for `build-work` and `fix-work` |
| `author-defect-analysis` | The root cause of a defect: reproduced, located, reduced and traced, with the feature and criterion it breaks and the files a fix may change, in two parts for two readers | `fix-work` |
| `author-lessons` | The lessons of merged work, each "When X, do Y, because Z" with its evidence, sorted into context, an ADR or the changelog | `learn-work` |

## Review skills

| Skill | What it does | Used by |
|-------|--------------|---------|
| `assess-pr` | The author's self-review checklist for the pull request body; it informs people and never decides the verdict | `review-work` |
| `check-pr-quality` | A script scan of the diff against the PR severity taxonomy; a keyword in prose is never a code defect | `review-work` |

## Git and tracker skills

| Skill | What it does | Used by |
|-------|--------------|---------|
| `commit-files` | Stages exactly the files of each group the command decided and makes one conventional commit per group; never `git add -A`, never pushes | `build-work`, `fix-work`, `review-work`, `merge-work`, `validate-work`, `learn-work` |
| `cut-branch` | Cuts one branch for an issue, optionally in its own worktree; never force-pushes or moves an existing branch | `shape-work`, `fix-work` |
| `open-pr` | Pushes the branch and opens its one pull request, or updates the open one | `review-work` |
| `merge-pr` | Merges a pull request its caller already found ready, recovers from a host error, and cleans up the branch | available to commands; `merge-work` does the same through its own script |
| `track-issue` | Reads, finds, creates, comments on, edits or closes one issue, in one shape on GitHub and GitLab | available to commands; most call the shared tracker client directly |
| `platform-adapter` | The map from each code-host verb to its `gh` or `glab` command, and how to run a verb through the shared tracker client | a lookup for scripts and commands |

## Shared file

`skills/_shared/asking-a-person.md` is the rule for how a command shows a question to a person: an
opening of two or three sentences, then each question with a proposed answer and what it rests on.
The install lays it at `.claude/skills/_shared/asking-a-person.md`. It is not context.

## Adding or changing a skill

1. Name it `<verb>-<object>` with a skill verb (`naming.md`).
2. Keep it to the practice; the order of steps and the questions to the person belong in the
   command.
3. Give each script a test, and run the linter from the repository root.
