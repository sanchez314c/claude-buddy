# Wire Audit — Full-Stack Data Flow Verification

You are about to perform a WIRE AUDIT. This is NOT a code review. This is NOT a pattern scan. This is a CONNECTION TRACE that follows every data path from origin to termination and proves each link exists.

## WHAT THIS IS

A wire audit treats the codebase like an electrical circuit. Every UI element, API endpoint, WebSocket message, config value, and feature flag is a wire. You must trace each wire from START to END and verify every single hop in between. If any hop is missing, the wire is DEAD and must be flagged.

## MANDATORY METHODOLOGY

You MUST follow this exact process. No shortcuts. No assumptions. No "it looks like it's there."

### Phase 1: INVENTORY

Spawn a subagent to build a complete inventory of every externally-facing connection point:

**UI Layer (index.html or equivalent):**
- Every `<input>`, `<select>`, `<button>`, `<checkbox>` with an `id`
- Every `addEventListener` and what it sends (WebSocket messages, fetch calls)
- Every element that reads/displays server state
- Every WebSocket message type sent FROM the client

**Server Layer (server.ts or equivalent):**
- Every HTTP endpoint (GET, POST, PATCH, DELETE, PUT)
- Every WebSocket message type the server RECEIVES
- Every WebSocket message type the server SENDS/BROADCASTS
- Every `engine.*` method called from server handlers

**Engine/Core Layer (engine.ts or equivalent):**
- Every public method (setters, getters, action methods)
- Every private property that is exposed via getState() or getSettings()
- Every property passed to child objects (bots, agents, etc.) during construction or via setters

**Child Object Layer (bot.ts, agents, etc.):**
- Every constructor parameter
- Every public setter
- Every private property that gates behavior (if-checks that enable/disable features)
- Every property exposed in getState() output

**Config Layer (config.ts, .env):**
- Every config value
- Where each config value is read

Output this inventory as a structured checklist BEFORE proceeding.

### Phase 2: TRACE EVERY WIRE

For EACH item in the inventory, trace the COMPLETE path. A wire is only LIVE if EVERY hop exists:

**For UI toggles/settings:**
```
[checkbox/input] → [JS event handler] → [WebSocket msg or fetch call] → [server handler receives field] → [server calls engine method] → [engine stores value] → [engine passes to child/propagates] → [child uses value in logic] → [value returned in getState/getSettings] → [UI reads and displays value]
```

**For API endpoints:**
```
[HTTP route defined] → [handler reads params/body] → [handler calls engine method] → [engine method exists and works] → [response sent back]
```

**For WebSocket messages (client → server):**
```
[client sends msg type] → [server has handler for msg type] → [handler extracts ALL fields from msg] → [each field is processed/stored]
```

**For WebSocket broadcasts (server → client):**
```
[event emitted] → [server listens for event] → [server broadcasts to clients] → [client has handler for msg type] → [client updates UI]
```

**For config values:**
```
[.env variable] → [config.ts reads it] → [consuming code imports and uses it]
```

### Phase 3: DEAD WIRE REPORT

For every wire where ANY hop is missing, produce a report entry:

```
DEAD WIRE: [name/description]
  ORIGIN: [where it starts - e.g., checkbox id="consensusToggle"]
  DESTINATION: [where it should end - e.g., bot.ts line 670 if-check]
  BREAK POINT: [exact file:line where the chain breaks]
  MISSING: [what code/logic is absent]
  IMPACT: [what doesn't work because of this break]
```

### Phase 4: ORPHAN DETECTION

Find code that exists but has no origin:
- Engine methods that nothing calls
- Bot properties that nothing sets
- Server handlers for message types no client sends
- UI elements that display data the server never provides
- Config values that nothing reads

### Phase 5: VERIFICATION PROOF

For every wire you declare LIVE, you MUST cite:
```
LIVE WIRE: [name]
  HOP 1: [file:line] — [what happens]
  HOP 2: [file:line] — [what happens]
  HOP 3: [file:line] — [what happens]
  ...
  TERMINATION: [file:line] — [final use]
```

No wire is declared live without file:line proof at every hop.

## RULES

1. **DO NOT SKIM.** Read every line of every handler, every message parser, every state builder. If a file is 5000 lines, you read 5000 lines or you dispatch subagents to read sections in parallel.

2. **DO NOT ASSUME.** "The engine probably has a setter for this" is not verification. Find the setter or flag it as missing.

3. **DO NOT PATTERN MATCH.** Seeing `consensusEnabled` in bot.ts and `consensusEnabled` in index.html does NOT mean they're connected. Trace every hop between them.

4. **SUBAGENT PARALLELISM.** This audit is large. Dispatch parallel subagents per layer (one for UI inventory, one for server inventory, one for engine inventory, one for bot/agent inventory). Then dispatch trace agents per feature area. Speed through parallelism, not through shortcuts.

5. **ZERO FALSE POSITIVES.** Do not declare a wire dead unless you have proven the break. Do not declare a wire live unless you have proven every hop.

6. **DEFAULT: READ-ONLY.** Produce the report first. When invoked standalone, fixes come after User reviews. **PIPELINE MODE OVERRIDE:** When invoked as part of `/repopipeline`, auto-fix all dead wires and orphaned code after producing the report.

## OUTPUT FORMAT

```
═══════════════════════════════════════════
  WIRE AUDIT REPORT — [project name]
  Date: [timestamp]
  Files scanned: [count]
  Total wires traced: [count]
═══════════════════════════════════════════

DEAD WIRES: [count]
[... dead wire entries ...]

ORPHANED CODE: [count]
[... orphan entries ...]

LIVE WIRES: [count]
[... live wire entries with hop proof ...]

SUMMARY:
  Health: [X]% of wires fully connected
  Critical breaks: [list the ones that affect runtime behavior]
  Cosmetic breaks: [list the ones that only affect display/reporting]
```

## WHEN TO RUN THIS

- After ANY implementation that touches UI + backend
- After ANY sync/copy operation between codebases
- After ANY "full review" claims everything is clean
- Before ANY production deployment or arena launch
- Whenever User says `/wire-audit`

**This audit is the ONLY way to prove the system is actually wired up. Pattern scanning is not enough. Surface reviews are not enough. Trace every wire or don't claim it works.**
