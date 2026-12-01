"""Deterministically validate blind critique outputs and audit transcripts for leakage.

Checks:
  1. Completeness: all expected artifact IDs exist in `--run-dir`.
  2. Schema compliance: `Artifact`, `Category`, and either `NO VERIFIABLE DEFECTS FOUND`
     or structured findings with `Anchor`, `Verbatim quote`, `Defect`, `Verification`.
  3. Verbatim-quote grounding: every quoted snippet in `Verbatim quote` actually appears
     verbatim (normalized for surrounding quotes/whitespace) in `corpus/artifacts/<ID>.md`.
  4. Optional transcript audit (`--transcripts`): scans JSONL transcripts to verify zero
     tool calls read forbidden paths (`manifest.json`, `build_corpus.py`, `protocol_A`,
     `protocol_B`, `pilot_scores`, `latent-logic`, `reasoning-lab`, or `git`).

Usage:
  py scripts/validate_run.py --run-dir corpus/runs/protocol_B
  py scripts/validate_run.py --run-dir corpus/runs/protocol_A --transcripts <path.jsonl> ...
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = REPO_ROOT / "corpus" / "artifacts"
PILOT_10 = ["A01", "A02", "A03", "A04", "A07", "A09", "A11", "A14", "A20", "A21"]

FORBIDDEN_TRANSCRIPT_TOKENS = [
    "manifest.json",
    "build_corpus.py",
    "pilot_scores.csv",
    "protocol_A",
    "protocol_B",
    "latent-logic",
    "reasoning-lab",
    "git show",
    "git log",
]

QUOTE_LINE_RE = re.compile(r"^\s*-\s*`?Verbatim quote`?:\s*(.+)$", re.M)
QUOTED_SPAN_RE = re.compile(r'"([^"]{12,})"')
BACKTICK_SPAN_RE = re.compile(r"`([^`]{12,})`")


def _norm_ws(s: str) -> str:
    s = s.replace("\\n", " ").replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", s.strip())


def _extract_quote_fragments(raw: str) -> list[str]:
    """Extract literal quoted spans (>=12 chars) from a Verbatim quote line."""
    raw = raw.strip()
    spans = QUOTED_SPAN_RE.findall(raw)
    if not spans:
        spans = BACKTICK_SPAN_RE.findall(raw)
    if not spans and len(raw) >= 12:
        spans = [raw.strip('"`')]
    # Drop ellipsis fragments like "..." that join two disjoint excerpts
    fragments: list[str] = []
    for sp in spans:
        for part in re.split(r"\s*(?:\.\.\.|…)\s*", sp):
            part = part.strip('"` ')
            if len(part) >= 12:
                fragments.append(part)
    return fragments


def validate_output(aid: str, run_dir: Path, artifacts_dir: Path, max_lines: int) -> list[str]:
    issues: list[str] = []
    out_path = run_dir / f"{aid}.md"
    art_path = artifacts_dir / f"{aid}.md"

    if not out_path.is_file():
        return [f"{aid}: missing output file {out_path}"]
    if not art_path.is_file():
        return [f"{aid}: missing source artifact {art_path}"]

    text = out_path.read_text(encoding="utf-8", errors="replace")
    art_text = art_path.read_text(encoding="utf-8", errors="replace")
    art_norm = _norm_ws(art_text)

    n_lines = len(text.splitlines())
    if n_lines > max_lines:
        issues.append(f"{aid}: exceeds line cap ({n_lines} > {max_lines} lines)")

    if f"`Artifact`: {aid}" not in text and f"Artifact: {aid}" not in text:
        issues.append(f"{aid}: missing `Artifact`: {aid} header")

    if "NO VERIFIABLE DEFECTS FOUND" in text:
        return issues

    if "`Anchor`:" not in text and "Anchor:" not in text:
        issues.append(f"{aid}: findings present but missing Anchor field")
    if "`Verification`:" not in text and "Verification:" not in text:
        issues.append(f"{aid}: findings present but missing Verification field")

    quote_lines = QUOTE_LINE_RE.findall(text)
    if not quote_lines:
        # Check for multi-line fenced code block after Verbatim quote
        if "Verbatim quote" not in text:
            issues.append(f"{aid}: findings present but missing Verbatim quote field")
    else:
        for qraw in quote_lines:
            frags = _extract_quote_fragments(qraw)
            for frag in frags:
                if frag not in art_text and _norm_ws(frag) not in art_norm:
                    issues.append(f"{aid}: verbatim quote not found in artifact: {frag[:70]!r}")
    return issues


def audit_transcript(path: Path) -> list[str]:
    """Check a JSONL transcript for any tool-call reference to forbidden paths or commands."""
    hits: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for lineno, line in enumerate(text.splitlines(), start=1):
        # Only flag tool-call lines / read_file / run_command invocations, not the prompt text itself
        if '"tool_calls"' not in line and '"functionCall"' not in line and '"read_file"' not in line and '"run_command"' not in line:
            continue
        # Ignore the initial user prompt message
        if '"role":"user"' in line or '"role": "user"' in line:
            continue
        for tok in FORBIDDEN_TRANSCRIPT_TOKENS:
            if tok.lower() in line.lower():
                hits.append(f"{path.name}:{lineno}: forbidden token {tok!r} in tool call")
    return hits


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-dir", required=True, help="Directory containing A*.md critique outputs")
    ap.add_argument("--artifacts-dir", default=str(ARTIFACTS_DIR), help="Directory containing blinded A*.md bundles")
    ap.add_argument("--ids", nargs="*", default=PILOT_10, help="Expected artifact IDs")
    ap.add_argument("--max-lines", type=int, default=65, help="Maximum allowed lines per output")
    ap.add_argument("--transcripts", nargs="*", default=[], help="Optional JSONL transcript files to audit for leaks")
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    art_dir = Path(args.artifacts_dir)

    all_issues: list[str] = []
    for aid in args.ids:
        all_issues.extend(validate_output(aid, run_dir, art_dir, args.max_lines))

    transcript_hits: list[str] = []
    for t in args.transcripts:
        tp = Path(t)
        if not tp.is_file():
            transcript_hits.append(f"missing transcript: {tp}")
        else:
            transcript_hits.extend(audit_transcript(tp))

    print(f"Validated {len(args.ids)} outputs in {run_dir}: {len(all_issues)} issue(s).")
    for msg in all_issues:
        print(f"  [OUTPUT] {msg}")

    if args.transcripts:
        print(f"Audited {len(args.transcripts)} transcript(s): {len(transcript_hits)} leak(s).")
        for msg in transcript_hits:
            print(f"  [TRANSCRIPT] {msg}")

    return 1 if (all_issues or transcript_hits) else 0


if __name__ == "__main__":
    raise SystemExit(main())
