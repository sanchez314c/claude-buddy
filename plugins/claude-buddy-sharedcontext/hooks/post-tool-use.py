#!/usr/bin/env python3
"""claude-buddy-sharedcontext: PostToolUse hook.

Extracts context fragments from tool use and appends to shared thread.
Heuristic-only — no LLM calls, must be fast (< 50ms).
"""

import json
import os
import sys
from pathlib import Path

# Add plugin root to path for core imports
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
sys.path.insert(0, str(PLUGIN_ROOT))

from core.extract import extract_from_tool
from core.thread import append_entry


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

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})
    tool_output = input_data.get("tool_output", "")
    session_id = resolve_session_id(input_data)
    project = input_data.get("cwd") or os.getcwd()

    # Skip non-substantive tools
    if tool_name in ("Read", "Grep", "Glob"):
        sys.exit(0)

    entry = extract_from_tool(tool_name, tool_input, tool_output, session_id, project)
    if entry:
        append_entry(entry)

    sys.exit(0)


if __name__ == "__main__":
    main()
