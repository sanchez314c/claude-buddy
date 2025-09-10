"""Tail buffer generation and management for claude-buddy-continuity."""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .config import (
    BUFFER_DIR, TIER2_THRESHOLD, TRANSCRIPT_TAIL_SIZE,
    BUFFER_TTL_HOURS, BUFFER_MAX_COUNT, OLLAMA_MODEL,
)
from .heuristic import extract_heuristic
from .ollama import extract_json


EXTRACTION_PROMPT = """You are summarizing a coding session for handoff to the next session. Be terse. No filler. Only facts.

SESSION HEARTBEAT:
Project: {project}
Task: {current_task}
Recent actions: {recent_actions}
Active files: {active_files}

TRANSCRIPT (last portion):
{transcript_tail}

Extract these fields as JSON. Each field is a string or list of strings. Be specific (file names, function names, error messages). Skip any field where there's nothing meaningful.

{{
  "task_state": "What was being worked on and its current status. One sentence.",
  "key_decisions": ["Decision 1 with rationale", "Decision 2"],
  "blockers": ["Specific blocker with detail"],
  "discoveries": ["Non-obvious finding"],
  "open_threads": ["Unfinished subtask or mentioned TODO"]
}}

Respond with ONLY the JSON object. No explanation. No markdown fences."""


def get_git_branch(cwd: str) -> str:
    """Get current git branch, empty string on failure."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd, capture_output=True, text=True, timeout=3
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except Exception:
        return ""


def extract_tier2(heartbeat: dict, transcript: str) -> dict:
    """Use Ollama to compress transcript into structured buffer."""
    prompt = EXTRACTION_PROMPT.format(
        project=Path(heartbeat.get("project", "")).name,
        current_task=heartbeat.get("current_task", "unknown"),
        recent_actions=", ".join(heartbeat.get("recent_actions", [])),
        active_files=", ".join(
            Path(f).name for f in heartbeat.get("active_files", [])
        ),
        transcript_tail=transcript[-TRANSCRIPT_TAIL_SIZE:],
    )

    result = extract_json(prompt)
    if result:
        # Ensure all expected fields exist
        for key in ("task_state", "key_decisions", "blockers",
                     "discoveries", "open_threads"):
            if key not in result:
                result[key] = [] if key != "task_state" else ""
        return result

    # Fallback to heuristic if LLM fails
    return extract_heuristic(heartbeat, transcript)


def write_tail_buffer(
    session_id: str,
    heartbeat: dict,
    transcript: str,
    trigger: str,
    compact_n: int = 0,
) -> Optional[Path]:
    """Generate and write a tail buffer file. Returns path or None."""
    BUFFER_DIR.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    project = heartbeat.get("project", os.getcwd())
    project_name = Path(project).name
    transcript_len = len(transcript)

    # Phase 1: Write heuristic buffer immediately (fast fallback)
    heuristic = extract_heuristic(heartbeat, transcript)

    # Determine filename
    if trigger == "precompact":
        filename = f"{session_id}_compact_{compact_n}.json"
    else:
        filename = f"{session_id}.json"
    buffer_path = BUFFER_DIR / filename

    # Build environment block
    environment = {
        "branch": get_git_branch(project),
        "cwd": project,
    }

    def build_doc(extracted: dict, tier: int, elapsed_ms: int) -> dict:
        return {
            "$schema": "tail-buffer-v1",
            "session_id": session_id,
            "project": project,
            "project_name": project_name,
            "created_at": now.isoformat(),
            "trigger": trigger,
            "ttl_hours": BUFFER_TTL_HOURS,
            "buffer": {
                "task_state": extracted.get("task_state", ""),
                "key_decisions": extracted.get("key_decisions", []),
                "active_files": heartbeat.get("active_files", [])[:10],
                "blockers": extracted.get("blockers", []),
                "discoveries": extracted.get("discoveries", []),
                "open_threads": extracted.get("open_threads", []),
                "environment": environment,
            },
            "meta": {
                "transcript_length": transcript_len,
                "extraction_tier": tier,
                "extraction_model": OLLAMA_MODEL if tier == 2 else "none",
                "extraction_ms": elapsed_ms,
            },
        }

    # Write heuristic version first (instant, guarantees something on disk)
    doc = build_doc(heuristic, 1, 0)
    _write_atomic(buffer_path, doc)

    # Phase 2: Attempt LLM enhancement if transcript is long enough
    if transcript_len > TIER2_THRESHOLD:
        start_ms = _now_ms()
        enhanced = extract_tier2(heartbeat, transcript)
        elapsed = _now_ms() - start_ms
        doc = build_doc(enhanced, 2, elapsed)
        _write_atomic(buffer_path, doc)

    # Update symlinks
    _update_symlinks(buffer_path, project_name)

    return buffer_path


def _write_atomic(path: Path, data: dict) -> None:
    """Atomic JSON write via tmp + rename."""
    tmp = path.with_suffix(".json.tmp")
    try:
        tmp.write_text(json.dumps(data, indent=2))
        tmp.rename(path)
    except OSError as e:
        sys.stderr.write(f"[continuity] Write failed: {e}\n")
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


def _update_symlinks(buffer_path: Path, project_name: str) -> None:
    """Update _latest.json and _latest_{project}.json symlinks."""
    for name in ("_latest.json", f"_latest_{project_name}.json"):
        link = BUFFER_DIR / name
        try:
            link.unlink(missing_ok=True)
            link.symlink_to(buffer_path.name)
        except OSError:
            pass


def prune_buffers() -> None:
    """Remove old tail buffers beyond TTL or count limit."""
    if not BUFFER_DIR.exists():
        return

    buffers = []
    for f in BUFFER_DIR.glob("*.json"):
        if f.name.startswith("_"):
            continue  # skip symlinks
        if f.is_symlink():
            continue
        try:
            data = json.loads(f.read_text())
            created = datetime.fromisoformat(data["created_at"])
            buffers.append((f, created))
        except (json.JSONDecodeError, KeyError, ValueError):
            # Corrupt buffer, remove
            f.unlink(missing_ok=True)
            continue

    now = datetime.now(timezone.utc)

    # Remove expired buffers (older than 30 days)
    from datetime import timedelta
    cutoff = now - timedelta(days=30)
    active = []
    for f, created in buffers:
        if created < cutoff:
            f.unlink(missing_ok=True)
        else:
            active.append((f, created))

    # Enforce count limit (keep most recent)
    if len(active) > BUFFER_MAX_COUNT:
        active.sort(key=lambda x: x[1], reverse=True)
        for f, _ in active[BUFFER_MAX_COUNT:]:
            f.unlink(missing_ok=True)


def _now_ms() -> int:
    return int(time.monotonic() * 1000)
