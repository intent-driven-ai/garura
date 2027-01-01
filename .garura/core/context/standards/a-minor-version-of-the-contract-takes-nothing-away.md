---
id: standards/a-minor-version-of-the-contract-takes-nothing-away
title: A minor version of the context tool's contract only adds. A value that is no longer given stays allowed, and what was valid stays valid.
conditions:
  part: a change to what the context tool takes or gives back
evolve_when: The contract gets a new file for a new major version, and the older one is taken away.
provenance: learned:1246
seen_on: #1240, #1246
---

# A minor version of the context tool's contract only adds. A value that is no longer given stays allowed, and what was valid stays valid.

## Topic

How the version of the context tool's contract goes up, and what may change in it.

## Conditions

Any change to a request, an answer or a rule in the contract of the context tool.

## Recommendation

In Garura, the contract is `core/tools/context/contract/v6.json`. It follows semantic versioning:

- **A minor version only adds:** a new verdict, a new field that may be left out. Raise `version`, such as 6.4.0 to 6.5.0, and leave `contract_version` as it is.
- **A value the tool no longer gives stays in the list.** `seen-once` is still allowed although `judge` never answers it any more.
- **Anything that would refuse what was valid needs a new file,** `v7.json`, with a new `contract_version`.
- **Write one sentence in `description`** on what the new version adds, and say there that nothing that was valid stops being valid.
- **Show it in the samples:** a good one in `contract/samples/`, and one that breaks the new rule in `contract/samples/broken/`. Put the rule itself in `check_contract.py`, then run that script. It does not notice a value you took out when no sample holds it.

The code to follow, in `core/tools/context/contract/v6.json`:

```
            "already-said",
            "seen-once",
            "not-a-lesson",
            "not-judged"
```

## Rationale

One change stopped giving a verdict and added another. Both are in the same minor line, because the old verdict stayed allowed.

## Evolve when

The contract gets a new file for a new major version, and the older one is taken away.

## Provenance

learned from #1246
