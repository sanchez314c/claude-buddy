#!/usr/bin/env python3
"""claude-buddy-sharedcontext: Stop hook.

Prunes entries from this session when it ends.
"""

import json
import os
import sys
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
sys.path.insert(0, str(PLUGIN_ROOT))

from core.thread import mark_session_ended


def resolve_session_id(input_data: dict) -> str:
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
    mark_session_ended(session_id)
    sys.exit(0)


if __name__ == "__main__":
    main()
