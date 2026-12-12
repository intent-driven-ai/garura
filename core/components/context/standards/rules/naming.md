# Naming — how every harness part is named

The single source for naming commands, skills and agents (ADR 046, ADR 066, ADR 073). The machine
half is `naming.yaml` beside this file: `lint-components` reads it, so a name that breaks a rule
cannot land. `rename-map.yaml` lists every name that changed when a rule changed, and every name
that was removed.

## Why one rule

A harness is used by people who learn its words once and then type them every day. When names grow
in four shapes (`vision`, `understand`, `fix-bug`, `play-creator`), a person has to remember each one
on its own. When one verb means two things ("build" a plan, "build" code), the name stops telling
you what the part does. And when a verb does not say who acts, a person cannot tell whose work a
command is. One rule, learned once, removes these problems, and it is the rule a client can take for
their own harness.

## The rules

1. **Plain words, spelled out.** Lowercase words joined by `-`, at most 64 characters. No shortened
   words (`arch`, `impl`). Only the fixed short words in `naming.yaml` may stay short:
   `pr`, `mvp`, `nfr`, `rca`, `lld`, `kb`, `ice`, `ux`, `tech`, `ci`, `yaml`, `adr`, `env`, `perf`, `uat`.
2. **The verb comes first, then the object.** The verb says who does the work and what they do; the
   object is the thing it works on (`product`, `work`, `ux`, `tech`).
3. **One verb, one meaning.** Every verb is listed in `naming.yaml` with its one meaning. A new
   verb is added there first, with its meaning, or it cannot be used.
4. **Never exactly a tool's own command.** No name is a built-in command of Claude Code or Codex
   (`plan`, `review`, `design`, `ship`, `run`, `focus`, `init`, …; the full list is in `naming.yaml`).
   A person typing `/review` must not have to choose between theirs and ours. A name may start with
   one: `design-ux` and `review-work` are allowed.
5. **Every name is used once**, across commands, skills and agents.

## By kind

**Commands** — `<verb>-<object>`. Five roles own the command verbs (ADR 066). A verb belongs to one
role, and a role can have several verbs; the verb says who does the work. `naming.yaml` keeps these
verbs under its `play` key.

| Role | Verbs | Commands (ADR 073) |
|------|-------|--------------------|
| Specifier | `specify`, `learn` | `specify-product`, `learn-work` |
| Designer | `design` | `design-ux`, `design-tech` |
| Builder | `build`, `fix`, `refactor` | `build-work`, `fix-work` |
| Validator | `validate` | `validate-work` |
| Orchestrator | `shape`, `reshape`, `view`, `list` | `shape-work`, `view-work` |

`view` means one thing; `list` means more than one. Some commands have no role: `review-work` and
`merge-work`, which anyone can run, and the admin tools `install-garura` and `uninstall-garura`.
`release` has no role and no command; it is parked with deploy. The verbs `refactor`, `reshape`,
`list`, `start` and `commit` stay listed but no command uses them now.

**Skills** — `<verb>-<object>`, the verb from the skill verbs (`author`, `infer`, `derive`, `scan`,
`check`, `judge`, `assess`, `find`, `link`, `enrich`, `propose`, `research`, `rank`, `recommend`,
`collect`, `walk`, `deploy`, `track`, `remove`, and the git verbs `commit`, `open`, `merge`, `cut`).
A verb that already says where its input comes from is not repeated: `find-model-gaps`, not
`find-model-gaps-in-model`. One named exception: `platform-adapter`, the tool every script calls.

**Agents** — `<domain>-<role>`, ending in a role noun (`code-reviewer`, `test-engineer`; ADR 004).

**Tools** under `core/tools/` are folders, not commands, and the naming linter does not check them.
That is why the context tool may live in `core/tools/context/` although `context` is a reserved
command name (ADR 076).

## Adding a name

1. Pick the verb from `naming.yaml`. If none fits, add the verb with its one meaning first.
2. Pick the object: the thing the part works on.
3. Run `node core/tools/lint-components/index.js --target core/components` from the repo root.
