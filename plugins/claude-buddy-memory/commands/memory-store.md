---
description: Manually store a memory in the semantic memory store
argument-hint: <text to remember>
---

# Memory Store

Store a new entry in the claude-buddy memory store with consolidation.

## Instructions

1. Take the user's text from $ARGUMENTS
2. Classify as "fragment" (fact, preference, config) or "solution" (problem/fix pair)
3. Run the store script:
```
python3 ${CLAUDE_PLUGIN_ROOT}/core/store_cli.py --type fragment "$ARGUMENTS"
```
4. Report: stored, merged with existing, or skipped (if redundant)
