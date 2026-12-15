---
name: check-pr-quality
description: Scan a change's diff against the PR severity taxonomy with a deterministic script - every changed path is classed by artifact type first (runtime code, deployable config, tests, docs, Garura prose, product model, run records, wireframes; pure globs, first match wins), then each taxonomy row's grep or path rule is matched against the added lines; a keyword in prose is never a code defect. Writes findings.yaml and findings.json, each finding with its standard id, its P1 to P4 severity from the table, its file, line, evidence and artifact type. No model judges a finding. Used by review-work for its mechanical scan, and by any command that needs the same scan of a diff.
user-invocable: false
model: haiku
allowed-tools: Read, Write, Bash
---

# check-pr-quality

You run one mechanical scan of a change and hand back its findings. The scan is a script, a
real glob and regex engine: you never match a rule by reading, never add a finding of your own,
never drop one and never change a severity. The same diff and the same taxonomy always give the
same findings.

## Input

| Field | Required | Meaning |
|-------|----------|---------|
| `pages` | yes | The folder of the practice pages gathered for this run, `<W>/pages/`, where `<W>` is the run's working folder |
| `diff_path` | yes | The change's unified diff (review-work writes `change.diff`) |
| `changed_paths` | no | A file with the changed paths, one a line; it bounds the scan. Without it the script takes the paths from the diff's own headers |
| `out_dir` | yes | The caller's folder for this run; you write only inside it |

## Process

### 1. Find the taxonomy

It is this run's copy, `<pages>/standards/rules/pr.md`. The script reads it; you do not. When it is not
there, stop and say so: a missing taxonomy is never an empty scan.

### 2. Run the scan

```
python3 <this skill>/scripts/scan_taxonomy.py --taxonomy <pages>/standards/rules/pr.md \
    --diff <diff_path> [--paths <changed_paths>] \
    --out <out_dir>/findings.yaml --json-out <out_dir>/findings.json
```

In one pass the script:

1. classes every changed path by artifact type, from the taxonomy's Artifact-Type Scoping
   table, first match wins (`runtime-code` when nothing else matches);
2. matches every severity row: a `grep:` rule fires only on the added lines of code types
   (`runtime-code`, `deployable-config`, `tests`); a `path:` rule fires on a prose type only
   when its glob aims at docs (#438, #454);
3. counts the `**/*` catch-all (CODE-20) once, never as one finding per file;
4. gives no finding on a path under `<arch>/adr/` or of type `stm-evidence` (#851);
5. gives no finding on a file no one on the project writes, and lists each with the reason in
   `not_written_here`: a lock file, a `*.min.*` file, a vendored folder, a file `.gitattributes`
   marks `linguist-generated` or `linguist-vendored`, one whose first lines say it is generated
   and not to be edited, or one Garura's own install laid (`not_reviewed` counts those in one line);
6. drops a `--paths` entry that is not a path and lists it in `meta.rejected_paths`;
7. writes the findings sorted by severity, file, line and standard id.

### 3. Check

Confirm the script exited 0 and both files exist. When `errors` is not empty, a taxonomy row
did not compile: return that as a failure, never as a clean scan.

## Output

Return to the caller:

```yaml
findings_json: <out_dir>/findings.json
findings_yaml: <out_dir>/findings.yaml
counts: {P1: <n>, P2: <n>, P3: <n>, P4: <n>}
errors: []
```

## What a finding holds

| Field | Rule |
|-------|------|
| `standard_id` | A row of the taxonomy; a finding with no row is never written |
| `severity` | P1 to P4, read from the row, never judged |
| `file`, `line` | A changed path, and the line of the added text (1 for a path rule) |
| `evidence` | The matched text or the matched path, never empty |
| `artifact_type` | From the scoping table; a grep finding only on a code type |

What the severities mean is the taxonomy's own. A finding is a match of a pattern, not a problem
someone has seen: the caller decides what it counts for. `review-work` gives the matches to its
reviewers as places to look at, and no match blocks a change on its own.

## Boundaries

- Never read a file outside the diff; never walk the repository. (The
  script alone reads `.gitattributes` and the first lines of a changed file.)
- Never infer a severity, re-class a path or "double-check" a finding by reading.
- Never write outside `out_dir`. Never ask a person anything; return the problem.
