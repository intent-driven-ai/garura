---
id: standards/blank-secrets-before-a-text-reaches-a-sub-agent
title: Take passwords out before you give files to a sub-agent.
conditions:
  part: a script that collects files, changes or notes for a sub-agent or for a kept file
evolve_when: Every text for a sub-agent goes through one shared function that does all of this.
provenance: learned:1198
seen_on: #1198
---

# Take passwords out before you give files to a sub-agent.

## Topic

What a script takes out of the text it collects.

## Conditions

- part: a script that collects files, changes or notes for a sub-agent or for a kept file

## Recommendation

Use the shared functions in `core/components/commands/_shared/`. `collect_lessons_input.py` shows all of them together in its method `files`:

- **Leave out a file whose name is that of a secret:** `secret_check.why(path)` gives a reason, or None.
- **Blank each value that looks like a secret:** `secret_check.blank(path, text)`. It reads a plain text and the change of a file, where each line starts with a sign. For a note, a commit message or a person's words, give `"a note"` as the path.
- **Read nothing through a link.** Compare the real path with the expected one, as `Collector.linked` does, and leave out a change of a link (mode 120000).
- **Leave out what the Garura install laid:** `garura_install.read(root, base)` once, then `garura_install.ours(path, laid)` for each file.
- **Leave out what an earlier run of the same command wrote,** or its own words come back as facts.
- **Say what was left out,** by name, in the output the sub-agent or the person reads.

`secret_check.refusal` is for something else: it stops a commit. It does not clean a text that is handed on. For words that a sub-agent wrote and that end in the project's files, `unfit` in `lessons.py` also finds names of people, email addresses and paths of a machine.

Test it with a made-up key in a changed file and with a link that leads out of the repository.

## Rationale

The reviews of this work found all of these in what reached a sub-agent: what an earlier run had committed, files read through links, secrets in a change, and names and paths of a machine.

## Evolve when

Every text for a sub-agent goes through one shared function that does all of this.

## Provenance

learned from #1198
