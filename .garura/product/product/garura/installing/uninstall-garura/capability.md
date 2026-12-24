# Capability: Remove exactly what an install placed

Serves: bi-28

The admin tool uninstall reads the install record a project holds and takes out exactly the parts, settings and tools it names, puts back what the person had where a part was laid, and keeps the team's work [1] [2] [3]. It is the reverse of the install [4] [5].

**For:** a team leaving Garura; the person runs the admin tool from a clone of Garura, as it is never installed into a project [1] [6].
**Out:** an install that stopped before its record was written, which uninstall cannot see (D19); installing and upgrading, which the install does.
**Recommended, not built, approved:** show what goes and what stays, and remove on a yes (R47); take Garura out through the one line, with no clone (R48). The side panels (R80, R81), once laid, go like any part the record names.
**Never:** removes a file the record does not name, or one outside the project's folder; removes Phoenix context or the pages an older install laid on the machine [7] [8] [9].

## Rules

- Without an install record nothing was installed here: nothing changes, so a second uninstall does nothing [2] [10].
- Only Garura's instructions written beside the project's own go; an instructions file the install wrote where the project had none stays [11] [12].
- A part named by a link is taken away, never what the link leads to [13].
- Short-term context, the project's context and Garura's folders go only when they are empty [3] [14] (proven by [15]).
- The record itself is the last thing removed [16].

## Actions

|Action|Who|Gives|Gets back|Refused when (and the message)|
|---|---|---|---|---|
|Uninstall|person, from a clone|the project's folder|what was removed and how many; what was put back|the folder is not there: "target is not a directory: <path>"; the record cannot be read: "manifest unreadable: <why>"; there is no record: "nothing to do — no install manifest at <path>"|
|Show what would go|person, from a clone|the project's folder, as a dry run|what would be removed and put back, and how many|the folder is not there: as in Uninstall; the record cannot be read: as in Uninstall; there is no record: as in Uninstall|
|Purge the coding tool's settings|person, from a clone|the project's folder, with the purge|each machine-wide setting removed|the purge was not asked: "kept host config <path> (use --purge to remove)"|
|Put back what the person had|product|the parts the record kept beside|each part in its own place|something else is in its place: "your own <part> stays at <kept>, because something else is in its place now"; its place is outside the project: no message, because it is never touched|
|Take out the context tool and its guide|product|the record's context system|the tool, its settings and the guide gone|the instructions file holds no block of Garura's: no message, because the file stays as it is|
|Leave what the team made|product|the project's folder|"left <folder> as it is: an older install laid it, and Garura no longer uses it"|a folder still holds work: no message, because only an empty folder goes|

Messages as the code words them.

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/components/plays/uninstall-garura/SKILL.md:9-12
- [2] code: garura:core/components/plays/uninstall-garura/SKILL.md:20-25
- [3] code: garura:core/components/plays/uninstall-garura/SKILL.md:30-39
- [4] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:2-10
- [5] document: garura:README.md:229
- [6] document: garura:core/grounding/glossary.md:18
- [7] code: garura:core/components/plays/uninstall-garura/SKILL.md:100-107
- [8] code: garura:core/components/plays/uninstall-garura/SKILL.md:61-65
- [9] code: garura:core/components/plays/install-garura/scripts/persons_files.py:56-60
- [10] code: garura:core/components/plays/uninstall-garura/SKILL.md:87
- [11] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:161-165
- [12] code: garura:core/components/plays/install-garura/scripts/adapters/claude.py:127-129
- [13] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:56-58
- [14] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:210-227
- [15] test: garura:core/components/plays/install-garura/scripts/test_install.py:901-905
- [16] code: garura:core/components/plays/uninstall-garura/scripts/uninstall.py:207-208
