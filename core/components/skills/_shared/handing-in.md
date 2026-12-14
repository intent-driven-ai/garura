# Handing in your work

Every sub-agent gives back one JSON object, on the standard input of the `hand-in` command of its brief. A script checks it,
keeps it and gives it to the next step. When it answers with errors, correct the file it names with a small edit and hand that
in with `--form`. Then stop, and answer with the one word the script tells you. Nobody reads anything else you write.

**Keep it thin: at most 500 words, and most need fewer than 150.** Never repeat what stands in a file or what the context
tool gave you: name its id. Say nothing a script can see: which files changed, versions, counts, the result of a check.
Leave out every list that would be empty.

```json
{"status": "done", "says": "<one sentence>"}
```

**`done`**: the work is there.
- `decisions`: the choices that shape the work, a line each: `{"decision": "<what, and because of what>", "rests_on": ["<the id of a part
  you were given, product/x.md:12, or an address>"], "record": "<the file of its decision record, when it has one>", "settles": "Q2"}`.
  `settles` names the question a person answered.
- `findings`, from a reviewer only: `{"where": "<file:line>", "what": "<what is wrong>", "breaks": "<the source line or rule>"}`, worst first.
- `open`: what is left open, a line each. `ask`: a question that does not block you, in the form below, with `rests_on`.
- When your brief asks for the last page: `product` (at most eight words), `approve` (two or three sentences: what the person says
  yes to, with no file name) and `assumptions` (at most three).

**`needs-person`**: a person must settle something before you can work. A script makes the one page they read out of it, so
write for someone who knows the product and not its technology: short, whole sentences, no file names.
- `product`: at most eight words. `assumptions`: at most three facts you took for granted that would change a proposal,
  at most 15 words each.
- `ask`: an entry for each thing to settle:
  `{"decides": "back end", "question": "...", "options": [{"id": "<the option's id>", "name": "<at most four words>", "fits": "<when it
  fits this product, at most 12 words>"}], "propose": "<the name of one option>", "why": "<for this product, at most 20 words>",
  "matters": "<what goes wrong with the wrong one, at most 15 words>", "example": "<what other kinds of product take, at most 12 words>"}`
  - `decides` is `back end`, `front end`, `structure`, `where it runs`, `store`, `sign-in`, `other`, or `product` for a question to the
    product owner, which says with `rests_on` what your proposal comes from.
  - `propose` can be used as it stands after a plain yes. For a fact only the person knows, such as the country, propose the one you would
    work with. When every option takes for granted what nobody decided, such as one cloud, say that in the question.
  - For an answer from outside, add `"answer": "<its id>"`. With one answer it needs no `options`, and `propose` is that answer in
    one sentence. For a section marked `new_decision`, add `"ids": ["<its id>"]`.
- `leave`: `{"ids": ["..."], "why": "<why this work need not settle it>"}`. Every option of a choice, both sides of a conflict, every section
  marked `new_decision` and every answer from outside is in `ask` or in `leave`.

**`stopped`**: you could not work, for example because the context tool could not be run. `says` is the reason, in its words.
