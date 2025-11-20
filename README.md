# claude-buddy

A plugin suite for Claude Code that turns isolated terminal sessions into a connected, persistent, self-aware AI development system.

Built on the OpenClaw plugin format. Runs as an isolated instance alongside your normal `claude` install. Zero risk to your existing setup.

## What it does

**Session Mesh** -- All your Claude Code sessions see each other. Heartbeats, events, and shared context flow between tabs automatically. Session A knows Session B is editing auth.ts and stays away. Session C discovers a bug, Session D picks it up 30 seconds later without you copy-pasting anything.

**Semantic Memory** -- Three-tier persistent memory across sessions. Auto-recall injects relevant context before each prompt. Auto-memorize extracts knowledge after each session. Consolidation engine prevents bloat by merging duplicates. All local, no external database.

**Session Continuity** -- Tail buffers, rolling digests, and tonal memory preserve working context and conversational texture across sessions. The AI remembers your shorthand, your correction style, your pacing. Context loads silently, not as a briefing.

**Soul System** -- Persistent identity files (SOUL.md, IDENTITY.md, USER.md) loaded into every session. Same voice, same personality, same vocabulary, everywhere.

**Conductor Mode** -- Spawn and orchestrate parallel Claude Code worker sessions via Kitty terminal IPC. Decompose complex tasks, launch workers, monitor via mesh heartbeats, synthesize results.

**Desktop Control** -- Three MCP servers for visual control: VNC (remote desktop), X11 Desktop (native apps), Playwright (browser automation). The AI can see your screen, click, type, and verify.

**49 Commands** -- Full skill library: repo lifecycle (`/repopipeline`, `/repoaudit`, `/repoship`), code quality (`/codereview`, `/tdd`, `/testcoverage`), orchestration (`/nero`, `/swarm`, `/conductor`), recon (`/reconwww`, `/reconapi`), media, and more.

**Pre-Edit Backup** -- Every file is automatically backed up before modification. 5 most recent backups per file, auto-pruned.

## Quick start

```bash
# Run it (launcher is already at ~/bin/)
claude-buddy

# Or with a specific task
claude-buddy -p "audit the auth module"

# Spawn a worker from inside a session
/spawn-worker "run all tests and fix failures"

# Check what sibling sessions are doing
/worker-status

# Search your persistent memory
/memory-search "database migration pattern"
```

## Architecture

```
~/bin/claude-buddy                     # Launcher (wraps claude with --plugin-dir flags)
~/.claude-buddy/                       # Shared data directory
  heartbeats/                          #   Session heartbeat files
  events/                              #   Cross-session event bus
  memory/entries/                      #   Semantic memory store (JSON + embeddings)
  memory/YYYY-MM-DD.md                 #   Daily logs
  continuity/{buffers,digest,tone}/    #   Session continuity data
  state/personality.json               #   Personality persistence

plugins/                               # Plugin modules
  claude-buddy-core/                   #   Soul, identity, workspace, SessionStart hook
  claude-buddy-mesh/                   #   Heartbeat, event bus, shared context hooks
  claude-buddy-memory/                 #   Vector store, auto-recall, auto-memorize, consolidation
  claude-buddy-skills/                 #   49 commands (28 commands + 16 agents + 5 in other plugins)
  claude-buddy-guardian/               #   Pre-edit backup hook
  claude-buddy-agents/                 #   Code reviewer, spec reviewer, architect, triangulator
  claude-buddy-conductor/              #   Kitty IPC worker spawning and management
  claude-buddy-continuity/             #   Tail buffers, rolling digests, tonal memory
```

## Plugins (8 built)

| Plugin | What it does |
|--------|-------------|
| **core** | Loads SOUL.md, IDENTITY.md, USER.md, HEARTBEAT.md into every session |
| **mesh** | Session heartbeats + event bus. Sessions see each other. |
| **memory** | Semantic memory with auto-recall, auto-memorize, consolidation |
| **skills** | 49 commands from Master Control, migrated to plugin format |
| **guardian** | Auto-backup files before edit/write operations |
| **agents** | Code reviewer, spec reviewer, architect, triangulator |
| **conductor** | Spawn/manage parallel Claude workers via Kitty IPC |
| **continuity** | Session continuity via tail buffers, digests, tonal memory |

## Remaining (7 planned)

| Plugin | What it will do |
|--------|----------------|
| **cognition** | 6-phase perpetual cognitive loop (systemd daemon) |
| **perception** | Desktop awareness via tiered screenshot analysis |
| **app** | Electron companion chat UI wrapping Claude Code |
| **tdd** | TDD enforcement hooks |
| **metrics** | Statusline, session footer, cost tracking |
| **pipeline** | Repo lifecycle commands as dedicated plugin |
| **swarm** | NERO + SWARM orchestration framework |

## How it works

The launcher (`~/bin/claude-buddy`) wraps `claude` with `--plugin-dir` flags pointing to each plugin. Your daily `claude` command is completely untouched. Sessions are native Claude Code sessions, stored in `~/.claude/projects/`, resumable with `--resume`.

Hooks drive everything:
- `SessionStart` -- inject soul, identity, continuity context, overdue tasks
- `UserPromptSubmit` -- refresh sibling heartbeats, recall relevant memories
- `PostToolUse` -- write heartbeat, track active files
- `PreToolUse` -- backup files before modification (guardian)
- `Stop` -- mark session complete, extract memories, write events
- `PreCompact` -- flush working state to daily log before context compression

## Requirements

- Claude Code 2.1.x+
- Python 3.12+
- Ollama (for local embeddings and memory consolidation)
- Kitty terminal (for conductor mode)
- x11vnc (for VNC desktop control)

## Credits

Built by Jason Paul Michaels with Master Control.
Based on the OpenClaw plugin architecture by Anthropic.
Memory system adapted from BetterClaw.
