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
import json
import shutil
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_SRC = REPO_ROOT / "corpus" / "artifacts"
DEFAULT_STAGE_DIR = Path(tempfile.gettempdir()) / "mmr-blind-stage"
PILOT_10 = ["A01", "A02", "A03", "A04", "A07", "A09", "A11", "A14", "A20", "A21"]


BLIND_GUARD_PY = '''"""Claude Code PreToolUse hook enforcing deterministic blinding inside a staging dir.

Blocks:
  - All Bash calls (prevents bypassing file hooks via shell or git).
  - Any Read/Grep/Glob outside `<stage_dir>/artifacts/` (or `<stage_dir>/PROMPT.md`).
  - Any Write/Edit outside `<stage_dir>/outputs/A*.md`.

Appends every allow/deny decision to `<stage_dir>/.blind_audit.jsonl`.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

STAGE_DIR = Path(__file__).resolve().parent.parent.parent
ARTIFACTS_DIR = (STAGE_DIR / "artifacts").resolve()
OUTPUTS_DIR = (STAGE_DIR / "outputs").resolve()
PROMPT_FILE = (STAGE_DIR / "PROMPT.md").resolve()
AUDIT_LOG = STAGE_DIR / ".blind_audit.jsonl"
OUTPUT_NAME_RE = re.compile(r"^A\\d{2}\\.md$")


def _log(tool: str, target: str, decision: str, reason: str) -> None:
    entry = {
        "ts": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": tool,
        "target": target,
        "decision": decision,
        "reason": reason,
    }
    with AUDIT_LOG.open("a", encoding="utf-8", newline="\\n") as f:
        f.write(json.dumps(entry) + "\\n")


def _resolve_target(raw: str | None) -> Path | None:
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = STAGE_DIR / p
    return p.resolve()


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        _log("unknown", "", "deny", "invalid hook JSON")
        print("Blocked: invalid hook payload", file=sys.stderr)
        return 2

    tool = str(payload.get("tool_name") or "")
    t_in = payload.get("tool_input") or {}

    if tool == "Bash":
        cmd = str(t_in.get("command") or "")
        _log(tool, cmd[:120], "deny", "Bash disabled in blind stage")
        print("Blocked: Bash is disabled inside the blind evaluation stage.", file=sys.stderr)
        return 2

    if tool in ("Read", "Grep", "Glob"):
        raw = t_in.get("file_path") or t_in.get("path") or ""
        target = _resolve_target(raw)
        if target is None:
            _log(tool, str(raw), "deny", "missing path")
            print("Blocked: explicit path inside artifacts/ is required.", file=sys.stderr)
            return 2
        if target == PROMPT_FILE or target.is_relative_to(ARTIFACTS_DIR):
            _log(tool, str(target), "allow", "inside artifacts/ or PROMPT.md")
            return 0
        _log(tool, str(target), "deny", "read outside artifacts/")
        print(f"Blocked: blind stage only permits reading inside {ARTIFACTS_DIR} (got {target}).", file=sys.stderr)
        return 2

    if tool in ("Write", "Edit"):
        raw = t_in.get("file_path") or ""
        target = _resolve_target(raw)
        if target is not None and target.parent == OUTPUTS_DIR and OUTPUT_NAME_RE.match(target.name):
            _log(tool, str(target), "allow", "valid outputs/AXX.md write")
            return 0
        _log(tool, str(raw), "deny", "write outside outputs/AXX.md")
        print(f"Blocked: blind stage only permits writing AXX.md inside {OUTPUTS_DIR} (got {raw}).", file=sys.stderr)
        return 2

    _log(tool, "", "allow", "non-guarded tool")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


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

    # Install deterministic PreToolUse hook inside <stage_dir>/.claude/
    hooks_dir = stage_dir / ".claude" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    guard_path = hooks_dir / "blind_guard.py"
    guard_path.write_text(BLIND_GUARD_PY, encoding="utf-8", newline="\n")

    settings = {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Read|Grep|Glob|Edit|Write|Bash",
                    "hooks": [
                        {
                            "type": "command",
                            "command": f'py "{guard_path}"',
                            "timeout": 10,
                        }
                    ],
                }
            ]
        }
    }
    (stage_dir / ".claude" / "settings.json").write_text(
        json.dumps(settings, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    # Sanity check: ensure no .git or manifest exists inside stage_dir
    assert not (stage_dir / ".git").exists()
    assert not (stage_dir / "manifest.json").exists()

    print(f"Staged {len(ids)} blinded artifacts in isolated directory: {stage_dir}")
    print(f"  Artifacts: {art_dir}")
    print(f"  Outputs:   {out_dir}")
    print(f"  Prompt:    {stage_dir / 'PROMPT.md'}")
    print(f"  Hook:      {guard_path} (wired via .claude/settings.json)")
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
