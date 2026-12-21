# Domain: Validating

Built work is checked, on its branch or after it merged, by checks its builder never saw: the hidden eval, run by a script, and auditors of speed, accessibility and security, against the numbers the project set [1]. A script decides the verdict, and it says what was checked and what was not [2]. This domain changes no code and fixes nothing it finds; each failure goes to /fix-work [3] [4].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] document: garura:core/components/commands/validate-work/reference/ice.md:5-17
- [2] code: garura:core/components/commands/validate-work/SKILL.md:10-14
- [3] code: garura:core/components/commands/validate-work/SKILL.md:130-136
- [4] code: garura:core/components/commands/validate-work/scripts/verdict.py:177-180
