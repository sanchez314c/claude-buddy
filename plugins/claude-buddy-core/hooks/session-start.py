#!/usr/bin/env python3
"""claude-buddy-core SessionStart hook.

Loads workspace files (SOUL.md, IDENTITY.md, USER.md, HEARTBEAT.md, MEMORY.md)
and injects them as additional context at the start of every session.
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
WORKSPACE = PLUGIN_ROOT / "workspace"
BUDDY_DIR = Path.home() / ".claude-buddy"
MEMORY_DIR = BUDDY_DIR / "memory"
STATE_DIR = BUDDY_DIR / "state"


def read_file(path: Path, max_lines: int = 0) -> str:
    """Read file contents, optionally limiting to last N lines."""
    try:
        text = path.read_text(encoding="utf-8").strip()
        if max_lines > 0:
            lines = text.split("\n")
            if len(lines) > max_lines:
                text = "\n".join(lines[-max_lines:])
        return text
    except (FileNotFoundError, PermissionError):
        return ""


def get_overdue_tasks(heartbeat_text: str) -> list[str]:
    """Extract overdue or due-today tasks from HEARTBEAT.md."""
    now = datetime.now()
    overdue = []
    for line in heartbeat_text.split("\n"):
        if "- [ ]" in line and "[DUE:" in line:
            try:
                due_str = line.split("[DUE:")[1].split("]")[0].strip()
                # Parse "YYYY-MM-DD HH:MM TZ"
                parts = due_str.rsplit(" ", 1)  # split off timezone
                due_dt = datetime.strptime(parts[0], "%Y-%m-%d %H:%M")
                if due_dt <= now + timedelta(hours=12):
                    overdue.append(line.strip())
            except (IndexError, ValueError):
                continue
    return overdue


def get_daily_log(date_str: str) -> str:
    """Read a daily log file."""
    log_path = MEMORY_DIR / f"{date_str}.md"
    return read_file(log_path, max_lines=100)


def build_context() -> str:
    """Build the full session context from workspace files."""
    sections = []

    # 0. SYSTEM.md (self-knowledge, always, full)
    system = read_file(WORKSPACE / "SYSTEM.md")
    if system:
        sections.append(system)

    # 1. SOUL.md (always, full)
    soul = read_file(WORKSPACE / "SOUL.md")
    if soul:
        sections.append(soul)

    # 2. IDENTITY.md (always, full)
    identity = read_file(WORKSPACE / "IDENTITY.md")
    if identity:
        sections.append(identity)

    # 3. USER.md (always, full)
    user = read_file(WORKSPACE / "USER.md")
    if user:
        sections.append(user)

    # 4. HEARTBEAT.md (scan for due/overdue items)
    heartbeat = read_file(WORKSPACE / "HEARTBEAT.md")
    if heartbeat:
        overdue = get_overdue_tasks(heartbeat)
        if overdue:
            sections.append(
                "# Attention: Due/Overdue Tasks\n\n"
                + "\n".join(overdue)
                + "\n\nCheck HEARTBEAT.md for full task list."
            )

    # 5. MEMORY.md (last 50 lines)
    memory = read_file(WORKSPACE / "MEMORY.md", max_lines=50)
    if memory:
        sections.append(memory)

    # 6. Daily logs: today + yesterday
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    today_log = get_daily_log(today)
    if today_log:
        sections.append(f"# Today's Log ({today})\n\n{today_log}")

    yesterday_log = get_daily_log(yesterday)
    if yesterday_log:
        sections.append(f"# Yesterday's Log ({yesterday})\n\n{yesterday_log}")

    # 7. Personality state (if exists)
    personality_path = STATE_DIR / "personality.json"
    if personality_path.exists():
        try:
            state = json.loads(personality_path.read_text())
            tone = state.get("conversationalTone", "")
            mood = state.get("lastConversationMood", "")
            if tone or mood:
                sections.append(
                    f"# Personality State\n\nLast tone: {tone}. Last mood: {mood}."
                )
        except (json.JSONDecodeError, PermissionError):
            pass

    return "\n\n---\n\n".join(sections)


def main():
    # Read stdin (session info from Claude Code)
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    context = build_context()

    if context:
        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": context,
            }
        }
        print(json.dumps(output))

    sys.exit(0)


if __name__ == "__main__":
    main()
