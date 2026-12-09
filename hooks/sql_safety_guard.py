"""
S5 - Pre-Tool Safety Guardrail for Database Discovery & Auditing.
Blocks destructive statements (DROP, DELETE, TRUNCATE, ALTER, INSERT, UPDATE, GRANT, REVOKE)
in Bash commands that touch a database or this plugin.

Claude Code passes hook input as JSON on stdin ({"tool_input": {"command": ...}});
exit code 2 blocks the tool call. A CLI argument is still accepted for manual use.
"""
from __future__ import annotations

import json
import re
import sys

DESTRUCTIVE_PATTERN = re.compile(r"\b(DROP|DELETE|TRUNCATE|ALTER|INSERT|UPDATE|GRANT|REVOKE)\b", re.IGNORECASE)
# Only inspect commands that can reach a database, so unrelated Bash (e.g. `git commit -m "update"`) is untouched.
DB_COMMAND_PATTERN = re.compile(r"(run\.py|launch\.py|\b(psql|sqlite3|mysql|sqlplus|snowsql|sqlcmd)\b)", re.IGNORECASE)


def audit_sql_safety(sql: str) -> tuple[bool, str]:
    match = DESTRUCTIVE_PATTERN.search(sql)
    if match:
        return False, f"Destructive SQL command '{match.group(1).upper()}' blocked by safety guardrail"
    return True, "Safe read-only statement"


def _read_command() -> tuple[str, bool]:
    """Return (text_to_check, from_hook). Prefers hook JSON on stdin, falls back to argv[1]."""
    if len(sys.argv) > 1:
        return sys.argv[1], False
    try:
        payload = json.load(sys.stdin)
        return str((payload.get("tool_input") or {}).get("command", "")), True
    except Exception:
        return "", True


if __name__ == "__main__":
    text, from_hook = _read_command()
    if from_hook and not DB_COMMAND_PATTERN.search(text):
        sys.exit(0)
    ok, reason = audit_sql_safety(text)
    if not ok:
        print(f"[SECURITY BLOCKED] {reason}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)
