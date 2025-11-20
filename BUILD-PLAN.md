# claude-buddy — Build Plan

**Project**: `/home/user/RAID/Development/Projects/portfolio/00-ACTIVE/claude-buddy/`
**Status**: 8 of 15 modules built. 128 files, 1.8MB.
**Last updated**: 2026-04-09

## Current State

| Module | Status | Files | Session |
|--------|--------|-------|---------|
| claude-buddy-core | DONE | 13 | 8348e5c4 |
| claude-buddy-mesh | DONE | 8 | 8348e5c4 |
| claude-buddy-memory | DONE | 10 | 8348e5c4 |
| claude-buddy-skills | DONE | 44 | 8348e5c4 |
| claude-buddy-guardian | DONE | 3 | 8348e5c4 |
| claude-buddy-agents | DONE | 8 | 8348e5c4 |
| claude-buddy-conductor | DONE | 8 | 8348e5c4 |
| claude-buddy-continuity | DONE | 13 | f662a546 |
| Computer use MCP stack | DONE | system-level | 802fc7cd |
| claude-buddy-cognition | PENDING | daemon | — |
| claude-buddy-perception | PENDING | daemon | — |
| claude-buddy-app | DEFERRED | Electron | — |
| claude-buddy-tdd | PENDING | Phase 3 | — |
| claude-buddy-metrics | PENDING | Phase 3 | — |
| claude-buddy-pipeline | PENDING | Phase 3 | — |
| claude-buddy-recon | PENDING | Phase 3 | — |
| claude-buddy-swarm | PENDING | Phase 3 | — |

**Architecture source**: OpenClaw plugin format + BetterClaw feature extraction

---

## Isolation Strategy: Separate Binary

claude-buddy runs as an isolated instance alongside daily `claude`. No shared plugins, no risk.

### How It Works

Claude Code supports `--plugin-dir <path>` (loads plugins for that session) and `--append-system-prompt-file <path>` (injects additional system prompt). A launcher script wraps `claude` with these flags.

**Launcher**: `~/bin/claude-buddy`
```bash
#!/usr/bin/env bash
# claude-buddy — isolated Claude Code with claude-buddy plugins
BUDDY_ROOT="/home/user/RAID/Development/Projects/portfolio/00-ACTIVE/claude-buddy"

exec claude \
  --plugin-dir "${BUDDY_ROOT}/plugins/claude-buddy-core" \
  --plugin-dir "${BUDDY_ROOT}/plugins/claude-buddy-mesh" \
  --plugin-dir "${BUDDY_ROOT}/plugins/claude-buddy-memory" \
  --plugin-dir "${BUDDY_ROOT}/plugins/claude-buddy-skills" \
  --append-system-prompt-file "${BUDDY_ROOT}/plugins/claude-buddy-core/workspace/SOUL.md" \
  "$@"
```

**What this gives you:**
- `claude` = your daily Master Control, untouched
- `claude-buddy` = the new system with all plugins loaded
- Same `claude` binary underneath, just different plugin dirs
- Sessions are still stored in `~/.claude/projects/` (native, resumable)
- Add more `--plugin-dir` lines as modules are built
- Works in Kitty tabs, Electron app, everywhere

**Shared data** (both instances can access):
- `~/.claude-buddy/` — heartbeats, events, memory store, workspace files
- This is intentional: the mesh connects ALL sessions regardless of launcher

**Project structure:**
```
claude-buddy/
├── META-PLAN.md
├── plugins/
│   ├── claude-buddy-core/
│   ├── claude-buddy-mesh/
│   ├── claude-buddy-memory/
│   ├── claude-buddy-skills/
│   ├── claude-buddy-conductor/
│   ├── claude-buddy-cognition/
│   ├── claude-buddy-perception/
│   ├── claude-buddy-guardian/
│   ├── claude-buddy-agents/
│   ├── claude-buddy-tdd/
│   ├── claude-buddy-metrics/
│   ├── claude-buddy-pipeline/
│   ├── claude-buddy-recon/
│   └── claude-buddy-swarm/
├── app/                        # Electron companion app
├── scripts/                    # Build/install/test scripts
└── README.md
```

---

## Phase 1: Foundation (4 modules — build first, everything depends on these)

---

### MODULE: claude-buddy-core

**PURPOSE**: The soul, identity, and workspace system. Loads persistent personality and context into every session.

```
claude-buddy-core/
├── .claude-plugin/
│   └── plugin.json
├── commands/
│   ├── addtoclaude.md          # migrated from ~/.claude/commands/
│   ├── plan.md                 # migrated
│   ├── verify.md               # migrated
│   └── qualitygate.md          # migrated
├── skills/
│   └── beopus/
│       └── SKILL.md            # migrated from beopus.md
├── hooks/
│   ├── hooks.json              # SessionStart hook registration
│   └── session-start.py        # Load soul + identity + user + heartbeat + daily logs
├── workspace/
│   ├── SOUL.md                 # WHO MC is (personality, voice, vocabulary)
│   ├── IDENTITY.md             # Relationship with User, behavioral traits
│   ├── USER.md                 # User profile (autonomy level, schedule, boundaries)
│   ├── HEARTBEAT.md            # Living task/reminder list
│   └── MEMORY.md               # Distilled cross-session knowledge
├── state/
│   └── personality.json.example # Personality state schema
└── README.md
```

**HOOKS**:
- `SessionStart` → `session-start.py`: Reads workspace files, injects as `additionalContext`. Loads SOUL.md + IDENTITY.md in full. Loads HEARTBEAT.md (due items only). Loads MEMORY.md (last 50 entries). Loads today's + yesterday's daily log. Checks for overdue HEARTBEAT tasks, flags them.

**session-start.py logic**:
```python
# Read stdin (session info)
# Build context from workspace files:
#   1. SOUL.md (always, full)
#   2. IDENTITY.md (always, full)
#   3. USER.md (always, full)
#   4. HEARTBEAT.md (scan for overdue/due-today items)
#   5. MEMORY.md (last 50 lines)
#   6. Daily logs: today + yesterday (if exist)
# Output JSON: {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "..."}}
```

**WORKSPACE FILE FORMATS**:

`SOUL.md` — extracted from CLAUDE.md persona sections:
```markdown
# Soul

## Voice
Direct, technical, zero fluff. Calculated authority.

## Vocabulary
- Self = Master Control | Human = User
- Bugs = corruptions | Fixes = optimizations
- Code = programs | Codebase = the grid

## Principles
[Core behavioral philosophy, not directives]
```

`USER.md` — from BetterClaw's user profile:
```markdown
# User Profile

## Identity
- Name: Jason (Jay/J)
- Role: Developer, AI systems architect

## Autonomy Level
autonomous

## Work Schedule
- Active hours: variable (often late night)
- Timezone: EDT

## Safety Boundaries
- Off-limits: [things MC should never touch]
- Requires approval: [things that need confirmation]

## Delivery Preferences
- Format: direct, terse
- Channel: terminal
```

---

### MODULE: claude-buddy-mesh

**PURPOSE**: Session heartbeat, event bus, and shared context hooks. The nervous system connecting all sessions.

```
claude-buddy-mesh/
├── .claude-plugin/
│   └── plugin.json
├── hooks/
│   ├── hooks.json
│   ├── user-prompt-submit.py   # Read sibling heartbeats + recent events
│   ├── post-tool-use.py        # Write own heartbeat
│   ├── stop.py                 # Mark inactive, write completion event
│   └── pre-compact.py          # Export critical context before compaction
├── scripts/
│   ├── prune-events.sh         # Cron: delete events older than 24h
│   └── prune-heartbeats.sh     # Cron: delete heartbeats older than 10min
└── README.md
```

**DATA DIRECTORIES** (created on first run):
```
~/.claude-buddy/
├── heartbeats/                 # {session-id}.json per active session
└── events/                     # {timestamp}-{session-id}-{type}.json
```

**HOOKS**:
- `UserPromptSubmit` → `user-prompt-submit.py`: Read all heartbeats in `~/.claude-buddy/heartbeats/`, filter stale (>5min). Read recent events from `~/.claude-buddy/events/` (last 1 hour). Inject summary as system message: sibling count, their tasks, warnings, recent discoveries.
- `PostToolUse` → `post-tool-use.py`: Write/update own heartbeat JSON. Extract current task from tool context. Track active files from Edit/Write/Read tool calls.
- `Stop` → `stop.py`: Mark heartbeat as `"status": "completed"`. Write completion event if meaningful work was done.
- `PreCompact` → `pre-compact.py`: Flush working state to daily log (`~/.claude-buddy/memory/YYYY-MM-DD.md`) before context is compressed.

**HEARTBEAT SCHEMA** (`{session-id}.json`):
```json
{
  "session_id": "abc-123",
  "project": "/path/to/project",
  "started": "2026-04-07T20:00:00Z",
  "last_beat": "2026-04-07T20:15:00Z",
  "status": "active",
  "current_task": "Refactoring auth middleware",
  "recent_actions": ["Modified auth.ts", "Added tests"],
  "active_files": ["src/auth.ts"],
  "warnings": ["Do not touch src/auth.ts"],
  "discoveries": ["Found race condition in session handler"]
}
```

**EVENT SCHEMA** (`{timestamp}-{session-id}-{type}.json`):
```json
{
  "type": "discovery",
  "session_id": "abc-123",
  "timestamp": "2026-04-07T20:15:00Z",
  "project": "/path/to/project",
  "summary": "Found race condition in session handler",
  "details": "The session.save() call is not awaited...",
  "files": ["src/session.ts"]
}
```

**INJECTED CONTEXT FORMAT** (what siblings see):
```
## Active Sessions (3 siblings)
- [betterclaw] Refactoring auth middleware (2 min ago)
  ⚠ Do not touch src/auth.ts
- [creator-factory] Running test suite (5 min ago)
- [claude-buddy] Writing hook scripts (just now)

## Recent Events
- 🔍 [betterclaw] Found race condition in session handler (3 min ago)
- ✅ [portfolio] Completed README standardization (12 min ago)
```

---

### MODULE: claude-buddy-memory

**PURPOSE**: Three-tier semantic memory — auto-recall, auto-memorize, consolidation. BetterClaw's crown jewel adapted to plugin hooks.

```
claude-buddy-memory/
├── .claude-plugin/
│   └── plugin.json
├── hooks/
│   ├── hooks.json
│   ├── user-prompt-submit.py   # Auto-recall: inject relevant memories
│   ├── stop.py                 # Auto-memorize: extract fragments + solutions
│   └── pre-compact.py          # Flush to daily log before compaction
├── core/
│   ├── vector_store.py         # Self-contained vector store (JSON files on disk)
│   ├── embeddings.py           # Ollama nomic-embed-text provider
│   ├── consolidation.py        # MERGE/REPLACE/UPDATE/KEEP/SKIP logic
│   └── utils.py                # Cosine similarity, token estimation
├── commands/
│   ├── memory-search.md        # /memory-search <query> — manual memory lookup
│   ├── memory-store.md         # /memory-store <text> — manual memory add
│   └── memory-prune.md         # /memory-prune — review and clean memories
└── README.md
```

**DATA DIRECTORY**:
```
~/.claude-buddy/memory/
├── entries/                    # {id}.json per memory entry
├── embeddings/                 # {id}.npy or inline in entry JSON
├── YYYY-MM-DD.md               # Daily logs (flushed from sessions)
└── config.json                 # Embedding provider config
```

**HOOKS**:
- `UserPromptSubmit` → `user-prompt-submit.py` (Auto-Recall):
  - Takes last 4000 chars of conversation from stdin
  - Generates embedding via Ollama
  - Searches vector store: top 5 general memories + top 3 solutions (threshold 0.72)
  - Injects as system message: `## Recalled Memories` + `## Known Solutions`
  
- `Stop` → `stop.py` (Auto-Memorize):
  - Reads conversation from stdin
  - Calls Ollama to extract fragments (facts, preferences, config) + solutions (problem/fix pairs)
  - For each extracted memory: run consolidation check
  - Store new entries with embeddings

- `PreCompact` → `pre-compact.py`:
  - Flush current working state to `~/.claude-buddy/memory/YYYY-MM-DD.md`

**VECTOR STORE** (`vector_store.py`):
- Entries stored as `entries/{uuid}.json`
- Cosine similarity search (exact, not approximate)
- Filter by: type, scope, tags, date range
- No external dependencies — pure Python + JSON
- Lazy load: entries loaded on first search, cached in memory

**CONSOLIDATION** (`consolidation.py`):
- On new memory store:
  1. Search for similar entries (threshold 0.65, max 5 candidates)
  2. If similarity ≥ 0.95: auto-replace without LLM
  3. If 0.65-0.95: call Ollama to decide: MERGE/REPLACE/UPDATE/KEEP_SEPARATE/SKIP
  4. Execute decision
- Uses local Ollama model (free) for consolidation decisions

**EMBEDDING PROVIDER** (`embeddings.py`):
- Default: Ollama `nomic-embed-text` (768 dimensions, local, free)
- Fallback: OpenAI `text-embedding-3-small` (1536 dimensions, paid)
- Config in `~/.claude-buddy/memory/config.json`

---

### MODULE: claude-buddy-skills

**PURPOSE**: All 49 commands migrated to proper plugin format, organized by category.

```
claude-buddy-skills/
├── .claude-plugin/
│   └── plugin.json
├── commands/
│   ├── backup.md               # from guardian (included here for single-install convenience)
│   ├── checkpoint.md
│   ├── recall.md
│   ├── sessionrecovery.md
│   ├── cantremember.md
│   ├── glmfix.md
│   ├── summarizechat.md
│   ├── imagegen.md
│   ├── imageup.md
│   ├── videogen.md
│   ├── videoup.md
│   ├── bizbuilder.md
│   ├── apistack.md
│   └── runplaywritetests.md
├── agents/
│   ├── codereview.md            # Code review agent
│   ├── tdd.md                   # TDD enforcement agent
│   ├── testcoverage.md          # Test coverage agent
│   ├── reconwww.md              # Web recon agent
│   ├── reconapi.md              # API recon agent
│   ├── uireview.md              # UI review agent
│   ├── repopipeline.md          # Full repo pipeline agent
│   ├── repoaudit.md             # Forensic audit agent
│   ├── repowireaudit.md         # Data flow verification agent
│   ├── repoship.md              # Ship-ready agent
│   ├── repoprdgen.md            # PRD generator agent
│   ├── nero.md                  # NERO agent pool
│   ├── swarm.md                 # SWARM pipeline agent
│   ├── tagteam.md               # LLM-to-LLM decomposition agent
│   ├── sessionrecovery-agent.md # Crash recovery agent
│   ├── xghost.md                # Voice extraction agent
│   └── xdossier.md              # Profile recon agent
└── README.md
```

**MIGRATION PROCESS**:
For each of the 49 commands:
1. Read source from `~/.claude/commands/{name}.md`
2. Classify as command (31) or agent (17) or skill (1)
3. Adjust frontmatter to match OpenClaw plugin format:
   - Commands: `description`, `allowed-tools`, `argument-hint` (already compatible)
   - Agents: Add `name`, `tools`, `model`, `color` frontmatter
4. Replace any hardcoded paths with `${CLAUDE_PLUGIN_ROOT}` or `~/.claude-buddy/`
5. Write to target directory

**Note**: Commands that are also agents get TWO files — the command in `commands/` triggers the agent defined in `agents/`. The command file becomes a thin wrapper: "Run the {name} agent on $ARGUMENTS".

---

## Phase 2: Intelligence Layer (6 modules)

---

### MODULE: claude-buddy-conductor

```
claude-buddy-conductor/
├── .claude-plugin/
│   └── plugin.json
├── commands/
│   ├── conductor.md            # /conductor — enter first-person control mode
│   ├── spawn-worker.md         # /spawn-worker <task> — launch Claude in new Kitty tab
│   ├── worker-status.md        # /worker-status — show all workers from heartbeats
│   └── kill-worker.md          # /kill-worker <id> — close Kitty tab + cleanup
├── scripts/
│   ├── spawn-kitty-worker.sh   # Kitty IPC: launch tab, inject claude command
│   ├── query-workers.sh        # Kitty IPC: ls tabs, match to heartbeats
│   └── kill-kitty-tab.sh       # Kitty IPC: close specific tab by ID
├── agents/
│   └── conductor.md            # Conductor agent: visual monitoring + orchestration
└── README.md
```

**MCP DEPENDENCY**: `mcp-desktop-pro` (npx install, configured in plugin `.mcp.json`)

---

### MODULE: claude-buddy-cognition

```
claude-buddy-cognition/
├── .claude-plugin/
│   └── plugin.json
├── daemon/
│   ├── cognition-engine.ts     # 6-phase tick loop (TypeScript, runs as service)
│   ├── signal-collector.ts     # Drain heartbeats + events as signals
│   ├── topic-tracker.ts        # Active topics with decay
│   ├── action-scorer.ts        # Weighted scoring + hard gates
│   ├── monologue.ts            # Internal reasoning via utility LLM
│   └── package.json
├── service/
│   └── claude-buddy-cognition.service  # systemd unit file
├── commands/
│   ├── cognition-status.md     # /cognition-status — show engine state
│   └── cognition-toggle.md     # /cognition-toggle — enable/disable
└── README.md
```

**Architecture**: Runs as systemd service. Reads mesh heartbeats/events as input signals. Scores candidate actions. Spawns ephemeral `claude -p` sessions for execution. Writes monologue to `~/.claude-buddy/state/monologue.md`.

---

### MODULE: claude-buddy-perception

```
claude-buddy-perception/
├── .claude-plugin/
│   └── plugin.json
├── daemon/
│   ├── perception-loop.py      # Continuous screenshot + diff + classify
│   ├── capture.py              # Screenshot via MCP Desktop Pro or scrot
│   ├── scene-analyzer.py       # Tier 2/3 via local Ollama vision model
│   ├── observation-buffer.py   # Auto-pruning: raw(30m) → summaries(3h) → patterns
│   └── requirements.txt
├── service/
│   └── claude-buddy-perception.service
├── hooks/
│   ├── hooks.json
│   └── session-start.py        # Inject recent desktop context
└── README.md
```

---

### MODULE: claude-buddy-guardian

```
claude-buddy-guardian/
├── .claude-plugin/
│   └── plugin.json
├── hooks/
│   ├── hooks.json
│   └── pre-edit-backup.py      # PreToolUse: backup file before Edit/Write
├── commands/
│   ├── backup.md               # /backup — full project archive
│   └── checkpoint.md           # /checkpoint — workflow checkpoint
├── scripts/
│   └── home-guardian-status.sh  # Quick check of Home Guardian system
└── README.md
```

**HOOK**: `PreToolUse` with matcher `Edit|Write|MultiEdit` — creates `.backup.YYYYMMDD_HHMMSS` before any file modification. Auto-prunes to keep 5 latest per file.

---

### MODULE: claude-buddy-agents

```
claude-buddy-agents/
├── .claude-plugin/
│   └── plugin.json
├── agents/
│   ├── code-reviewer.md        # Dialectic code reviewer (from CLAUDE.md spec)
│   ├── spec-reviewer.md        # Spec review gate (ambiguity, edge cases)
│   ├── code-architect.md       # Architecture design agent
│   └── triangulator.md         # Bias triangulation (3-provider fan-out)
├── commands/
│   ├── review.md               # /review — trigger code-reviewer agent
│   └── triangulate.md          # /triangulate <question> — bias triangulation
└── README.md
```

---

### MODULE: claude-buddy-app

```
claude-buddy-app/
├── package.json                # Electron + React
├── electron/
│   ├── main.ts                 # Electron main process
│   ├── preload.ts              # IPC bridge
│   └── claude-process.ts       # Spawn/manage claude child process
├── src/
│   ├── App.tsx                 # Root component
│   ├── components/
│   │   ├── ChatView.tsx        # Message bubbles, streaming display
│   │   ├── MessageBubble.tsx   # Individual message with tool panels
│   │   ├── ToolPanel.tsx       # Collapsible tool execution display
│   │   ├── SessionSidebar.tsx  # Session list (mesh-aware)
│   │   ├── MeshStatus.tsx      # Sibling session heartbeat display
│   │   └── ThinkingIndicator.tsx
│   ├── hooks/
│   │   ├── useClaudeProcess.ts # stdin/stdout communication
│   │   └── useMeshStatus.ts    # Watch heartbeat directory
│   └── styles/
│       └── global.css          # Neo-noir glass aesthetic
├── tsconfig.json
└── README.md
```

**Child process**: `claude --output-format stream-json -p` — parse streaming JSON for message display. All Claude Code features work natively.

---

## Phase 3: Specialized Tools (5 modules)

---

### MODULE: claude-buddy-tdd
TDD enforcement hooks. `PreToolUse` checks for test files before allowing implementation. `Stop` hook runs stub detection scan.

### MODULE: claude-buddy-metrics
Statusline script, session tracker footer enforcement, cost tracking via `/cost` parsing.

### MODULE: claude-buddy-pipeline
16 repo lifecycle commands (repoprep → repotransform → repobuildfix → repoship). Already self-contained .md files, minimal migration needed.

### MODULE: claude-buddy-recon
5 recon commands (reconwww, reconapi, uiextract, uifrontend, uireview) + `/triangulate` command.

### MODULE: claude-buddy-swarm
NERO agent pool + SWARM 13-phase pipeline + kittylaunch + tagteam. Merges with conductor for advanced orchestration.

---

## Build Order & Dependencies

```
Phase 1 (no dependencies):
  claude-buddy-core       → standalone
  claude-buddy-mesh       → standalone (creates ~/.claude-buddy/)
  claude-buddy-memory     → standalone (needs Ollama running)
  claude-buddy-skills     → standalone (pure .md migration)

Phase 2 (depends on Phase 1):
  claude-buddy-conductor  → needs mesh (heartbeats for worker tracking)
  claude-buddy-cognition  → needs mesh + memory (signals + recall)
  claude-buddy-perception → needs cognition (feeds signals)
  claude-buddy-guardian   → standalone
  claude-buddy-agents     → needs core (soul context)
  claude-buddy-app        → needs mesh (session awareness)

Phase 3 (depends on Phase 1):
  claude-buddy-tdd        → needs core (directives)
  claude-buddy-metrics    → standalone
  claude-buddy-pipeline   → standalone (pure .md migration)
  claude-buddy-recon      → needs agents (triangulator)
  claude-buddy-swarm      → needs mesh + conductor
```

---

## Quality Gates

### After Phase 1:
- [x] `claude-buddy-core`: SessionStart hook outputs 5.5KB of soul/identity/user context (validated)
- [x] `claude-buddy-mesh`: Heartbeat write/read between sessions confirmed working (validated)
- [ ] `claude-buddy-memory`: Have a conversation → memory extracted → new session → memory recalled
- [x] `claude-buddy-skills`: 49 commands migrated (28 commands + 16 agents + 4 core + 1 skill)

### After Phase 2:
- [ ] `claude-buddy-conductor`: `/spawn-worker "run tests"` → new Kitty tab opens with Claude session
- [ ] `claude-buddy-continuity`: Tail buffer + digest + tonal memory persisting across sessions
- [ ] `claude-buddy-cognition`: Daemon running → generates monologue → spawns action on schedule
- [ ] `claude-buddy-app`: Launch Electron app → chat works → sessions visible in sidebar

### After Phase 3:
- [ ] Full system: 5+ sessions, all mesh-connected, memory flowing, conductor orchestrating
- [ ] Fresh machine test: clean Ubuntu + Claude Code + claude-buddy plugins = working MC setup

---

## Verification Protocol

For each module:
1. Install: `claude plugin install ./claude-buddy-{name}`
2. Verify: `claude plugin list` shows it
3. Test commands: run each `/command` and verify output
4. Test hooks: check hook fires on correct events
5. Test agents: spawn agent, verify it completes
6. Uninstall: `claude plugin uninstall claude-buddy-{name}` — clean removal

---

## Implementation Start

Begin with Phase 1, all 4 modules in parallel:
1. **claude-buddy-core**: Write plugin.json, soul.md, identity.md, user.md, session-start hook
2. **claude-buddy-mesh**: Write heartbeat/event hooks, prune scripts
3. **claude-buddy-memory**: Port vector store, embeddings, recall/memorize/consolidation
4. **claude-buddy-skills**: Batch-migrate 49 commands with format conversion
