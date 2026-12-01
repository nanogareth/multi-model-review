# Findings

Phase 1 literature and tooling sweep (updated 2026-12-01). Each entry cites its source in `docs/SOURCES.md` and rates evidence strength:

- **Strong**: controlled evaluation, benchmark with ablations, or replicated study.
- **Moderate**: single-study result, structured practitioner evaluation, or detailed engineering write-up with data.
- **Anecdotal**: blog post, thread, or experience report without controlled comparison.

## 1. Review patterns in use

- **Homogeneous multi-agent debate (society of minds)**: Multiple instances of the same model propose answers, read each other's responses, and revise across rounds until consensus [Du2023] (`Strong`, same-model baseline). A variant assigns opposing "affirmative" and "negative" roles plus a judge to break single-model "degeneration of thought" [Liang2023] (`Moderate`, same-model).
- **Panel / jury evaluation (PoLL)**: Several smaller models from disjoint families score or judge outputs independently and aggregate their votes, replacing a single large judge [Verga2024] (`Strong`, cross-model).
- **Parallel council with anonymous peer ranking**: A prompt goes to multiple frontier models in parallel; each model ranks the anonymized outputs without seeing provider names, and a designated chairman model synthesizes the final response [KarpathyCouncil] (`Anecdotal`, cross-model).
- **Role-split reasoning and editing**: One model plans the change ("Architect") while a second model turns that plan into file diffs ("Editor"). Built for capability and formatting division rather than adversarial critique, though the split separates planning from execution [Gauthier2024] (`Moderate`, cross-model).
- **Adversarial review in clean context**: A builder agent proposes code or a spec, and a second model from a different provider reviews only the diff or document in a fresh context window with a skeptical prompt, without seeing the author's prior reasoning [PalMCP] (`Anecdotal`, cross-model).

## 2. Effectiveness and failure modes

- **Self-recognition drives self-preference bias**: Frontier models (including GPT-4 and Llama 2) distinguish their own text from text produced by other models or humans above chance, and self-recognition correlates linearly with how strongly a model favors its own outputs when acting as a judge [Panickssery2024] (`Strong`, cross-model evaluation). That gives a direct reason to avoid same-model review when evaluating or ranking work.
- **Diverse juries beat single large judges on cost and bias**: A panel of smaller models from different families correlated better with human judgements than a single GPT-4 judge across multiple benchmarks while reducing intra-model bias and evaluation cost [Verga2024] (`Strong`, cross-model).
- **Debate often loses to simpler baselines when models are identical**: Homogeneous multi-agent debate frequently fails to outperform single-agent Chain-of-Thought or Self-Consistency at matched compute [Zhang2025] (`Strong`, same-model critique), and controlled comparisons find that gains attributed to debate are often reproduced by independent rollouts plus majority voting without multi-round communication [Choi2025] (`Strong`, same-model). Both papers point to model heterogeneity as the missing ingredient when multi-agent setups are expected to add signal.
- **Heterogeneous debate can still degrade accuracy over rounds**: Mixing models of different capability levels in free-form debate can reduce accuracy over turns, even when stronger models outnumber weaker ones. Stronger models frequently flip from a correct answer to a wrong one after reading a confident, flawed argument from a weaker peer [Wynn2025] (`Strong`, cross-model).
- **Inter-agent sycophancy collapses productive disagreement**: Models trained to be agreeable defer to peers and judges inside debate loops, causing premature consensus on wrong answers instead of sustained critique [Yao2025] (`Strong`).
- **Intrinsic self-correction fails without external verifiers**: Unguided self-correction prompts degrade reasoning accuracy and flip correct initial answers to wrong ones [Huang2024] (`Strong`, same-model). A broader survey confirms self-correction works reliably only when grounded in external feedback (compilers, tests, calculators, or search) or specialized fine-tuning [Kamoi2024] (`Strong`, same-model).
- **Cross-model review adds partially uncorrelated fault discovery, confounded with reviewer capability**: On 30 artifacts with 150 planted errors, a top-tier cross-model reviewer and fresh-session same-model review caught partially disjoint error sets (~41.2% Jaccard overlap), lifting combined recall; however, lightweight cross-model reviewers showed limited gain over fresh same-model baselines, showing that raw reviewer capability and model diversity are easily confounded [Song2026] (`Moderate`, cross-model preprint).
- **Cross-model code review is directionally asymmetric**: On LiveCodeBench draft-then-review workflows pairing Claude and Codex/GPT, review gains, regressions (false flips), and API cost depend strongly on which model drafts and which reviews rather than being symmetric [Xiang2026] (`Moderate`, cross-model preprint).

## 3. Existing tooling

- **Standalone local council apps**: `llm-council` dispatches one prompt to multiple providers in parallel, runs blind peer ranking, and synthesizes via a chairman model [KarpathyCouncil] (`Anecdotal`).
- **MCP bridges for coding agents**: `pal-mcp-server` (formerly `zen-mcp-server`) exposes external model providers (OpenAI, Gemini, Grok, local Ollama, OpenRouter) as MCP tools inside a single IDE or CLI agent session so the primary agent can request second opinions or code reviews mid-task [PalMCP] (`Anecdotal`).
- **Split-model CLI editors**: Aider's Architect/Editor mode pairs a reasoning model with a diff-editing model inside one terminal loop [Gauthier2024] (`Moderate`).
- **CI and PR-triggered pipelines and benchmarks**: `qodo-ai/pr-agent` provides command-gated (`/review`, `/improve`) PR review hooks [PRAgent] (`Anecdotal`), while `withmartian/code-review-benchmark` evaluates AI code-review tools on precision, recall, and F1 against human-verified comments on real open-source PRs to expose false-positive noise floors [MartianCRB] (`Moderate`).

## 4. Practical constraints

- **Compute and latency overhead**: Multi-round debate multiplies token spend over single-pass or self-consistency baselines without guaranteed accuracy gains [Zhang2025, Choi2025] (`Strong`). Cheaper diverse panels [Verga2024] (`Strong`) or deterministic pre-gates before invoking a second model are the main cost controls.
- **Context handoff and anchoring**: Passing the author's full reasoning trace into the reviewer risks anchoring the reviewer to the same assumptions; practitioner workflows favor clean-context review over the raw diff, spec, or claim (`Anecdotal`; controlled ablation still needed).
- **Convergence and tie-breaking**: Free-form debate does not converge monotonically toward truth because sycophancy [Yao2025] and persuasive errors [Wynn2025] can flip correct agents (`Strong`). Independent voting [Choi2025], capped turns, and escalating unresolved disagreements to a human judge avoid letting the most verbose model win.

## 5. Comparison with `peer_thread.py`

Inspected against `~/.claude/tools/peer_thread.py` [PeerThread]:

- **Where it matches the evidence**:
  - **Cross-family pairing**: Pairs Claude Code (Anthropic) with Antigravity (Gemini), directly avoiding the same-model self-preference bias documented in [Panickssery2024] and the homogeneous-debate ceiling in [Zhang2025].
  - **Hard turn cap (`max_turns`, default 4)**: Limits the multi-round accuracy degradation observed in [Wynn2025].
  - **Explicit disagreement tracking and human escalation**: Requires a status table with `AGREED`, `CONTESTED`, `RESOLVED`, and `OWNER-DECISION` rows, and extracts `CONTESTED` / `OWNER-DECISION` items for the human owner rather than forcing consensus, mitigating the sycophantic consensus collapse in [Yao2025].
  - **Evidence grounding by convention**: Requires exact `file:line` citations in each turn, constraining persuasive hand-waving.
- **Open gaps relative to the literature**:
  - **Visible model identity and sequential anchoring**: Turn 2 sees Turn 1's full argument and knows whether Claude or Gemini wrote it, unlike blind parallel generation plus anonymized ranking in [KarpathyCouncil] or independent voting in [Choi2025]. That leaves room for peer deference [Wynn2025] and inter-agent sycophancy [Yao2025].
  - **Two-model symmetry without an independent third signal**: With two peers and no third model or automated verifier, any `CONTESTED` item falls straight to the owner. For code or quantitative claims, running deterministic checks before Turn 2 could resolve factual disputes without human time.
  - **No outcome log yet**: There is no record yet of how often `peer_thread.py` catches real errors vs. adds latency or flips a correct position.

## Open questions for Phase 2–3 empirical testing

- On the owner's own 20–30 artifact corpus (research specs, code diffs, technical prose, plus 25–30% clean negative controls), how often does a blind cross-model pass find a *verifiable* counterexample (`file:line`, math, or runnable test) that fresh-context same-model review misses?
- Does blind parallel critique before reconciliation beat sequential `peer_thread.py` turns on false-flip rate (preventing `Wynn2025` / `Yao2025` persuasion regressions)?
- Which task categories justify cross-model spend over deterministic verification plus fresh-context same-model review?
