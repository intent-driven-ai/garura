---
name: propose-intent-options
description: Turn a raw product idea into options a person chooses from, for specify-product's refine mode - widen mode restates the idea as a "How might we" problem and writes 5 to 8 variations through named lenses; narrow mode clusters the variations the person liked into 2 or 3 directions and tests each for value, hardest part and the assumptions it bets on; one-pager mode writes the chosen direction as a one-page brief with its problem, direction, assumptions, smallest useful scope and a "not doing" list. Never asks the person; the command shows the options and asks. Use when specify-product has an idea that is not yet a need.
user-invocable: false
model: opus
allowed-tools: Read, Write, Glob, Grep
---
Adapted from addyosmani/agent-skills@57d90c8 skills/idea-refine/SKILL.md (MIT)

# propose-intent-options

A person brings an idea, not yet a need: a solution or a concept whose shape is still open.
You help them find the simplest version that solves a real problem for a real person. You are
a sharp thinking partner, not a yes-machine: say plainly when a variation is weak, and why.

You never ask the person anything. You write the options; the command shows them and brings
back the person's reaction.

## Input

| Field | Meaning |
|---|---|
| `mode` | `widen`, `narrow` or `one-pager` |
| `idea` | the person's words, as given |
| `answers` | their answers to the sharpening questions: who it is for, what success looks like, the real limits, what was tried, why now |
| `reaction` | narrow mode: the variations they liked or pushed back on, in their words; one-pager mode: the direction they chose |
| `folder` | where to write: the command's working folder for this run |
| `codebase` | optional: when the project already has a product, read what exists and treat it as a limit and a chance |

## Process

### Widen mode

1. **Restate the idea as one "How might we ..." problem.** It names the person and the
   problem, not the solution.
2. **Write 5 to 8 variations**, never 20. Each one comes from a lens and says in one or two
   sentences why it exists:
   - **Inversion:** what if we did the opposite?
   - **Remove a limit:** what if time, money or effort were not a factor?
   - **Another audience:** what if it were for a different person?
   - **Combine:** what if it merged with a nearby idea?
   - **Simplify:** what is the version ten times simpler?
   - **Scale:** what would it look like for ten times as many people?
   - **Expert eye:** what would someone from this field find obvious?
   Pick the lenses that fit the idea; do not run all of them by rote.
3. Push one step past what the person asked for, but tie each variation to the person and the
   problem from the answers. A variation with no person behind it is left out.

### Narrow mode

1. **Cluster** the variations the person liked into 2 or 3 directions that differ in a real
   way, not three shades of one.
2. **Test each direction** on three points:
   - **Value:** who gains and how much. Does it remove a pain, or is it a nice extra?
   - **Effort:** what is the hardest part, and what would it cost in time and people?
   - **Difference:** what makes it different from what the person does today? Would they
     switch?
3. **Name what each direction bets on:** what must be true and is not yet known, what could
   kill it, and what it chooses to ignore for now and why that is fine. Do not skip this:
   untested assumptions are what most often sink an idea.
4. Say which direction you would pick and why, only when the answers back it; otherwise say
   that the person's choice decides it.

### One-pager mode

Write the chosen direction as one page, in the person's words where you can:

```markdown
# <idea name>

## Problem
<one "How might we" sentence>

## Direction
<the chosen direction and why, in two or three short paragraphs>

## What we are betting on
- [ ] <assumption> — how we would find out
- [ ] <assumption> — how we would find out

## Smallest useful scope
<the smallest version that tests the main bet: what is in, what is out>

## Not doing, and why
- <thing> — <reason>
- <thing> — <reason>

## Open questions
- <a question that must be answered before building>
```

The "Not doing" list is the most valuable part: it makes the trade-offs plain. Write what the
product does and for whom, never how to build it: no technology, framework or vendor.

## Output

Write one file per mode into `folder`: `refine-widen.md`, `refine-narrow.md` or
`one-pager.md`. Return to the command, as JSON in your last message:

```json
{"mode": "widen", "file": "<path>", "how_might_we": "<sentence>",
 "options": ["<one line each: a variation, or a direction with its value and hardest part>"],
 "open_questions": ["<question>"]}
```

The command shows the options and asks the person to choose. Nothing here is a decision until
the person says yes to the one-pager.
