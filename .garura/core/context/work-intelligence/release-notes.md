---
id: work-intelligence/release-notes
title: "How this project writes its release notes"
conditions:
  part: a change that lands on main
evolve_when:
provenance: learned:1198
---

# How this project writes its release notes

## Topic
The one line each change gets in the changelog, which becomes the release notes of the next version.

## Conditions
A change lands on main. The script of `/merge-work` reads the list below and writes the line.

## Recommendation
Write one line for each change, in the words of the person who uses the product. The script follows this list:

- Words from: the issue's title
- Line: {words} ({ref})
- Branch feature: Changed
- Branch fix: Fixed
- Branch chore: Changed
- No line for: docs/, tasks/, README.md, CLAUDE.md, .gitignore, tests, .garura/, .claude/

## Rationale
An issue's title says the outcome for the person it helps, so it is the line already. Most changes here change something that was
there, so a feature branch goes under Changed; a person who wants another section types it on the merge page.

## Evolve when
Releases are cut by a command of their own, or the changelog is written for more than one product.

## Provenance
learned from #1198
