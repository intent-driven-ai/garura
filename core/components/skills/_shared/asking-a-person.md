# Asking a Person

The rule for how a command asks a person a question: at a stop for the person, in a draft
the person approves, or in a brief that ends with questions. It does not say *what* to ask;
it says how each question is shown. Only commands ask; skills and agents hand their open
questions back to the command (command standard, rule 6).

This file is not context. The install lays it beside the installed skills, at
`_shared/asking-a-person.md`, and every command that asks a person reads it there.

## The opening

Before the first question, say in two or three plain sentences what the person decides, and
what happens with their answer. The person must know what is at stake before they read a
question.

## Each question

Each question asks one thing. When a question has an "and" in it, make it two questions.

Each question about what the product must do shows four parts, in this order (a technical choice has the form further down):

1. **Question** — the one thing the person decides, in plain words.
2. **Answer** — what the model or the proposal gives back: a real answer, in general words.
   Never "the place where X is kept" or "see the file". If there is no answer yet, write the
   proposed answer and say that it is proposed.
3. **Why it matters** — what goes wrong, or what changes, if the answer is wrong.
4. **Example** — several examples from different domains, never just one (for example a
   clinic, a shop and a bank). One example pulls the answer into that one domain.

## The page at a stop

A person approves one page, never a set of files. It has no limit of length. One rule holds for its writing, and for
every file a person reads: **whole sentences that somebody understands at first reading, what the person decides first, and
nothing said twice.** Nothing is cut short or left out to make it fit, and it never hides something that the yes writes.
Before a command stops, it writes the page in this shape, in the words the person would use:

```markdown
# Approve: <what it is, in one line>

## What you approve
<two or three sentences: what they decide, and what happens after their yes. No file names.>

## What changed since last time
<what is different from the page or the version they last approved, or "First time.">

## Assumptions that matter most
- <the few that would change the work if they are wrong, each with its tag, or "None.">
- The page script adds one line for each ask of this run that the finder did not answer itself (degraded) or that nothing answered. Never remove it.

## Open questions
### Q3: <the one thing to decide>
- Answer (proposed): <a real answer>
- Rests on: <what is behind it>
- Why it matters: <what goes wrong if it is wrong>
- Example: <several, from different domains>

Also open, and asked on another page: Q7, Q8

## Full files
- [<what it is>](<path from the project's root>)
```

**The last page of `/specify-product`** says why the change is needed, with the source of the reason and its words, and shows every line of the
product model that changed, in the tree of the model: what was and what is gone in red. It has no part on what changed since last time and none
on assumptions. When it is shown again, the person's corrections stand above the tree, and each line that changed since has a mark.

**The page of `/fix-work`** has the parts of its analysis in place of the assumptions
that matter most: Expectations, Context, Where it came from, Changes to the intent, The approach, The blast radius, Assumptions. A fix has only those it needs. A
script makes it from the analysis (`analysis.py`), whole, and nobody writes or shortens it. A fix that stopped to ask has nothing to approve yet:
its questions go on the page above, checked with `stop_page.py --ask`.

A technical choice goes to an architect, so it takes another form, in the terms engineers use. One question is one
area of architecture, with everything to decide in it, and never one product name:

```markdown
### Q4: <the area, such as Front end>
- To decide: **<sub-question>**: <short answer>; **<sub-question>**: <short answer>
- Recommendation: <what to take, for the whole area>
- Because: <the facts of the product, and the engineering reason>
- Rejected: **<a real alternative>**: <why it lost>; **<another>**: <why it lost>
- Revisit when: <the change that would reopen it>
- Source: <where the options come from, and who recommends>
```

- With nothing behind an answer, write `- Answer: none proposed, because <why>` and no "Rests on".
- Every open question stands on the page in full. Only one that another page of the run asks may be named, on the
  "Also open" line. None is ever left off the page.
- Show the page exactly as it is, in the reply itself, with nothing before it and nothing left out; the
  run check looks for it in the session. `stop_page.py` (beside this file) holds it to this shape. Run
  it on the draft before you show the page, at every value of `evidence`, and show the `<W>/stop.md` it keeps: a
  person is never asked to say yes twice because a page was wrong.
  After a correction, write the page again and show it again.

## Read it back

Read each question back with no context: not the issue, not the earlier questions, not the
files. Ask it only when a stranger could answer it. If a stranger could not, rewrite it.

## Words

- Plain English, in the style of ASD-STE100: whole sentences, one idea each, common words.
- Personas only (for example "the clinic manager"). Never a real person's name.

## Stops for a person

A command's stop shows its draft in this format, and asks every question at once (the
exception is `specify-product`'s interview mode, which asks one at a time, each with a guess). A draft that does not follow this rule is
not ready to show.
