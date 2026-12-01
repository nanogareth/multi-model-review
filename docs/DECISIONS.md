# Decisions

Concise log of scope, methodology, and design decisions for `multi-model-review`.

## 2026-12-01 — Initial repository scope and structure

- **Decision:** Keep the repository focused on evidence-backed research into cross-model review, critique, and adversarial testing across code, research reasoning, designs, and prose, anchored by the five questions in `README.md`.
- **Docs layout:** Living documents under `docs/` (`FINDINGS.md`, `SOURCES.md`, `DECISIONS.md`) plus `AGENTS.md` for operating rules and `PROJECT.yaml` for portfolio tracking.
- **Evidence bar:** Every claim in `docs/FINDINGS.md` must cite an entry in `docs/SOURCES.md` and carry an explicit strength rating (`Strong`, `Moderate`, or `Anecdotal`).

## 2026-12-01 — Reframe core question around uncorrelated fault discovery and 4-phase strategy

- **Decision:** Reframe the target mechanism from "multi-round adversarial debate" to **uncorrelated fault discovery paired with evidence-gated verification**. A second model family is evaluated as an independent counterexample generator (blind, clean-context critique accepted only when backed by a `file:line` contradiction, counterexample, or runnable check), not as a debating judge.
- **Rationale:** Empirical findings (`Wynn2025`, `Yao2025`, `Choi2025`) show free-form multi-round debate amplifies persuasive error flips and sycophancy. Stopping fluent persuasion from wasting compute requires terminating claims in external verification rather than rhetoric.
- **4-phase strategy:**
  1. **Phase 1 (Targeted literature sweep):** Close the three gaps in `docs/FINDINGS.md` — cross-model review on code and research reasoning, blind/independent critique vs. sequential review and self-correction limits, and verified primary repos/benchmarks for CI/PR multi-model review tools.
  2. **Phase 2 (Ground-truthed personal corpus):** Assemble 20–30 real artifacts across research reasoning/specs, code diffs, and technical prose with known defects, plus 25–30% clean negative controls to measure false alarms and false flips.
  3. **Phase 3 (Four-protocol ablation):** Compare (A) deterministic checks + fresh-context same-model self-review, (B) one-shot clean-context cross-model critic, (C) blind parallel critique + single reconciliation pass, and (D) sequential `peer_thread.py` (2–4 turns) on true catches, false flips, false-alarm noise, and cost.
  4. **Phase 4 (Targeted tooling upgrade):** Modify `~/.claude/tools/peer_thread.py` only for features that beat Baseline A in Phase 3 (e.g., blind initial pass, pre-Turn-2 deterministic checks, append-only outcome log).
- **Kill bar:** Drop cross-model review for any task category where it fails to beat fresh-context same-model self-review on verifiable defect detection or produces more false flips than true catches.
