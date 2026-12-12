---
id: review/harness
title: "Reviewing harness code (commands, skills, agents, grounding)"
conditions:
  recognises: "the PR changes the Markdown-defined 'code' of the agentic system"
  signals: ["core/components/commands/**", "core/components/skills/**", "core/components/agents/**", "core/grounding/**", ".claude/skills/**", ".claude/agents/**", "AGENTS.md scaffolding"]
provenance: "seeded:#443; rewritten for commands:#1084"
---

# Reviewing harness code (commands, skills, agents, grounding)

## Topic
How to review the framework's own "code": the commands, skills, agents and grounding written as
Markdown, with the scripts beside them. This is the central category.

## Recognise
The diff changes a command (`SKILL.md` and its `reference/ice.md`), a skill, an agent persona, or
grounding under `core/components/**`, or an installed copy of one. These files are the system's
behaviour, so they get the deepest treatment.

## Treatment
- **Reviewer:** a person (the design) and the tool (conformance).
- **Layers:** Layer 1 **and** Layer 2.
- **Linter (Layer 1):** structural conformance, with the installed tools only, on the changed
  parts where they sit in the repository under review:
  - When the PR changes `core/components/` (the repository holds Garura's source):
    `node .garura/core/tools/lint-components/index.js --layout source --target core/components`
  - Otherwise, the installed layout:
    `node .garura/core/tools/lint-components/index.js --layout installed --target .claude`
  - For each changed command, its check script, which confirms every scenario in `ice.md` is
    covered by a step and a test (command standard, rule 1).
  - Only a violation whose file is in the PR's changed paths is a finding. Count the others and
    record the count as "there before".
  - When a tool is not installed, record `not installed` for that check. When a tool crashes,
    record `did not run: <first error line>`. Neither is a pass, and the review goes on.
- **Design-grounding (Layer 2):** **yes.** Rebuild the harness design principles from
  **committed** sources — `docs/standards/command-standard.md`, `docs/adr/**`, the rules under
  `context/standards/rules/**` (for example user-facing-voice, builder-isolation, naming), and the
  glossary — never from the branch's own new prose. Then check each changed command, skill and
  agent against them.
- **Rubric:**
  - A command says when and in what order; a skill holds how; an agent works apart only where
    something must stay unseen, and has a "Never receives" list the command honours.
  - A change to what a command guarantees is made in its `ice.md` and its `SKILL.md` in the same
    commit.
  - Mechanical work is a script with a test; judgment is a model.
  - Agents and skills read context only through the context tool.
  - Sizes hold: a command at most 150 lines, its `ice.md` at most 60, a skill at most 250, an
    agent at most 120.
  - Adapted practice starts with its `Adapted from …` line and is listed in
    `THIRD_PARTY_NOTICES.md`.

## Rationale
A harness PR can agree with itself and still be wrong against the framework's design. The only way
to catch that is to ground the principles from committed sources first, then test conformance;
otherwise the branch grades its own homework.

## Provenance
seeded #443, adapted from the PR Review Approach spec (category C); rewritten for the commands
under #1084.
