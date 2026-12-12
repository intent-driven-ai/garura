# Third-Party Notices

Garura is licensed under the GNU General Public License, version 3 (`LICENSE`). Some of its files
are adapted from the third-party work below, which is under its own licence. Each adapted file
starts with a line naming its source:

`Adapted from addyosmani/agent-skills@57d90c8 <path> (MIT)`

## addyosmani/agent-skills

- **Source:** https://github.com/addyosmani/agent-skills
- **Commit:** `57d90c8`
- **Licence:** MIT (full text below)
- **How it is used:** engineering practice (rules and checklists) is rewritten in Garura's words and
  kept as context (ADR 077). Nothing is copied whole. A later commit of the source is adopted only
  by a change that names it.

### Files adapted from it

| Garura file | Adapted from (path in addyosmani/agent-skills) |
|-------------|-----------------------------------------------|
| `core/components/context/knowledge/architecture/interface-contracts.md` | `skills/api-and-interface-design/SKILL.md` |
| `core/components/context/knowledge/technology/source-grounding.md` | `skills/source-driven-development/SKILL.md` |
| `core/components/context/standards/rules/quality-floor.md` | `skills/constraint-driven-development/SKILL.md`, `skills/constraint-driven-development/references/floor-guard.md` |
| `core/components/context/standards/rules/test-first.md` | `skills/test-driven-development/SKILL.md` |
| `core/components/context/standards/rules/increments.md` | `skills/incremental-implementation/SKILL.md` |
| `core/components/context/standards/rules/task-sizing.md` | `skills/planning-and-task-breakdown/SKILL.md` |
| `core/components/context/standards/rules/user-questions.md` (the "want versus should want" and explicit-yes sections only) | `skills/interview-me/SKILL.md` |
| `core/components/context/knowledge/review/code-review.md` | `skills/code-review-and-quality/SKILL.md`, `agents/code-reviewer.md` |
| `core/components/context/knowledge/review/simplification.md` | `skills/code-simplification/SKILL.md` |
| `core/components/context/knowledge/review/doubt-review.md` | `skills/doubt-driven-development/SKILL.md` |
| `core/components/context/knowledge/review/debugging.md` | `skills/debugging-and-error-recovery/SKILL.md`, `skills/test-driven-development/SKILL.md` |
| `core/components/context/knowledge/review/security.md` | `skills/security-and-hardening/SKILL.md`, `references/security-checklist.md`, `agents/security-auditor.md` |
| `core/components/context/knowledge/review/performance.md` | `skills/performance-optimization/SKILL.md`, `references/performance-checklist.md`, `agents/web-performance-auditor.md` |
| `core/components/context/knowledge/review/accessibility.md` | `skills/accessibility-engineering/SKILL.md`, `references/accessibility-checklist.md`, `agents/accessibility-auditor.md` |
| `core/components/context/knowledge/review/observability.md` | `skills/observability-and-instrumentation/SKILL.md`, `references/observability-checklist.md` |
| `core/components/agents/fresh-eyes-reviewer.md` | `skills/doubt-driven-development/SKILL.md` |
| `core/components/commands/specify-product/SKILL.md` | `.claude/commands/spec.md`, `skills/interview-me/SKILL.md`, `skills/idea-refine/SKILL.md` |
| `core/components/skills/author-decision/SKILL.md` | `skills/documentation-and-adrs/SKILL.md` |
| `core/components/skills/author-product-spec/SKILL.md` | `skills/spec-driven-development/SKILL.md` |
| `core/components/skills/author-quality-floor/SKILL.md` | `skills/constraint-driven-development/SKILL.md`, `skills/constraint-driven-development/references/floor-guard.md`, `.claude/commands/constraints.md` |
| `core/components/skills/author-tech-design/SKILL.md` | `skills/api-and-interface-design/SKILL.md`, `skills/source-driven-development/SKILL.md` |
| `core/components/skills/author-ux-design/SKILL.md` | `skills/frontend-ui-engineering/SKILL.md`, `skills/accessibility-engineering/SKILL.md`, `references/accessibility-checklist.md` |
| `core/components/skills/propose-intent-options/SKILL.md` | `skills/idea-refine/SKILL.md` |
| `core/components/agents/accessibility-auditor.md` | `agents/accessibility-auditor.md`, `skills/accessibility-engineering/SKILL.md` |
| `core/components/agents/code-builder.md` | `skills/incremental-implementation/SKILL.md` |
| `core/components/agents/performance-auditor.md` | `agents/web-performance-auditor.md`, `skills/performance-optimization/SKILL.md` |
| `core/components/agents/security-auditor.md` | `agents/security-auditor.md` |
| `core/components/agents/test-engineer.md` | `agents/test-engineer.md` |
| `core/components/commands/build-work/SKILL.md` | `.claude/commands/build.md`, `skills/incremental-implementation/SKILL.md`, `skills/test-driven-development/SKILL.md`, `skills/code-simplification/SKILL.md` |
| `core/components/commands/fix-work/SKILL.md` | `.claude/commands/test.md`, `skills/debugging-and-error-recovery/SKILL.md`, `skills/test-driven-development/SKILL.md` |
| `core/components/commands/shape-work/SKILL.md` | `.claude/commands/plan.md`, `skills/planning-and-task-breakdown/SKILL.md` |
| `core/components/commands/validate-work/SKILL.md` | `.claude/commands/test.md`, `.claude/commands/webperf.md`, `.claude/commands/a11y.md`, `skills/security-and-hardening/SKILL.md` |
| `core/components/skills/author-code/SKILL.md` | `skills/incremental-implementation/SKILL.md`, `skills/code-simplification/SKILL.md` |
| `core/components/skills/author-defect-analysis/SKILL.md` | `skills/debugging-and-error-recovery/SKILL.md`, `skills/test-driven-development/SKILL.md` |
| `core/components/skills/author-failing-tests/SKILL.md` | `skills/test-driven-development/SKILL.md` |
| `core/components/skills/author-hidden-eval/SKILL.md` | `skills/spec-driven-development/SKILL.md`, `skills/test-driven-development/SKILL.md` |
| `core/components/skills/author-task-plan/SKILL.md` | `skills/planning-and-task-breakdown/SKILL.md` |
| `core/components/agents/code-reviewer.md` | `agents/code-reviewer.md`, `skills/code-review-and-quality/SKILL.md` |
| `core/components/agents/coverage-reviewer.md` | `agents/test-engineer.md` |
| `core/components/commands/learn-work/SKILL.md` | `skills/documentation-and-adrs/SKILL.md`, `skills/shipping-and-launch/SKILL.md` |
| `core/components/commands/merge-work/SKILL.md` | `skills/git-workflow-and-versioning/SKILL.md`, `.claude/commands/ship.md` |
| `core/components/commands/review-work/SKILL.md` | `.claude/commands/review.md`, `.claude/commands/ship.md`, `skills/code-review-and-quality/SKILL.md` |
| `core/components/skills/author-lessons/SKILL.md` | `skills/documentation-and-adrs/SKILL.md` |

When a command, skill or agent is adapted from this work, its file carries the same line and is
added to this table in the same commit.

### Licence text

```
MIT License

Copyright (c) 2025 Addy Osmani

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
