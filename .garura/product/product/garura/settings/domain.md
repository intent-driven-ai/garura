# Domain: Settings

A team decides once, in the project's settings of Garura, how much each run of a command checks and writes down, which model does each job, how many tries a builder gets and how finished work lands [1]. One script decides each setting for each part of a run, so no command decides one by its own reading [2] [3].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:48-54
- [2] code: garura:core/components/commands/_shared/depth.py:1-3
- [3] code: garura:core/components/commands/_shared/settings.py:1-6
