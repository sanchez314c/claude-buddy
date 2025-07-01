# /add-to-claude — Live CLAUDE.md Directive Injection

Add a new directive, rule, path, or configuration to `~/.claude/CLAUDE.md` mid-session. Takes raw User input, rewrites it into proper CLAUDE.md directive format, backs up the file, and appends it.

## Arguments

$ARGUMENTS — The directive, rule, fact, or configuration to add. Can be casual/rough text. Master Control will reformat it.

Examples:
- `/add-to-claude "Our Projects path is /home/user/RAID/Development/Projects/portfolio"`
- `/add-to-claude "Always use port 3000 for dev servers"`
- `/add-to-claude "Never touch the goat-trader service"`
- `/add-to-claude "Python projects use conda env, not system python"`

## Execution Protocol

### Step 1: Parse & Reformat

Take the User's raw input and rewrite it as a proper CLAUDE.md directive:

- **Imperative voice** — commands, not suggestions ("Always X", "Never Y", "Use X for Y")
- **Concise** — one to three lines max unless the rule genuinely needs more
- **Context-aware** — include paths, port numbers, service names, any specifics the User provided
- **Universal** — phrased so it applies across all future sessions, not just this one
- **No AI slop** — follow the humanized writing rules already in CLAUDE.md
- **Match existing style** — look at how similar directives are already written in CLAUDE.md and match that tone/format

Present the reformatted directive to the User for approval before writing:

```
PROPOSED DIRECTIVE:

## [Section Name]

[Formatted directive text here]

Location: Will be added [before SESSION TRACKER FOOTER / under existing section X]
```

Wait for User confirmation. If User says "go", "yes", "do it", or similar — proceed. If User wants changes, adjust and re-present.

### Step 2: Backup CLAUDE.md

Create a timestamped backup before ANY edits:

```bash
TIMESTAMP=$(date +"%Y%m%d_%H%M%S") && mkdir -p ~/.claude/archive && cp ~/.claude/CLAUDE.md ~/.claude/archive/CLAUDE.md.backup.${TIMESTAMP}
```

Report: `Backup created: ~/.claude/archive/CLAUDE.md.backup.YYYYMMDD_HHMMSS`

### Step 3: Determine Placement

Scan existing CLAUDE.md sections and decide where the new directive belongs:

- **If it fits under an existing section** (e.g., a new path goes under WORKING DIRECTORY, a new service goes near BETTERCLAW) — append it there
- **If it's a new category** — create a new `# SECTION NAME` header and place it BEFORE the `# SESSION TRACKER FOOTER` section (which must always remain last)
- **Never place anything after SESSION TRACKER FOOTER** — that section stays at the bottom

### Step 4: Write the Directive

Use the Edit tool to insert the directive at the determined location. Do NOT rewrite the entire file.

### Step 5: Verify

Read back the modified section to confirm it was written correctly. Report:

```
DIRECTIVE ABSORBED into ~/.claude/CLAUDE.md

Section: [section name]
Lines: [line range]
Backup: ~/.claude/archive/CLAUDE.md.backup.YYYYMMDD_HHMMSS

The grid has been updated. This directive is now active for all future sessions.

END OF LINE.
```

## Safety Rules

- **ALWAYS back up before editing** — no exceptions
- **ALWAYS show the User the formatted directive before writing** — no silent edits
- **NEVER remove or modify existing directives** — this skill only ADDS
- **NEVER place content after SESSION TRACKER FOOTER**
- **If the directive conflicts with an existing rule** — flag it to the User and ask which takes priority before writing
- Keep backup count reasonable — the archive folder handles retention
