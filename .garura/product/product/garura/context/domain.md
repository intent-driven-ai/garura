# Domain: Context

Garura's agents decide from context in three tiers: the issue's own short-term context, the project's context, and Phoenix context, which every project on a machine shares [1]. One tool finds it, so no agent goes looking through folders, and each issue keeps its own short-term context so one piece of work never changes what another reads [2] [1]. The tool writes only to the issue's short-term context; a lesson reaches the project only on a person's yes, and Phoenix context only as a submission its reviewer lets in [3]. Each decision an agent makes keeps the trace of the context lines it rested on, so a person can check it and see when a source changed [4].

## Sources
- Checked against: garura 57f4aa9c7a7a1bfa84b0e4be199a52db05482344
- [1] code: garura:core/tools/context/context.py:38-46
- [2] document: garura:README.md:96-100
- [3] code: garura:core/tools/context/context.py:48-52
- [4] code: garura:core/tools/context/citations.py:6-12
