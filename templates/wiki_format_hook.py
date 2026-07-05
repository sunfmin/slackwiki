#!/usr/bin/env python3
"""Claude Code hook that enforces the slackwiki uniform format.

Shipped into every data repo at `.claude/wiki_format_hook.py` and wired in
`.claude/settings.json`. It runs the deterministic validator and, on any
violation, exits 2 so the violation text is fed back to Claude to FIX in-loop.
It never rewrites a file — it only stops the violation from standing.

Two events:
  * PostToolUse (Write|Edit|MultiEdit): validate the single file just touched
    (`validate_wiki.py --check <file>`). Prevents new drift at the moment it is
    written.
  * Stop: whole-wiki backstop (`validate_wiki.py --report`) so a run cannot end
    while any page is non-conformant. Respects `stop_hook_active` to avoid loops.

Input: hook JSON on stdin. Output: exit 0 (ok) or 2 (block + feedback on stderr).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VALIDATOR = HERE / "validate_wiki.py"


def run_validator(args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), *args],
        capture_output=True, text=True,
    )
    return proc.returncode, (proc.stderr or proc.stdout)


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # never break the run on a malformed hook payload

    event = data.get("hook_event_name", "")

    if event == "Stop":
        if data.get("stop_hook_active"):
            return 0  # avoid infinite stop-loop; already surfaced once
        code, out = run_validator(["--report"])
        if code != 0:
            print(
                "Wiki format is not clean — fix these before finishing:\n" + out,
                file=sys.stderr,
            )
            return 2
        return 0

    # PostToolUse
    tool_input = data.get("tool_input", {}) or {}
    fp = tool_input.get("file_path")
    if not fp:
        return 0
    p = Path(fp)
    # only care about wiki markdown
    if p.suffix != ".md" or "wiki" not in p.parts:
        return 0
    code, out = run_validator(["--check", str(p)])
    if code != 0:
        print(
            f"Format violation in {p} — fix it (do not leave it):\n" + out,
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
