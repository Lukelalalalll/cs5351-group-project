"""D7 gate 6: a PR that changes code or prompts must update the AI-use log.

A pull request that touches `src/`, `prompts/`, `AGENTS.md` or `Prompt.md` and
does not also touch `docs/ai-use-log.yaml` fails this gate. Documentation-only
changes are not gated: the course requires the log to record AI-assisted work on
the product, not on the report itself.

Exit codes: 0 = pass (or not a pull request), 1 = the log is missing.
"""

from __future__ import annotations

import os
import subprocess
import sys

LOG = "docs/ai-use-log.yaml"
CODE_PREFIXES = ("src/", "prompts/")
CODE_FILES = ("AGENTS.md", "Prompt.md")


def changed_files(base: str, head: str) -> list[str]:
    """Files changed between two commits, using a three-dot diff."""
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...{head}"],
        capture_output=True,
        text=True,
        check=True,
    )
    return [line for line in result.stdout.splitlines() if line.strip()]


def needs_log(files: list[str]) -> bool:
    """True when a changed file is code or a runtime prompt."""
    return any(
        path.startswith(CODE_PREFIXES) or path in CODE_FILES for path in files
    )


def main() -> int:
    base = os.environ.get("BASE_SHA", "").strip()
    head = os.environ.get("HEAD_SHA", "").strip() or "HEAD"
    if not base:
        print("AI-use log gate: no base commit (not a pull request); skipping")
        return 0
    files = changed_files(base, head)
    if not needs_log(files):
        print("AI-use log gate: no code or prompt change; the log is not required")
        return 0
    if LOG in files:
        print(f"AI-use log gate: {LOG} is updated")
        return 0
    print(
        f"AI-use log gate: FAIL — a change under src/ or prompts/ must update {LOG}",
        file=sys.stderr,
    )
    for path in files:
        print(f"  changed: {path}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
