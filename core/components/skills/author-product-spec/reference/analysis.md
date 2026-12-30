# The analysis the person approves

Write `analysis.json` where your brief says, once the pages stand. A script makes the one page the person reads from it, and nothing else:

```json
{"kind": "enhancement", "title": "a patient moves a visit",
 "asked": "Patients want to move a visit themselves, without phoning.",
 "why": {"says": "The front desk spends its mornings on calls that only change a time.",
         "from": "issue #41", "words": "half of the calls before noon are about moving a visit"},
 "earlier": "Booking online came in March (#12); moving a visit was left to the phone on purpose.",
 "questions": ["Q3"]}
```

- `kind` is `new requirement`, `bug`, `enhancement`, or what else it is in a few words. `asked`, `why.says` and `earlier` are one or two sentences each, short and
  crisp, and name no file. When nothing was done before, `earlier` says so.
- `why` is the reason as a source gives it. `from` names that source: a file of what the person gave (`brief.md`), an issue (`issue #41`), a page of the model
  (`intents/bi-1.md`), a file of the project (`app/visits.py:12`) or the id of a section the context gave you. `words` are at least three words of it, word for
  word: a script refuses words the source does not hold. When no source says why, write `"why": null`: the page then says "Nothing says why this is needed."
  Never make a reason up, and never give what the change does as the reason for it.
- You list no change. A script compares the model as it was with the model as it is, and shows the person every line you changed, as it was and as it is, in the tree of
  business intent, capability and feature, and the lines of any other page below it. A line you reword for its looks is a line they have to read: leave it alone.
- `questions` holds the ids of the open questions of this change. `changed`, `since` and `why.name` are the script's: never write them.

## For a bug

No page of the model changes, and no question goes into it. The file has `kind` "bug", `title`, `asked`, `why`, `earlier`, and:

```json
"model": [{"page": "care/booking/book-visit.md", "title": "A patient books a visit online", "line": 31,
           "words": "Must never: two patients hold the same slot"}]
```

one entry for each line of the business intent, the capability and the feature that the bug breaks, word for word. A script keeps
them in the short-term context of the issue for whoever looks for the root cause. When the model has no line that speaks of it, or there is no
model yet, leave `model` out and say why in `not_in_model`.
