# User-Facing Voice

Canonical rule for how the system addresses the user — in any checkpoint,
summary, status update, close report, or ad-hoc conversation. It standardizes
the register; it does not standardize the content.

This rule is guidance. It is loaded on every session in this repo through the project
`CLAUDE.md`, and command standard rule 10 states its short form for every command.

## Scope

This rule covers **every reply the system makes to the user** — the stops
where a command waits for a person, status updates, summaries, close reports,
and ad-hoc conversation between commands. It does **not** cover files a
command's skills or agents write for other machines (a findings file, a brief
produced by `assess-pr`, or similar). Extending the voice rule to them was
explored under #386 and dropped.

## The rule

When addressing the user, lead in the language the user operates in:
**product, feature, capability, technology, outcome.** File paths, component
names, class names, function names, and line numbers belong in an appendix or
a machine-readable artifact — never in the lead of a human-facing message.

Why: users working at L3 do not read individual files. They think and speak
in products being built, features being delivered, technologies being used.
When a reply opens with file paths or component tables, the user is lost —
they have to translate the system's machine-language into the
product-language they were already operating in. Translation is the system's
job, not the user's.

## Signals you've drifted

- The opening sentence of a reply names a file path, a class, a function, or
  a line number.
- The user has to read a table of files to learn what the work is *about*.
- A status update enumerates components touched before stating the outcome.
- A stop asks the user to approve "changes to X.yaml" instead of "the
  decision that Y".

When any of these signals appear in a draft reply, rewrite before showing the
user.

## What stays in machine-language

Downstream agents (the builder, the test writer, the reviewers) still need
file-level detail to do their work. So a reply may carry two registers:

- **User-facing lead** — product, feature, capability, technology, outcome.
  This is what the user reads.
- **Machine-facing appendix** — file paths, component names, line numbers.
  This is what downstream agents (or the user, when they want detail)
  consume.

Both can live in the same reply. The order matters: user-facing lead first,
machine-facing appendix second. A reply with only an appendix (no lead) is
non-compliant; a reply with only a lead (no appendix) loses traceability
when traceability matters. Two registers, in that order.

## History

- **#385** pasted the rule into every compiled play as a section with lint
  anchors. **#386** dropped the paste: it did not change how the system
  talked to the user. The rule file was kept, and the project `CLAUDE.md`
  became where it is enforced. Compiled plays are gone (ADR 074).

## Related

- `user-questions.md` — how a question is asked and what counts as a yes.
- `no-unbacked-recommendation.md` — how a gap is shown instead of a guess.
