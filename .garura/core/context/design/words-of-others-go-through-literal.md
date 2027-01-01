---
id: design/words-of-others-go-through-literal
title: A script puts the words of an agent or a person on a page through `stop_page.literal`, so that code in them is not read as a link.
conditions:
  part: a script that quotes an agent or a person on a page
evolve_when: Pages are no longer written in Markdown.
provenance: learned:1247
seen_on: #1247, #1282
---

# A script puts the words of an agent or a person on a page through `stop_page.literal`, so that code in them is not read as a link.

## Topic

How words that somebody else wrote reach a page without changing.

## Conditions

Any script that puts a finding, a reason, a title, an answer or a person's reply into a page written in Markdown.

## Recommendation

In Garura, `literal` in `core/components/commands/_shared/stop_page.py` does it. Call it on each value, at the place where the value goes into the page:

- `stop_page.literal(text)` for a finding, a reason, a title, or what the person said.
- `stop_page.literal(text, links=True)` only for a field that may hold a real link, such as what an answer rests on or the changelog line. A link to an address or a file then stays a link.
- Do not call it on the lines the script writes itself, because their own links would stop working.
- Test it with `as_written(self, page, text)` from `test_manifest_support.py`, and with a text that holds `handlers[name](request)`.

In general: what somebody else wrote is shown as they wrote it. Each place that quotes it has to do this, because the page cannot tell afterwards whose words they were.

The code to follow, in `core/components/commands/_shared/stop_page.py`:

```
def literal(text, links=False):
    """Words of an agent or a person as a page shows them: just as written, so that `handlers[name](request)` is no link. With
    `links`, for a field that may hold a real link, one that leads to an address or a file stays a link."""
```

## Rationale

The same fault stood in the pages of several commands. Each was put right with this one function and a test of its own.

## Evolve when

Pages are no longer written in Markdown.

## Provenance

learned from #1247
