---
id: design/a-script-still-reads-the-older-form-of-a-record
title: A script that changes how it writes a record still reads the older form. Records that were kept are never rewritten.
conditions:
  part: a script that changes the form of something kept with an issue or on the host
evolve_when: A record carries the version of its form, and an update rewrites the older ones.
provenance: learned:1247
seen_on: #1247, #1282
---

# A script that changes how it writes a record still reads the older form. Records that were kept are never rewritten.

## Topic

What happens to records that were written before their form changed.

## Conditions

Any change to what a script writes into an issue's folder, such as `approvals.md`, or into a comment on the host, and reads again later.

## Recommendation

Garura never rewrites what it kept. So the reader has to know both forms:

1. **Find every reader first.** Search for the file's name and for the words the old form held, in all commands and the side panels, not only in the script you change.
2. **Accept both forms in the comparison.** `is_same` in `core/components/commands/review-work/scripts/merge_findings.py` takes a finding for the same one when the kept text is the whole text or the text an older Garura cut, and the constant `SHORT` stays for that reason alone.
3. **Look for the new form first, then the older one.** `recorded` in `core/components/commands/view-orchestrator/scripts/work_list.py` reads the features an approval names and, when there are none, the older name of a page of features.
4. **Say in a comment that the line is for records of an older Garura,** so that nobody takes it out as unused.
5. **Test with a record in the old form,** written out in the test, beside one in the new form.

In general: changing what is written is half of the work. What was written before is read for as long as the issue is there.

The code to follow, in `core/components/commands/review-work/scripts/merge_findings.py`:

```
        return f["file"] == old.get("file") and f.get("move") == old.get("move") and \
            (f.get("move") == 2 or old["what"] in (f["what"], f["what"][:SHORT]))
```

## Rationale

Findings were no longer cut at 400 letters, and the approvals began to name each part. Both are compared with, or read from, records that were written before.

## Evolve when

A record carries the version of its form, and an update rewrites the older ones.

## Provenance

learned from #1247
