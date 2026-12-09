---
name: list-connections
description: Display all saved database connection profiles (SQLite, PostgreSQL, Snowflake, Oracle, MySQL).
---

# /agentic-discovery:list-connections

Lists all connection profiles stored in `connections.json` with masked URLs and detected dialects.

### Syntax
```bash
/agentic-discovery:list-connections
```

### CLI Equivalent
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/launch.py" --list-conns
```
