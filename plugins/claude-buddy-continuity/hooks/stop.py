#!/usr/bin/env python3
"""claude-buddy-continuity: Stop hook.

Fires when a session ends. Three phases:
1. (Instant) Write heuristic tail buffer from heartbeat data
2. (Slow) Enhance with Ollama-generated summary, append to rolling digest
3. (Slow) Extract tonal memory, evolve tonal state

Phase 1 guarantees something on disk even if Ollama times out.
"""

import json
import os
import signal
import sys
from pathlib import Path

# Add plugin root to path for core imports
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
sys.path.insert(0, str(PLUGIN_ROOT))

from core.config import BUFFER_DIR, HEARTBEAT_DIR
from core.transcript import get_transcript_from_input
from core.tail_buffer import write_tail_buffer, prune_buffers
from core.digest import append_to_digest, build_digest_entry
from core.tonal import extract_tone, evolve_tonal_state

# Global state for signal handler
_buffer_written = False


def signal_handler(signum, frame):
    """Flush whatever we have on SIGTERM."""
    if _buffer_written:
        sys.exit(0)
    sys.exit(1)


signal.signal(signal.SIGTERM, signal_handler)


def main():
    global _buffer_written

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

    # Load heartbeat for this session
    heartbeat = _load_heartbeat(session_id)
    if not heartbeat:
        # No heartbeat = very short session or unknown session. Nothing useful to capture.
        sys.exit(0)

    # Get transcript
    transcript, transcript_path = get_transcript_from_input(input_data)

    # Skip if nothing happened
    if not heartbeat.get("recent_actions") and not transcript:
        sys.exit(0)

    project = heartbeat.get("project", os.getcwd())
    project_name = Path(project).name

    # === PHASE 1: Heuristic tail buffer (instant) ===
    buffer_path = write_tail_buffer(
        session_id=session_id,
        heartbeat=heartbeat,
        transcript=transcript,
        trigger="stop",
    )
    _buffer_written = True

    # === PHASE 2: Append to rolling digest ===
    try:
        # Build summary from the buffer we just wrote
        if buffer_path and buffer_path.exists():
            buf_data = json.loads(buffer_path.read_text())
            summary = buf_data.get("buffer", {}).get("task_state", "")
            key_decisions = buf_data.get("buffer", {}).get("key_decisions", [])
            warnings = buf_data.get("buffer", {}).get("blockers", [])
            active_files = buf_data.get("buffer", {}).get("active_files", [])
        else:
            summary = heartbeat.get("current_task", "Session completed.")
            key_decisions = []
            warnings = heartbeat.get("warnings", [])
            active_files = heartbeat.get("active_files", [])

        if summary:
            digest_entry = build_digest_entry(
                session_id=session_id,
                project=project,
                project_name=project_name,
                summary=summary,
                key_decisions=key_decisions,
                warnings=warnings,
                active_files=active_files,
            )
            append_to_digest(digest_entry)
    except Exception as e:
        sys.stderr.write(f"[continuity] Digest append error: {e}\n")

    # === PHASE 3: Tonal extraction (slow, Ollama) ===
    if transcript and len(transcript) > 500:
        try:
            snapshot = extract_tone(transcript)
            if snapshot:
                evolve_tonal_state(snapshot)
        except Exception as e:
            sys.stderr.write(f"[continuity] Tonal extraction error: {e}\n")

    # Periodic cleanup
    try:
        prune_buffers()
    except Exception:
        pass

    sys.exit(0)


def _load_heartbeat(session_id: str) -> dict:
    """Load heartbeat for this session. Returns empty dict on failure."""
    heartbeat_path = HEARTBEAT_DIR / f"{session_id}.json"
    if not heartbeat_path.exists():
        return {}
    try:
        return json.loads(heartbeat_path.read_text())
    except (json.JSONDecodeError, PermissionError, OSError):
        return {}


if __name__ == "__main__":
    main()
