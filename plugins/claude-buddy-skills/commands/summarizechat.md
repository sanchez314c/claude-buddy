# Chat Session Extraction Command

Extract important, actionable, and forward-relevant information from the current Claude Code chat session into a structured markdown companion document.

**This is NOT a summary.** This is a comprehensive extraction of everything that matters for continuity across sessions.

## Instructions

### 1. Determine Output Location

- Check if a `cc-chats/` directory exists in the current project root. Create it if missing.
- Generate filename: `session-{YYYY-MM-DD}-{slug}.md` where `{slug}` is a 3-5 word kebab-case descriptor of the session's primary work (e.g., `temporal-cognition-unified-chat`, `signal-integration-bugfix`, `dashboard-overhaul`).
- If a file with the same date and slug already exists, append `-2`, `-3`, etc.

### 2. Audit the ENTIRE Conversation

Read the full session transcript. Do NOT skim. Do NOT skip tool call results. Examine every message from both user and assistant. Pay special attention to:

- **What was built** — every file created or modified, with specific details
- **Bugs found and fixed** — root causes, symptoms, fixes applied
- **Architectural decisions** — patterns chosen, trade-offs discussed, rationale
- **Open items** — anything discussed but NOT yet implemented
- **New ideas** — features, improvements, or approaches mentioned but deferred
- **User preferences** — workflow preferences, design opinions, naming conventions
- **Configuration changes** — config values, environment variables, port assignments
- **Key file paths** — files that are central to the work done
- **Tool/dependency inventory** — new tools registered, packages installed, APIs integrated
- **Lessons learned** — gotchas, pitfalls, things that tripped up the implementation

### 3. Write the Extraction Document

Use this structure (adapt sections as needed — skip empty sections, add new ones if the session warrants it):

```markdown
# BetterClaw Session: {Descriptive Title}
**Date**: {YYYY-MM-DD}
**Session IDs**: {session ID(s) if known}
**Versions Built**: {version range, e.g., v0.3.18 → v0.3.22}
**Cost**: {approximate cost if visible in context}
**Participants**: {User name} + Master Control (Claude {model})

---

## WHAT WAS BUILT THIS SESSION
### {version} — {Title}
{Detailed description of each version's changes with file lists}

---

## BUGS FOUND AND FIXED
### {N}. {Bug Title}
**File**: {path}
**Problem**: {description}
**Fix**: {what was done}

---

## OPEN ITEMS — NOT YET IMPLEMENTED
### {N}. {Item Title}
{Description of what was discussed, any design decisions made, what remains}

---

## KEY ARCHITECTURAL DECISIONS
### {Decision Title}
{Description, rationale, trade-offs}

---

## KEY FILE PATHS (Quick Reference)
| File | Purpose |
|------|---------|
| {path} | {one-line description} |

---

## TOOL INVENTORY ({count} tools as of {version})
{comma-separated list of all registered tools}

---

## CONFIG QUICK REFERENCE
```typescript
// Key config fields
{relevant config snippets}
```

---

## SESSION STATISTICS
| Metric | Value |
|--------|-------|
| Versions built | {range} |
| New files created | {count} |
| Files modified | {count} |
| Lines added | {estimate} |
| Lines removed | {estimate} |
| Sub-agents spawned | {count} |
| Bugs fixed | {count} |
| Cost | {amount} |
| Tokens | {count} |
```

### 4. Quality Checks

Before saving, verify:
- [ ] Every version/change mentioned in the session is documented
- [ ] Every bug discussed is listed with its fix
- [ ] Every "we should do X" or "next time" or "TODO" is in OPEN ITEMS
- [ ] Every new idea or feature suggestion (even casual ones) is captured
- [ ] File paths are absolute or project-relative (not ambiguous)
- [ ] No sensitive data (API keys, passwords, tokens) is included
- [ ] The document stands alone — a fresh Claude Code session could read it and understand the full state

### 5. Save and Report

- Write the document to `cc-chats/{filename}.md`
- Report: filename, section count, open items count, and a one-line summary of the session

## Optional Arguments

$ARGUMENTS

If arguments are provided, they modify behavior:
- `/chatsum quick` — Abbreviated extraction (skip statistics, config reference, tool inventory)
- `/chatsum {slug}` — Override the auto-generated slug with a custom one
- `/chatsum update {filename}` — Update an existing extraction file instead of creating new

## Notes

- This command should be invoked near the END of long sessions, before context runs out
- The extraction document is a **living reference** — future sessions should consult `cc-chats/` for continuity
- Prioritize OPEN ITEMS and NEW IDEAS — these are the most valuable for session continuity
- When in doubt about whether something is important, include it. Over-extraction is better than under-extraction.
