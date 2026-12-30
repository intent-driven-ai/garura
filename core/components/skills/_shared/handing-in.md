# Handing in your work

You give back one JSON object on the standard input of your brief's `hand-in` command, and then the one word the script
tells you; nobody reads anything else. Refused: change only what each error names, in the file it names, and hand that in
with `--form`. Never read a script, a schema or a test to learn the format.

**Keep it thin:** at most 500 words for what only agents read, most need fewer than 150. What lands on a page a person reads is not counted
(`ask`, `assumptions`, `product`, `approve`, `decisions`, and what a reviewer or an auditor found): write that in whole sentences somebody
understands at first reading, and say nothing twice. Name an id or a file instead of repeating it. Say nothing a
script can see (files changed, versions, counts, a check's result), and leave out empty lists. Write paths from the project's
root as your brief or the files gave them, never as `<product>` or another word in angle brackets.

**Citing:** the id of a part the context tool gave (`c0-482cfd33edc5`) goes in this JSON only. A file a person or a builder
reads cites what a reader can follow: the subject and section the part came from, a product page and line, an official
address, or UNVERIFIED.

`{"status": "done" | "mid-job" | "needs-person" | "stopped", "says": "<one sentence>", ...}`

**`done`**, the work is there:
- `decisions`: the choices that shape the work, a line each: `{"decision": "<what, and because of what>", "rests_on": ["<a part's id,
  <product>/x.md:12, or an address>"], "record": "<its decision record, when it has one>", "settles": "<the question a person answered, Q2>"}`.
- `findings`, from a reviewer only, worst first: `{"where": "<file:line>", "what": "<what is wrong>", "breaks": "<the source line or rule>"}`.
  A reviewer or an auditor whose own file names more fields (a label, a fix, the criteria it checked) adds those, and no others.
- `ask`: every point a person must still settle that does not block you now (the country, who receives an alert, whether a rule fits
  the law), each a question for the product owner as below, with the answer you propose and work by.
- `notes`: what only the builder needs, a line each. `learned`: the ids of the rules you drafted (any status but `stopped`).
- When your brief asks for the last page: `product` (its name), `approve` (two or three sentences on what the person says
  yes to, with no file name and no word on the decision records) and `assumptions`.

**A question for the product owner** (what the product must do, or a fact about it), in their words, with no technical term or file name:
`{"decides": "product", "question": "...", "propose": "<a real answer, as it stands after a plain yes>", "why": "<what changes if they
say otherwise>", "matters": "<what goes wrong otherwise>", "example": "<other kinds of product>", "rests_on": "<what your proposal comes from>"}`. The proposal names a value, never "tell us", a question back or "once it is
known". A question a person settled is never asked again: work by its answer.

**`assumptions`** (never from the product manager, who assumes nothing): at most three, your own reading of something the files do say and a choice rests on:
`{"says": "<your reading>", "rests_on": "<product>/x.md:12"}`. What no file says outright and would change a choice (the country, the
size, who runs it) is a question, never an assumption; a currency, a language or a phone format is no country.

**`mid-job`**, one step of a longer job is there and the job goes on (your brief says when a step is one): write your handoff
first, where your brief says, then hand in what `done` would. You may be woken for the next step. `done` ends your job, and nobody
wakes you after it.

**`needs-person`**, a person must settle something before you can work: write your handoff first, where your brief says, then hand in
`ask` and `leave`. A script makes one page from it, with at most four technical areas, so ask only what the work hangs on; your brief says how to
ask an architect.
- An entry for an answer from outside has `"answers": ["<its id>"]`; one for a section marked `new_decision` has `"ids": ["<its id>"]`.
- `leave`: `{"ids": ["..."], "why": "<why this work need not settle it>"}`. Every option of a choice, both sides of a conflict, every
  section marked `new_decision` and every answer from outside is in `ask` or in `leave`.

**`stopped`**: you could not work, for example because the context tool could not run. `says` is the reason.
