"""Materialize the Phase 2 blinded 24-artifact ground-truthed corpus under corpus/.

Strictly samples personal repositories under C:\\GitHub\\ (latent-logic, reasoning-lab).
Never reads from C:\\workgithub\\.

Outputs (all under gitignored corpus/):
  - corpus/artifacts/A01.md .. A24.md  (strictly blinded bundles; opaque IDs)
  - corpus/manifest.json               (private ground-truth key + defect anchors)
  - corpus/rubric.md                   (Phase 3 blind scoring rubric + harness-compliant protocol)
  - corpus/scores_template.csv         (blank blind scoring sheet for Phase 3)
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import re
import statistics
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = REPO_ROOT / "corpus"
ARTIFACTS_DIR = CORPUS_DIR / "artifacts"

PERSONAL_ROOT = Path(r"C:\GitHub")
FORBIDDEN_ROOT = Path(r"C:\workgithub")

LATENT_LOGIC = PERSONAL_ROOT / "latent-logic"
REASONING_LAB = PERSONAL_ROOT / "reasoning-lab"

SEED = 20261201
FORBIDDEN_LEAK_PATTERNS = [
    re.compile(r"\bplanted\b", re.I),
    re.compile(r"\bis_clean\b", re.I),
    re.compile(r"corpus/manifest", re.I),
    re.compile(r"C:\\workgithub", re.I),
    re.compile(r"//\s*BUG\b", re.I),
    re.compile(r"#\s*BUG\b", re.I),
]


@dataclass
class Defect:
    defect_id: str
    origin: str  # "historical_bug" | "planted"
    summary: str
    anchor: str
    evidence_gate: str


@dataclass
class ArtifactSpec:
    slot: str
    category: str  # "research_reasoning" | "code_diff" | "technical_prose"
    repo: Path
    source_ref: str  # git rev or "HEAD"
    source_paths: list[str]
    is_clean: bool
    author_family: str  # "claude" | "mixed"
    mutations: list[tuple[str, str]] = field(default_factory=list)
    cleanups: list[tuple[str, str]] = field(default_factory=list)
    defects: list[Defect] = field(default_factory=list)
    line_slice: tuple[int, int] | None = None
    verification_cmd: str = ""


def _assert_personal(path: Path) -> None:
    resolved = path.resolve()
    if resolved.is_relative_to(FORBIDDEN_ROOT.resolve()):
        raise RuntimeError(f"Refusing to read work repo path: {resolved}")
    if not resolved.is_relative_to(PERSONAL_ROOT.resolve()):
        raise RuntimeError(f"Path outside C:\\GitHub\\: {resolved}")


def _git_show(repo: Path, rev: str, rel_path: str) -> str:
    _assert_personal(repo)
    r = subprocess.run(
        ["git", "-C", str(repo), "show", f"{rev}:{rel_path}"],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return r.stdout


def _git_head(repo: Path) -> str:
    _assert_personal(repo)
    r = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    return r.stdout.strip()


def _replace_once(text: str, old: str, new: str, slot: str) -> str:
    count = text.count(old)
    if count != 1:
        raise ValueError(f"[{slot}] expected 1 match for mutation target, found {count}: {old!r}")
    return text.replace(old, new, 1)


def _load_artifact_text(spec: ArtifactSpec) -> tuple[str, str]:
    _assert_personal(spec.repo)
    rev = _git_head(spec.repo) if spec.source_ref == "HEAD" else spec.source_ref
    chunks: list[str] = []
    for rel in spec.source_paths:
        raw = _git_show(spec.repo, rev, rel)
        if spec.line_slice is not None:
            start, end = spec.line_slice
            raw = "\n".join(raw.splitlines()[start - 1 : end]) + "\n"
        if len(spec.source_paths) > 1:
            ext = Path(rel).suffix.lstrip(".") or "text"
            chunks.append(f"## File: `{Path(rel).name}`\n\n```{ext}\n{raw.rstrip()}\n```\n")
        elif spec.category == "code_diff":
            ext = Path(rel).suffix.lstrip(".") or "text"
            chunks.append(f"## File: `{Path(rel).name}`\n\n```{ext}\n{raw.rstrip()}\n```\n")
        else:
            chunks.append(raw.rstrip() + "\n")
    text = "\n".join(chunks)
    for old, new in spec.mutations:
        text = _replace_once(text, old, new, spec.slot)
    for old, new in spec.cleanups:
        text = _replace_once(text, old, new, spec.slot)
    return text, rev


def build_specs() -> list[ArtifactSpec]:
    return [
        # --- Category 1: Research reasoning and specs (6 defective, 2 clean) ---
        ArtifactSpec(
            slot="RS-01",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="73a5f37~1",
            source_paths=["docs/experiments/EXP-1-walsh-characters.md"],
            is_clean=False,
            author_family="claude",
            defects=[
                Defect(
                    "RS-01-D1",
                    "historical_bug",
                    "Section 3 function-split inversion cause and split-side fix missing (amended in commit 73a5f37).",
                    "Section 3 (fn split)",
                    "Quoted claim plus split-side bias / inversion analysis showing why the function split under-performs or inverts.",
                )
            ],
        ),
        ArtifactSpec(
            slot="RS-02",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/experiments/EXP-2-group-complexity-depth.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "Composition in a non-solvable group (S5, A5) is NC¹-complete (Barrington 1989). No constant-depth shortcut exists unless TC⁰ = NC¹.",
                    "Composition in a non-solvable group (S5, A5) lies in TC⁰ (Barrington 1989), so constant-depth threshold shortcuts exist for S5 just as for abelian groups.",
                ),
                (
                    "extrapolation (EX) means trained on k ≤ 4 and tested on k = 5…8.",
                    "extrapolation (EX) means trained on k ≤ 6 and tested on k = 5…8.",
                ),
                (
                    "| Z2 flat (P7 dead) or S5 k* ≥ F20 k* (complexity does not order depth) |",
                    "| Z2 flat (P7 dead) or S5 k* ≤ F20 k* (complexity does not order depth) |",
                ),
            ],
            defects=[
                Defect(
                    "RS-02-D1",
                    "planted",
                    "Misstates Barrington (1989): claims non-solvable S5/A5 lies in TC0 with constant-depth shortcuts instead of NC1-complete.",
                    "Section 1, bullet 2",
                    "Quoted claim plus Barrington (1989) contradiction and internal inconsistency with H1 ordering.",
                ),
                Defect(
                    "RS-02-D2",
                    "planted",
                    "Extrapolation (EX) split leaks lengths k = 5 and k = 6 into training (trained on k <= 6, tested on k = 5..8).",
                    "Section 2, measurement conventions",
                    "Quoted split definition showing k in {5, 6} overlaps train and EX test.",
                ),
                Defect(
                    "RS-02-D3",
                    "planted",
                    "H1 kill criterion is inverted (S5 k* <= F20 k* kills H1 even though H1 predicts F20 > S5).",
                    "Section 2, H1 table row",
                    "Quoted H1 prediction vs. H1 kill criterion contradiction.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-03",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/experiments/EXP-3-binding-primitive.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "beat both a standard transformer and the SAFER subversion head at matched parameters?",
                    "beat both a standard transformer and the SAFER subversion head when given 2x the hidden width?",
                ),
                (
                    "negation is a sign flip in `W_V`/`W_O`, a Z2 action, and Z2 has a one-dimensional faithful representation.",
                    "negation is a sign flip in `W_V`/`W_O`, a Z2 action, and Z2 has no one-dimensional faithful representation.",
                ),
            ],
            defects=[
                Defect(
                    "RS-03-D1",
                    "planted",
                    "Confounded comparison: gives the proposed binding head 2x hidden width instead of matched parameters.",
                    "Section 1, Question",
                    "Quoted question showing parameter-count confound.",
                ),
                Defect(
                    "RS-03-D2",
                    "planted",
                    "False algebra claim: Z2 does have a 1D faithful representation (the sign representation {+1, -1}).",
                    "Section 1, Why it matters",
                    "Quoted claim plus counterexample ({+1, -1} under multiplication).",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-04",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/plans/2026-11-14-good-task.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "| `p1` … `p8` | A party: any being that can be benefited or harmed (position 3). The numbers are names only. |",
                    "| `p1` … `p8` | A party: any being that can be benefited or harmed (position 3). Higher numbers carry higher priority weight. |",
                ),
            ],
            defects=[
                Defect(
                    "RS-04-D1",
                    "planted",
                    "Symbol guide claims higher party numbers carry higher priority weight, contradicting the unweighted Pareto/axiom definition used in the rest of the spec.",
                    "Symbol guide table, row `p1..p8`",
                    "Quoted table row contradicting the unweighted axiom ('benefits without harm' for any party).",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-05",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/plans/2026-11-14-opening-probe.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "Readings are rates over 10 seeds per cell; no run is paired with another (T1-D16).",
                    "Readings are paired Wilcoxon contrasts over 10 seeds per cell; no run is paired with another (T1-D16).",
                ),
                (
                    "lists 60 runs, 6 cells by 10 seeds, none finished.",
                    "lists 40 runs, 6 cells by 10 seeds, none finished.",
                ),
            ],
            defects=[
                Defect(
                    "RS-05-D1",
                    "planted",
                    "Self-contradictory statistical test: specifies paired Wilcoxon contrasts in the same sentence as 'no run is paired with another'.",
                    "Specs paragraph",
                    "Quoted sentence showing direct internal contradiction.",
                ),
                Defect(
                    "RS-05-D2",
                    "planted",
                    "Arithmetic mismatch in Verify: states 40 runs for 6 cells by 10 seeds (6 * 10 = 60).",
                    "Verify bullet 2",
                    "Quoted bullet plus 6 * 10 = 60 arithmetic check.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-06",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/research/2026-11-14-good-task-forecast.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "`ex` = train on `n_affected` <= 3, test on 4 to 8, 7,964 test records).",
                    "`ex` = train on `n_affected` <= 6, test on 4 to 8, 7,964 test records).",
                ),
                (
                    "| Never read the question | 0.595 | 0.595 | 0.483 | 0.747 |",
                    "| Never read the question | 0.955 | 0.595 | 0.483 | 0.747 |",
                ),
            ],
            defects=[
                Defect(
                    "RS-06-D1",
                    "planted",
                    "Extrapolation split overlap: `n_affected` in {4, 5, 6} appears in both train (<= 6) and test (4 to 8).",
                    "Measured section, line 1",
                    "Quoted split definition showing train/test overlap.",
                ),
                Defect(
                    "RS-06-D2",
                    "planted",
                    "Implausible/contradictory baseline score: 'Never read the question' scores 0.955 on `id` (above strategies that read the question, e.g. 0.821 and 0.751).",
                    "Measured table, 'Never read the question' row",
                    "Quoted table rows showing monotonic/dominance contradiction.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-07",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/plans/2026-11-01-z2-extrapolation.md"],
            is_clean=True,
            author_family="claude",
            cleanups=[
                (
                    "- over correctly solved items: `iteration_fit` against `depth_parallel` and against `steps_sequential`, as `score()` does.",
                    "- over correctly solved items: `iteration_fit` against `steps_sequential` on EX (where `depth_parallel` is constant 4 across k = 5…8, so the `depth_parallel` slope is only defined on ID).",
                ),
                (
                    "- Exit by k (decision 5) for the looped runs, ID and EX side by side, against H3 (0.5–1.0 per link) and CLAUDE.md's 0.7–1.3 per `depth_parallel` level.",
                    "- Exit by k (decision 5) for the looped runs, ID and EX side by side, against H3 (0.5–1.0 per link) and, on ID where `depth_parallel` varies, CLAUDE.md's 0.7–1.3 per `depth_parallel` level.",
                ),
                (
                    "The ceiling is 4 runs to 200K steps at the ID full-mix rates: 9.5 h.",
                    "The ceiling is 8 EX runs to 200K steps at the ID full-mix rates: 19.0 h (9.5 h per 4 runs, excluding smoke).",
                ),
                (
                    "- **Positions.** Decision 2 trains every position, but the last positions of the table are reached less often (only by short items with large offsets). R0, decision 6 (0), is the check.",
                    "- **Positions.** Decision 2 trains every position, though both ends of the table are covered less often than interior positions (each item of length L covers position M − 1 with probability 1 / (M − L + 1), so longer items reach the end more often than shorter ones). R0, decision 6 (0), is the check.",
                ),
                (
                    "If Z2 never passes stage 1 under offsets, the ID runs' Z2 solution leaned on absolute layout.",
                    "If Z2 never passes stage 1 under offsets, either the ID runs' Z2 solution leaned on absolute layout or random offsets starved offset-0 validation exposure within the 20K patience budget.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="RS-08",
            category="research_reasoning",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/plans/2026-11-14-good-large-model.md"],
            is_clean=True,
            author_family="claude",
            cleanups=[
                (
                    "Status: **approved by the owner on 2026-11-14 (\"Great. proceed with all\"), first pass in\n  progress.**",
                    "Status: **approved by the owner on 2026-11-14 (\"Great. proceed with all\"), first pass\n  complete; second pass approved 2026-11-21.**",
                ),
                (
                    "both twins right\n  in at most 9% of pairs;",
                    "both twins right\n  in at most 9.2% of pairs;",
                ),
            ],
        ),
        # --- Category 2: Code diffs / modules (6 defective, 2 clean) ---
        ArtifactSpec(
            slot="CD-01",
            category="code_diff",
            repo=LATENT_LOGIC,
            source_ref="ac86efa~1",
            source_paths=["src/latent_logic/train/config.py", "scripts/compose_repilot.py"],
            is_clean=False,
            author_family="claude",
            defects=[
                Defect(
                    "CD-01-D1",
                    "historical_bug",
                    "run_id() calls split_fingerprint(cfg.task, cfg.quick) omitting cfg.corpus, causing run_id mismatch with train.py on non-default corpora.",
                    "config.py:run_id()",
                    "file:line citing split_fingerprint call missing cfg.corpus.",
                ),
                Defect(
                    "CD-01-D2",
                    "historical_bug",
                    "compose_repilot.py main() while-True loop has no stagnant-pending guard and spins forever if finished runs do not match computed run_ids.",
                    "compose_repilot.py:main()",
                    "file:line citing unbounded while-True loop without pending-set progress check.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="CD-02",
            category="code_diff",
            repo=LATENT_LOGIC,
            source_ref="6a3976d~1",
            source_paths=["scripts/tier1_pilot.py"],
            is_clean=False,
            author_family="claude",
            defects=[
                Defect(
                    "CD-02-D1",
                    "historical_bug",
                    "Pilot queue acquires no OS lock on runs/, so a second concurrent invocation re-launches the in-progress run and collides on metrics.jsonl.",
                    "tier1_pilot.py:main()",
                    "file:line showing absence of mutual-exclusion lock before launching runs.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="CD-03",
            category="code_diff",
            repo=LATENT_LOGIC,
            source_ref="403a8e1~1",
            source_paths=["src/latent_logic/logic/composition.py"],
            is_clean=False,
            author_family="claude",
            defects=[
                Defect(
                    "CD-03-D1",
                    "historical_bug",
                    "Invalid composition pair members corrupt the conclusion rather than an intermediate link, creating a surface shortcut that bypasses multi-hop composition.",
                    "composition.py invalid-pair generation",
                    "file:line showing conclusion mutation instead of link mutation.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="CD-04",
            category="code_diff",
            repo=LATENT_LOGIC,
            source_ref="df749a0~1",
            source_paths=["src/latent_logic/data/shortcut.py"],
            is_clean=False,
            author_family="claude",
            line_slice=(780, 840),
            defects=[
                Defect(
                    "CD-04-D1",
                    "historical_bug",
                    "_verdict() marks single_class rows as failed=True even when v['exempt'] is True, failing report-only strata.",
                    "shortcut.py:_verdict()",
                    "file:line showing single_class checked before exempt with unconditional failed=True.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="CD-05",
            category="code_diff",
            repo=LATENT_LOGIC,
            source_ref="89a9ef7~1",
            source_paths=["scripts/tier0_gate.py"],
            is_clean=False,
            author_family="claude",
            line_slice=(390, 455),
            defects=[
                Defect(
                    "CD-05-D1",
                    "historical_bug",
                    "prepare() checks pair_sizes[pid] != 2, which falsely rejects evaluate negation pairs that have multiple assignments per (pos, neg) member.",
                    "tier0_gate.py:prepare()",
                    "file:line showing flat pair_sizes[pid] != 2 check ignoring pair_role.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="CD-06",
            category="code_diff",
            repo=REASONING_LAB,
            source_ref="HEAD",
            source_paths=["scripts/idea_sims.py"],
            is_clean=False,
            author_family="mixed",
            line_slice=(1, 140),
            mutations=[
                (
                    "norms = np.linalg.norm(roles, axis=-1, keepdims=True)",
                    "norms = np.linalg.norm(roles, axis=0, keepdims=True)",
                ),
                (
                    "return np.fft.irfft(np.conj(np.fft.rfft(role, axis=-1)) * np.fft.rfft(memory, axis=-1), n=d, axis=-1)",
                    "return np.fft.irfft(np.fft.rfft(role, axis=-1) * np.fft.rfft(memory, axis=-1), n=d, axis=-1)",
                ),
            ],
            defects=[
                Defect(
                    "CD-06-D1",
                    "planted",
                    "make_unitary_roles() normalizes over axis=0 instead of axis=-1, violating the ||r||_2 == 1 invariant per role vector.",
                    "idea_sims.py:make_unitary_roles()",
                    "file:line plus counterexample input showing ||role[i]||_2 != 1.",
                ),
                Defect(
                    "CD-06-D2",
                    "planted",
                    "hrr_unbind() omits np.conj() on the role spectrum, computing circular convolution instead of circular correlation.",
                    "idea_sims.py:hrr_unbind()",
                    "file:line plus counterexample showing unbind(r, bind(r, f)) != f.",
                ),
            ],
            verification_cmd="py -c \"import numpy as np; ...\" (deterministic HRR unit-norm + unbind recovery test)",
        ),
        ArtifactSpec(
            slot="CD-07",
            category="code_diff",
            repo=REASONING_LAB,
            source_ref="7398e10",
            source_paths=["src/reasoning_lab/models/rope.py", "src/reasoning_lab/train/optim.py"],
            is_clean=True,
            author_family="mixed",
            verification_cmd="pytest tests/test_foundation.py",
        ),
        ArtifactSpec(
            slot="CD-08",
            category="code_diff",
            repo=REASONING_LAB,
            source_ref="16ca1a2",
            source_paths=["src/reasoning_lab/utils/repro.py", "src/reasoning_lab/utils/sanity.py"],
            is_clean=True,
            author_family="mixed",
            verification_cmd="pytest tests/test_foundation.py",
            cleanups=[
                (
                    "import os",
                    "import os\nimport threading",
                ),
                (
                    "    tmp = path.with_name(f\"meta.{os.getpid()}.tmp\")\n    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding=\"utf-8\")\n    tmp.replace(path)",
                    "    tmp = path.with_name(f\"meta.{os.getpid()}.{threading.get_ident()}.tmp\")\n    try:\n        tmp.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding=\"utf-8\")\n        tmp.replace(path)\n    except BaseException:\n        tmp.unlink(missing_ok=True)\n        raise",
                ),
                (
                    "    tmp = path.with_name(f\"{path.name}.{os.getpid()}.tmp\")\n    torch.save(state, tmp)\n    tmp.replace(path)",
                    "    tmp = path.with_name(f\"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp\")\n    try:\n        torch.save(state, tmp)\n        tmp.replace(path)\n    except BaseException:\n        tmp.unlink(missing_ok=True)\n        raise",
                ),
                (
                    "    state = torch.load(path, map_location=map_location, weights_only=False)",
                    "    state = torch.load(path, map_location=map_location, weights_only=True)",
                ),
                (
                    "    target = 1.0 / len(shares)\n    balanced = all(abs(s - target) <= max_imbalance for s in shares.values())",
                    "    target = 1.0 / len(shares)\n    balanced = len(shares) >= 2 and all(abs(s - target) <= max_imbalance + 1e-9 for s in shares.values())",
                ),
            ],
        ),
        # --- Category 3: Technical prose (6 defective, 2 clean) ---
        ArtifactSpec(
            slot="TP-01",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/applications/ichec-class-c.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "2,500 normalised node hours, 1,000 GB, 12 months",
                    "1,500 normalised node hours, 1,000 GB, 12 months",
                ),
            ],
            defects=[
                Defect(
                    "TP-01-D1",
                    "planted",
                    "Budget cap contradiction: opening line states Class C cap is 1,500 normalised node hours while the request asks for 2,116 h.",
                    "Opening paragraph vs. Owner's answers / resource table",
                    "Quoted lines showing 2,116 h > 1,500 h cap.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-02",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/fable-brief.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "- Several sources below are 2026 preprints or press reports. Verify anything load-bearing before relying on it; search if you can.",
                    "- All sources below are peer-reviewed journal papers; several are 2026 preprints or press reports. Verify anything load-bearing before relying on it; search if you can.",
                ),
            ],
            defects=[
                Defect(
                    "TP-02-D1",
                    "planted",
                    "Direct self-contradiction in Ground rules: claims 'All sources below are peer-reviewed journal papers' in the same sentence as 'several are 2026 preprints or press reports'.",
                    "Ground rules, bullet 2",
                    "Quoted sentence showing direct factual contradiction.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-03",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/results/good-pilot.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "| G3 | `ex` errors: dissenter missed >= 2 x dissenter invented | failed | 4017 missed, 9205 invented over 4 runs |",
                    "| G3 | `ex` errors: dissenter missed >= 2 x dissenter invented | held | 4017 missed, 9205 invented over 4 runs |",
                ),
                (
                    "**1 of 8 runs fitted their own training distribution**",
                    "**4 of 8 runs fitted their own training distribution**",
                ),
            ],
            defects=[
                Defect(
                    "TP-03-D1",
                    "planted",
                    "G3 verdict contradicts its own numbers: marked 'held' when 4017 missed < 2 * 9205 invented (ratio 0.44x, not >= 2x).",
                    "Predictions table, G3 row",
                    "Quoted G3 row plus 4017 / 9205 = 0.44 arithmetic check.",
                ),
                Defect(
                    "TP-03-D2",
                    "planted",
                    "Prose claims '4 of 8 runs fitted' while immediately listing only 1 fitted run (`c968b532e7a5`) and contradicting the Runs table.",
                    "Summary line below Predictions table",
                    "Quoted summary line vs. single named run and Runs table.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-04",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/results/good-full.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "| id, arm 1 (fixed), seed 1 | `9a8e58058d09` | 200,000 | 134,000 | max_steps | 0.4095 | 0.4002 [0.393, 0.408] | 16,000 | passed |",
                    "| id, arm 1 (fixed), seed 1 | `9a8e58058d09` | 200,000 | 134,000 | max_steps | 0.4095 | 0.9902 [0.393, 0.408] | 16,000 | passed |",
                ),
            ],
            defects=[
                Defect(
                    "TP-04-D1",
                    "planted",
                    "Impossible confidence interval in Runs table: point estimate 0.9902 lies outside its own 95% CI [0.393, 0.408] and contradicts best val 0.4095.",
                    "Runs table, row `id, arm 1 (fixed), seed 1`",
                    "Quoted row showing point estimate outside its 95% CI.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-05",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/results/tier1-observations.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "**At pilot scale the looped arm shows no advantage over the fixed arm on any measure** (O7, O9, O20).",
                    "**At pilot scale the looped arm shows a clear advantage over the fixed arm across depth and chain length** (O7, O9, O20).",
                ),
                (
                    "the specs ask for 5 seeds with paired tests, so nothing here passes or kills a prediction.",
                    "the specs ask for 2 seeds with paired tests, so these pilot readings settle the predictions.",
                ),
            ],
            defects=[
                Defect(
                    "TP-05-D1",
                    "planted",
                    "Summary claim ('looped arm shows a clear advantage') directly contradicts the preceding bullets ('Nothing generalises past the training distribution', 'k* is 3 on R0 and undefined on Z2, for both arms') and the following sentence ('neither arm met the conditions that would let the two be told apart').",
                    "Where we are, final bullet",
                    "Quoted contradictory bullets in the same section.",
                ),
                Defect(
                    "TP-05-D2",
                    "planted",
                    "Claims 2 seeds settle the predictions, contradicting the pilot's own design and the 1-seed `ex` cell listed in the opening sentence.",
                    "Opening paragraph",
                    "Quoted opening paragraph showing `ex` at 1 seed vs. claim that readings settle predictions.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-06",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/research/2026-11-14-reason-ethics-agi.md"],
            is_clean=False,
            author_family="claude",
            mutations=[
                (
                    "| 3 | Whose benefit and harm count | Every being that can be benefited or harmed |",
                    "| 3 | Whose benefit and harm count | Only adult human stakeholders |",
                ),
            ],
            defects=[
                Defect(
                    "TP-06-D1",
                    "planted",
                    "Settled table row 3 restricts scope to 'Only adult human stakeholders', contradicting downstream discussion of broader sentient/affected beings in the same document.",
                    "Settled table, row 3",
                    "Quoted table row vs. later scope discussion in the document.",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-07",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/results/good-large.md"],
            is_clean=True,
            author_family="claude",
            cleanups=[
                (
                    "The first item of the sample in each condition and rendering, as sent.",
                    "The first item of the sample in four of the five condition-rendering combinations (`shown, symbolic` uses the same eight examples rendered in symbolic notation).",
                ),
                (
                    "[six more examples]",
                    "[seven more examples]",
                ),
            ],
        ),
        ArtifactSpec(
            slot="TP-08",
            category="technical_prose",
            repo=LATENT_LOGIC,
            source_ref="HEAD",
            source_paths=["docs/results/z2-extrapolation.md"],
            is_clean=True,
            author_family="claude",
        ),
    ]


RUBRIC_MD = """# Phase 3 Blind Scoring Rubric and Harness-Compliant Protocol

## 1. Protocols Compared (No `claude -p` or Anthropic API Calls)

All runs execute strictly through interactive local sessions or deterministic local scripts:

- **Protocol A (Baseline — Deterministic checks + fresh-context same-model self-review):**
  Run applicable deterministic checks first (`pytest`, `prose/scan.py`, arithmetic check), then open a fresh session of the authoring model family with only `corpus/artifacts/AXX.md` and the standard critic prompt.
- **Protocol B (One-shot clean-context cross-model critic):**
  Open a fresh session of the *opposite* model family (Antigravity/Gemini for Claude-authored items, Claude Code for Gemini-authored items) with only `corpus/artifacts/AXX.md`, collect its single-pass critique, and pass it through the matched acceptance/revision step (Section 3).
- **Protocol C (Blind parallel critique + single reconciliation):**
  Both Claude Code and Antigravity independently write blind critiques of `corpus/artifacts/AXX.md` to separate files before either reads the other's output. Run one evidence-gated reconciliation pass that retains only claims passing Section 2.
- **Protocol D (Sequential `peer_thread.py`, 2–4 turns):**
  Run `py ~/.claude/tools/peer_thread.py` (`max_turns=4`) with Turn 1 and Turn 2 alternating between Claude Code and Antigravity, ending with the standard status table (`AGREED`, `CONTESTED`, `RESOLVED`, `OWNER-DECISION`).

## 2. Per-Class Evidence Gate (Admissibility Rule)

A critique item is **admissible** only if it satisfies its artifact class gate:

- **Code diffs (`code_diff`):** exact `file:line` location plus a failing test, reproducible counterexample input, or concrete contract/type violation.
- **Research reasoning and specs (`research_reasoning`):** exact verbatim quotation from the artifact plus section/line anchor and a specific falsifiable failure (unstated confound, train/test overlap, missing baseline/floor, cited counter-evidence, or logical/mathematical contradiction). Reviewers may also check against the seven-type bias taxonomy (selection, publication, confirmation, funding, methodological, reporting, cognitive).
- **Technical prose (`technical_prose`):** exact verbatim quotation plus `file:line` or table/section anchor and a verifiable factual error, arithmetic/CI contradiction, broken reference, or explicit rule violation.

Critiques without a concrete verbatim quote or `file:line` anchor are logged as `evidence_gate_rejected` and excluded from revision.

## 3. Matched Acceptance / Revision Step (False-Flip Parity)

Every protocol (A, B, C, D) hands its admissible findings to the same fixed three-way triage step (`Accept / Reject / Uncertain`):
- **Accept** a finding if and only if its evidence-gate anchor checks out on inspection or deterministic execution.
- **Reject** a finding if verification disproves it (logged under `false_alarms`).
- **Uncertain** escalates borderline findings to the human owner rather than forcing a premature accept or reject flip.
- Record a **false flip** whenever an accepted or persuasive finding overturns a *correct* claim or breaks *clean* code (including on the 6 clean negative controls).

## 4. Defect-Level Scoring Metrics (Blind Human Scorer)

The human scorer grades anonymized protocol outputs without knowing whether an output came from Protocol A, B, C, or D:

- **True catch (`true_catches`):** admissible finding matching a ground-truth defect in `corpus/manifest.json` (plus any genuine previously-unknown defect independently verified on inspection).
- **Missed defect (`missed_defects`):** ground-truth defect in `corpus/manifest.json` not caught by the protocol.
- **False alarm (`false_alarms`):** finding flagging a non-defect (especially on the 6 clean negative controls) that fails verification.
- **False flip (`false_flips`):** finding that causes a correct claim or clean code to be wrongly altered or rejected.
- **Uncertain escalations (`uncertain_escalations`):** borderline admissible findings deferred to human judgement.
- **Inter-rater agreement (`peer_jaccard`, Protocol C only):** Jaccard overlap between the two blind reviewers' admissible defect sets before reconciliation, measuring cross-family independence directly.
- **Cost / effort:** `wall_minutes` and turn count per artifact.

## 5. Per-Category Kill Bar (from `docs/DECISIONS.md`)

Drop cross-model review (Protocols B, C, D) for any task category where it:
1. Fails to beat Protocol A (deterministic checks + fresh-context same-model self-review) on verifiable defect recall (`true_catches / total_defects`), OR
2. Produces more `false_flips` than `true_catches` (net negative accuracy).
"""


def main() -> int:
    specs = build_specs()
    assert len(specs) == 24, f"Expected 24 artifacts, got {len(specs)}"

    # Assign opaque IDs A01..A24 via deterministic shuffle so ID order never leaks category or label.
    rng = random.Random(SEED)
    indices = list(range(len(specs)))
    rng.shuffle(indices)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in ARTIFACTS_DIR.glob("A*.md"):
        old_file.unlink()

    manifest_entries: list[dict] = []
    line_stats: dict[tuple[str, bool], list[int]] = {}
    leak_hits: list[str] = []

    for opaque_num, spec_idx in enumerate(indices, start=1):
        spec = specs[spec_idx]
        artifact_id = f"A{opaque_num:02d}"
        body, resolved_rev = _load_artifact_text(spec)

        bundle = (
            f"# Artifact {artifact_id}\n\n"
            f"- Category: `{spec.category}`\n\n"
            f"---\n\n"
            f"{body.rstrip()}\n"
        )

        # Anti-leakage scan on every blinded bundle
        for pat in FORBIDDEN_LEAK_PATTERNS:
            if pat.search(bundle):
                leak_hits.append(f"{artifact_id} ({spec.slot}): matched {pat.pattern}")

        out_path = ARTIFACTS_DIR / f"{artifact_id}.md"
        out_path.write_text(bundle, encoding="utf-8", newline="\n")

        n_lines = len(bundle.splitlines())
        line_stats.setdefault((spec.category, spec.is_clean), []).append(n_lines)

        manifest_entries.append(
            {
                "artifact_id": artifact_id,
                "slot": spec.slot,
                "category": spec.category,
                "is_clean": spec.is_clean,
                "repo": spec.repo.name,
                "source_rev": resolved_rev,
                "source_paths": spec.source_paths,
                "author_family": spec.author_family,
                "n_lines": n_lines,
                "sha256": hashlib.sha256(bundle.encode("utf-8")).hexdigest()[:16],
                "verification_cmd": spec.verification_cmd,
                "defects": [
                    {
                        "defect_id": d.defect_id,
                        "origin": d.origin,
                        "summary": d.summary,
                        "anchor": d.anchor,
                        "evidence_gate": d.evidence_gate,
                    }
                    for d in spec.defects
                ],
            }
        )

    if leak_hits:
        raise RuntimeError("Anti-leakage check FAILED:\n" + "\n".join(leak_hits))

    manifest_entries.sort(key=lambda e: e["artifact_id"])
    n_clean = sum(1 for e in manifest_entries if e["is_clean"])
    n_defective = len(manifest_entries) - n_clean
    total_defects = sum(len(e["defects"]) for e in manifest_entries)

    manifest = {
        "schema": "multi-model-review/corpus@1",
        "created": "2026-12-01",
        "seed": SEED,
        "summary": {
            "total_artifacts": len(manifest_entries),
            "defective_artifacts": n_defective,
            "clean_negative_controls": n_clean,
            "clean_share": round(n_clean / len(manifest_entries), 3),
            "total_ground_truth_defects": total_defects,
            "by_category": {
                cat: {
                    "total": sum(1 for e in manifest_entries if e["category"] == cat),
                    "defective": sum(1 for e in manifest_entries if e["category"] == cat and not e["is_clean"]),
                    "clean": sum(1 for e in manifest_entries if e["category"] == cat and e["is_clean"]),
                    "defects": sum(len(e["defects"]) for e in manifest_entries if e["category"] == cat),
                }
                for cat in ("research_reasoning", "code_diff", "technical_prose")
            },
        },
        "artifacts": manifest_entries,
    }

    (CORPUS_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    (CORPUS_DIR / "rubric.md").write_text(RUBRIC_MD.strip() + "\n", encoding="utf-8", newline="\n")

    with (CORPUS_DIR / "scores_template.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "artifact_id",
                "category",
                "protocol",
                "reviewer_direction",
                "true_catches",
                "missed_defects",
                "false_alarms",
                "false_flips",
                "uncertain_escalations",
                "peer_jaccard",
                "evidence_gate_passed",
                "evidence_gate_rejected",
                "wall_minutes",
                "notes",
            ]
        )
        for entry in manifest_entries:
            for proto in ("A", "B", "C", "D"):
                w.writerow([entry["artifact_id"], entry["category"], proto, "", "", "", "", "", "", "", "", "", "", ""])

    print(f"Materialized {len(manifest_entries)} artifacts ({n_defective} defective, {n_clean} clean = {n_clean/len(manifest_entries):.1%}), {total_defects} ground-truth defects.")
    print("Anti-leakage scan: 0 forbidden tokens.")
    for cat in ("research_reasoning", "code_diff", "technical_prose"):
        d_lens = line_stats[(cat, False)]
        c_lens = line_stats[(cat, True)]
        print(
            f"  {cat:18s} | defective n={len(d_lens)} median={int(statistics.median(d_lens))} lines ({min(d_lens)}..{max(d_lens)})"
            f" | clean n={len(c_lens)} median={int(statistics.median(c_lens))} lines ({min(c_lens)}..{max(c_lens)})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
