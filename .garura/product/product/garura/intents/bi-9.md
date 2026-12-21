# A builder takes one small task at a time

**Outcome:** Before any code is written, the features a person wants to work on have one issue, its own branch and a plan of small, ordered tasks, each delivering one path a person or a test can see, so a builder takes them one at a time and every promised line of the model is built by some task; the design is used while building, never turned into the issue [1] [2] [8].
**Why:** The model and the design say what to build and how, never in what order or in what pieces; a builder who gets one large piece of work builds it in one go and leaves lines of the model behind [1] [3].
**Asked by:** a tech lead or a developer [4]
**Proof it is met:**
- Every live acceptance criterion and "Must never" line of the planned features is covered by a task, no task is larger than one focused session, and the check refuses a plan where either fails [5] [6].
**Must not:** change the product model, the screens or the design, write code, or overwrite an open plan of other work [7].
**Stage:** confirmed - 2026-12-21
**Source:** [1], [2], [3], [4], [5], [6], [7], [8]

## Sources
- Checked against: garura 2c76a8c12f72305da4a7c860f47f53089bc6295c
- [1] document: garura:core/components/commands/shape-work/reference/ice.md:5-6
- [2] code: garura:core/components/commands/shape-work/SKILL.md:1-6
- [3] document: garura:core/components/commands/shape-work/reference/ice.md:13
- [4] document: garura:core/components/commands/shape-work/reference/ice.md:29
- [5] code: garura:core/components/commands/shape-work/scripts/check_task_plan.py:267-316
- [6] test: garura:core/components/commands/shape-work/scripts/test_check_task_plan.py:297-345
- [7] document: garura:core/components/commands/shape-work/reference/ice.md:12-14
- [8] document: answers-c4-2026-12-16.md:1
