---
id: standards/read-a-kept-permission-strictly
title: Read a kept permission in one exact form, and let any other line take it back
conditions:
  part: a script that reads from a file what a person allowed
  data: notes a person or a session edits by hand
evolve_when: permissions are kept as structured data and no longer as lines of text
provenance: learned:1216
seen_on: #1216
---

# Read a kept permission in one exact form, and let any other line take it back

## Topic

How a script decides from kept notes that it may act without asking.

## Conditions

- part: a script that reads from a file what a person allowed
- data: notes a person or a session edits by hand

## Recommendation

Match the whole line against one form, such as `- push: yes`, with the person's words in brackets behind it or without them. Never look for a yes inside a sentence. Take out hidden comments first. When several lines name the same kind of write, it is allowed only when every one of them is a yes. Pass on the line as it stands, so that the reader sees the words it rests on. When a line that must be obeyed, such as a check to run, is not in the form, stop and quote that line; never leave it out without a word. Write a test for a yes that was taken back, one in a comment, and one with a condition behind it.

## Rationale

`hand_out.py` reads standing yeses this way, and its tests hold each case: a no after a yes, a no before a yes, a yes in a comment, and "yes, but ask first". Before this work, one check line that could not be read made the brief leave out every check, and nobody was told.

## Evolve when

permissions are kept as structured data and no longer as lines of text

## Provenance

learned from #1216
