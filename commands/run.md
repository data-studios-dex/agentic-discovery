---
name: run
description: Run the full autonomous database discovery and DQ audit pipeline against a selected connection profile.
---

# /agentic-discovery:run

Executes the pipeline directly using a named connection profile.

### Syntax
```bash
/agentic-discovery:run [connection_name] [schema] [mode]
```

### Examples
```bash
/agentic-discovery:run sqlite_sample main both
/agentic-discovery:run postgres_dev public both
```

### Execution
Map the positional arguments `$ARGUMENTS` (connection_name, schema, mode) to flags and run with the Bash tool:
```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/launch.py" run --conn <connection_name> --schema <schema> --mode <profiling|checks|both>
```
