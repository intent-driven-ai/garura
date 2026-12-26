---
id: standards/a-script-that-needs-a-yes-stops-and-shows-the-line
title: A script that needs the person's yes halfway stops and shows the line
conditions:
  part: a script that must run or send something only after a person said yes to it
evolve_when: The coding tool gives a script a way of its own to ask the person and get a signed answer.
provenance: learned:1206
seen_on: #1206, #1207
---

# A script that needs the person's yes halfway stops and shows the line

## Topic

Pattern: how a script asks for a person's yes in the middle of its work.

## Conditions

- part: a script that must run or send something only after a person said yes to it

## Recommendation

In Garura, a repository may set a line, such as `npm ci`, that runs once in each new copy of the code. `where.open_copy` does not run it before the person said yes on this machine. Build another such stop the same way:

1. **Stop with the line.** Raise an exception that holds the exact line and the question, as `where.NeedsYes` does, and keep the time it was first shown (`where.asked_at`). The script changes nothing and prints `{"ok": false, "needs": "setup-yes", "show": "<the line and the question>"}`.
2. **The command shows it** word for word, waits for the person's reply, and runs the same script again with their words: `--setup-yes "<their words>"`.
3. **The script looks for the yes itself.** `open_copy.with_yes(make, place, typed)` reads the session's record and goes on only when the person typed exactly those words after the line was shown, and they are an explicit yes (`where.says_yes`). The words an agent hands over are only what to look for; they are never the yes.
4. **Keep the yes for that line alone,** as a fingerprint of the line, the repository and the folder, in the person's own user folder (`_yes_file` in `where.py`), never in a repository. Another line asks again.
5. When the session's record cannot be read, stop and name the command the person can run at a terminal.

Test a yes typed before the line was shown, a "no", words nobody typed, and a part of a message: each must stop again. `test_the_line_that_sets_a_copy_up_is_shown_first_and_runs_after_a_yes` in `test_code_apart.py` is the example.

## Rationale

The line comes from a settings file that others can change, and it runs on the person's machine. The reviews of this work found that a yes must count only for a line that was shown. A yes that lay in the repository could be committed by somebody else, so it is kept outside every repository.

## Evolve when

The coding tool gives a script a way of its own to ask the person and get a signed answer.

## Provenance

learned from #1206
