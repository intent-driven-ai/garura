# No unbacked recommendation — the cardinal rule

**Silence beats a wrong answer.** A command that recommends an action must be able to name the
source that backs it. Where it cannot, it says nothing. It never fills the gap with a default, a
generic pointer or another command's name.

Set on 2026-09-08 as a cardinal rule: it is better not to recommend when the source is not known
than to recommend wrongly.

## When this applies

Whoever proposes an answer, a default or a next step to a person, and must say what backs it, or leave it out.

## The failure this rule stops

A command reaches an entry it cannot resolve. Rather than leave it blank, which looks unfinished,
it offers something that looks harmless: "see the docs", the most common command, the first row of
a table. That default is not neutral. The reader cannot tell it apart from the recommendations the
command did derive, so it borrows their authority while it has none of their backing.

The case that set the rule: a list of ten issues where eight had no kind label, so the lookup table
had no command for them, and each was shown with the same generic pointer. Two of the eight were
plainly defects that needed a fix. A blank would have been read as "label these", which was true.
The pointer was read as "this is the answer", which was false.

A default offered in place of an answer is worse than the gap, because it hides the gap.

## The rule

A command in scope meets all four:

1. **Backed or blank.** Every recommendation traces to a named source the command can cite: a
   table row, a context line read through the context tool, a rule, a person's earlier answer. An
   entry the command cannot back carries no recommendation.
2. **No substitute.** The blank is never filled: not with a default, a generic pointer, the most
   common answer or another command's name. Text shown in place of a recommendation says what is
   not known and names no action.
3. **The gap is reported.** The command counts the entries it could not recommend for and shows
   the count to the person. A gap no one sees is the same failure one step later.
4. **It is in the command's intent.** The command's `reference/ice.md` states the rule as a limit
   and as a "fails if" line, and a scenario checks it. Its check script fails a run that carries an
   unbacked recommendation. A fix strips the recommendation; it never picks a different one,
   because the blank is the right answer.

## Scope

Any command that recommends, suggests, advises or ranks actions for a person, including:

- a proposed answer to a question (`user-questions.md`): a proposal with no basis is stripped and
  counted, never replaced;
- the next step a command names when it finishes;
- a verdict a review or validation command posts: it never posts one that no completed review
  backs.

A command that only reports (a status, a diff, a list of facts) is out of scope: it makes no
recommendation to back.

## What a check can and cannot see

A check script can prove that the command's intent states the rule and that a run's output has no
recommendation without a named source. It cannot prove that a source says what the command claims;
the decision trace does that (`resolution.md`), and `citations --check` reads the source again.

## Related

- `resolution.md` — every decision names what it rests on.
- `user-questions.md` — proposed answers and their basis.
- `user-facing-voice.md` — how the gap is worded to the person.
