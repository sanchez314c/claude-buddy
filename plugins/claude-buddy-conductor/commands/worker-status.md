---
description: Show status of all active worker sessions from mesh heartbeats and Kitty tabs
allowed-tools: ["Bash(${CLAUDE_PLUGIN_ROOT}/scripts/query-workers.sh:*)"]
---

# Worker Status

Show all active workers: Kitty tabs and mesh heartbeats.

## Instructions

Run: `"${CLAUDE_PLUGIN_ROOT}/scripts/query-workers.sh"`

Present results in a clean table showing: session ID, project, current task, last heartbeat, status.
