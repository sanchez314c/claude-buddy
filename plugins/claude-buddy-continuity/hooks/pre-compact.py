#!/usr/bin/env python3
"""claude-buddy-continuity: PreCompact hook.

Fires before context compression. Captures current session state as a
tail buffer and appends to rolling digest. Does NOT extract tonal memory
(tone requires full session arc, not a mid-session snapshot).
"""

import json
import os
import sys
from pathlib import Path

# Add plugin root to path for core imports
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
sys.path.insert(0, str(PLUGIN_ROOT))

from core.config import BUFFER_DIR, HEARTBEAT_DIR
from core.transcript import get_transcript_from_input
from core.tail_buffer import write_tail_buffer
from core.digest import append_to_digest, build_digest_entry


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    # Resolve session ID with triple fallback: stdin → transcript_path → env.
    session_id = input_data.get("session_id")
    if not session_id or session_id == "unknown":
        transcript = input_data.get("transcript_path", "")
        if transcript:
            stem = Path(transcript).stem
            if stem and stem != "unknown":
                session_id = stem
    if not session_id or session_id == "unknown":
        session_id = os.environ.get("CLAUDE_SESSION_ID", "unknown")

    # Load heartbeat
    heartbeat = _load_heartbeat(session_id)
    if not heartbeat:
        sys.exit(0)

    # Get transcript
    transcript, _ = get_transcript_from_input(input_data)

    if not heartbeat.get("recent_actions") and not transcript:
        sys.exit(0)

    project = heartbeat.get("project", os.getcwd())
    project_name = Path(project).name

    # Count existing compaction buffers for this session
    compact_n = 0
    if BUFFER_DIR.exists():
        compact_n = len(list(BUFFER_DIR.glob(f"{session_id}_compact_*.json")))

    # Write tail buffer (heuristic + LLM enhancement)
    buffer_path = write_tail_buffer(
        session_id=session_id,
        heartbeat=heartbeat,
        transcript=transcript,
        trigger="precompact",
        compact_n=compact_n,
    )

    # Append to rolling digest
    try:
        if buffer_path and buffer_path.exists():
            buf_data = json.loads(buffer_path.read_text())
            summary = buf_data.get("buffer", {}).get("task_state", "")
            key_decisions = buf_data.get("buffer", {}).get("key_decisions", [])
            warnings = buf_data.get("buffer", {}).get("blockers", [])
            active_files = buf_data.get("buffer", {}).get("active_files", [])
        else:
            summary = heartbeat.get("current_task", "Session compacting.")
            key_decisions = []
            warnings = heartbeat.get("warnings", [])
            active_files = heartbeat.get("active_files", [])

        if summary:
            digest_entry = build_digest_entry(
                session_id=session_id,
                project=project,
                project_name=project_name,
                summary=f"[compaction] {summary}",
                key_decisions=key_decisions,
                warnings=warnings,
                active_files=active_files,
            )
            append_to_digest(digest_entry)
    except Exception as e:
        sys.stderr.write(f"[continuity] PreCompact digest error: {e}\n")

    sys.exit(0)


def _load_heartbeat(session_id: str) -> dict:
    """Load heartbeat for this session."""
    heartbeat_path = HEARTBEAT_DIR / f"{session_id}.json"
    if not heartbeat_path.exists():
        return {}
    try:
        return json.loads(heartbeat_path.read_text())
    except (json.JSONDecodeError, PermissionError, OSError):
        return {}


if __name__ == "__main__":
    main()
