# multi-model-review

Evidence-based research into using more than one language model family to review, critique, and adversarially test code, research reasoning, designs, and technical prose.

## Motivation

Switching from one model family to another mid-session often catches overstated claims, statistical errors, or logic bugs that the authoring model missed. This repository examines when cross-model review actually beats fresh-context same-model self-review and deterministic verification, where multi-model loops fail (inter-agent sycophancy, persuasive wrong answers, capability confounds, token overhead), and which review protocols hold up under controlled testing.

## Current status and early findings

- **Phase 1 (Literature and tooling sweep) — complete.** Twelve papers, preprints, and open-source tools are logged in [docs/FINDINGS.md](docs/FINDINGS.md) and [docs/SOURCES.md](docs/SOURCES.md), separating same-model from cross-model evidence and rating every claim (`Strong`, `Moderate`, or `Anecdotal`).
  - Frontier models recognize and favor their own generations ([Panickssery et al., 2024](https://arxiv.org/abs/2404.13076)), while diverse cross-family juries outperform single large judges on human alignment and cost ([Verga et al., 2024](https://arxiv.org/abs/2404.18796)).
  - Homogeneous multi-agent debate rarely beats self-consistency or independent voting at matched compute ([Zhang et al., 2025](https://arxiv.org/abs/2502.08788); [Choi et al., 2025](https://arxiv.org/abs/2508.17536)), and free-form debate can degrade accuracy over rounds when sycophancy or confident errors flip a stronger model ([Wynn et al., 2025](https://arxiv.org/abs/2509.05396); [Yao et al., 2025](https://arxiv.org/abs/2509.23055)).
  - Recent cross-model verification studies show partially disjoint fault discovery (~41.2% Jaccard overlap) confounded by reviewer capability ([Song, 2026](https://arxiv.org/abs/2610.01471)) and directional asymmetry in code review ([Xiang et al., 2026](https://arxiv.org/abs/2607.21656)).
- **Phase 2–3 (Controlled ablation) — in progress.** Based on Phase 1, the study reframes multi-model review around **uncorrelated fault discovery paired with evidence-gated verification** rather than free-form debate (see [docs/DECISIONS.md](docs/DECISIONS.md)). A local 24-artifact ground-truthed corpus (research reasoning, code diffs, technical prose, plus 25% audited clean negative controls) compares four protocols: fresh-context same-model self-review, one-shot clean-context cross-model critique, blind parallel critique with inter-rater agreement, and capped sequential peer threads.

## Research questions

1. **Patterns in use:** How do parallel comparison, author-critic splits, juries, blind councils, red-team/blue-team roles, and sequential peer threads differ structurally?
2. **Effectiveness and failure modes:** When does cross-model review catch verifiable errors that fresh-context same-model review misses, and when do shared blind spots, sycophancy, or persuasive errors degrade accuracy?
3. **Tooling landscape:** What open-source frameworks, MCP bridges, IDE plugins, and CI pipelines exist for cross-model review, and how do they gate cost and noise?
4. **Operational constraints:** How do practical workflows handle token overhead, context anchoring, convergence, tie-breaking, and keeping a human as final judge?
5. **Local workflow benchmark:** How does a capped numbered-turn peer-thread workflow (alternating two model families with exact `file:line` citations and an explicit `AGREED / CONTESTED / RESOLVED / OWNER-DECISION` status table) compare against blind parallel and one-shot protocols?

## Repository layout

- [AGENTS.md](AGENTS.md) — research operating rules, citation requirements, and evidence-strength definitions.
- [docs/FINDINGS.md](docs/FINDINGS.md) — sourced findings organized by the five research questions.
- [docs/SOURCES.md](docs/SOURCES.md) — verified bibliography of papers, engineering write-ups, and tools.
- [docs/DECISIONS.md](docs/DECISIONS.md) — log of scope, methodology, and Phase 2–3 experimental controls.
- [scripts/build_corpus.py](scripts/build_corpus.py) — deterministic builder for the local Phase 2 blinded corpus, scoring rubric, and anti-leakage checks (reads local personal repositories not bundled in this repo; materialized bundles stay gitignored under `corpus/`).

## Reproducibility and local boundaries

The literature survey, bibliography, methodology decisions, and corpus-builder logic are all published here. The materialized evaluation bundles (`corpus/`) stay local and gitignored because they sample artifacts from separate personal repositories on disk. Any Phase 3 summary tables and aggregate metrics will be published in [docs/FINDINGS.md](docs/FINDINGS.md) without leaking private source files.

## Licence

- **Code and scripts** (`scripts/`): [MIT License](LICENSE).
- **Documentation and research findings** (`README.md`, `docs/`, `AGENTS.md`): [CC BY 4.0](LICENSE-DOCS).
