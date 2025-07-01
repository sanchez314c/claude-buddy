---
description: Spawn a new Claude Code worker session in a Kitty terminal tab
argument-hint: <task description>
allowed-tools: ["Bash(${CLAUDE_PLUGIN_ROOT}/scripts/spawn-kitty-worker.sh:*)"]
---

# Spawn Worker

Launch a new Claude Code worker in a dedicated Kitty tab. The worker runs `claude-buddy` with the specified task, connected to the session mesh.

## Instructions

1. Parse the task from $ARGUMENTS
2. Create a concise title (max 30 chars) from the task
3. Determine the working directory (current directory unless specified)
4. Execute:
```
"${CLAUDE_PLUGIN_ROOT}/scripts/spawn-kitty-worker.sh" "<title>" "<task prompt>" "<cwd>"
```
5. Confirm to User: worker spawned, title, working directory
6. The worker's heartbeat will appear in mesh within seconds
