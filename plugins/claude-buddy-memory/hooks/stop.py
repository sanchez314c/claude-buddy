#!/usr/bin/env python3
"""claude-buddy-memory: Auto-Memorize hook (Stop).

After a session ends, extracts knowledge fragments and problem/solution pairs
from the conversation and stores them with consolidation.
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.vector_store import VectorStore
from core.consolidation import consolidate

EXTRACT_PROMPT = """Analyze this conversation excerpt and extract discrete knowledge items.

CONVERSATION:
{conversation}

Extract TWO types of items:

FRAGMENTS: Discrete facts (preferences, config details, technical patterns, file paths, API names, environment details). Max 10.

SOLUTIONS: Problem/solution pairs where something was successfully fixed. Format: "Problem: X. Solution: Y." Max 5.

Respond with ONLY valid JSON:
{{"fragments": ["fact1", "fact2"], "solutions": ["Problem: X. Solution: Y."]}}

If nothing worth extracting, respond: {{"fragments": [], "solutions": []}}"""


def extract_via_ollama(conversation: str) -> dict:
    """Call Ollama to extract memories from conversation."""
    prompt = EXTRACT_PROMPT.format(conversation=conversation[-6000:])

    payload = json.dumps(
        {
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 500},
        }
    ).encode()

    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
            response_text = data.get("response", "")
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response_text[start:end])
    except Exception:
        pass

    return {"fragments": [], "solutions": []}


def main():
    try:
        input_data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        input_data = {}

    # Get conversation text
    conversation = input_data.get("transcript", "")
    if not conversation or len(conversation) < 100:
        sys.exit(0)

    # Extract memories
    extracted = extract_via_ollama(conversation)

    store = VectorStore()

    # Store fragments with consolidation
    fragments = extracted.get("fragments", [])
    for fragment in fragments[:10]:
        if len(fragment) > 10:
            consolidate(store, fragment, entry_type="fragment")

    # Store solutions with consolidation
    solutions = extracted.get("solutions", [])
    for solution in solutions[:5]:
        if len(solution) > 20:
            consolidate(store, solution, entry_type="solution")

    sys.exit(0)


if __name__ == "__main__":
    main()
