#!/usr/bin/env python3
"""claude-buddy-mesh: Stop hook.

Marks the session heartbeat as completed and writes a completion event
if meaningful work was done.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

BUDDY_DIR = Path.home() / ".claude-buddy"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"
EVENTS_DIR = BUDDY_DIR / "events"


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
    heartbeat_path = HEARTBEAT_DIR / f"{session_id}.json"

    # Mark heartbeat as completed
    if heartbeat_path.exists():
        try:
            heartbeat = json.loads(heartbeat_path.read_text())
            heartbeat["status"] = "completed"
            heartbeat["last_beat"] = datetime.now(timezone.utc).isoformat()

            # Write completion event if there were actions
            actions = heartbeat.get("recent_actions", [])
            if actions:
                EVENTS_DIR.mkdir(parents=True, exist_ok=True)
                now = datetime.now(timezone.utc)
                ts = now.strftime("%Y%m%d_%H%M%S")
                event = {
                    "type": "completion",
                    "session_id": session_id,
                    "timestamp": now.isoformat(),
                    "project": heartbeat.get("project", os.getcwd()),
                    "summary": f"Session completed. Last actions: {', '.join(actions[:3])}",
                    "details": "",
                    "files": heartbeat.get("active_files", [])[:5],
                }
                event_path = EVENTS_DIR / f"{ts}-{session_id[:8]}-completion.json"
                event_path.write_text(json.dumps(event, indent=2))

            heartbeat_path.write_text(json.dumps(heartbeat, indent=2))
        except (json.JSONDecodeError, PermissionError):
            pass

    sys.exit(0)


if __name__ == "__main__":
    main()
