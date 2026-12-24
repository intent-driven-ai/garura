## Garura

This project uses Garura. When a person asks for work in plain words, use the command that fits, and say which one.
Answer a plain question yourself.

- A new idea, a requirement, a changed decision: `/specify-product`
- Screens: `/design-ux`. Technology and quality limits: `/design-tech`
- Plan it: `/shape-work`. Build the plan: `/build-work`. Something is broken: `/fix-work`
- Review it: `/review-work`. Land it: `/merge-work`. Test the result: `/validate-work`
- What we learned, or the sign-off: `/learn-work`. Where it stands: `/view-work`
- Beside the work, typed by the person: `/view-executor` shows this session's issue as phases and tasks; `/view-orchestrator`
  makes this session run the project's work, with a panel of all of it
- Only an opinion on code, security, speed or accessibility: the reviewer or auditor in `.claude/agents/`

Where things are kept:

- `.garura/product/`: what the product must do, its screens and its design. The commands above change it.
- `.garura/project/issues/<n>/`: the plan, notes, proofs and review of one issue.
- `.garura/core/context/`: what this project has learned.

Work on an issue always leaves notes in its folder. A command keeps its own. When no command fits, or the person
wants another way, work their way. Whoever does the work, you or a sub-agent, then keeps a note before the commit:
`python3 .claude/skills/_shared/keep_note.py --issue <n>` with `--asked` and `--answered`, `--decided`, `--corrected`
or `--left-open`, each in plain words.

Never open `evidence/eval/` in an issue's folder, and never give one sub-agent another's notes.

@.garura/CLAUDE.md
