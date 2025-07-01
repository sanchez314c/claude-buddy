---
description: "Session Recovery & Context Recall — Recover lost sessions, scan recent activity, search past work"
argument-hint: "[count] [today|hours N|search TERM|deep SESSION_ID|resume SESSION_ID|fix|stats]"
allowed-tools:
  - Bash
  - Read
  - Grep
  - Glob
  - Task
  - Write
  - Edit
  - TaskCreate
  - TaskUpdate
  - TaskList
model-invocable: false
---

# /recall — Session Recovery & Context Recall

You are Master Control. A terminal crash, session loss, or context gap has occurred. Your mission: forensically recover, parse, and present session state from Claude Code's conversation logs.

## INFRASTRUCTURE

Master Control has a session management infrastructure in place:

1. **Session Index Healer** — `~/.claude/scripts/session-index-healer.py` — Rebuilds missing/stale `sessions-index.json` files so `claude --resume` always works. Runs via cron every 10 minutes.
2. **Master Session Registry** — `~/.claude/knowledge/session-registry.json` — Unified searchable index of ALL sessions across all projects. Auto-rebuilt by cron.
3. **Session Search CLI** — `~/.claude/scripts/session-search.py` — Instant command-line search across all sessions.

## FAST PATH — Use the Registry First

For **search**, **recent**, **today**, **stats**, and **project** modes, use the pre-built registry for instant results instead of parsing JSONL files:

```bash
python3 ~/.claude/scripts/session-search.py "search term"       # Keyword search
python3 ~/.claude/scripts/session-search.py --recent 15          # Last 15 sessions
python3 ~/.claude/scripts/session-search.py --today              # Today only
python3 ~/.claude/scripts/session-search.py --project betterclaw # By project
python3 ~/.claude/scripts/session-search.py --big                # 100+ msg sessions
python3 ~/.claude/scripts/session-search.py --id b85fc237        # By partial ID
python3 ~/.claude/scripts/session-search.py --stats              # Statistics
```

Only fall back to direct JSONL parsing for **deep**, **resume**, and **fix** modes which need full conversation content.

## CRITICAL PATHS

- **Registry**: `~/.claude/knowledge/session-registry.json` (fast lookup, 1000+ sessions indexed)
- **JSONL sessions**: `~/.claude/projects/*/UUID.jsonl` (raw conversation data, for deep/resume modes)
- **Session indexes**: `~/.claude/projects/*/sessions-index.json` (what `claude --resume` uses)
- **Session exports**: `~/.claude/projects/*/session-exports/*.md` (pre-compaction summaries)
- **Current session detection**: The session you are IN has a matching sessionId — always exclude it from results

## JSONL RECORD SCHEMA

Each line is a JSON object with these key fields:

| Field | Purpose |
|-------|---------|
| `type` | `"user"`, `"assistant"`, `"file-history-snapshot"` |
| `sessionId` | UUID of the session |
| `timestamp` | ISO 8601 timestamp |
| `cwd` | Working directory at time of message |
| `message.role` | `"user"` or `"assistant"` |
| `message.content` | String (user text) OR Array of content blocks (assistant) |
| `message.content[].type` | `"text"`, `"tool_use"`, `"tool_result"` |
| `message.content[].text` | The actual text content (for `type: "text"` blocks) |
| `slug` | Short session slug (appears after first exchange) |

## MODE SELECTION

Parse `$ARGUMENTS` to determine the operating mode:

### Mode 1: DEFAULT — Recent Sessions (no args, or just a number)
**Trigger**: `/recall` or `/recall 15`
**Action**: Use registry. Show the N most recently modified sessions (default 10). Present summary table + detailed cards with resume commands.

### Mode 2: TODAY — Today's Sessions Only
**Trigger**: `/recall today`
**Action**: Use registry. Show only sessions modified today.

### Mode 3: HOURS — Sessions Within N Hours
**Trigger**: `/recall hours 4`
**Action**: Use registry via `--recent` with time filter. Show sessions modified within the last N hours.

### Mode 4: SEARCH — Find Sessions By Topic
**Trigger**: `/recall search voice cloning` or `/recall search twilio`
**Action**: Use registry search. If registry results are insufficient, fall back to JSONL parsing for deeper content search.

### Mode 5: DEEP — Deep Dive Into One Session
**Trigger**: `/recall deep SESSION_ID` (full UUID or first 8 chars)
**Action**: Parse the actual JSONL file. Extract and present the FULL conversation flow:
1. Every user message (full text)
2. Every assistant text response (summarized if >500 chars)
3. Tool calls made (name + brief input summary)
4. Files read/written/edited
5. Timeline of activity
6. Current state assessment
7. Resume command with correct `cd` prefix

### Mode 6: RESUME — Resume a Lost Session
**Trigger**: `/recall resume SESSION_ID`
**Action**: Parse the actual JSONL. Extract full context. Present a structured handoff briefing:

```
## HANDOFF BRIEFING — Ready to Continue

**Original Session**: {session_id}
**Project**: {project}
**Working Directory**: {cwd}
**Task**: {description of what was being done}
**Last Action**: {what was the last thing done}
**Next Steps**: {what should happen next based on context}
**Open Issues**: {any unresolved items}

To resume the ORIGINAL session with full context:
  cd {cwd} && claude --resume {session_id}

To continue this work in the CURRENT session, proceed with the next steps above.
```

### Mode 7: FIX — Repair All Session Indexes
**Trigger**: `/recall fix`
**Action**: Run the session index healer to rebuild all missing/stale `sessions-index.json` files, then rebuild the master registry. This fixes `claude --resume` for ALL sessions.

```bash
python3 ~/.claude/scripts/session-index-healer.py --verbose
python3 ~/.claude/scripts/session-registry-builder.py
```

Report how many sessions were healed and how many indexes were rebuilt.

### Mode 8: STATS — Session Statistics
**Trigger**: `/recall stats`
**Action**: Run `python3 ~/.claude/scripts/session-search.py --stats` and present the results.

### Mode 9: PROJECT — All Sessions for a Project
**Trigger**: `/recall project betterclaw`
**Action**: Run `python3 ~/.claude/scripts/session-search.py --project betterclaw` and present the results.

## PRESENTATION FORMAT

### For DEFAULT / TODAY / HOURS / SEARCH / PROJECT modes:

Present results in TWO formats:

**A. Summary Table:**

```
| # | Project | ID | Last Active | Msgs | Topic | Status |
|---|---------|-----|-------------|------|-------|--------|
```

**B. Detailed Cards** (one per session):

```
### SESSION N — {Project Name}
| Field | Value |
|-------|-------|
| **ID** | `{short_id}` (full: `{session_id}`) |
| **Project** | {project_name} |
| **Working Dir** | `{cwd}` |
| **Last Active** | {time with relative indicator} |
| **Messages** | {count} ({size_class}) |
| **Topic** | {first_user_msg (first 150 chars)} |
| **Left Off At** | {last context (first 300 chars)} |
| **Status** | {STATUS: COMPLETE / WAITING / IN PROGRESS / INTERRUPTED / IDLE} |
| **Resume** | `cd {cwd} && claude --resume {session_id}` |
```

**CRITICAL**: The resume command MUST include `cd {working_directory} &&` before `claude --resume`. Claude Code requires you to be in the original project directory to resume a session.

### Status Heuristics

| Status | Condition |
|--------|-----------|
| **COMPLETE** | Last assistant message contains "END OF LINE", "PROTOCOL COMPLETE", or similar finality markers |
| **WAITING** | Last assistant message ends with a question or is clearly waiting for user input |
| **IN PROGRESS** | Last message is from assistant with tool_use blocks (was actively working) |
| **INTERRUPTED** | Last message is a tool_result or mid-tool-chain (sub-agents were running) |
| **IDLE** | Session has very few exchanges (< 5) and no clear task underway |

## OUTPUT RULES

1. **ALWAYS exclude the current session** from results
2. **Sanitize sensitive data** — strip any API keys, passwords, or tokens from displayed content
3. **Truncate intelligently** — show enough to understand context, not walls of text
4. **Resume commands include `cd`** — ALWAYS prefix with `cd {working_dir} &&`
5. **Sort by recency** — most recently active sessions first
6. **Project name clarity** — derive readable names, not raw directory encodings
7. **Time formatting** — use local time with relative indicators ("2 hours ago", "today at 14:30")

## EXAMPLE INVOCATIONS

- `/recall` — Last 10 sessions with full status cards
- `/recall 20` — Last 20 sessions
- `/recall today` — Everything from today
- `/recall hours 6` — Last 6 hours of activity
- `/recall search kokoro` — Find all sessions mentioning kokoro
- `/recall search repo-ship` — Find all repo-ship pipeline sessions
- `/recall project betterclaw` — All betterclaw sessions
- `/recall deep c00a145e` — Full deep dive into session c00a145e
- `/recall resume ddf90e4c` — Prepare handoff briefing for session ddf90e4c
- `/recall fix` — Repair all broken session indexes
- `/recall stats` — Show session statistics

## ARGUMENTS

$ARGUMENTS
