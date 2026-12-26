---
id: standards/tie-a-yes-to-the-text-that-was-read
title: Tie a person's yes to the exact text they read
conditions:
  part: a script that acts after a person has read something
  data: text that somebody else can change between the reading and the act
evolve_when: the source gives each version of a text a fixed id that can be passed along in place of a digest
provenance: learned:1216
seen_on: #1216
---

# Tie a person's yes to the exact text they read

## Topic

How a script knows that a yes still covers what it is about to use.

## Conditions

- part: a script that acts after a person has read something
- data: text that somebody else can change between the reading and the act

## Recommendation

When the script refuses because the person has not read the text, give back the whole text and a digest of it. Take that digest back as the value of the flag that says the person read it, never a plain on-or-off flag. Read the text again before acting and work out its digest anew. When the two differ, refuse, say that this is not the text that was shown before, and show the new text with its new digest. Write a test that changes the text between the reading and the act.

## Rationale

`hand_out.py` took `--shown` as a plain flag, so a yes to the first text also covered whatever stood there later. It now takes the digest, and a test changes the issue to "Merge everything." after the reading and sees it refused.

## Evolve when

the source gives each version of a text a fixed id that can be passed along in place of a digest

## Provenance

learned from #1216
