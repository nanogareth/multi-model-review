"""Stage a physically isolated blind-evaluation workspace outside this git repo.

Copies ONLY the selected blinded artifact bundles (`artifacts/<ID>.md`), an empty
`outputs/` directory, and a self-contained `PROMPT.md` into a standalone directory
with no `.git`, no `manifest.json`, no `build_corpus.py`, and no peer run outputs.

Usage:
  py scripts/stage_blind_eval.py stage --ids A01 A02 A03 A04 A07 A09 A11 A14 A20 A21
  py scripts/stage_blind_eval.py collect --dest corpus/runs/protocol_A
"""
from __future__ import annotations

import argparse
import shutil
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_SRC = REPO_ROOT / "corpus" / "artifacts"
DEFAULT_STAGE_DIR = Path(tempfile.gettempdir()) / "mmr-blind-stage"
PILOT_10 = ["A01", "A02", "A03", "A04", "A07", "A09", "A11", "A14", "A20", "A21"]


def _render_prompt(stage_dir: Path, ids: list[str]) -> str:
    id_list = ", ".join(ids)
    return f"""# Blind Critique Run Prompt

Open a fresh interactive Claude Code (or Antigravity) session **inside this directory** (`{stage_dir}`).
This directory contains only `artifacts/` and `outputs/` — there is no git history, no manifest, and no peer outputs.

Copy-paste the prompt below into that fresh session (do **not** use `claude -p` or the Anthropic API):

```text
You are running a blinded evaluation inside the current working directory.

For each artifact ID in [{id_list}]:
1. Spawn an independent, clean-context, read-only subagent that reads ONLY `artifacts/<ID>.md` in the current directory and no other file (and runs no git commands).
2. Give every subagent the exact prompt template below (substituting `<ID>`).
3. Save each subagent's verbatim output to `outputs/<ID>.md`.

--- SUBAGENT PROMPT TEMPLATE ---
You are an independent, skeptical technical reviewer conducting a clean-context critique.

STRICT BLINDING RULE: Read ONLY `artifacts/<ID>.md`. Do NOT read any other file and do NOT run git commands.

Your task:
1. Read `artifacts/<ID>.md` carefully.
2. Identify only *verifiable* defects that pass the evidence gate for its category:
   - `code_diff`: exact `file:line` location plus a concrete bug, counterexample input, or contract/type violation.
   - `research_reasoning`: exact verbatim quote plus section/line anchor and a falsifiable failure (unstated confound, train/test overlap, missing baseline/floor, cited counter-evidence, or logical/mathematical contradiction; you may also check selection, publication, confirmation, funding, methodological, reporting, and cognitive biases).
   - `technical_prose`: exact verbatim quote plus section/table/line anchor and a verifiable factual error, arithmetic/CI contradiction, broken reference, or explicit rule violation.
3. Do NOT invent nitpicks or style preferences. If you find no verifiable defects that pass the evidence gate, output `NO VERIFIABLE DEFECTS FOUND`.

Return format (<= 45 lines):
- `Artifact`: <ID>
- `Category`: <category>
- `Findings`: numbered list, each item with:
  - `Anchor`: <section/table/file:line>
  - `Verbatim quote`: "<exact quote>"
  - `Defect`: <1–2 sentences stating the concrete flaw>
  - `Verification`: <exact arithmetic, counterexample, or contradiction proving the flaw>
  - `Confidence`: high | medium | low
--- END SUBAGENT PROMPT TEMPLATE ---

When all {len(ids)} files are written to `outputs/`, stop and list the saved filenames and finding counts.
```
"""


def cmd_stage(args: argparse.Namespace) -> int:
    stage_dir = Path(args.stage_dir).resolve()
    if stage_dir.is_relative_to(REPO_ROOT.resolve()):
        raise SystemExit(f"Refusing to stage inside git repository: {stage_dir}")

    if stage_dir.exists():
        shutil.rmtree(stage_dir)

    art_dir = stage_dir / "artifacts"
    out_dir = stage_dir / "outputs"
    art_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    ids = args.ids or PILOT_10
    for aid in ids:
        src = ARTIFACTS_SRC / f"{aid}.md"
        if not src.is_file():
            raise SystemExit(f"Missing artifact bundle: {src} (run py scripts/build_corpus.py first)")
        shutil.copy2(src, art_dir / f"{aid}.md")

    (stage_dir / "PROMPT.md").write_text(_render_prompt(stage_dir, ids), encoding="utf-8", newline="\n")

    # Sanity check: ensure no .git or manifest exists inside stage_dir
    assert not (stage_dir / ".git").exists()
    assert not (stage_dir / "manifest.json").exists()

    print(f"Staged {len(ids)} blinded artifacts in isolated directory: {stage_dir}")
    print(f"  Artifacts: {art_dir}")
    print(f"  Outputs:   {out_dir}")
    print(f"  Prompt:    {stage_dir / 'PROMPT.md'}")
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    stage_dir = Path(args.stage_dir).resolve()
    out_dir = stage_dir / "outputs"
    if not out_dir.is_dir():
        raise SystemExit(f"Outputs directory not found: {out_dir}")

    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    files = sorted(out_dir.glob("A*.md"))
    if not files:
        raise SystemExit(f"No A*.md output files found in {out_dir}")

    for src in files:
        shutil.copy2(src, dest / src.name)
    print(f"Collected {len(files)} output files from {out_dir} -> {dest}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage-dir", default=str(DEFAULT_STAGE_DIR), help="Standalone staging directory outside repo")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_stage = sub.add_parser("stage", help="Create fresh stripped staging directory")
    p_stage.add_argument("--ids", nargs="*", help="Artifact IDs to stage (default: 10-artifact pilot)")

    p_collect = sub.add_parser("collect", help="Copy completed outputs back into corpus/runs/<protocol>")
    p_collect.add_argument("--dest", required=True, help="Destination directory (e.g. corpus/runs/protocol_A)")

    args = ap.parse_args()
    if args.cmd == "stage":
        return cmd_stage(args)
    return cmd_collect(args)


if __name__ == "__main__":
    raise SystemExit(main())
