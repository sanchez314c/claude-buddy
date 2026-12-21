"""Shared thread file I/O with file locking for claude-buddy-sharedcontext."""

import fcntl
import json
import time
from pathlib import Path
from typing import Optional  # noqa: F401

from .config import (
    THREAD_FILE,
    LOCK_FILE,
    LOCK_RETRIES,
    LOCK_RETRY_DELAY,
    MAX_TOKENS,
    MAX_ENTRIES,
    ENTRY_TTL_SECONDS,
    TYPE_PRIORITY,
    CHARS_PER_TOKEN,
)


def _acquire_lock():
    """Acquire exclusive lock with retry. Returns file object or None."""
    from typing import TextIO
    fd: TextIO | None = None
    for attempt in range(LOCK_RETRIES):
        try:
            fd = open(LOCK_FILE, "w")
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except (IOError, OSError):
            if fd:
                fd.close()
            if attempt < LOCK_RETRIES - 1:
                time.sleep(LOCK_RETRY_DELAY)
    return None


def _release_lock(fd) -> None:
    """Release lock and close fd."""
    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
        fd.close()
    except (IOError, OSError):
        pass


def read_thread() -> dict:
    """Read the shared thread. No lock needed (atomic read on Linux)."""
    if not THREAD_FILE.exists():
        return {"version": 1, "entries": [], "total_tokens": 0, "last_pruned": ""}
    try:
        data = json.loads(THREAD_FILE.read_text())
        if not isinstance(data, dict) or "entries" not in data:
            return _reset_thread()
        return data
    except (json.JSONDecodeError, PermissionError, OSError):
        return _reset_thread()


def _reset_thread() -> dict:
    """Reset thread file to empty state."""
    empty = {"version": 1, "entries": [], "total_tokens": 0, "last_pruned": ""}
    _write_thread_unlocked(empty)
    return empty


def _write_thread_unlocked(data: dict) -> None:
    """Write thread data (caller handles locking)."""
    THREAD_FILE.parent.mkdir(parents=True, exist_ok=True)
    THREAD_FILE.write_text(json.dumps(data, indent=2))


def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // CHARS_PER_TOKEN)


def append_entry(entry: dict) -> bool:
    """Append an entry to the shared thread with file locking.

    Returns True if written, False if lock couldn't be acquired.
    """
    fd = _acquire_lock()
    if fd is None:
        return False

    try:
        # Re-read after acquiring lock (another writer may have changed it)
        data = read_thread()

        # Estimate tokens for new entry
        entry["tokens"] = _estimate_tokens(entry.get("text", ""))
        data["entries"].append(entry)
        data["total_tokens"] = sum(e.get("tokens", 0) for e in data["entries"])

        # Prune
        data = _prune(data)

        _write_thread_unlocked(data)
        return True
    except Exception:
        return False
    finally:
        _release_lock(fd)


def _prune(data: dict) -> dict:
    """Prune stale, excess, and over-budget entries."""
    # 1. Remove entries older than TTL
    data["entries"] = [
        e for e in data["entries"]
        if _entry_age_seconds(e) < ENTRY_TTL_SECONDS
    ]

    # 2. Remove entries from completed sessions
    data["entries"] = _prune_completed_sessions(data["entries"])

    # 3. Enforce token budget (oldest + lowest priority first)
    data["entries"] = _prune_to_budget(data["entries"])

    # 4. Hard cap on entry count
    if len(data["entries"]) > MAX_ENTRIES:
        data["entries"] = data["entries"][-MAX_ENTRIES:]

    data["total_tokens"] = sum(e.get("tokens", 0) for e in data["entries"])
    data["last_pruned"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return data


def _entry_age_seconds(entry: dict) -> float:
    ts = entry.get("timestamp", "")
    if not ts:
        return float("inf")
    try:
        from datetime import datetime, timezone
        dt = datetime.fromisoformat(ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - dt).total_seconds()
    except (ValueError, TypeError):
        return float("inf")


def _prune_completed_sessions(entries: list[dict]) -> list[dict]:
    """Remove entries whose session is explicitly marked completed.

    Sessions with no heartbeat file at all are KEPT — the session may
    be running but hasn't written a heartbeat yet (startup race) or
    the sharedcontext hook fired before mesh heartbeat.
    """
    from .config import HEARTBEAT_DIR
    completed_sessions = set()

    for f in HEARTBEAT_DIR.glob("*.json"):
        try:
            hb = json.loads(f.read_text())
            if hb.get("status") == "completed":
                completed_sessions.add(hb.get("session_id", ""))
        except (json.JSONDecodeError, PermissionError):
            pass

    return [e for e in entries if e.get("session_id") not in completed_sessions]


def _prune_to_budget(entries: list[dict]) -> list[dict]:
    """Prune entries to fit token budget, respecting priority."""
    total = sum(e.get("tokens", 0) for e in entries)
    if total <= MAX_TOKENS:
        return entries

    # Sort: lowest priority first, then oldest first
    indexed = [(i, e) for i, e in enumerate(entries)]
    indexed.sort(key=lambda x: (
        TYPE_PRIORITY.get(x[1].get("type", ""), 0),
        -_entry_age_seconds(x[1]),  # older = lower sort = removed first
    ))

    # Remove from front until under budget
    to_remove = set()
    for idx, entry in indexed:
        if total <= MAX_TOKENS:
            break
        total -= entry.get("tokens", 0)
        to_remove.add(idx)

    return [e for i, e in enumerate(entries) if i not in to_remove]


def mark_session_ended(session_id: str) -> None:
    """Mark all entries from a session as ended (for pruning next cycle)."""
    fd = _acquire_lock()
    if fd is None:
        return

    try:
        data = read_thread()
        # Prune entries from this session
        data["entries"] = [e for e in data["entries"] if e.get("session_id") != session_id]
        data["total_tokens"] = sum(e.get("tokens", 0) for e in data["entries"])
        data["last_pruned"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        _write_thread_unlocked(data)
    except Exception:
        pass
    finally:
        _release_lock(fd)


def format_for_injection(my_session_id: str) -> str:
    """Format the thread for injection into a session's context.

    Returns empty string if nothing to inject.
    """
    data = read_thread()
    entries = data.get("entries", [])

    # Filter out own entries (don't re-inject what we wrote)
    other_entries = [e for e in entries if e.get("session_id") != my_session_id]

    if not other_entries:
        return ""

    lines = ["## Live Shared Context (from sibling sessions)"]
    type_icons = {
        "decision": "Decision",
        "discovery": "Found",
        "blocker": "BLOCKED",
        "warning": "Warning",
        "progress": "Progress",
    }

    for e in other_entries:
        icon = type_icons.get(e.get("type", ""), "Note")
        project = Path(e.get("project", "")).name or "?"
        text = e.get("text", "")
        ago = _format_ago(e.get("timestamp", ""))
        lines.append(f"- [{icon}] [{project}] {text} ({ago})")

    lines.append("")
    lines.append("(Live context from active sibling sessions. Do not announce.)")

    return "\n".join(lines)


def _format_ago(iso_str: str) -> str:
    if not iso_str:
        return "unknown"
    try:
        from datetime import datetime, timezone
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        diff = (datetime.now(timezone.utc) - dt).total_seconds()
        if diff < 60:
            return "just now"
        if diff < 3600:
            return f"{int(diff / 60)}m ago"
        return f"{int(diff / 3600)}h ago"
    except (ValueError, TypeError):
        return "unknown"
