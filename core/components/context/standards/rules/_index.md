# Rules

One file per rule. Each is the single source for how a kind of file or a piece of work must be
done; commands and skills point to these files instead of repeating the rule in their own text.
Agents and skills read them through the context tool when they need to know: **"What rules must
this follow?"**

## Contents

### Naming

| Path | Description | Consumers |
|------|-------------|-----------|
| `naming.md` | How commands, skills and agents are named: verb first, one meaning per verb, five roles own the command verbs, never exactly a tool's built-in command (ADR 046, ADR 066, ADR 073) | every author of a harness part |
| `naming.yaml` | The machine half: the verbs with their meanings, the short words allowed, the reserved built-in names (with `ship`) | `core/tools/lint-components` |
| `rename-map.yaml` | Every old name and its new name; a name mapped to `null` was removed with no successor, including everything ADR 072 removed | `install-garura` |

### Asking, deciding and showing

| Path | Description | Consumers |
|------|-------------|-----------|
| `user-questions.md` | When a command asks a person (once, all together; interview mode only for thin input), the "want versus should want" check, an explicit yes and what is not one, and the questions file kept in the issue's short-term context | every command that shows a person an inference |
| `no-unbacked-recommendation.md` | The cardinal rule: a recommendation names its source or is left blank, never filled with a default, and the gaps are counted | every command that recommends, proposes an answer or posts a verdict |
| `resolution.md` | Decision traces: the context tiers and their order, what a decision records, what happens when no tier answers, what never backs a decision | every command, skill and agent |
| `user-facing-voice.md` | How the system talks to a person: lead with the product and the outcome; paths and names in an appendix | every reply to a person |

### Building and checking work

| Path | Description | Consumers |
|------|-------------|-----------|
| `feature-page.md` | What a good feature page holds: Intent, Context, Expectation with acceptance criteria and "Must never" lines, trace or label (ADR 075) | `specify-product`, `design-tech`, `shape-work`, reviewers |
| `builder-isolation.md` | Who sees what: the test writer never sees the code, the builder never sees the tests or the hidden eval, a fresh-eyes reviewer never sees the reasoning; limit versus fails-if | `build-work`, `fix-work`, `review-work`, `validate-work`, every agent with a "Never receives" list |
| `eval-format.md` | The hidden eval: one file per feature, steps from a step library, exact results, no score, a fixed yardstick | the command that writes the hidden eval, `validate-work` |
| `concurrent-fanout.md` | The one allowed concurrency: independent read-only sub-tasks run at once, then wait for all | `review-work`, `validate-work` |
| `task-sizing.md` | XS to XL, when to split, vertical slices, riskiest first, about one task per feature, a checkpoint every 3 tasks, never overwrite an open plan, the task template (adapted from agent-skills) | `shape-work` |
| `test-first.md` | Red first (a test passing on its first run is a red flag), Prove-It for bugs, the 80/15/5 split, test outcomes not calls, real before fake before stub before mock, find the project's test command (adapted from agent-skills) | `build-work`, `fix-work`, `review-work` |
| `increments.md` | Simplest first, NOTICED BUT NOT TOUCHING, one thing at a time, always compiles, each increment revertable, a red flag past about 100 lines untested (adapted from agent-skills) | `build-work`, `fix-work` |
| `quality-floor.md` | `CONSTRAINTS.md`: Floor, Enforced, Measured and Exceptions with owner and expiry; detect before asking; defaults; the five weakening moves; at least one outside check; ratchets (adapted from agent-skills) | `design-tech`, `build-work`, `fix-work`, `review-work`, `validate-work` |

### Git, commits and pull requests

| Path | Description | Consumers |
|------|-------------|-----------|
| `commits.md` | Commit types, the conventional format, subject and body rules, scope, large files, secrets | `assess-pr`, `commit-files`, `build-work`, `fix-work` |
| `git.md` | Branch names (`feature/<issue>-<slug>` off `main`, one per issue) and how a branch pattern changes check priorities | `cut-branch`, `shape-work`, `merge-work` |
| `pr.md` | The PR severity taxonomy: each standard ID (SEC, ARCH, BE, CODE, FE, TEST, DOC, OPS, PERF, DATA, DEBT) mapped to P1–P4 with exact path and grep rules, no model judgment | `check-pr-quality`, `assess-pr`, `review-work` |
| `self-review.md` | The base scope-and-quality checklist a change runs before it is raised; a project may override it | `review-work`, `assess-pr` |

Files marked "adapted from agent-skills" start with their `Adapted from
addyosmani/agent-skills@57d90c8 …` line and are listed in `THIRD_PARTY_NOTICES.md`.

## When to add here

A file belongs in `rules/` when:

- it says how a kind of file or a piece of work must be done;
- at least one command, skill or check follows it;
- it is the single source for that rule, not a copy of a skill's text.

It does not belong here when it is an output template (`templates/`), a YAML contract (`schemas/`),
or something the code itself already settles.
