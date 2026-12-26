---
id: standards/a-script-gets-its-folders-from-where-py
title: A script gets its folders from where.py
conditions:
  part: a script of a Garura command or skill that reads or changes files
evolve_when: Garura's scripts become one program that hands each part its folders.
provenance: learned:1206
seen_on: #1206, #1207
---

# A script gets its folders from where.py

## Topic

How a script of a command or a skill finds Garura's home and the team's code.

## Conditions

- part: a script of a Garura command or skill that reads or changes files

## Recommendation

In Garura, the folder that holds Garura (the home) and the folder that holds the team's code may be two folders. `_shared/where.py` is the one place that says where each is. In a new script:

```python
where.arguments(parser)      # adds --home, --code and --issue-dir; pass issue=False when the script has its own --issue-dir
args = parser.parse_args()
place = where.of(args)       # place.home and place.code
```

- Read and write the model, the issues, the plans and the records under `place.home`. Run git, the tests and the build of the product in `place.code`.
- Never use `.` as the code's folder, and never add `--repo`, `--root`, `--project`, `--home` or `--code` yourself. The lint rule `folders/own-folder` refuses it.
- Catch `where.Stop` and give its text to the person as it is: it is one plain line. Use no other folder in its place.
- A script that works on Garura's own files alone, or is handed its folder by another script, is named in the `HOME` list of `core/tools/lint-components/lib/rules/folders.js`.

## Rationale

Scripts used to take `--repo` with the folder at hand as its default. Once the code could be in a repository of its own, such a script looked at, changed or checked the home in place of the code, and nothing said so.

## Evolve when

Garura's scripts become one program that hands each part its folders.

## Provenance

learned from #1206
