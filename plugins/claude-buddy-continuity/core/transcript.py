"""JSONL transcript parser for claude-buddy-continuity."""

import json
import sys
from pathlib import Path
from typing import Optional


def parse_transcript(transcript_path: str) -> str:
    """Parse a Claude Code JSONL transcript file into readable text.

    Returns the conversation as a string with role prefixes.
    Handles corrupt lines gracefully.
    """
    path = Path(transcript_path)
    if not path.exists():
        return ""

    lines = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    role = entry.get("role", "unknown")
                    content = ""

                    # Handle different content formats
                    if isinstance(entry.get("content"), str):
                        content = entry["content"]
                    elif isinstance(entry.get("content"), list):
                        # Content blocks (text, tool_use, tool_result)
                        parts = []
                        for block in entry["content"]:
                            if isinstance(block, str):
                                parts.append(block)
                            elif isinstance(block, dict):
                                if block.get("type") == "text":
                                    parts.append(block.get("text", ""))
                                elif block.get("type") == "tool_use":
                                    tool = block.get("name", "unknown")
                                    parts.append(f"[Tool: {tool}]")
                                elif block.get("type") == "tool_result":
                                    parts.append("[Tool result]")
                        content = " ".join(parts)

                    if content.strip():
                        lines.append(f"{role}: {content.strip()}")
                except json.JSONDecodeError:
                    continue
    except (PermissionError, OSError) as e:
        sys.stderr.write(f"[continuity] Transcript read error: {e}\n")
        return ""

    return "\n".join(lines)


def get_transcript_tail(transcript_path: str, max_chars: int = 8000) -> str:
    """Get the last max_chars of parsed transcript."""
    full = parse_transcript(transcript_path)
    if len(full) <= max_chars:
        return full
    return full[-max_chars:]


def get_transcript_from_input(input_data: dict) -> tuple[str, Optional[str]]:
    """Extract transcript text from hook input data.

    Returns (transcript_text, transcript_path).
    Handles both 'transcript' (direct text) and 'transcript_path' (file path).
    """
    # Try transcript_path first (correct field name per hook spec)
    path = input_data.get("transcript_path", "")
    if path and Path(path).exists():
        return parse_transcript(path), path

    # Fall back to transcript field (some hooks pass text directly)
    text = input_data.get("transcript", "")
    if text:
        return text, None

    return "", None
