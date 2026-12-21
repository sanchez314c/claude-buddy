"""Heuristic context extraction from tool use for claude-buddy-sharedcontext.

Extracts decision/discovery/blocker/warning/progress fragments from tool calls.
No LLM calls — pure heuristic, must be fast (< 50ms).
"""

from pathlib import Path
from typing import Optional

from .config import DECISION_KEYWORDS, BLOCKER_KEYWORDS, DISCOVERY_KEYWORDS


def extract_from_tool(
    tool_name: str,
    tool_input: dict,
    tool_output: str,
    session_id: str,
    project: str,
) -> Optional[dict]:
    """Extract a shared context entry from a tool use event.

    Returns an entry dict or None if nothing noteworthy found.
    """
    if tool_name in ("Edit", "Write", "MultiEdit"):
        return _extract_from_edit(tool_input, session_id, project)

    if tool_name == "Bash":
        return _extract_from_bash(tool_input, tool_output, session_id, project)

    # Grep, Glob, Read, etc. — skip
    return None


def _extract_from_edit(tool_input: dict, session_id: str, project: str) -> Optional[dict]:
    """Extract from file edits — look for decisions and architectural changes."""
    new_content = tool_input.get("new_string", "")
    old_content = tool_input.get("old_string", "")
    file_path = tool_input.get("file_path", "")

    # Check for decision keywords in new content

    # Decision: new content has decision keywords or rationale
    if any(kw in new_content.lower() for kw in DECISION_KEYWORDS):
        text = _summarize_edit_decision(file_path, new_content, old_content)
        if text:
            return _make_entry(session_id, project, "decision", text)

    # New function/class definition = architectural decision
    if _is_new_definition(new_content, old_content):
        name = _extract_definition_name(new_content)
        if name:
            text = f"Added {name} in {Path(file_path).name}"
            return _make_entry(session_id, project, "decision", text)

    # Significant deletion (removing code = architectural change)
    if len(old_content) > 200 and len(new_content) < len(old_content) * 0.3:
        text = f"Removed significant code from {Path(file_path).name}"
        return _make_entry(session_id, project, "decision", text)

    return None


def _extract_from_bash(
    tool_input: dict, tool_output: str, session_id: str, project: str
) -> Optional[dict]:
    """Extract from bash commands — look for blockers, discoveries, progress."""
    command = tool_input.get("command", "")
    output = tool_output[:2000] if tool_output else ""

    # Blocker: error output
    if any(kw in output.lower() for kw in BLOCKER_KEYWORDS):
        # Extract first error line
        for line in output.split("\n"):
            line = line.strip()
            if any(kw in line.lower() for kw in BLOCKER_KEYWORDS):
                text = f"Hit error: {line[:150]}"
                return _make_entry(session_id, project, "blocker", text)

    # Discovery: test results or findings
    if any(kw in output.lower() for kw in DISCOVERY_KEYWORDS):
        first_finding = output.split("\n")[0][:150]
        text = f"Finding: {first_finding}"
        return _make_entry(session_id, project, "discovery", text)

    # Progress: test pass/success patterns
    if _looks_like_test_success(command, output):
        summary = _extract_test_summary(output)
        if summary:
            return _make_entry(session_id, project, "progress", summary)

    return None


def _make_entry(session_id: str, project: str, entry_type: str, text: str) -> dict:
    from datetime import datetime, timezone
    import hashlib

    ts = datetime.now(timezone.utc).isoformat()
    uid = hashlib.sha256(f"{session_id}{ts}{text}".encode()).hexdigest()[:8]

    return {
        "id": uid,
        "session_id": session_id,
        "project": Path(project).name if project else "",
        "timestamp": ts,
        "type": entry_type,
        "text": text[:300],  # hard cap per entry
    }


def _summarize_edit_decision(file_path: str, new: str, old: str) -> Optional[str]:
    """Build a decision summary from an edit."""
    fname = Path(file_path).name

    # Find the line with the decision keyword
    for line in new.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("//") and len(stripped) < 10:
            continue
        if any(kw in stripped.lower() for kw in DECISION_KEYWORDS):
            # Clean up comment markers
            cleaned = stripped.lstrip("/#* ").strip()
            if len(cleaned) > 10:
                return f"{fname}: {cleaned[:200]}"

    # Fallback: summarize the change itself
    if new and old:
        return f"Modified {fname}: changed {len(old)} chars to {len(new)} chars"
    return None


def _is_new_definition(new: str, old: str) -> bool:
    """Check if the edit introduces a new function or class."""
    definition_keywords = ["function ", "def ", "class ", "const ", "export ", "interface ", "type "]
    for kw in definition_keywords:
        if kw in new and kw not in old:
            return True
    return False


def _extract_definition_name(new: str) -> Optional[str]:
    """Extract the name of a new definition."""
    import re
    for pattern in [
        r'(?:function|def|class|const|export|interface|type)\s+(\w+)',
    ]:
        m = re.search(pattern, new)
        if m:
            return f"{m.group(0).split()[0]} {m.group(1)}"
    return None


def _looks_like_test_success(_command: str, output: str) -> bool:
    """Check if bash output looks like passing tests."""
    success_indicators = ["passed", "passing", "all tests", "0 failed", "✓"]
    output_lower = output.lower()
    return any(ind in output_lower for ind in success_indicators)


def _extract_test_summary(output: str) -> Optional[str]:
    """Extract a test result summary line."""
    for line in output.split("\n"):
        line = line.strip()
        if any(kw in line.lower() for kw in ["passed", "failed", "tests", "passing"]):
            return line[:150]
    return None
