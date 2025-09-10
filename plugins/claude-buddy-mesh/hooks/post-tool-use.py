#!/usr/bin/env python3
"""claude-buddy-mesh: PostToolUse hook.

Writes/updates the current session's heartbeat file after each tool use.
Tracks current task, recent actions, and active files.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

BUDDY_DIR = Path.home() / ".claude-buddy"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"

# Rolling buffers
MAX_RECENT_ACTIONS = 5
MAX_ACTIVE_FILES = 10
MAX_WARNINGS = 5
MAX_DISCOVERIES = 5


def resolve_session_id(input_data: dict) -> str:
    """Resolve session ID with fallback chain.

    Priority:
      1. input_data["session_id"] — canonical, passed by Claude Code in hook stdin
      2. transcript_path filename stem — fallback when session_id key missing
      3. $CLAUDE_SESSION_ID env var — legacy, rarely set in hook subprocess env
      4. "unknown" — final fallback

    Env var is effectively never set for hooks because Claude Code spawns hook
    subprocesses without propagating its own internal session state. This is
    why every session was colliding on unknown.json before this fix.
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


def get_heartbeat_path(session_id: str) -> Path:
    HEARTBEAT_DIR.mkdir(parents=True, exist_ok=True)
    return HEARTBEAT_DIR / f"{session_id}.json"


def load_heartbeat(session_id: str) -> dict:
    """Load existing heartbeat or create new one."""
    path = get_heartbeat_path(session_id)
    if path.exists():
        try:
            return json.loads(path.read_text())
        except (json.JSONDecodeError, PermissionError):
            pass

    return {
        "session_id": session_id,
        "project": os.getcwd(),
        "started": datetime.now(timezone.utc).isoformat(),
        "last_beat": datetime.now(timezone.utc).isoformat(),
        "status": "active",
        "current_task": "",
        "recent_actions": [],
        "active_files": [],
        "warnings": [],
        "discoveries": [],
    }


def extract_action(tool_name: str, tool_input: dict) -> str:
    """Extract a human-readable action from tool use."""
    if tool_name in ("Edit", "Write", "MultiEdit"):
        path = tool_input.get("file_path", "unknown")
        return f"Modified {Path(path).name}"
    if tool_name == "Read":
        path = tool_input.get("file_path", "unknown")
        return f"Read {Path(path).name}"
    if tool_name == "Bash":
        cmd = tool_input.get("command", "")[:60]
        return f"Ran: {cmd}"
    if tool_name == "Grep":
        pattern = tool_input.get("pattern", "")
        return f"Searched for '{pattern}'"
    if tool_name == "Glob":
        pattern = tool_input.get("pattern", "")
        return f"Found files: {pattern}"
    return f"Used {tool_name}"


def extract_active_file(tool_name: str, tool_input: dict) -> str | None:
    """Extract file path from file-related tool uses."""
    if tool_name in ("Edit", "Write", "MultiEdit", "Read"):
        return tool_input.get("file_path")
    return None


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    session_id = resolve_session_id(input_data)
    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    heartbeat = load_heartbeat(session_id)

    # Update timestamp
    heartbeat["last_beat"] = datetime.now(timezone.utc).isoformat()
    heartbeat["status"] = "active"
    heartbeat["project"] = input_data.get("cwd") or os.getcwd()
    heartbeat["session_id"] = session_id

    # Add action
    action = extract_action(tool_name, tool_input)
    if action:
        heartbeat["recent_actions"] = (
            [action] + heartbeat.get("recent_actions", [])
        )[:MAX_RECENT_ACTIONS]

    # Track active files
    active_file = extract_active_file(tool_name, tool_input)
    if active_file:
        files = heartbeat.get("active_files", [])
        if active_file not in files:
            files.insert(0, active_file)
        heartbeat["active_files"] = files[:MAX_ACTIVE_FILES]

    # Write heartbeat
    get_heartbeat_path(session_id).write_text(json.dumps(heartbeat, indent=2))

    sys.exit(0)


if __name__ == "__main__":
    main()
