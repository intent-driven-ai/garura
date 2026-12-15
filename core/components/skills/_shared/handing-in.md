# Handing in your work

Every sub-agent gives back one JSON object, on the standard input of the `hand-in` command of its brief. A script checks it,
keeps it and gives it to the next step. When it answers with errors, correct the file it names with a small edit and hand that
in with `--form`. Then stop, and answer with the one word the script tells you. Nobody reads anything else you write.

**Keep it thin: at most 500 words, and most need fewer than 150.** Never repeat what stands in a file or what the context
tool gave you: name its id.

**Paths.** Write every path as the one your brief or the files gave you, from the project's root. A word in angle brackets
below, such as `<product>` or `<arch>`, stands for that place and is never written as it is.

**Citing.** The id of a part the context tool gave (`c0-482cfd33edc5`) belongs in this JSON only. A file a person or a builder
reads cites what a reader can follow: the subject and section the part came from, a product page and line, an official
address, or UNVERIFIED. A check refuses an id in such a file. Say nothing a script can see: which files changed, versions, counts, the result of a check.
Leave out every list that would be empty.

```json
{"status": "done", "says": "<one sentence>"}
```

**`done`**: the work is there.
- `decisions`: the choices that shape the work, a line each: `{"decision": "<what, and because of what>", "rests_on": ["<the id of a part
  you were given, <product>/x.md:12, or an address>"], "record": "<the file of its decision record, when it has one>", "settles": "Q2"}`.
  `settles` names the question a person answered.
- `findings`, from a reviewer only: `{"where": "<file:line>", "what": "<what is wrong>", "breaks": "<the source line or rule>"}`, worst first.
- `ask`: every point a person must settle that does not block you now (the country, who receives an alert, whether a rule fits
  the law), each a question for the product owner in the form below, with the answer you propose and work by. The last page shows each one.
- `outline`, from a lead whose documents a scriber writes: one entry for each document, `{"file": "<arch>/DESIGN.md", "after": [],
  "sections": [{"name": "<section>", "holds": ["<a point it must hold, with every number and name>"], "decisions": ["D1"]}]}`. D1 is the
  first of your `decisions`. Leave `after` out and the design is written first; `after: []` says the document needs nothing written
  before it. It has its own limit of 1500 words: name the points, never write the document.
- `gaps`, from a scriber only: what the outline and the decisions leave out and the document cannot do without, each a question for
  the lead. A scriber hands in nothing else that decides: no `decisions`, `ask` or `outline`.
- `notes`: what only the builder needs to know, a line each. No person reads them, so never put there what a person must settle.
- `learned`, with any status but `stopped`: the ids of the rules you drafted, nothing of what they say.
- When your brief asks for the last page: `product` (at most eight words), `approve` (two or three sentences: what the person says
  yes to, with no file name and no word on the decision records: the page says which were accepted and which wait) and `assumptions` (as below).

**`needs-person`**: a person must settle something before you can work. Write your handoff first, where your brief says: a
new agent of your role may go on from it. A script makes the one page they read out of it: at most 600
words for everything, so ask only what the work hangs on. Who reads it follows from what you ask:

- **How it is built: an architect.** Write as one engineer to another, in the exact terms of the field, and give an engineer's reason: the
  facts of the product, and what follows from them for load, data, team, releases, security or running it. One entry is one area of architecture with
  everything to decide in it, never one brand name. An entry has at most 75 words, and the page holds four areas and one question about the
  product: with more open, ask the ones that are hardest to undo and decide the others in your work, where the last page shows them. To make it
  fit, shorten the words; never drop a sub-question or a real alternative:
  `{"decides": "<area>", "decide": [{"what": "<sub-question, a few words>", "take": "<the answer, at most 5 words>"}], "recommend": "<the whole area, at most 12 words>",
  "because": "<whole sentences, at most 25 words>", "rejected": [{"name": "<a real alternative>", "id": "<its id>", "why": "<why it lost here, at most 6 words>"}], "revisit": "<the change
  that reopens it>", "ids": ["<the id of each option you recommend>"]}`
  - `decides` is `front end`, `back end`, `data`, `deployment and runtime`, `sign-in and security`, `operations` or `other`. The choices `structure` and `where it
    runs` belong to one area, deployment and runtime.
  - `decide` holds every sub-question the area has for this product, also those no option of the context names. Reject what an architect
    would really weigh for any of them (a rendering, an app shape, a structure, a product), not only what the context listed. Never recommend or reject anything as if the context had said so: the options are the context's, the judgement is yours.
- **What the product must do, or a fact about it: the product owner.** Whole, short sentences in their words, with no technical term and no file name:
  `{"decides": "product", "question": "...", "propose": "<a real answer you work by, as it stands after a plain yes>", "why": "<what changes if they say otherwise, at most 15 words>", "matters": "<what goes
  wrong otherwise, at most 12 words>", "example": "<other kinds of product, at most 12 words>", "rests_on": "<what your proposal comes from>"}`
- A proposal names a value: never "tell us", a question back, or "once it is known"; the script refuses those. A question the person
  settled is never asked again: work by its answer.
- For an answer from outside, either kind has `"answers": ["<its id>"]`; for a section marked `new_decision`, `"ids": ["<its id>"]`.
- `product`: at most eight words.
- `assumptions`: at most three, your own reading of something the files do say and that a choice rests on: `{"says": "<at most 12 words>", "rests_on": "<product>/x.md:12"}`. What no
  file says outright and would change a choice, such as the country, the size or who runs it, is a question and never an assumption. A hint does not count: a currency, a language or a phone format is no country, and the
  script refuses an assumption or a reason that rests a place on one.
- `leave`: `{"ids": ["..."], "why": "<why this work need not settle it>"}`. Every option of a choice, both sides of a conflict, every section
  marked `new_decision` and every answer from outside is in `ask` or in `leave`.

A whole `needs-person` form, for a product with one area and one product question open:

```json
{"status": "needs-person", "says": "Two things must be settled before the design.", "product": "Online booking for a small shop",
 "ask": [
  {"decides": "front end", "decide": [{"what": "search reach", "take": "public pages only"}, {"what": "rendering", "take": "server per request"},
    {"what": "app shape", "take": "server pages, client navigation"}, {"what": "front ends", "take": "one app"}, {"what": "framework", "take": "Next.js"}],
   "recommend": "One server-rendered Next.js app.", "because": "Customers arrive by search on phones, and one team builds it.",
   "rejected": [{"name": "SPA", "id": "c0-0a1b2c3d4e5f", "why": "slow first load, poor search"}], "revisit": "A second team or a native app.",
   "ids": ["c0-1f2e3d4c5b6a"]},
  {"decides": "product", "question": "In which country does the shop sell?", "propose": "Ireland only.", "why": "Another country changes the law and the data region.",
   "matters": "Data kept where the law forbids it.", "example": "A bakery, a florist, a bike repair shop.", "rests_on": "<product>/README.md:3"}],
 "leave": [{"ids": ["c0-9a8b7c6d5e4f"], "why": "Content sites do not fit a shop with accounts."}]}
```

**Never read a script, a schema or a test to learn how to hand in:** this page and your brief say all of it. When the hand-in is refused,
change only what each error names, in one edit, and hand in again.

**`stopped`**: you could not work, for example because the context tool could not be run. `says` is the reason, in its words.
