---
description: Search semantic memory store for relevant memories
argument-hint: <query text>
---

# Memory Search

Search the claude-buddy memory store for entries matching the query.

## Instructions

1. Run the search script with the user's query:
```
python3 ${CLAUDE_PLUGIN_ROOT}/core/search_cli.py "$ARGUMENTS"
```

2. Display results grouped by type (fragments vs solutions)
3. Show similarity scores
4. If no results, suggest broader search terms
