# claude-buddy-continuity — Session Continuity Plugin

## Overview

Carries ambient conversational context across Claude Code sessions. Three layers:

1. **Tail Buffer** — Compressed session summary written on Stop/PreCompact
2. **Rolling Digest** — Accumulated recent summaries, time-windowed (6h), auto-pruned
3. **Tonal Memory** — Conversational texture extraction (shorthand, pacing, trust, register)

All injected silently at SessionStart. The AI doesn't announce it. It's there if reached for, invisible otherwise. Like a coworker who stepped out for coffee, not one who went home.

## Architecture

```
Session ends (Stop hook)
  -> Parse transcript
  -> Phase 1: Heuristic tail buffer (instant, no LLM)
  -> Phase 2: Ollama-enhanced summary (overwrites heuristic)
  -> Phase 3: Tonal extraction via Ollama (evolves composite state)
  -> Append to rolling digest (with file locking)

New session starts (SessionStart hook)
  -> Read rolling digest (time-filtered)
  -> Read tonal state (with time decay)
  -> Generate tonal prose (Ollama, 10s timeout, direct fallback)
  -> Inject as additionalContext (~200-800 tokens)
```

## Data Layout

```
~/.claude-buddy/continuity/
  buffers/
    {session-id}.json              # Individual tail buffers
    {session-id}_compact_N.json    # Mid-session compaction buffers
    _latest.json                   # Symlink to most recent (any project)
    _latest_{project}.json         # Symlink to most recent per project
  digest/
    rolling-digest.json            # Accumulated recent summaries
  tone/
    tonal-state.json               # Evolving conversational texture composite
```

## Token Budget

800 tokens hard ceiling for all continuity context. Breakdown:
- Digest (recent activity): 300-400 tokens
- Tonal (conversational texture): 100-150 tokens
- Header + behavior instruction: ~50 tokens

Priority trimming when over budget: tonal detail -> oldest digest entries -> working state (last cut).

## Tonal Dimensions

8 extractable signals of conversational texture:
1. Shorthand density (established abbreviations with decay)
2. Explanation depth (verbose -> telegraphic)
3. Pacing signature (rapid-volley, deep-dive, mixed)
4. Correction style (direct-override, guided-redirect, restate)
5. Register (formality, humor, profanity)
6. Initiative expectation (autonomous, consultative, approval-gated)
7. Loaded terms (emotionally charged references with decay)
8. Trust gradient (0.0-1.0, exponential moving average)

## Hooks

| Hook | Timeout | Purpose |
|------|---------|---------|
| SessionStart | 10s | Read digest + tone, inject context |
| Stop | 120s | Write tail buffer, digest entry, extract tone |
| PreCompact | 90s | Write tail buffer, digest entry (no tone) |

## Graceful Degradation

- Ollama down: heuristic extraction (heartbeat + regex), direct tone formatting
- Disk full: caught, logged, session starts clean
- Corrupt JSON: reset file, continue
- Very short session (<500 chars): skip tonal extraction
- No prior sessions: no injection (cold start, no pretending)

## Evolution

Tonal state evolves across sessions:
- Shorthand: union with confidence decay (unseen = -0.05/session, pruned at 0.2)
- Trust: exponential moving average (recent sessions weighted more)
- Categorical fields: latest wins (register, pacing, depth)
- Time decay: after 14 days of inactivity, trust regresses toward 0.5
- Session vibes: rolling window of last 5

## Build

17 minutes. Design (5 parallel tagteam agents) -> synthesis -> implementation -> validation.
2026-04-08, 02:08 - 02:25 EDT.
