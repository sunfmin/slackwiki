"""Run Claude Code to ingest state/new_files.txt into wiki/.

Skips the Claude run entirely when there are no new files (cheap no-op
on quiet days).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import format_claude_stream  # noqa: E402


REPO_ROOT = Path(os.environ.get("GITHUB_WORKSPACE") or ".").resolve()
NEW_FILES = REPO_ROOT / "state" / "new_files.txt"
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-4-7")


PROMPT = """Read every file listed in `state/new_files.txt` (only those — do not
scan the rest of the repo). Then execute the **"Ingest workflow"** defined in
CLAUDE.md exactly — all steps, in order (pre-pass resolve → entity extraction →
recurring-entity log + portrait updates → non-recurring pages → ticket auto-link
→ per-source-day digests → index → log line). CLAUDE.md is the single source of
truth for the steps, the page-types table and thresholds, the entity-detection
rules, the recurring-entity portrait/log layout, the citation-anchor scheme, and
the language policy; do not rely on any summary of them here.

Apply edits, do not just describe them. Never modify anything under `raw/`. A
format hook validates every page you write and will report any violation for you
to fix in-loop — leave no page non-conformant.

When done, print one final line: `INGEST OK: <one-sentence summary>`.
"""


def main() -> int:
    if not NEW_FILES.exists() or not NEW_FILES.read_text().strip():
        print("no new files to ingest; skipping Claude run")
        return 0

    print(f"running: claude --model {MODEL} --print --verbose --output-format stream-json …", flush=True)
    proc = subprocess.Popen(
        [
            "claude",
            "--model", MODEL,
            "--print",
            "--verbose",
            "--output-format", "stream-json",
            "--permission-mode", "acceptEdits",
            PROMPT,
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        cwd=REPO_ROOT,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        format_claude_stream.format_line(line)
    proc.wait()
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
