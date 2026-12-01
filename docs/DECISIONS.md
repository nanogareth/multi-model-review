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

## 2026-12-01 — Phase 2–3 experimental controls and per-class evidence gate

- **Per-class evidence gate:**
  - *Code diffs:* cite `file:line` plus a failing test, a reproducible counterexample input, or a concrete contract/type violation.
  - *Research reasoning and specs:* quote the claim and name a falsifiable failure (an unstated confound, a missing baseline or floor, cited counter-evidence, or a logical/mathematical contradiction).
  - *Technical prose:* cite `file:line` plus a factual error, a broken reference, or an explicit rule violation.
- **Unit of analysis and pilot scope:** Score individual defects rather than whole files. Targeting 4–5 independent defects per defective artifact gives per-category kill bars usable precision without inflating file count. Start with one category—research reasoning and specs, piloted on the `reasoning-lab` test case—before adding code diffs and prose.
- **Directionality control:** Balance Claude-authored and Gemini-authored artifacts, or run both review directions on a paired subset. That separates cross-model diversity from raw reviewer capability (`Song2026`, `Xiang2026`).
- **Selection-bias control and blind scoring:** Source known defects from human-caught bugs, failing tests, or independently planted faults, never from defects caught only by one of the evaluated models. Keep the human scorer blind to which protocol produced each critique.
- **Matched revision step for false flips:** Run outputs from all four protocols (A, B, C, and D) through the same author-revision or acceptance rule so one-shot critics (Protocol B) and multi-turn threads (Protocol D) face identical false-flip and false-alarm scoring.

## 2026-12-01 — Adopt four systematic-review controls from `research_tool`

- **Verbatim-quote provenance:** Tighten the evidence gate for research reasoning and technical prose so every critique cites an exact verbatim quote plus section/line anchor rather than a paraphrase (adapted from `C:\GitHub\research_tool\PROVENANCE.md`).
- **Dual-screener inter-rater agreement:** Track defect-level Jaccard overlap and agreement rate between the two blind reviewers in Protocol C before reconciliation, measuring cross-family independence directly (addressing the single-screener gap in `C:\GitHub\research_tool\METHODOLOGY_REVIEW.md`).
- **Three-way acceptance triage (`Accept / Reject / Uncertain`):** Add an explicit `Uncertain` bucket to the matched acceptance step so borderline findings escalate to the human owner instead of forcing premature flips.
- **Structured bias checklist:** Supply the seven-type bias checklist (selection, publication, confirmation, funding, methodological, reporting, cognitive) from `C:\GitHub\research_tool\SYSTEMATIC_RESEARCH.md` as a concrete rubric aid for research reasoning and prose reviews.
