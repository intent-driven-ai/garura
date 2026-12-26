---
id: work-intelligence/touched-tests-while-building
title: Run the touched tests while building, and leave the full run to a release
conditions:
  work: building or fixing a change, before it lands
  setting: the project's settings do not ask for the full test suite
evolve_when: a defect reaches a release that the touched tests missed and the full suite would have caught
provenance: learned:1216
seen_on: #1216
---

# Run the touched tests while building, and leave the full run to a release

## Topic

Which tests to run before a change lands.

## Conditions

- work: building or fixing a change, before it lands
- setting: the project's settings do not ask for the full test suite

## Recommendation

Run the test files your change touches, by name: while you work, before the reviews, and again after you bring in a newer base. `pick_tests.py --base <base>` names them; when it cannot, choose them yourself and say which you chose. Run the full suite only for a release, or where the project's settings ask for it (`checks.test-scope: full`). Say in the report which tests ran and what failed.

## Rationale

The product owner said it while this work was being built: no full test runs while building. The project's instructions and the brief of each session now say the same.

## Evolve when

a defect reaches a release that the touched tests missed and the full suite would have caught

## Provenance

learned from #1216
