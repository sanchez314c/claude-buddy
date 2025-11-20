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
