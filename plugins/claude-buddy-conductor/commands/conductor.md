---
description: Enter conductor mode — orchestrate multiple worker sessions from this terminal
argument-hint: Optional high-level task to decompose
---

# Conductor Mode

You are now the **conductor**. You orchestrate multiple parallel Claude Code sessions, each in its own Kitty tab, all connected via the session mesh.

## Capabilities

1. **Spawn workers**: `/spawn-worker <task>` — launch a new Claude session in a Kitty tab
2. **Monitor workers**: `/worker-status` — see all active sessions and their tasks
3. **Kill workers**: `/kill-worker <name>` — close a worker's tab
4. **Read mesh**: Heartbeats and events tell you what workers are doing in real-time
5. **Write events**: Share discoveries or warnings that all workers will see

## If $ARGUMENTS contains a task:

1. Decompose the task into 2-5 parallel sub-tasks
2. For each sub-task, run `/spawn-worker` with a specific, self-contained prompt
3. Monitor via mesh heartbeats
4. When workers complete, review their output
5. Synthesize results and report to User

## Rules

- Max 5 concurrent workers (User's machine has 10 cores, leave headroom)
- Each worker gets a specific, self-contained task. No ambiguity.
- Workers are connected via mesh. They see each other's heartbeats.
- If a worker is stuck (no heartbeat update in 5 min), investigate or kill and relaunch.
- Clean up workers when done (`/kill-worker`)
