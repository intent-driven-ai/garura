# Design (approved 2026-12-24): work on an issue always leaves its notes, and plain requests go to Garura (#1196)

## Today
Work no command ran leaves nothing in the issue's folder. Nothing tells the AI to use a command for a plain request.
An install over a project's own CLAUDE.md writes CLAUDE.md.new, which reaches the AI only when a person merges it. A
person's corrections sit in an ignored folder and go with the worktree, and a second run writes over the first run's.
/learn-work never reads what was kept under _unfiled.

## Changes
1. The instructions are 26 lines: which command fits which plain request, where things are kept, and that work done by
   hand keeps a note. Their text is core/components/plays/install-garura/project-instructions.md.
2. The install puts them into CLAUDE.md between two marker lines, after what the person wrote. A re-install replaces
   only that part and uninstall takes only that part out. The longer text of an earlier install is replaced when nobody
   edited it. CLAUDE.md.new is no longer written, which also settles #782 (every install writes CLAUDE.md.new again).
3. keep_note.py writes a question with its answer to context/grounding-questions.md, and each decision, correction and
   open point to evidence/by-hand-<time>.md. /learn-work reads all of it.
4. /view-work, /review-work and /merge-work say in one line when an issue has no notes. The line stops nothing.
5. Corrections of /specify-product, /design-ux and /design-tech go to context/corrections/<command>.md, are added to by
   later runs and are committed. /learn-work #<n> --unfiled also learns from _unfiled, under the issue the person names.
6. The walls: keep_note.py refuses a note that names a file of the hidden eval; the corrections of /shape-work stay out
   of git and out of /learn-work; by-hand notes are run records, which every role that works apart is barred from.

## Choices (approved)
1. The instructions go into a marked part of CLAUDE.md, not a file in .claude/rules/.
2. The check sits in the three commands, not in a Claude Code hook at each commit.
