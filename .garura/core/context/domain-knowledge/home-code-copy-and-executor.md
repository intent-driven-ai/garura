---
id: domain-knowledge/home-code-copy-and-executor
title: What home, code, copy and executor mean
conditions:
  part: anything that says where files are, or who works on an issue
evolve_when: One session may work in several repositories, or the copies move out of the home.
provenance: learned:1206
seen_on: #1206, #1207
---

# What home, code, copy and executor mean

## Topic

Domain knowledge: the four words for work whose code is not in Garura's own folder.

## Conditions

- part: anything that says where files are, or who works on an issue

## Recommendation

In Garura these four words have one meaning each:

| Word | Meaning |
|---|---|
| **Home** | The folder that holds Garura: the product model, the issues, the plans and the records. Every command is started there. |
| **Code** | The folder that holds what is built. It is the home itself, unless the home's config names other repositories under `code:`. |
| **Copy** | A git worktree of the team's repository, for one issue in one repository, in `.garura/copies/<issue>/<repository>/` inside the home. The work is done there. The team's own folder is fetched into, and its files and its branch are never touched. |
| **Executor** | One session that works on one issue in one repository. |

What follows from them:

- An issue that needs three repositories gets three executors, each with its own copy, branch and request. The issue closes when the last of them has landed (`where.waits` names those that have not).
- An executor changes the code of its own repository only. What it keeps goes into the home, in files that carry its repository's name.
- Work that rests on another repository's work waits until that work has landed.

## Rationale

The product owner decided it: "if 1 issue needs multiple repos, then we spawn multiple executors, 1 per repo". The copies stand inside the home because a session may already write there, and the limits of an agent are paths from the home. ADR 083 holds the decision.

## Evolve when

One session may work in several repositories, or the copies move out of the home.

## Provenance

learned from #1206
