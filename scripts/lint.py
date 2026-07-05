"""Run Claude Code in lint mode: diagnose AND fix.

The lint run does five things in one pass:
  1. Apply mechanical fixes to existing pages (wikilink case, symmetric related,
     quote-block wrapping for non-English, decision back-links).
  2. Auto-create stub pages for missing-but-warranted topics and people.
  3. Inject `⚠️ Unverified as of <date>` markers above stale claims.
  4. Append residual items to wiki/todos.md.
  5. Write a report at wiki/lint/<date>.md.

The resulting PR is one reviewable changeset containing diagnosis + fixes.
"""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import format_claude_stream  # noqa: E402


REPO_ROOT = Path(os.environ.get("GITHUB_WORKSPACE") or ".").resolve()
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-4-7")


PROMPT_TEMPLATE = """Today is {today}. Execute the **"Lint workflow"** defined in
CLAUDE.md exactly — all steps, in one pass, in the order given there (mechanical
fixes → stub creation → dormancy flips → `⚠️ Unverified` markers → todos →
glossary → per-person action-item rollups → decision↔incident cross-links → lint
report → index → log line). CLAUDE.md is the single source of truth for those
steps, the page-types table and thresholds, the portrait-ownership boundaries
(what lint may write on portraits vs what ingest owns), and the stub format; do
not rely on any summary of them here.

This is a combined diagnose-and-fix pass: apply edits, do not just describe them.
Scope: every file under `wiki/`. Never touch anything under `raw/`. Never edit a
`## Resolved` todo item. A format hook validates every page you write and will
report any violation for you to fix in-loop — leave no page non-conformant.

When done, print one final line: `LINT OK: <one-sentence summary>`.
"""


def main() -> int:
    today = date.today().isoformat()
    prompt = PROMPT_TEMPLATE.format(today=today)

    print(f"running: claude --model {MODEL} --print --verbose --output-format stream-json (lint+fix) …", flush=True)
    proc = subprocess.Popen(
        [
            "claude",
            "--model", MODEL,
            "--print",
            "--verbose",
            "--output-format", "stream-json",
            "--permission-mode", "acceptEdits",
            prompt,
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
