# multi-model-review

Research into how practitioners and researchers use more than one language model to review, critique, or adversarially test work: code, research reasoning, designs and prose.

## Origin

In `reasoning-lab` (1 Dec 2026) the owner switched from one model to another mid-session to get a second opinion on a research thesis. The second model corrected several overstated claims made by the first. That raised the question of how other people do this deliberately and what evidence exists that it works.

## Research questions

1. What patterns are in use? Examples include the same task sent to several models and then compared, one model authoring while another critiques, structured debate with a judge, red-team/blue-team roles, and rotating reviewers.
2. What evidence exists that cross-model review catches more errors than self-review or same-model resampling? Where does it fail (shared blind spots, sycophancy toward the other model, a confident wrong answer winning the debate)?
3. What tooling exists: open-source frameworks, IDE and agent features, CI integrations, and personal scripts that people publish?
4. How do people handle the practical problems: cost, context handoff between models, convergence criteria, deciding who wins a disagreement, and keeping a human as the final judge?
5. How does the owner's existing practice compare? The `peer_thread.py` tool in `~/.claude/tools/` runs numbered-turn threads between Claude Code and Antigravity with a turn cap and a status table.

## Docs

- `AGENTS.md`: research operating rules and evidence standards.
- `docs/FINDINGS.md`: sourced findings, each with a citation and a note on how strong the evidence is.
- `docs/SOURCES.md`: bibliography of papers, posts, repositories and tools.
- `docs/DECISIONS.md`: log of scope, methodology, and design decisions.
