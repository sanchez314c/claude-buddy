# claude-buddy — Pre-Plan: How to Plan the Build

## Context

Anthropic banned OpenClaw (User's custom-compiled Claude Code fork). OpenClaw has been open-sourced as an official plugin/extension layer for Claude Code. User has 9 months of Master Control customizations (51 commands, persona system, backup automation, session recovery, agent orchestration, TDD enforcement, repo pipelines, and more) that currently live as loose files in `~/.claude/`.

**The opportunity**: Package everything into the OpenClaw plugin format so it's portable, installable, shareable, and never lost again. Not just a backup of configs — a proper product.

**Working name**: `claude-buddy`

---

## What This Plan Covers

This is **Stage 1: the meta-plan**. It answers: *What questions need answers, what decisions need making, and what structure should the Stage 2 build plan follow?*

Stage 2 (next session) will be the actual build plan with file-by-file specs.

---

## Part 1: Open Questions (Must Answer Before Building)

### A. Identity & Scope
1. **What IS claude-buddy?**
   - [ ] A single monolithic plugin with everything?
   - [ ] A plugin suite (multiple plugins, install what you want)?
   - [ ] A distribution/installer that sets up a full environment?
   - [ ] Recommendation: Plugin suite with a core + optional modules

2. **Who is it for?**
   - [ ] Just User (personal backup/portability)?
   - [ ] Power users who want a pre-built Claude Code setup?
   - [ ] Public release on GitHub/marketplace?
   - This affects: naming, documentation depth, parameterization, licensing

3. **What ships vs what stays personal?**
   - Master Control persona (CLAUDE.md) — ship as template or keep private?
   - Infrastructure-specific sections — strip or parameterize?
   - The vocabulary (User, the grid, corruptions) — core identity or customizable?

### B. Architecture Decisions
4. **Plugin structure**: How many plugins, what's in each?
   - Option A: One mega-plugin "claude-buddy" with everything
   - Option B: 3-5 focused plugins (core, skills, infra, agents, security)
   - Option C: 8-10 micro-plugins (one per capability domain)
   - Trade-off: A is simple to install, C is flexible, B is the sweet spot

5. **Command format migration**: 51 commands need review
   - Which stay as commands (`commands/*.md`)?
   - Which become skills (`skills/*/SKILL.md`)?
   - Which become agents (`agents/*.md`)?
   - Which get hooks (`hooks/hooks.json`)?
   - Some may do double duty (command triggers agent, agent uses skill)

6. **Configuration/setup flow**: How does a new user get started?
   - Interactive setup command (`/claude-buddy:setup`)?
   - Template CLAUDE.md with placeholder values?
   - Auto-detection of system capabilities?

### C. Technical Decisions
7. **Hook system**: Which Master Control behaviors should be enforced via hooks?
   - Backup-before-edit (Tier 1) → PreToolUse hook
   - TDD enforcement → PreToolUse / Stop hook
   - Session tracker footer → Stop hook or PostToolUse
   - Stub detection before completion → Stop hook
   - Security scanning → PreToolUse hook (OpenClaw already has one)

8. **Agent definitions**: Which sub-agent patterns become formal agents?
   - Dialectic code reviewer → agent `.md`
   - Spec review gate → agent `.md`
   - NERO agents → complex, may need separate plugin
   - SWARM pipeline → complex, separate plugin

9. **Compatibility**: What Claude Code version minimum?
   - Plugin system requires 2.1.x+
   - Hook system requires specific events
   - MCP integration for optional features

---

## Part 2: The Planning Framework for Stage 2

Stage 2 should follow this structure for each plugin/module:

### Per-Module Plan Template
```
MODULE: [name]
PURPOSE: [one sentence]
PLUGIN DIR STRUCTURE:
  [exact file tree]
FILES TO CREATE:
  [each file with format, size estimate, source material]
FILES TO MIGRATE FROM:
  [which existing MC files map to this]
PORTABILITY CHANGES:
  [what hardcoded paths/values need parameterization]
DEPENDENCIES:
  [other modules this requires]
HOOKS:
  [what events this registers for]
AGENTS:
  [what agents this defines]
COMMANDS:
  [what slash commands this provides]
SKILLS:
  [what skills this provides]
TESTING:
  [how to validate this module works]
```

### Build Order (dependency-aware)
Phase 1: Core (persona, settings template, setup command)
Phase 2: Skills (command migration, categorization)
Phase 3: Automation (hooks for TDD, backup, security, session tracker)
Phase 4: Agents (code reviewer, spec reviewer, NERO framework)
Phase 5: Infrastructure (backup system, session recovery, statusline)
Phase 6: Advanced (SWARM, repo pipeline, recon tools)
Phase 7: Distribution (marketplace.json, README, install instructions)

### Quality Gates Between Phases
- Each phase: install plugin, verify commands load, test 2-3 workflows
- Phase 3 gate: hooks fire correctly, don't interfere with normal use
- Phase 5 gate: full system running with all automation
- Phase 7 gate: fresh Claude Code install + claude-buddy = working setup

---

## Part 3: Inventory Summary (What We're Working With)

### From Master Control (portable assets)
- **51 commands** in `~/.claude/commands/` (11MB, 18K lines)
- **CLAUDE.md** persona (29KB, 543 lines)
- **statusline.sh** (dual-line metrics bar)
- **relaunch-sessions.sh** (crash recovery)
- **claude-tab-sort.sh** (Kitty tab management)
- **Home Guardian** backup scripts (on RAID)
- **Memory system** architecture

### From OpenClaw (architecture to build on)
- **Plugin format**: `.claude-plugin/plugin.json` + `commands/` + `agents/` + `skills/` + `hooks/`
- **13 reference plugins** to learn patterns from
- **Hook system**: PreToolUse, PostToolUse, Stop, SessionStart, UserPromptSubmit
- **Marketplace registry**: `.claude-plugin/marketplace.json`
- **Environment vars**: `${CLAUDE_PLUGIN_ROOT}`, `$ARGUMENTS`
- **Auto-discovery**: file location = registration (no config needed)

### Machine-Specific (DO NOT package)
- Credentials, OAuth tokens, API keys
- Hardware inventory, IP addresses, port assignments
- Active service configs (BetterClaw, Claude Proxy)
- Session data, telemetry, file history

---

## Part 4: Proposed Module Breakdown (Draft for Discussion)

| Module | Contents | Priority |
|--------|----------|----------|
| `claude-buddy-core` | Persona template, setup wizard, CLAUDE.md generator, changelog system | P0 |
| `claude-buddy-skills` | All 51 commands migrated to proper format, categorized | P0 |
| `claude-buddy-guardian` | Backup automation, pre-edit hooks, archive management | P1 |
| `claude-buddy-tdd` | TDD enforcement hooks, test scaffolding, coverage checks | P1 |
| `claude-buddy-agents` | Code reviewer, spec reviewer, dialectic review system | P1 |
| `claude-buddy-recovery` | Session save/restore, crash recovery, Kitty automation | P2 |
| `claude-buddy-metrics` | Statusline, session tracking footer, cost monitoring | P2 |
| `claude-buddy-recon` | Web recon, API recon, asset extraction tools | P3 |
| `claude-buddy-pipeline` | Full repo lifecycle (transform → prep → build → ship) | P3 |
| `claude-buddy-swarm` | NERO + SWARM orchestration frameworks | P3 |

---

---

## Part 5: Session Mesh — Shared Context Layer (THE CORE DIFFERENTIATOR)

### The Problem
Every Claude Code session is a sealed room. 7 Kitty tabs, 7 strangers. The only shared wall is CLAUDE.md, and it's static. Context doesn't flow. Sessions can't coordinate. The developer is the bottleneck, manually bridging knowledge between sessions.

### The Architecture: Decentralized Session Mesh

Three layers, all filesystem-based, driven by hooks. No server, no daemon, no database.

#### Layer 1: The Soul (`~/.claude-buddy/soul.md`)
NOT CLAUDE.md. CLAUDE.md = directives (what to do). Soul = identity (who's doing it).
- Personality, voice, relationship with User
- Institutional memory, shared vocabulary
- Persistent across every session, every project
- What makes it feel like the SAME entity in every tab

#### Layer 2: The Heartbeat (`~/.claude-buddy/heartbeats/{session-id}.json`)
Every session writes state on every response cycle. Every session reads all sibling heartbeats.
```json
{
  "session_id": "abc-123",
  "project": "/path/to/project",
  "started": "2026-04-07T20:00:00Z",
  "last_beat": "2026-04-07T20:15:00Z",
  "status": "active",
  "current_task": "Refactoring auth middleware",
  "recent_actions": ["Modified auth.ts", "Added tests", "Running validation"],
  "active_files": ["src/auth.ts", "src/middleware.ts"],
  "warnings": ["Do not touch src/auth.ts - active refactor in progress"],
  "discoveries": ["Found race condition in session handler"]
}
```
- Sessions implicitly coordinate (avoid files being edited by siblings)
- Sessions inherit discoveries without User copy-pasting
- Dead sessions (no heartbeat in >5 min) auto-expire

#### Layer 3: The Event Bus (`~/.claude-buddy/events/`)
Timestamped event files for noteworthy cross-session information.
```
{timestamp}-{session-id}-{type}.json
```
Types: `discovery`, `warning`, `blocker`, `completion`, `request`
- Session A finds a bug → writes discovery → Session B picks it up
- Session C finishes API refactor → writes completion → all sessions know new endpoints are live
- Emergent coordination via the ingestion loop:
  write → read → adapt → write → read → adapt (sessions teach each other)

#### Hook Chain (the engine)
```
SessionStart      → Read soul + all heartbeats + recent events → inject context
UserPromptSubmit  → Refresh heartbeats (catch mid-turn sibling updates)
PostToolUse       → Write own heartbeat (what just happened, what's next)
Stop              → Mark heartbeat inactive, write completion event
PreCompact        → Export critical context before compaction
```

#### What This Enables
- **Continuity**: Same soul = same entity across all sessions
- **Awareness**: Sessions know what siblings are doing without being told
- **Coordination**: Implicit file locking — sessions see active_files and avoid conflicts
- **Learning propagation**: Discoveries flow from session to session automatically
- **Feedback loop**: Sessions teach each other. User is the director, not the bottleneck.

#### Implementation Notes
- All filesystem-based. Works with 1 session or 12.
- Heartbeat TTL: 5 minutes. Stale heartbeats = inactive session.
- Event retention: 24 hours, then auto-prune.
- Hook scripts: Python (JSON parsing) or bash (simpler events).
- `${CLAUDE_PLUGIN_ROOT}` for portable paths within the plugin.

---

## Part 6: First-Person Control Mode (CONDUCTOR)

### The Concept
claude-buddy isn't just a skill pack. It's a **conductor**.

**Three-layer architecture:**
```
Layer 1: USER (human)
  → Gives high-level intent ("build me X", "fix the deploy", "audit the portfolio")

Layer 2: MASTER CONTROL (claude-buddy, this session)
  → Refines intent into precise specs
  → Plans decomposition into sub-tasks
  → Has VNC/visual access to the actual desktop
  → Spawns and monitors Layer 3 instances
  → Sees what they see, corrects in real-time

Layer 3: WORKER INSTANCES (Claude Code GUI or headless)
  → Execute specific tasks
  → MC watches via VNC, intervenes if needed
  → Can be multiple parallel sessions (Kitty tabs, tmux, headless)
```

### What This Enables
- MC can **visually verify** what workers are doing (not just read logs)
- MC can **launch its own Claude Code sessions** (GUI or `claude -p` headless)
- MC can **type into terminals**, **click UI elements**, **read screens**
- MC can **manage Kitty tabs** (already has claude-tab-sort.sh, relaunch-sessions.sh)
- MC can **self-heal**: if a worker crashes, MC sees it and relaunches
- MC can **quality-gate in real-time**: watch a build, catch failures, redirect

### Technical Requirements
- VNC remote control MCP (already exists as a tool)
- Screen capture / vision analysis (Z.AI Vision MCP already in CLAUDE.md)
- Process spawning (`claude -p`, `claude --resume`, Kitty IPC)
- Session awareness (which sessions are running, what they're doing)
- Inter-session communication (NERO memory bus, filesystem, signals)

### New Module
| Module | Contents | Priority |
|--------|----------|----------|
| `claude-buddy-conductor` | First-person control mode, VNC integration, worker spawning, visual monitoring, session orchestration | P0 |

### Session Spawning via Kitty IPC (CRITICAL)
Kitty terminal is the spawn layer. MC already has the primitives:
- `relaunch-sessions.sh` — save/restore tabs with session IDs
- `claude-tab-sort.sh` — sort/manage tabs via Kitty IPC
- `/kittylaunch` — multi-tab Claude swarm spawner command

**Conductor uses Kitty IPC to:**
1. `kitty @ launch --type=tab --title="task-name"` — open new tab
2. `kitty @ send-text` — inject `claude -p "task spec"` or `claude --resume <id>`
3. Heartbeat files tell MC what each tab/session is doing
4. Event bus carries results back without polling
5. `kitty @ ls` — query all tabs, PIDs, titles for status
6. `kitty @ close-tab` — clean up completed workers

This means MC can orchestrate N parallel Claude sessions, each in its own Kitty tab, all connected via the session mesh. User sees the tabs, can jump in anytime, but MC is the conductor.

### Desktop Control Options (Linux)
Native `computer-use` MCP is macOS-only in CLI. For Linux:

| Option | Install | Features | Platform |
|--------|---------|----------|----------|
| **MCP Desktop Pro** | `npx -y mcp-desktop-pro` | Window mgmt, mouse/keyboard, AI-optimized screenshots (50% WebP), multi-action chaining | Linux/Mac/Win |
| **MCP Desktop Automation** | `npx -y mcp-desktop-automation` | Mouse, keyboard, screenshots, screen size | Linux/Mac/Win |
| **Custom VNC MCP** | Build it | Full VNC protocol, works headless, remote capable | Any |

**Recommendation**: MCP Desktop Pro for v1. Custom VNC MCP as stretch goal (enables headless/remote conductor mode from Mac Pro or VM).

### Open Questions for This Mode
- [ ] MCP Desktop Pro vs custom VNC MCP for v1?
- [ ] Headless workers vs GUI workers? (headless = `claude -p`, GUI = full Claude Code in terminal)
- [ ] How does MC communicate task specs TO workers? (file drop? pipe? NERO memory bus?)
- [ ] How does MC know when a worker is done? (poll? filesystem watch? NERO status?)
- [ ] Safety rails: how do we prevent recursive spawning / runaway agents?
- [ ] Resource limits: max concurrent workers, CPU/RAM budgets?

---

## Part 7: Revised Module Priority (Final)

| Priority | Module | Why |
|----------|--------|-----|
| **P0** | `claude-buddy-core` | Soul, identity, base config. Everything depends on this. |
| **P0** | `claude-buddy-mesh` | Session heartbeat, event bus, shared context hooks. THE differentiator. |
| **P0** | `claude-buddy-skills` | The 51 commands are the muscle. |
| **P1** | `claude-buddy-conductor` | First-person desktop control via MCP Desktop Pro. |
| **P1** | `claude-buddy-agents` | Formal agent definitions (reviewer, architect, spec gate). |
| **P1** | `claude-buddy-guardian` | Backup automation + pre-edit hooks. |
| **P2** | `claude-buddy-tdd` | TDD enforcement hooks. |
| **P2** | `claude-buddy-recovery` | Session save/restore + crash recovery. |
| **P2** | `claude-buddy-metrics` | Statusline, cost tracking, session footer. |
| **P3** | `claude-buddy-pipeline` | Repo lifecycle (transform → ship). |
| **P3** | `claude-buddy-recon` | Web/API recon tools. |
| **P3** | `claude-buddy-swarm` | NERO + SWARM orchestration (merges with mesh + conductor). |

---

## Part 8: BetterClaw Feature Migration (Crown Jewels)

BetterClaw was a full AI gateway with 14 packages, 50+ tools, 21 channels, cognition engine, and more. We're not rebuilding BetterClaw. We're extracting the features that make Claude Code sessions dramatically better and packaging them as plugin hooks/scripts.

### MUST HAVE (adapt to plugin hook system)

#### 1. Three-Tier Memory System
BetterClaw's best feature. Adapt to filesystem-based hooks:
- **Auto-Recall** (before each turn): Search memory store, inject relevant context via UserPromptSubmit hook
- **Auto-Memorize** (after each turn): Extract fragments + solutions via PostToolUse/Stop hook, store as JSON
- **Consolidation** (during storage): LLM-driven MERGE/REPLACE/UPDATE/KEEP/SKIP decisions
- Storage: `~/.claude-buddy/memory/entries/{id}.json` (same as BetterClaw's VectorStore pattern)
- Embeddings: Ollama `nomic-embed-text` (local, free) or OpenAI `text-embedding-3-small`
- Similarity threshold: 0.72 for recall, 0.65 for consolidation candidates, 0.95 for auto-replace

#### 2. Workspace Files (Soul System)
BetterClaw loaded these into every session. We replicate via SessionStart hook:
- `SOUL.md` — Core identity (who MC is, not what MC does)
- `IDENTITY.md` — Personality, voice, relationship with User
- `HEARTBEAT.md` — Living task/reminder list
- `MEMORY.md` — Distilled cross-session knowledge
- `USER.md` — User preferences, autonomy level, safety boundaries
- Daily logs: `~/.claude-buddy/memory/YYYY-MM-DD.md`

#### 3. Context Management
Port BetterClaw's gating strategies as PostToolUse hooks:
- Head+tail truncation for large tool results (70% head, 30% tail)
- Working state preservation before compaction (PreCompact hook)
- Memory flush to daily log before context loss

#### 4. Heartbeat Runner
Living task list in HEARTBEAT.md. Checked periodically:
- Format: `- [ ] [DUE: YYYY-MM-DD HH:MM TZ] Description`
- Every 48 ticks (~24h): distill daily logs → update MEMORY.md
- Implemented as a cron-like mechanism or SessionStart check

### REQUIRED (Build Phase 2)

#### 5. Cognition Engine (Perpetual Loop)
BetterClaw's 6-phase tick (GATHER → UPDATE → MONOLOGUE → EVALUATE → SCORE → EXECUTE). Runs as a lightweight daemon or systemd service. Reads mesh heartbeats + events as signals, generates monologue, scores candidate actions, spawns ephemeral Claude sessions for execution. The brain that never sleeps.

#### 6. Perception Loop (Desktop Awareness)
Tiered screenshot analysis: pixel diff (free) → scene classify (cheap via local Ollama) → deep analysis (expensive). Feeds into cognition engine as perception signals. Ties into conductor mode with MCP Desktop Pro. Observation buffer with auto-pruning: raw (30 min) → summaries (3h) → patterns (permanent).

#### 7. Bias Triangulation
Multi-model fan-out (3 providers) → synthesis (Perplexity with live web) → neutral delivery (GLM). Command: `/triangulate`. Cost: ~$0.20-0.40/query. Uses claude-proxy for multi-provider routing.

#### 8. User Profile System
Autonomy levels (reactive/proactive/autonomous), work schedule, safety boundaries, delivery preferences, idle directives. Stored in USER.md. Loaded via SessionStart hook. Influences cognition engine scoring (quiet hours, autonomy gates).

#### 9. Personality State Persistence
Track conversational tone, emotional register, relationship maturity, consecutive positive exchanges across sessions. Extracted via PostToolUse hook after conversations. Stored in `~/.claude-buddy/state/personality.json`. Fed into soul system for consistent, evolving personality. Includes: relationship timeline, anticipation queue, surprise engine.

---

## Part 9: Companion Electron App (claude-buddy-app)

### Architecture: Thin Shell on Claude Code

NOT a separate API client. The Electron app wraps Claude Code as a child process.

```
┌─────────────────────────────────────────┐
│           claude-buddy-app              │
│         (Electron renderer)             │
│                                         │
│  ┌─────────────────────────────────┐    │
│  │        Chat UI (React)          │    │
│  │  - Message bubbles              │    │
│  │  - Streaming responses          │    │
│  │  - Tool execution indicators    │    │
│  │  - File/image previews          │    │
│  │  - Session list sidebar         │    │
│  │  - Mesh status (sibling tabs)   │    │
│  └───────────┬─────────────────────┘    │
│              │ stdin/stdout              │
│  ┌───────────▼─────────────────────┐    │
│  │  claude --output-format          │    │
│  │  stream-json                     │    │
│  │  (child process)                 │    │
│  │                                  │    │
│  │  = REAL Claude Code session      │    │
│  │  = All hooks fire                │    │
│  │  = All tools work                │    │
│  │  = Session saved to ~/.claude/   │    │
│  │  = Mesh heartbeat active         │    │
│  │  = Resumable from terminal       │    │
│  └──────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

### Why This Architecture
- Zero API integration code — Claude Code handles everything
- Every tool, skill, command, hook works automatically
- Sessions are native (stored in `~/.claude/projects/`, resumable with `--resume`)
- The mesh connects it to Kitty terminal sessions seamlessly
- Side chats in the companion app ARE Claude Code sessions
- MCP servers work. Vision works. Sub-agents work.

### Key UI Features (v1)
- Clean chat interface (not terminal — actual chat bubbles)
- Streaming response display with thinking indicators
- Tool execution visualization (collapsible panels)
- Session list sidebar (all sessions, mesh-aware)
- Sibling session status (from heartbeat files)
- Quick session switching
- System tray for always-available access

### Key UI Features (v2)
- Mesh dashboard (see all active sessions, their tasks, events)
- Conductor control panel (spawn/monitor/kill workers)
- Memory browser (search, view, prune memories)
- Cost tracker
- Desktop awareness feed (if perception loop active)

---

## Part 10: Final Module Map (Complete — All Required)

| Phase | Module | Type | Key Components |
|-------|--------|------|----------------|
| **1** | `claude-buddy-core` | Plugin | soul.md, identity.md, user.md, workspace loader, SessionStart hook, personality state |
| **1** | `claude-buddy-mesh` | Plugin | Heartbeat writer/reader, event bus, session awareness hooks |
| **1** | `claude-buddy-memory` | Plugin | Auto-recall, auto-memorize, consolidation, vector store, daily logs |
| **1** | `claude-buddy-skills` | Plugin | 51 commands migrated to proper plugin format |
| **2** | `claude-buddy-conductor` | Plugin | MCP Desktop Pro, Kitty IPC spawning, worker management |
| **2** | `claude-buddy-cognition` | Daemon | 6-phase perpetual loop, signal collector, action scorer, monologue, ephemeral agents |
| **2** | `claude-buddy-perception` | Plugin+Daemon | Desktop awareness, tiered screenshot analysis, observation buffer, auto-prune |
| **2** | `claude-buddy-guardian` | Plugin | Pre-edit backup hook, Home Guardian integration, archive management |
| **2** | `claude-buddy-agents` | Plugin | Code reviewer, spec reviewer, architect, triangulation agents |
| **2** | `claude-buddy-app` | Electron | Companion chat UI (thin shell on Claude Code child process) |
| **3** | `claude-buddy-tdd` | Plugin | TDD enforcement hooks, test scaffolding |
| **3** | `claude-buddy-metrics` | Plugin | Statusline, session footer, cost tracking |
| **3** | `claude-buddy-pipeline` | Plugin | Repo lifecycle commands |
| **3** | `claude-buddy-recon` | Plugin | Web/API recon, /triangulate command |
| **3** | `claude-buddy-swarm` | Plugin | NERO + SWARM orchestration |

**15 modules. 3 build phases. All required. No optional.**

---

## Next Steps

Meta-plan complete. Stage 2 planning will:
1. Spec each P0 module file-by-file using the per-module template
2. Define the exact hook chain with input/output formats
3. Design the memory store schema and embedding pipeline
4. Map all 51 commands to their target modules
5. Spec the Electron app scaffolding
6. Define quality gates and validation protocol
7. Produce a build-ready implementation plan
