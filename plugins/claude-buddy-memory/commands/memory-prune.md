---
description: Review and clean the semantic memory store
---

# Memory Prune

Review all entries in the memory store and remove duplicates, outdated, or low-value entries.

## Instructions

1. List all entries with `python3 ${CLAUDE_PLUGIN_ROOT}/core/list_cli.py`
2. Group by type (fragment, solution)
3. Identify: duplicates, outdated facts, low-importance entries
4. Present findings to User with recommended deletions
5. Only delete after User confirms
6. Report: entries before, entries after, entries removed
