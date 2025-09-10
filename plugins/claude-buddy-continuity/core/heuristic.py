"""Pure-Python heuristic summarizer — no LLM fallback for tail buffers."""

import re
from pathlib import Path
from typing import Optional


def extract_heuristic(heartbeat: dict, transcript: str = "") -> dict:
    """Build tail buffer content from heartbeat + basic transcript parsing.

    No LLM required. Fast fallback when Ollama is unavailable.
    """
    task = heartbeat.get("current_task", "")
    actions = heartbeat.get("recent_actions", [])
    warnings = heartbeat.get("warnings", [])
    discoveries = heartbeat.get("discoveries", [])

    # Build task_state from heartbeat
    if actions:
        status = "in-progress" if task else "idle"
        task_state = f"{task}. Last actions: {', '.join(actions[:3])}. Status: {status}."
    else:
        task_state = f"{task or 'No active task'}."

    # Try to extract key decisions and open threads from transcript
    key_decisions = []
    open_threads = []
    extra_discoveries = []

    if transcript:
        # Look for decision language
        for pattern in [
            r"(?:decided|choosing|going with|picked|settled on)\s+(.{20,100}?)(?:\.|$)",
            r"(?:decision|choice):\s*(.{20,100}?)(?:\.|$)",
        ]:
            matches = re.findall(pattern, transcript[-4000:], re.IGNORECASE)
            key_decisions.extend(m.strip() for m in matches[:3])

        # Look for TODO/open thread language
        for pattern in [
            r"(?:TODO|FIXME|still need to|haven't yet|left to do|remaining)[\s:]+(.{10,80}?)(?:\.|$)",
            r"(?:next up|after this|then we need)[\s:]+(.{10,80}?)(?:\.|$)",
        ]:
            matches = re.findall(pattern, transcript[-4000:], re.IGNORECASE)
            open_threads.extend(m.strip() for m in matches[:3])

        # Look for error/discovery patterns
        for pattern in [
            r"(?:found that|turns out|discovered|realized)\s+(.{20,100}?)(?:\.|$)",
            r"(?:the issue was|root cause|bug was)\s+(.{20,100}?)(?:\.|$)",
        ]:
            matches = re.findall(pattern, transcript[-4000:], re.IGNORECASE)
            extra_discoveries.extend(m.strip() for m in matches[:2])

    return {
        "task_state": task_state,
        "key_decisions": key_decisions[:3],
        "blockers": warnings,
        "discoveries": (discoveries + extra_discoveries)[:5],
        "open_threads": open_threads[:3],
    }
