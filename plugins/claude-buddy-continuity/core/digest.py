"""Rolling digest manager for claude-buddy-continuity."""

import fcntl
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from .config import (
    DIGEST_FILE, DIGEST_WINDOW_SECONDS, DIGEST_MAX_ENTRIES,
    DIGEST_TOKEN_BUDGET, CHARS_PER_TOKEN,
)


def load_digest() -> dict:
    """Load the rolling digest with full error recovery."""
    empty = {
        "version": 1,
        "last_pruned": datetime.now(timezone.utc).isoformat(),
        "entries": [],
    }

    if not DIGEST_FILE.exists():
        return empty

    try:
        content = DIGEST_FILE.read_text()

        # Size guard: 100KB max
        if len(content) > 100_000:
            sys.stderr.write(f"[continuity] Digest too large ({len(content)} bytes), resetting\n")
            DIGEST_FILE.unlink()
            return empty

        digest = json.loads(content)

        if digest.get("version", 0) != 1:
            sys.stderr.write(f"[continuity] Unknown digest version {digest.get('version')}, resetting\n")
            return empty

        if not isinstance(digest.get("entries"), list):
            digest["entries"] = []

        return digest

    except json.JSONDecodeError as e:
        sys.stderr.write(f"[continuity] Corrupt digest JSON: {e}, resetting\n")
        try:
            DIGEST_FILE.unlink()
        except OSError:
            pass
        return empty

    except (PermissionError, OSError) as e:
        sys.stderr.write(f"[continuity] Digest read error: {e}\n")
        return empty


def append_to_digest(entry: dict) -> None:
    """Append a tail buffer entry to the rolling digest with dedup and prune.

    Uses file locking for concurrent write safety.
    """
    DIGEST_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        # Acquire file lock (2s timeout)
        lock_path = DIGEST_FILE.with_suffix(".lock")
        lock_fd = open(lock_path, "w")
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            # Can't get lock, skip this append. Individual buffer is already on disk.
            sys.stderr.write("[continuity] Digest locked, skipping append\n")
            lock_fd.close()
            return

        try:
            digest = load_digest()

            # Dedup: remove existing entry with same session_id
            session_id = entry.get("session_id", "")
            digest["entries"] = [
                e for e in digest["entries"]
                if e.get("session_id") != session_id
            ]

            # Append new entry
            digest["entries"].append(entry)

            # Prune
            _prune_digest(digest)

            # Atomic write
            _write_atomic(DIGEST_FILE, digest)

        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            lock_fd.close()
            lock_path.unlink(missing_ok=True)

    except OSError as e:
        sys.stderr.write(f"[continuity] Digest append error: {e}\n")


def build_digest_entry(session_id: str, project: str, project_name: str,
                       summary: str, key_decisions: list = None,
                       warnings: list = None, active_files: list = None) -> dict:
    """Build a digest entry from tail buffer data."""
    return {
        "session_id": session_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "project": project,
        "project_name": project_name,
        "summary": summary,
        "key_decisions": (key_decisions or [])[:3],
        "warnings": warnings or [],
        "active_files": (active_files or [])[:5],
        "token_estimate": max(20, len(summary) // CHARS_PER_TOKEN),
    }


def format_digest_for_injection() -> str:
    """Format digest entries into injectable text, respecting token budget."""
    digest = load_digest()
    entries = digest.get("entries", [])
    if not entries:
        return ""

    # Filter stale entries at read time too (belt and suspenders)
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=DIGEST_WINDOW_SECONDS)
    entries = [
        e for e in entries
        if _parse_ts(e.get("timestamp", "")) and _parse_ts(e["timestamp"]) > cutoff
    ]

    if not entries:
        return ""

    # Group by project, most recent first
    entries = _group_by_project_recency(entries)

    max_chars = DIGEST_TOKEN_BUDGET * CHARS_PER_TOKEN
    lines = []
    char_count = 0
    current_project = None

    for entry in entries:
        # Project header
        pname = entry.get("project_name", "unknown")
        if pname != current_project:
            current_project = pname
            project_line = f"\n**{current_project}**"
            if char_count + len(project_line) > max_chars:
                break
            lines.append(project_line)
            char_count += len(project_line)

        # Entry
        age = _format_time_ago(entry.get("timestamp", ""))
        block = f"- ({age}) {entry.get('summary', '')}"

        if entry.get("key_decisions"):
            for d in entry["key_decisions"][:2]:
                block += f"\n  Decision: {d}"

        if entry.get("warnings"):
            for w in entry["warnings"]:
                block += f"\n  WARNING: {w}"

        block += "\n"

        if char_count + len(block) > max_chars:
            break

        lines.append(block)
        char_count += len(block)

    if not lines:
        return ""

    return "### Recent Activity\n" + "".join(lines)


def _prune_digest(digest: dict) -> None:
    """Remove entries outside the time window. Enforce max entry count."""
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=DIGEST_WINDOW_SECONDS)

    # Time-based prune
    digest["entries"] = [
        e for e in digest["entries"]
        if _parse_ts(e.get("timestamp", "")) and _parse_ts(e["timestamp"]) > cutoff
    ]

    # Count-based prune
    if len(digest["entries"]) > DIGEST_MAX_ENTRIES:
        digest["entries"] = sorted(
            digest["entries"],
            key=lambda e: e.get("timestamp", ""),
            reverse=True,
        )[:DIGEST_MAX_ENTRIES]

    # Token cap: 1.5x budget for storage headroom
    storage_cap = int(DIGEST_TOKEN_BUDGET * 1.5)
    total_tokens = sum(e.get("token_estimate", 50) for e in digest["entries"])
    if total_tokens > storage_cap:
        digest["entries"] = sorted(
            digest["entries"],
            key=lambda e: e.get("timestamp", ""),
            reverse=True,
        )
        trimmed = []
        running = 0
        for e in digest["entries"]:
            t = e.get("token_estimate", 50)
            if running + t > storage_cap:
                break
            trimmed.append(e)
            running += t
        digest["entries"] = trimmed

    digest["last_pruned"] = now.isoformat()


def _group_by_project_recency(entries: list) -> list:
    """Sort entries: group by project, order groups by most recent entry."""
    from collections import defaultdict

    groups = defaultdict(list)
    group_latest = {}

    for e in entries:
        p = e.get("project_name", "unknown")
        groups[p].append(e)
        ts = e.get("timestamp", "")
        if p not in group_latest or ts > group_latest[p]:
            group_latest[p] = ts

    sorted_projects = sorted(group_latest, key=group_latest.get, reverse=True)

    result = []
    for p in sorted_projects:
        result.extend(sorted(groups[p], key=lambda e: e.get("timestamp", ""), reverse=True))
    return result


def _parse_ts(ts_str: str) -> Optional[datetime]:
    """Parse ISO timestamp, return None on failure."""
    if not ts_str:
        return None
    try:
        return datetime.fromisoformat(ts_str)
    except (ValueError, TypeError):
        return None


def _format_time_ago(ts_str: str) -> str:
    """Format timestamp as relative time (e.g., '25 min ago')."""
    ts = _parse_ts(ts_str)
    if not ts:
        return "unknown"

    now = datetime.now(timezone.utc)
    delta = now - ts
    seconds = delta.total_seconds()

    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        mins = int(seconds / 60)
        return f"{mins} min ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours}h ago"
    else:
        days = int(seconds / 86400)
        return f"{days}d ago"


def _write_atomic(path: Path, data: dict) -> None:
    """Atomic JSON write via tmp + rename."""
    tmp = path.with_suffix(".json.tmp")
    try:
        tmp.write_text(json.dumps(data, indent=2))
        tmp.rename(path)
    except OSError as e:
        sys.stderr.write(f"[continuity] Digest write failed: {e}\n")
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
