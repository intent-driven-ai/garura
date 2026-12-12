# lint-components

The component linter checks every command, skill and agent against the rules of the
[command standard](../../standards/command-standard.md) that a machine can check. A change lands
only when it reports 0 errors.

## Run it

From the repository root (run from its own folder, it finds nothing and reports 0 errors):

```bash
node core/tools/lint-components/index.js --target core/components
```

In a project where Garura is installed:

```bash
node .garura/core/tools/lint-components/index.js --layout installed --target .claude --naming <naming.yaml>
```

The installed layout needs `--naming` with the path of `naming.yaml` (fetched through the context
tool); without it the naming rules are skipped and a note says so.

| Flag | Default | What it does |
|------|---------|--------------|
| `--target <path>` | `core/components` | The folder to check |
| `--layout <source\|installed>` | `source` | Whether the folder is Garura's source or an installed `.claude/` |
| `--naming <path>` | the source's `naming.yaml` | The naming rules to check against |
| `--output <json\|text>` | `json` | The report's format |

## What it checks

| Rule file | What fails |
|-----------|------------|
| `structural.js` | A command, skill or agent whose front matter or folder shape is wrong |
| `command.js` | A command with no `reference/ice.md` (or one without Intent, Context, Expectation or a `Scenario:` line); a command over 150 lines, a skill over 250, an agent over 120 (an `ice.md` over 60 is a warning); a command with scripts but no test; an agent with no **Never receives** list |
| `naming.js` | A name that breaks `naming.yaml`: its shape, a reserved built-in name, a shortened word, a verb not owned by a role |
| `semantic.js` | A command or skill that names a skill or agent that does not exist |
| `asking-a-person.js` | A command that asks the person and does not point to `_shared/asking-a-person.md` |
| `context-reading.js` | An agent or skill that uses the context tool without pointing to its guide, or that pastes the tool's steps |
| `installed-paths.js` | A part that names Garura's source, a context folder or Garura's `docs/`; the admin tools and dev tests are exempt |
| `adapted.js` | A file that names agent-skills and does not start with its `Adapted from ...` line |

Each finding is one entry with its file, line, rule id, severity and message; the summary counts
errors, warnings and notes.

## Its own tests

```bash
cd core/tools/lint-components
npm install
npm test
```
