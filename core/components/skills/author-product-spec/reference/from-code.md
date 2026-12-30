# From-code mode: the model of a product that exists

The code says what the product does today. Documents, decision records and tickets say what someone wanted, and may be
out of date. You write what the product does, say which source says what, and send every disagreement to the person.
Pages still name no technology: the file and the line stand in the page's Sources, and the words say what the product does.

## The map (its own job, before any page)

Find what a user or another system can reach, by the kind of project, as the context gave you for this stack: screens,
routes, public interfaces, events, queues or topics consumed, timed jobs, commands and their flags, public functions of a
library, the inputs and outputs of a pipeline. From each, follow the calls and events behind it, across every service
and every repository named, until the product answers or keeps something. Write `map.json` where your brief says:

```json
{"repositories": [{"name": "shop", "path": ".", "commit": "<git rev-parse HEAD of it>"}],
 "documents": ["document: shop:docs/ordering.md:1-5"],
 "capabilities": [{"id": "C1", "name": "Place an order", "for": "a shopper",
   "reached_by": [{"kind": "route", "what": "the checkout sends the basket", "source": "code: shop:orders/app.py:7-15"}],
   "through": [{"what": "payments hears of the order", "source": "code: shop:orders/app.py:14"}],
   "tests": ["test: shop:orders/test_orders.py:4-5"], "documents": ["document: shop:docs/ordering.md:3"]}],
 "left_out": [{"what": "the message bus", "why": "how the services talk; nobody reaches it"}]}
```

- When your brief says that the code is in repositories of its own, take each one's name and path from it, as they stand there.
- `kind` is one of screen, route, interface, event, job, command, function, pipeline.
- One capability that runs through several services is one entry that cites each of them.
- A call from one service to another is evidence, under `through`; it is never a capability.
- `tests` lists every test that reaches the capability: the map counts them.
- Write down what you leave out, and why.

## A source, by its kind

`code: <repository>:<path>:<line>[-<line>]`, `test:` the same, `document: [<repository>:]<path>:<line>` (else a path from
the project's root, or a file kept with an issue, in its `context/sources/`), `history: <repository>:<commit>:<path>:<line>` for lines as they read at an
earlier commit, before they were taken out, and `person: Q<n>` for an answer the person gave. Name the repositories once,
in `_index.yaml`: `repositories: [{name: shop, path: .}]`. Give each capability's entry in the index `map: C<n>`.

On every page, the words carry a number for each source, `[1]`, and the Sources part says what each number is, with the
commit of each repository the page cites:

```markdown
## Sources
- Checked against: shop 3f2a1b9c
- [1] code: shop:orders/app.py:9-12
- [2] test: shop:orders/test_orders.py:4-5
- [3] document: shop:docs/ordering.md:4
```

Every rule and every acceptance criterion cites at least one number or carries the tag of an open question (Q2) or of an old assumption (A3); you add no new assumption. A claim from code with no
file and line is not written.

## Earlier answers hold for the whole model

What the person answered on the map and on an earlier capability's page is a decision for every capability, not only for
the one it was given on. Your brief hands you those answers. Apply each one wherever it touches the capability you write,
cite it as `person: Q<n>`, and never ask a question that an earlier answer settles: a question whose `Rests on` names only
an earlier answer is refused before its page is shown. Ask only what the earlier answers leave open, resting on a line of
its own.

## Reconcile: each case lands in one place

- **The code and a document agree:** the line cites both, `[1, 3]`.
- **Only the code says it:** write it as it behaves, citing the code. When the person named documents, ask once for the
  capability: "These behaviours stand only in the code: features to keep, or accidents?", proposed "Features: keep them as
  they behave", resting on the code lines. Several behaviours go in that one question.
- **Only a document says it, or it was built and dropped:** the pages say only what the code does today, so it gets no
  page. Write one line under `## Open` in `RECOMMENDATIONS.md`; the person approves or rejects it on the capability's page:

  ```markdown
  # Recommendations

  ## Open
  - R1 (C1): a shopper can ask for a refund within 14 days. Found only in a document: document: shop:docs/ordering.md:5
  - R2 (C1): an order can be paid with a gift card. Built and dropped: document: shop:docs/ordering.md:6; history: shop:9c1e4d2a:orders/gift_cards.py:1-4

  ## Approved
  None.

  ## Rejected
  None.
  ```

  "Built and dropped" cites what shows it: a stub, a removed command or a "retired" or "dropped" note in the code as it
  is (`code:`), or, only when your brief says the depth is deep, the lines in the commit history before they were taken
  out (`history:`; search the history only with `git log --format=%H -S '<words>' -- <path>` and `git show <commit>:<path>`:
  other git commands show the authors' messages). Never recommend again what is under
  Rejected. A script moves a line to Approved or Rejected with the person's answer; for an approved one, write a feature
  with stage proposed, `recommended: R1` in its entry of the index and `Recommended: R1, from a document` under its title,
  its lines citing the document and the evidence.
- **They disagree:** the page states what the code does today, citing both and the question; the question's proposed
  answer is today's code, resting on its line.
- **The code looks wrong:** write it as it behaves, never as it should be, and mark the line "suspected defect D<n>" with
  its code or test source. List each under `## Suspected defects` in README (`- D1 — <what it does>; looks wrong because
  <why> [n]` or with an inline `code:` source); `None.` when there is none. Never fix it in the model.
- **Unclear:** leave it out and ask, with no proposed answer and why. Never guess.

## The tests

Each acceptance criterion ends with a note: `(proven by [2])`, where [2] is a `test:` source that checks it, or `(not
proven by a test)`. It is a note: nothing fails and nothing is owed for a missing test.
