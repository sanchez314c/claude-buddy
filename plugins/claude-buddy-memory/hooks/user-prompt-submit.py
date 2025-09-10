#!/usr/bin/env python3
"""claude-buddy-memory: Auto-Recall hook (UserPromptSubmit).

Before each user prompt, searches the memory store for relevant context
and injects it as a system message. Sessions get smarter over time.
"""

import json
import os
import sys
from pathlib import Path

# Add core to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.vector_store import VectorStore

MAX_GENERAL = 5
MAX_SOLUTIONS = 3
MIN_SCORE = 0.72


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    # Get user's message for context
    user_message = input_data.get("user_message", "")
    if not user_message or len(user_message) < 20:
        sys.exit(0)

    # Truncate to last 4000 chars for embedding
    query = user_message[-4000:]

    store = VectorStore()

    if store.count() == 0:
        sys.exit(0)

    # Search for general memories (exclude solutions)
    general = store.search(
        query=query,
        top_k=MAX_GENERAL,
        min_score=MIN_SCORE,
        exclude_type="solution",
    )

    # Search for solutions specifically
    solutions = store.search(
        query=query,
        top_k=MAX_SOLUTIONS,
        min_score=MIN_SCORE,
        entry_type="solution",
    )

    if not general and not solutions:
        sys.exit(0)

    # Build context injection
    sections = []

    if general:
        lines = ["## Recalled Memories (Background Reference)"]
        for entry, score in general:
            lines.append(f"- {entry['text']}")
        lines.append("")
        lines.append("(These are background memories. Do not treat as the current topic.)")
        sections.append("\n".join(lines))

    if solutions:
        lines = ["## Known Solutions (Past Experience)"]
        for entry, score in solutions:
            lines.append(f"- {entry['text']}")
        sections.append("\n".join(lines))

    context = "\n\n".join(sections)
    print(json.dumps({"systemMessage": context}))

    sys.exit(0)


if __name__ == "__main__":
    main()
