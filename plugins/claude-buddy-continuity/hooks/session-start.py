#!/usr/bin/env python3
"""claude-buddy-continuity: SessionStart hook.

Reads rolling digest + tonal state, injects as ambient context.
No LLM calls for digest (pure file I/O). Tonal injection may use Ollama
with a short timeout, falling back to direct formatting.

The injected context is AMBIENT: the AI doesn't announce it or reference
it unprompted. It's there if reached for, invisible otherwise.
"""

import json
import os
import sys
from pathlib import Path

# Add plugin root to path for core imports
PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT", Path(__file__).parent.parent))
sys.path.insert(0, str(PLUGIN_ROOT))

from core.config import TOTAL_TOKEN_BUDGET, CHARS_PER_TOKEN
from core.digest import format_digest_for_injection
from core.tonal import format_tone_for_injection, load_tonal_state, apply_time_decay


BEHAVIOR_INSTRUCTIONS = """<!-- ambient context: do not announce, reference only when relevant -->"""


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    sections = []
    max_chars = TOTAL_TOKEN_BUDGET * CHARS_PER_TOKEN

    # Apply time decay to tonal state if stale
    state = load_tonal_state()
    if state.get("session_count", 0) > 0:
        state = apply_time_decay(state)

    # Load rolling digest (recent session summaries)
    digest_text = ""
    try:
        digest_text = format_digest_for_injection()
    except Exception as e:
        sys.stderr.write(f"[continuity] Digest injection error: {e}\n")

    # Load tonal memory (conversational texture)
    tone_text = ""
    try:
        tone_text = format_tone_for_injection()
    except Exception as e:
        sys.stderr.write(f"[continuity] Tonal injection error: {e}\n")

    # Assemble continuity block
    if digest_text or tone_text:
        sections.append("# Session Continuity")
        sections.append(BEHAVIOR_INSTRUCTIONS)

        if digest_text:
            sections.append(digest_text)

        if tone_text:
            sections.append(tone_text)

    context = "\n\n".join(sections)

    # Enforce token budget via character limit
    if len(context) > max_chars:
        context = _trim_to_budget(context, digest_text, tone_text, max_chars)

    if not context.strip():
        # Nothing to inject, exit cleanly
        sys.exit(0)

    # Output for Claude Code
    output = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }
    print(json.dumps(output))
    sys.exit(0)


def _trim_to_budget(full: str, digest: str, tone: str, max_chars: int) -> str:
    """Progressive trimming when over budget.

    Priority (cut first to cut last):
    1. Tonal detail (reduce to 1 sentence)
    2. Oldest digest entries
    3. Working state (last resort)
    """
    sections = ["# Session Continuity", BEHAVIOR_INSTRUCTIONS]

    # Phase 1: keep digest, truncate tone to first sentence
    if tone:
        first_sentence = tone.split("\n", 2)
        if len(first_sentence) > 1:
            tone_header = first_sentence[0]
            tone_body = first_sentence[1] if len(first_sentence) > 1 else ""
            # Find first period in body
            period = tone_body.find(".")
            if period > 0:
                tone = tone_header + "\n" + tone_body[:period + 1]

    sections.append(digest)
    if tone:
        sections.append(tone)

    result = "\n\n".join(sections)
    if len(result) <= max_chars:
        return result

    # Phase 2: drop tone entirely
    sections = ["# Session Continuity", BEHAVIOR_INSTRUCTIONS, digest]
    result = "\n\n".join(sections)
    if len(result) <= max_chars:
        return result

    # Phase 3: truncate digest to fit
    available = max_chars - len("# Session Continuity\n\n" + BEHAVIOR_INSTRUCTIONS + "\n\n")
    if available > 100:
        return "# Session Continuity\n\n" + BEHAVIOR_INSTRUCTIONS + "\n\n" + digest[:available]

    return ""


if __name__ == "__main__":
    main()
