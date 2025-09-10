#!/usr/bin/env python3
"""claude-buddy-mesh: UserPromptSubmit hook.

Reads sibling heartbeats and recent events, injects as context so sessions
are aware of each other. Events pass through the Memory Keeper (GLM-5.1
scorer) for relevance ranking, with temporal fallback on failure.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
try:
    import memory_keeper
except Exception:
    memory_keeper = None

BUDDY_DIR = Path.home() / ".claude-buddy"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"
EVENTS_DIR = BUDDY_DIR / "events"

HEARTBEAT_TTL_SECONDS = 300  # 5 minutes
EVENT_CANDIDATE_WINDOW_SECONDS = 86400  # 24 hours — Keeper picks the best
EVENT_TEMPORAL_FALLBACK_WINDOW = 3600  # 1 hour — used when Keeper unavailable
MAX_CANDIDATES = 40  # cap before scoring to control prompt size
MAX_INJECTED = 10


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


def read_heartbeats(my_session: str) -> list[dict]:
    """Read all active sibling heartbeats."""
    if not HEARTBEAT_DIR.exists():
        return []

    now = time.time()
    siblings = []

    for f in HEARTBEAT_DIR.glob("*.json"):
        try:
            data = json.loads(f.read_text())
            # Skip our own heartbeat
            if data.get("session_id") == my_session:
                continue
            # Skip stale heartbeats
            last_beat = data.get("last_beat", "")
            if last_beat:
                beat_time = datetime.fromisoformat(last_beat).timestamp()
                if now - beat_time > HEARTBEAT_TTL_SECONDS:
                    continue
            # Skip completed sessions
            if data.get("status") == "completed":
                continue
            siblings.append(data)
        except (json.JSONDecodeError, ValueError, PermissionError):
            continue

    return siblings


def read_candidate_events(window_seconds: int, max_events: int) -> list[dict]:
    """Read candidate events within a time window. Newest first."""
    if not EVENTS_DIR.exists():
        return []

    now = time.time()
    events = []

    for f in sorted(EVENTS_DIR.glob("*.json"), reverse=True)[: max_events * 2]:
        try:
            data = json.loads(f.read_text())
            ts = data.get("timestamp", "")
            if ts:
                event_time = datetime.fromisoformat(ts).timestamp()
                if now - event_time > window_seconds:
                    continue
            events.append(data)
            if len(events) >= max_events:
                break
        except (json.JSONDecodeError, ValueError, PermissionError):
            continue

    return events


def read_current_task(my_session: str) -> str:
    """Pull current task description from own heartbeat."""
    path = HEARTBEAT_DIR / f"{my_session}.json"
    if not path.exists():
        return ""
    try:
        data = json.loads(path.read_text())
    except (json.JSONDecodeError, PermissionError):
        return ""

    task = data.get("current_task", "")
    if task:
        return task
    actions = data.get("recent_actions", [])
    return actions[0] if actions else ""


def format_time_ago(iso_str: str) -> str:
    """Format ISO timestamp as relative time."""
    try:
        dt = datetime.fromisoformat(iso_str)
        now = datetime.now(timezone.utc) if dt.tzinfo else datetime.now()
        diff = (now - dt).total_seconds()
        if diff < 60:
            return "just now"
        if diff < 3600:
            return f"{int(diff / 60)} min ago"
        return f"{int(diff / 3600)}h ago"
    except (ValueError, TypeError):
        return "unknown"


def build_mesh_context(
    siblings: list[dict],
    events: list[dict],
    keeper_active: bool,
) -> str:
    """Build the mesh context string for injection."""
    if not siblings and not events:
        return ""

    sections = []

    if siblings:
        lines = [f"## Active Sessions ({len(siblings)} sibling{'s' if len(siblings) != 1 else ''})"]
        for s in siblings:
            project = Path(s.get("project", "unknown")).name
            task = s.get("current_task", "idle")
            ago = format_time_ago(s.get("last_beat", ""))
            lines.append(f"- [{project}] {task} ({ago})")

            for w in s.get("warnings", []):
                lines.append(f"  Warning: {w}")

            for d in s.get("discoveries", []):
                lines.append(f"  Discovery: {d}")

        sections.append("\n".join(lines))

    if events:
        type_icons = {
            "discovery": "Found",
            "warning": "Warning",
            "blocker": "BLOCKED",
            "completion": "Done",
            "request": "Request",
        }
        header = "## Recent Events (Keeper-ranked)" if keeper_active else "## Recent Events"
        lines = [header]
        for e in events:
            icon = type_icons.get(e.get("type", ""), "Event")
            project = Path(e.get("project", "unknown")).name
            summary = e.get("summary", "")
            ago = format_time_ago(e.get("timestamp", ""))
            score = e.get("_score")
            score_tag = f" [score:{int(score)}]" if score is not None else ""
            lines.append(f"- [{icon}] [{project}] {summary} ({ago}){score_tag}")
        sections.append("\n".join(lines))

    return "\n\n".join(sections)


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    my_session = resolve_session_id(input_data)
    user_prompt = input_data.get("prompt", "") or ""
    current_task = read_current_task(my_session)

    siblings = read_heartbeats(my_session)
    candidates = read_candidate_events(
        EVENT_CANDIDATE_WINDOW_SECONDS, MAX_CANDIDATES
    )

    ranked = None
    if memory_keeper is not None and candidates:
        try:
            ranked = memory_keeper.score_events(
                candidates, current_task, user_prompt
            )
        except Exception:
            ranked = None

    if ranked is None:
        # Temporal fallback: narrow to 1h window and take newest
        now = time.time()
        events = []
        for e in candidates:
            ts = e.get("timestamp", "")
            if ts:
                try:
                    event_time = datetime.fromisoformat(ts).timestamp()
                    if now - event_time > EVENT_TEMPORAL_FALLBACK_WINDOW:
                        continue
                except ValueError:
                    continue
            events.append(e)
            if len(events) >= MAX_INJECTED:
                break
        keeper_active = False
    else:
        events = ranked
        keeper_active = True

    context = build_mesh_context(siblings, events, keeper_active)

    if context:
        print(json.dumps({"systemMessage": context}))

    sys.exit(0)


if __name__ == "__main__":
    main()
