---
id: design/one-bad-answer-of-a-model-stops-no-other
title: When a model answers for a list, a script checks each answer alone. One it cannot use is marked with the reason, and the others stand.
conditions:
  part: a script that asks a model about several items in one call
evolve_when: Each item is asked about in a call of its own.
provenance: learned:1246
seen_on: #1240, #1246, #1247
---

# When a model answers for a list, a script checks each answer alone. One it cannot use is marked with the reason, and the others stand.

## Topic

What a script does when a model's answer for one of several items cannot be used.

## Conditions

Any script that hands a model a list and reads one answer for each item.

## Recommendation

In Garura, `judge`, `answer_for` and `not_judged` in `core/tools/context/judging.py` show it. Do the same for another list:

1. **Check each answer in a function that raises nothing,** as `answer_for` does. An answer that is missing, has an unknown verdict or no reason, or names something the model was not shown, comes back as `not-judged` with the reason in `why`.
2. **Never guess what was meant,** and never count such an item as good. When a name fits two things, it is `not-judged` too.
3. **Refuse the whole request only when no answer can be used.**
4. **Ask the model once.** Do not ask again for the one that failed.
5. **Name the item to the person,** with the reason, and write nothing for it. `lessons.py` of `/learn-work` does this with `NOT_JUDGED`.

Test one bad answer between two good ones, for each way in which it can be bad, and a request in which all are bad. `test_judging.py` has both.

In general: an answer that breaks a rule is no answer for that item, and it says nothing about the others.

The code to follow, in `core/tools/context/judging.py`:

```
    answers = [answer_for(engine, finder, lesson, said.get(lesson["id"]), called, shown.get(lesson["id"], [])) for lesson in lessons]
    if all(a["verdict"] == "not-judged" for a in answers):
        raise unavailable(" ".join(f"{a['id']}: {a['why']}" for a in answers))
```

## Rationale

A model named a page by a title with other capitals and a full stop. The script found no such page and refused the answers for every lesson of the run.

## Evolve when

Each item is asked about in a call of its own.

## Provenance

learned from #1246
