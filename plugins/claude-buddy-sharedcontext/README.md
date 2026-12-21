# claude-buddy-sharedcontext

Live shared context bubble for claude-buddy. Connects simultaneously-active sessions with a real-time conversational thread.

## What it does

When multiple claude-buddy sessions are running, they share a live context file. One session makes a decision or discovers something, the others see it on their next prompt — not minutes later, not after the session ends. Now.

## Entry types

- **decision** — Architectural or design choices (detected from edit rationale)
- **discovery** — Noteworthy findings (detected from bash output)
- **blocker** — Errors or stuck states (detected from error output)
- **warning** — Things to avoid
- **progress** — Test results, completions

## Hooks

| Hook | Purpose | Timeout |
|------|---------|---------|
| PostToolUse | Extract context from tool use, append to shared thread | 5s |
| UserPromptSubmit | Read shared thread, inject as system message | 10s |
| Stop | Prune session entries on session end | 5s |

## Token budget

400 tokens hard ceiling, separate from continuity (800) and mesh heartbeat injection. Over budget → oldest + lowest priority entries pruned first.

## Data

```
~/.claude-buddy/sharedcontext/
  thread.json    # The shared context bubble
```

## Dependencies

- mesh plugin (reads heartbeat files to check session completion status)
