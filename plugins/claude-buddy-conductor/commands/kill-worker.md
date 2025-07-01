---
description: Close a worker session's Kitty tab by title match
argument-hint: <title substring to match>
allowed-tools: ["Bash(${CLAUDE_PLUGIN_ROOT}/scripts/kill-kitty-tab.sh:*)"]
---

# Kill Worker

Close a specific worker's Kitty tab. Matches by title substring.

## Instructions

1. If no $ARGUMENTS, run `/worker-status` first to show available workers
2. Execute: `"${CLAUDE_PLUGIN_ROOT}/scripts/kill-kitty-tab.sh" "$ARGUMENTS"`
3. The worker's heartbeat will auto-expire after 5 minutes
