#!/usr/bin/env python3
"""claude-buddy-mesh: PreCompact hook.

Flushes working state to daily log before context is compressed,
preserving important context that would otherwise be lost.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

BUDDY_DIR = Path.home() / ".claude-buddy"
MEMORY_DIR = BUDDY_DIR / "memory"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"


def resolve_session_id(input_data: dict) -> str:
    """Resolve session ID with fallback chain.

    1. input_data["session_id"] (canonical hook stdin)
    2. transcript_path filename stem
    3. $CLAUDE_SESSION_ID env var (legacy)
    4. "unknown"
    """
    sid = input_data.get("session_id")
    if sid and sid != "unknown":
        return sid

    transcript = input_data.get("transcript_path", "")
    if transcript:
        stem = Path(transcript).stem
        if stem and stem != "unknown":
            return stem

    env_sid = os.environ.get("CLAUDE_SESSION_ID", "")
    if env_sid:
        return env_sid

    return "unknown"


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    session_id = resolve_session_id(input_data)
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    timestamp = now.strftime("%H:%M:%S")

    # Read current heartbeat for state
    heartbeat_path = HEARTBEAT_DIR / f"{session_id}.json"
    heartbeat = {}
    if heartbeat_path.exists():
        try:
            heartbeat = json.loads(heartbeat_path.read_text())
        except (json.JSONDecodeError, PermissionError):
            pass

    # Build flush entry
    project = Path(heartbeat.get("project", os.getcwd())).name
    task = heartbeat.get("current_task", "unknown")
    actions = heartbeat.get("recent_actions", [])
    files = heartbeat.get("active_files", [])
    discoveries = heartbeat.get("discoveries", [])

    entry_lines = [
        f"\n## [{timestamp}] Session {session_id[:8]} compacting — {project}",
        f"**Task**: {task}" if task else "",
        f"**Recent actions**: {', '.join(actions)}" if actions else "",
        f"**Active files**: {', '.join(Path(f).name for f in files)}" if files else "",
        f"**Discoveries**: {', '.join(discoveries)}" if discoveries else "",
        "",
    ]
    entry = "\n".join(line for line in entry_lines if line or line == "")

    # Append to daily log
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    log_path = MEMORY_DIR / f"{today}.md"

    if not log_path.exists():
        log_path.write_text(f"# Daily Log — {today}\n")

    with open(log_path, "a") as f:
        f.write(entry)

    sys.exit(0)


if __name__ == "__main__":
    main()
