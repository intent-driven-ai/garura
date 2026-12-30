# The analysis the person approves

Write `analysis.json` where your brief says, once the pages stand. A script makes the one page the person reads from it, and nothing else:

```json
{"kind": "enhancement", "title": "a patient moves a visit",
 "asked": "Patients want to move a visit themselves, without phoning.",
 "why": "The front desk spends its mornings on calls that only change a time.",
 "earlier": "Booking online came in March (#12); moving a visit was left to the phone on purpose.",
 "changes": [{"page": "intents/bi-1.md", "title": "A patient books and moves a visit without phoning",
              "said": ["a patient books a visit without phoning"], "now": ["a patient books or moves a visit without phoning"]},
             {"page": "care/booking/move-visit.md", "title": "A patient moves their visit to another free time",
              "said": [], "now": ["Given a visit tomorrow, when the patient picks another free time, then the old time is free again"]}],
 "questions": ["Q3"]}
```

- `kind` is `new requirement`, `bug`, `enhancement`, or what else it is in a few words. `asked`, `why` and `earlier` are one or two sentences each, short and
  crisp, and name no file. When nothing was done before, `earlier` says so.
- `changes` names every business intent, capability and feature you changed or added. A domain or `DATA.md` is not named: the script counts its lines.
- `said` and `now` are lines of the page, whole and word for word, as they were and as they are ("Must never" stays with its line). Quote the ones that carry the
  decision, not every one: the script says how many more changed or went away, and shows each "Must never" that went away. A page that was replaced shows what it said, and its stub.
- `questions` holds the ids of the open questions of this change. `changed` is the script's: never write it.
- When a page changes afterwards, the analysis changes with it.

## For a bug

No page of the model changes, and no question goes into it. The file has `kind` "bug", `title`, `asked`, `why`, `earlier`, and in place of `changes`:

```json
"model": [{"page": "care/booking/book-visit.md", "title": "A patient books a visit online", "line": 31,
           "words": "Must never: two patients hold the same slot"}]
```

one entry for each line of the business intent, the capability and the feature that the bug breaks, word for word. A script keeps
them in the short-term context of the issue for whoever looks for the root cause. When the model has no line that speaks of it, or there is no
model yet, leave `model` out and say why in `not_in_model`.
