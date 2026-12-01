# Research Operating Rules

Operating rules for AI collaborators working in this repository.

1. **Cite every claim.** Every entry in `docs/FINDINGS.md` must point to a real, inspected source in `docs/SOURCES.md` with a URL, year, and author or organisation. Do not cite papers or repositories from memory without verifying them.
2. **Rate evidence strength honestly.** Tag every finding as `Strong` (controlled evaluation, benchmark with ablations, or replicated empirical study), `Moderate` (single-study empirical result or data-backed engineering write-up), or `Anecdotal` (practitioner post, thread, or experience report without controlled comparison).
3. **Separate cross-model from same-model evidence.** When a study tests multi-agent debate or self-critique using copies of the same model family, say so explicitly rather than counting it as cross-model evidence.
4. **Track failure modes alongside wins.** Record negative results, shared blind spots, sycophancy, persuasive wrong answers, and cost/latency overhead with the same rigour as positive results.
5. **Challenge scope drift.** Keep work tied to the five research questions in `README.md`. Record scope or methodology changes in `docs/DECISIONS.md` before expanding into new tooling or benchmarks.
6. **Keep `docs/` compact.** Maintain `docs/FINDINGS.md`, `docs/SOURCES.md`, and `docs/DECISIONS.md` as living documents rather than multiplying one-off summary files.
