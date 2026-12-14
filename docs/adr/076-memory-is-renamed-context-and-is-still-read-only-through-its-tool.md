# ADR 076 — Memory Is Renamed Context, and Is Still Read Only Through Its Tool

**Status:** Accepted
**Date:** 2026-12-14
**Level:** framework
**Decided by:** the product owner, who accepted the proposal · **Decided in:** #1084 (rewrite of Garura into 11 commands)
**Amends:** ADR 035 — the word only: "memory", "the memory tool" and "a memory update" become "context", "the context tool" and "a context update"; the three tiers, the lookup order and the rule that agents read it only through the tool stand · ADR 038 — "the install brings no memory": it now brings a copy that is read only when Phoenix context cannot be reached (§4); and the word, in "the memory tool lives in the project" · ADR 039 — §3 and §6, the word only, in the tiers and their config paths · ADR 055 — §2, "memory is never read by a folder path" now reads "context"
**Affects:** `core/tools/memory/` (`memory.py`, `GUIDE.md`, `README.md` and its tests); the installed guide `.claude/rules/garura-memory.md`; `core/components/plays/install-garura/` (`scripts/memory_system.py`) and `uninstall-garura/`; `core/components/memory/` (the folder name); `core/config.yaml` (the memory keys, line 62 and the ontology note at lines 189–190); `docs/components/memory.md`; `docs/standards/harness-standard.md` (principle 9 and "The parts"); `CLAUDE.md` (Behavioral Rule 6)
**ICE impact:** none of substance — every command's ICE that names memory says context instead; what it may read and write does not change.
**Business intent check:** none — a word changes; no business intent and no kind changes.
**Related:** ADR 035, ADR 039, ADR 072, ADR 077, #1084

## Context

Garura calls the knowledge agents read "memory": three tiers (the issue's short-term memory, Garura memory, Phoenix memory), one tool that finds and updates it, and the rule that an agent reads it only through that tool (ADR 035, ADR 039).

In the coding tools Garura runs in, "memory" already means something else: Claude Code keeps its own memory files and has built-in `/memory` commands (both `memory` and `context` sit in `naming.yaml`'s `reserved` list as command names). What Garura means is the context an agent is given to decide from. The bake-off findings list "'Memory' becomes 'context'" among the changes (`docs/evals/bakeoff/findings-2026-12-12.md`, §4 "Change"), and the engineering practice adopted under ADR 077 goes into it.

## Decision

### 1. The word

"Memory" becomes "context" in the tool, its guide and the docs: the memory tool is the context tool, Garura memory is Garura context, Phoenix memory is Phoenix context, short-term memory is short-term context, and a memory update is a context update.

### 2. What stays

The three tiers, their lookup order, the rule that every write goes to the issue's short-term tier, the trace each decision keeps, and the rule that context is read only through the tool all stand as ADR 035 and ADR 039 set them. As ADR 039 §3 says, one agent of a run, the `context-gatherer`, and the commands' scripts call the tool; every skill and every other agent reads the copies in the issue's short-term context.

### 3. The global repository

The new pages were put into the separate repository that holds Phoenix context on 2026-12-13, on the product owner's word; its earlier state is the tag `garura-v3-memory`. A later promotion is still a person's act.

The repository and its folder on each machine still say "memory". They are renamed too: `phoenix-memory` becomes `phoenix-context`, and `~/.phoenix/core/memory` becomes `~/.phoenix/core/context`. What is left to rename is #1103 (Garura says context everywhere, and nothing still says memory). An older install keeps working.

### 4. The install brings a copy of the pages, for when Phoenix context cannot be reached

This changes ADR 038, which says that an install brings no memory. The global repository is private, so a person outside the organisation could not start one command. The install now lays the pages it was released with at `~/.garura/core/context`. The context tool reads them only when Phoenix context cannot be reached, or does not hold a page a command must have, and every run says where each page came from. Phoenix context wins whenever it holds the page.

## Consequences

### Positive

- The word no longer collides with the coding tool's own memory.
- The word says what the thing is for: the context an agent decides from.

### Negative / Risks

- Until a person promotes the change, Garura's repo says "context" and the global repository says "memory"; a reader moving between them meets both words.
- Old ADRs, run records and installed projects keep the old word.

## Alternatives Considered

- **Keep "memory"** — it collides with the coding tool's memory and says less about the use.
- **"Knowledge"** — it covers the knowledge shelves but not the standards, templates and short-term working files that the same tool serves.

## For the Person Who Accepts This

### "context" is a reserved command name

- **What and where:** `core/components/memory/standards/rules/naming.yaml`, the `reserved` list holds both `context` and `memory`.
- **What is wrong, or worth knowing:** the naming rule forbids a part named exactly `context`. The tool lives in `core/tools/`, which the naming linter does not check, so a tool folder `core/tools/context/` is allowed; a skill or command named `context` is not.
- **Why it matters:** a later author may try to make a `/context` command and hit the linter.
- **What this decision does:** names the tool `context` only as a folder under `core/tools/`; no command or skill takes the bare name.
- **What you decide:** nothing.

### Promotion to the global repository is owed

- **What and where:** the separate repository that holds Phoenix memory, and each machine's copy at `~/.phoenix/core/memory`.
- **What is wrong, or worth knowing:** the context tool downloads that repository on first use (ADR 038 §2); its paths still say `memory`.
- **Why it matters:** if the tool's new paths expect `context`, a fresh project finds no global tier until the promotion is made.
- **What this decision does:** the pages were promoted on 2026-12-13; the tool reads the old path until #1103 renames it.
- **What you decide:** nothing; settled on acceptance.

## Work This Creates

- Rename the tool, its guide, the install script, the config keys and the docs (task 3 of `tasks/todo.md`).
- A person promotes the rename to the global repository, later.

## References

- `docs/evals/bakeoff/findings-2026-12-12.md` §4
- ADR 035, ADR 038, ADR 039, ADR 055
