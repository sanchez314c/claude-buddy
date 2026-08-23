# claude-buddy — Implementation Tracker

## Phase 1: Foundation — COMPLETE
- [x] claude-buddy-core (soul, identity, user, workspace, SessionStart hook, 5 commands)
- [x] claude-buddy-mesh (heartbeat, event bus, PreCompact, prune scripts)
- [x] claude-buddy-memory (vector store, embeddings, consolidation, auto-recall/memorize)
- [x] claude-buddy-skills (49 commands migrated: 28 commands + 16 agents + 4 core + 1 skill)
- [x] SYSTEM.md self-knowledge injected via launcher + SessionStart hook
- [x] Launcher: `~/bin/claude-buddy`

## Phase 2: Intelligence Layer — IN PROGRESS
- [x] claude-buddy-guardian (PreToolUse backup hook, auto-backup before Edit/Write/MultiEdit)
- [x] claude-buddy-agents (code-reviewer, spec-reviewer, code-architect, triangulator + /review, /triangulate)
- [x] claude-buddy-conductor (Kitty IPC spawning, /conductor, /spawn-worker, /worker-status, /kill-worker)
- [x] claude-buddy-continuity (tail buffers, rolling digests, tonal memory — built in session f662a546)
- [x] Computer use MCP stack integrated (vnc, x11-desktop, playwright — built in session 802fc7cd)
- [x] claude-buddy-sharedcontext (live shared context bubble, PostToolUse/UserPromptSubmit/Stop hooks, 400 token budget)
- [ ] claude-buddy-cognition (6-phase perpetual loop daemon, systemd service)
- [ ] claude-buddy-perception (desktop awareness daemon, tiered screenshot analysis)
- [ ] claude-buddy-app — **DEFERRED, see below**

## Phase 3: Specialized Tools
- [ ] claude-buddy-tdd (TDD enforcement hooks)
- [ ] claude-buddy-metrics (statusline, session footer, cost tracking)
- [ ] claude-buddy-pipeline (16 repo lifecycle commands)
- [ ] claude-buddy-recon (recon tools + /triangulate)
- [ ] claude-buddy-swarm (NERO + SWARM orchestration)

---

## DEFERRED: claude-buddy-app (Companion Electron Chat Window)

Clean chat-style UI that wraps Claude Code as a child process. Not a separate API client.

### Architecture
- Electron + React
- Spawns `claude --output-format stream-json` as child process via stdin/stdout
- Sessions are real Claude Code sessions (stored in ~/.claude/, resumable)
- All plugins/hooks fire natively

### UI (v1)
- Chat bubbles (not terminal output)
- Streaming response display with thinking indicators
- Tool execution panels (collapsible)
- Session list sidebar (mesh-aware, shows sibling heartbeats)
- System tray for always-available access
- Quick session switching

### UI (v2)
- Mesh dashboard (all active sessions, tasks, events)
- Conductor control panel (spawn/monitor/kill workers)
- Memory browser (search, view, prune)
- Cost tracker
- Desktop awareness feed

### Stack
- `electron` + `electron-builder`
- React 19 + TypeScript
- Tailwind CSS (neo-noir glass aesthetic)
- `child_process.spawn('claude', ['--output-format', 'stream-json', '-p'])`
- `chokidar` for heartbeat directory watching

---

## NEW MODULE: claude-buddy-sharedcontext — Live Shared Context Bubble

**Status**: COMPLETE (2026-04-16, session 35f50bd6)
**Session**: 35f50bd6-6437-42c1-85ce-71079109914e

### Problem

Continuity plugin handles *inter-session* context (session ends → context loaded by next session). Mesh handles *awareness* (heartbeats tell siblings what files are being edited). Neither provides a **live shared scratchpad** where multiple simultaneously-active sessions write conversational context and read each other's thinking in real-time.

The gap: Session A makes a design decision → Session B doesn't know for 2-5 minutes (next heartbeat read on UserPromptSubmit). And even then, it only knows "Session A edited auth.ts", not *why* or *what was decided*.

### Solution

A shared mutable context file that every session appends to on PostToolUse and reads on UserPromptSubmit. Not metadata (heartbeats), not past knowledge (memory/continuity) — live conversational thread fragments flowing between active sessions.

### Architecture

```
~/.claude-buddy/sharedcontext/
  thread.json                          # The shared context bubble (single file, atomic writes)
```

**thread.json schema:**
```json
{
  "version": 1,
  "entries": [
    {
      "id": "abc12345",
      "session_id": "35f50bd6-...",
      "project": "claude-buddy",
      "timestamp": "2026-04-16T01:15:00Z",
      "type": "decision",
      "text": "Decided to use file locking (fcntl.flock) instead of atomic rename for shared context writes. Reason: Linux-only, simpler, no temp file cleanup.",
      "tokens": 28
    },
    {
      "id": "def67890",
      "session_id": "8348e5c4-...",
      "project": "betterclaw",
      "timestamp": "2026-04-16T01:14:30Z",
      "type": "discovery",
      "text": "Found the race condition in session handler — save() not awaited after concurrent modify.",
      "tokens": 19
    }
  ],
  "total_tokens": 47,
  "last_pruned": "2026-04-16T01:00:00Z"
}
```

### Entry Types

| Type | When written | What it carries |
|------|-------------|----------------|
| `decision` | After a design/architectural choice is made | What was decided + why |
| `discovery` | After finding something noteworthy | What was found + impact |
| `blocker` | When stuck on something | What's blocking + what's needed |
| `warning` | When warning others about something | What to avoid + why |
| `progress` | After completing a significant step | What was done + what's next |

### Hook Wiring

| Hook | Script | Action | Timeout |
|------|--------|--------|---------|
| `PostToolUse` | `post-tool-use.py` | Extract context fragment from tool use → append to thread.json | 5s |
| `UserPromptSubmit` | `user-prompt-submit.py` | Read thread.json → inject as system message | 10s |
| `Stop` | `stop.py` | Mark session's entries as `ended` + prune stale entries | 5s |

### Token Budget

**400 tokens hard ceiling** for injected shared context. This is separate from the continuity budget (800 tokens) and mesh heartbeat injection.

Priority when over budget: oldest entries pruned first, then `progress` → `warning` → `discovery` → `decision` → `blocker` (blockers kept longest).

### File Locking Strategy

Linux-only deployment → `fcntl.flock(LOCK_EX)` with non-blocking acquire + retry (3 attempts, 50ms backoff). If can't acquire lock in 200ms, skip write (better stale than blocking a Claude Code turn).

Reads: no lock needed (JSON files on Linux are atomic for reads < 4KB). If corrupt JSON on read, reset file.

### Pruning Rules

On every write:
1. Remove entries older than 30 minutes
2. Remove entries from completed sessions (status=completed in heartbeat)
3. If total_tokens > 400, prune oldest first (respecting priority above)
4. Max 50 entries hard cap

### Context Extraction Logic (PostToolUse)

The hook analyzes the tool use and extracts a fragment when:

1. **Edit/Write/MultiEdit** → Extract from `old_string`/`new_string` diff if it looks like a decision (contains comments like "// decided", "// using X because", or significant logic change). Fragment = what changed + why (inferred from diff context).

2. **Bash** → Extract from command output if it contains error/warning patterns or test results. Fragment = finding.

3. **Grep/Glob** → Skip (search results, not decisions).

This extraction is **heuristic-only** — no LLM calls in PostToolUse (must be fast). The heuristic looks for:
- Edit comments containing decision keywords: "because", "reason", "decided", "chose", "using X instead of Y"
- New function/class definitions (signals architectural decision)
- Error output from Bash (signals blocker/discovery)
- Test results (pass/fail signals progress)

### Graceful Degradation

- **Lock contention**: Skip write, don't block. Try again next PostToolUse.
- **Corrupt JSON**: Reset thread.json to empty state, continue.
- **Disk full**: Caught, logged to stderr, no crash.
- **No entries**: Empty injection, no system message sent.
- **Single session**: Still works — writes entries, reads them back. Becomes a scratchpad for self-context across compactions.

### Plugin Structure

```
claude-buddy-sharedcontext/
  .claude-plugin/
    plugin.json
  hooks/
    hooks.json
    post-tool-use.py      # Write: extract context fragment → thread.json
    user-prompt-submit.py  # Read: thread.json → inject system message
    stop.py                # Cleanup: prune session entries on session end
  core/
    __init__.py
    thread.py              # Shared thread file I/O (read, append, prune, lock)
    extract.py             # Heuristic context extraction from tool use
    config.py              # Constants: paths, budgets, entry types, priorities
  README.md
```

### Build Order

1. `core/config.py` — constants, paths
2. `core/thread.py` — shared thread file I/O with locking
3. `core/extract.py` — heuristic extraction logic
4. `hooks/post-tool-use.py` — write path
5. `hooks/user-prompt-submit.py` — read path
6. `hooks/stop.py` — cleanup path
7. `hooks/hooks.json` — hook registration
8. `.claude-plugin/plugin.json` — plugin manifest
9. `README.md` — docs
10. Register in `~/bin/claude-buddy` launcher
11. Update `IMPLEMENT.md`

### Dependency

- **mesh**: Uses heartbeat files to check session completion status for pruning
- No other plugin dependencies (no Ollama, no external services)

### Testing

1. Single session: Write entries → read back → verify injection
2. Concurrent sessions: Two sessions writing simultaneously → no corruption
3. Token budget: Fill with 600 tokens worth → verify pruning to 400
4. Lock contention: Artificial contention → verify skip-not-block behavior
5. Stale entries: Old entries → verify 30-minute pruning
6. Graceful degradation: Corrupt JSON → verify reset + continue
