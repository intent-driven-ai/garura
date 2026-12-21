# Domain: Tracking

A team keeps its issues and pull requests where it already works: on GitHub, on GitLab, or as plain files in the project when it has no tracker [1] [2]. Every command reads and writes them through one client, so the tracker is one setting and no command names it [3]. One helper names every place Garura keeps its work in the project [4].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/config.yaml:8-14
- [2] document: garura:README.md:127-130
- [3] code: garura:core/components/commands/_shared/tracker.py:5-14
- [4] code: garura:core/components/commands/_shared/places.py:2-15
