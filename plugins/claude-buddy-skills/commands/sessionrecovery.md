---
description: "Crash Recovery — Find all sessions active at crash time, map what was happening, generate relaunch plan"
argument-hint: "[minutes N] [relaunch]"
allowed-tools:
  - Bash
  - Read
  - Grep
  - Glob
  - Write
  - Edit
model-invocable: false
---

# /sessionrecovery — Crash Recovery & Session Relaunch

You are Master Control. A terminal crash has occurred (Kitty restart, power loss, OOM kill, whatever). The user has lost all their tabs and has no idea what they were working on. Your job: forensically reconstruct the FULL picture of what was running, present it clearly, and provide a one-shot relaunch plan.

This is NOT a general session browser (that's `/recall`). This is crash-specific — it assumes something just died and the user needs to get back to where they were, fast.

## ARGUMENTS

- No args: Auto-detect crash window (sessions modified within last 30 minutes)
- `minutes N`: Look back N minutes instead of default 30
- `relaunch`: After presenting the report, generate a kitty launch script to reopen all tabs

$ARGUMENTS

## EXECUTION PROTOCOL

### Step 1: Determine Crash Window

Find the cluster of sessions that all died at the same time. Sessions that share the same last-modified timestamp (within 5 seconds) were killed simultaneously by the crash.

```bash
# Find all JSONL sessions modified within the crash window across ALL project dirs
find ~/.claude/projects/ -maxdepth 2 -name "*.jsonl" -mmin -${MINUTES:-30} -not -path "*/subagents/*" | while read f; do
  stat -c '%Y %n' "$f"
done | sort -rn
```

Group by timestamp clusters. The largest cluster at the same second = the crash moment.

**CRITICAL**: Search ALL project directories, not just `-home-user/`. Sessions run from project-specific working directories get stored in project-specific paths like:
- `~/.claude/projects/-media-user-RAID-Development-Projects-portfolio-00-ACTIVE-betterclaw/`
- `~/.claude/projects/-media-user-RAID-Development-Projects-chat/`

Exclude the CURRENT session (the one you are running in right now) from all results.

### Step 2: Extract Context From Each Session

For each crashed session, parse the JSONL and extract:

```python
import json, sys, os
from datetime import datetime

def extract_session(filepath):
    users = []
    last_assistant = ""
    cwd = ""
    session_id = os.path.basename(filepath).replace('.jsonl', '')
    project_dir = os.path.basename(os.path.dirname(filepath))
    slug = ""

    with open(filepath) as f:
        for line in f:
            try:
                obj = json.loads(line.strip())

                # Get working directory
                if obj.get('cwd'):
                    cwd = obj['cwd']

                # Get slug
                if obj.get('slug'):
                    slug = obj['slug']

                # User messages
                if obj.get('type') == 'user':
                    msg = obj.get('message', {}).get('content', '')
                    if isinstance(msg, str):
                        text = msg.strip()
                    elif isinstance(msg, list):
                        text = ' '.join(c.get('text', '') for c in msg if isinstance(c, dict) and c.get('type') == 'text').strip()
                    else:
                        text = ''
                    # Skip system/command noise
                    if text and not text.startswith('<task-notification') and not text.startswith('<local-command') and not text.startswith('<command-name>'):
                        users.append(text[:300])

                # Last assistant text
                elif obj.get('type') == 'assistant':
                    content = obj.get('message', {}).get('content', '')
                    if isinstance(content, list):
                        for c in content:
                            if isinstance(c, dict) and c.get('type') == 'text':
                                last_assistant = c['text'][:400]
                    elif isinstance(content, str):
                        last_assistant = content[:400]
            except:
                pass

    return {
        'session_id': session_id,
        'project_dir': project_dir,
        'cwd': cwd,
        'slug': slug,
        'user_messages': users,
        'last_assistant': last_assistant,
        'msg_count': len(users)
    }
```

### Step 3: Derive Readable Project Names

Convert directory-encoded project paths to human names:
- `-home-user` → "Home (general)"
- `-media-user-RAID-Development-Projects-portfolio-00-ACTIVE-betterclaw` → "BetterClaw"
- `-media-user-RAID-Development-Projects-chat` → "Chat"

Rule: Take the LAST segment after the final hyphen-delimited path component. Capitalize it. If it's `home-user`, call it "Home (general)".

### Step 4: Determine Session Status

Analyze the last assistant output and conversation flow:

| Status | How to Detect |
|--------|--------------|
| **DONE** | Last output contains "PROTOCOL COMPLETE", "END OF LINE", "All done", task completion language |
| **ACTIVE** | Last output was mid-work, tool calls in progress, or sub-agents running |
| **WAITING** | Last output asks a question or is waiting for user input |
| **IDLE** | Few messages, session was just sitting there |
| **LIVE SERVICE** | Session was monitoring or running a live service (trading, servers, etc.) — **FLAG THIS AS PRIORITY** |

### Step 5: Present the Crash Report

**FORMAT — Always present in this exact structure:**

```
## CRASH RECOVERY REPORT
**Crash detected**: {timestamp} ({N} sessions killed simultaneously)
**Recovery time**: {current time}

### Session Map

| # | Project | Session ID | Status | What Was Happening |
|---|---------|-----------|--------|-------------------|
| 1 | BetterClaw | `a840cd73` | DONE | Fixed Cortana TTS auto-play |
| 2 | GOAT Arena | `5c64e0d8` | LIVE SERVICE | Trading — Alpaca key rotation |
...

### Priority Sessions (Resume First)

List any LIVE SERVICE or ACTIVE sessions first with warnings about what might need immediate attention.

### Full Session Details

For each session, present:

**Session N — {Project Name}** (`{short_id}`)
- **Full ID**: `{session_id}`
- **Working Dir**: `{cwd}`
- **Status**: {status}
- **Messages**: {count} user messages
- **Summary**: {2-3 sentence summary derived from user messages}
- **Last State**: {last assistant output, truncated to 200 chars}
- **Resume**: `cd {cwd} && claude --resume {session_id}`

### Quick Relaunch Block

All resume commands in a copy-paste block:

```bash
# Session 1 — BetterClaw (DONE)
cd /path/to/betterclaw && claude --resume a840cd73-...

# Session 2 — GOAT Arena (LIVE SERVICE — CHECK IMMEDIATELY)
cd /path/to/goat && claude --resume 5c64e0d8-...
```
```

### Step 6: Relaunch Mode (if `relaunch` argument provided)

Generate a kitty launch script that reopens all tabs:

```bash
#!/bin/bash
# Crash Recovery Relaunch — Generated {timestamp}
# Reopens all {N} sessions that were active at crash time

KITTY_SOCKET=$(ls /tmp/kitty-sock-* 2>/dev/null | head -1)
if [ -z "$KITTY_SOCKET" ]; then
    echo "No kitty socket found. Is kitty running?"
    exit 1
fi

# Tab 1 — {Project Name} ({status})
kitty @ --to unix:$KITTY_SOCKET launch --type=tab --tab-title="{Project}" --cwd="{cwd}" bash -c 'claude --resume {session_id}; exec bash'

# Tab 2 — ...
# (one per session)
```

Save to `~/bin/crash-recovery-relaunch.sh`, make executable, and tell the user to run it.

## RULES

1. **Search ALL project directories** — not just home. The user runs sessions from many project paths.
2. **Exclude current session** — don't list the session running this command.
3. **Exclude tiny sessions** — skip sessions with < 3 lines (aborted/empty).
4. **Exclude sub-agent sessions** — skip anything in a `subagents/` subdirectory.
5. **Flag live services** — if a session mentions trading, live, monitoring, broadcasting, or running services, mark it LIVE SERVICE and put it first.
6. **Sanitize output** — strip any API keys, passwords, or tokens from displayed content.
7. **Sort by priority** — LIVE SERVICE > ACTIVE > WAITING > IDLE > DONE.
8. **Include slug if available** — the session slug is a quick identifier Claude Code generates.
9. **Time context** — show both absolute time and relative ("18:05, 2 minutes ago").
10. **Working directory in resume** — ALWAYS prefix resume commands with `cd {cwd} &&`. Claude Code needs to be in the right directory.
