---
id: design/an-update-removes-what-an-older-install-left
title: An update removes a file that an older Garura left in a project, by its exact path, and says so. It touches nothing a person may have written.
conditions:
  part: a change that stops writing or moves a file Garura keeps in a project
evolve_when: The install keeps a list of every file each version wrote, and removes by that list.
provenance: learned:1224
seen_on: #1224, #1246
---

# An update removes a file that an older Garura left in a project, by its exact path, and says so. It touches nothing a person may have written.

## Topic

What becomes of a file that Garura wrote in a project and no longer writes.

## Conditions

Any change that takes away, renames or moves a file that an installed Garura laid or wrote in a project.

## Recommendation

In Garura, both ways to install call `lay` in `core/components/plays/install-garura/scripts/context_system.py`, so the removal goes there, in the same change that stops writing the file:

1. **Put it after the new tool is in place,** beside the other leftovers. An install that stops half way then loses nothing.
2. **Name the one exact path,** check it with `os.path.isfile`, remove it, and say so with `info(...)`. Never use a pattern, and never remove the folder around it unless it is empty.
3. **Could a person have written a file of that name?** Then remove it only when the record of the last install names it, as `retire_previous_guide` does.
4. **Take the name out of every other place that allows it,** such as the lint rule `layout.js` and its test.
5. **Test an update** in `test_install.py`: the old file is gone, files of the person beside it are as they were, and a second update works too. `test_defect_an_update_removes_the_old_project_wide_usage_file_and_nothing_else` is the example.

In general: a change that stops writing a file is done only when the copies that exist are dealt with.

The code to follow, in `core/components/plays/install-garura/scripts/context_system.py`:

```
    usage = os.path.join(target, ".garura", "project", "agent-usage.json")
    if os.path.isfile(usage):
        os.remove(usage)
        info("  removed the usage numbers an older install kept at .garura/project/agent-usage.json")
```

## Rationale

Three roles asked how an old file is removed safely while this was built, and nothing answered them.

## Evolve when

The install keeps a list of every file each version wrote, and removes by that list.

## Provenance

learned from #1224
