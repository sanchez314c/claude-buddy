"""Memory consolidation engine for claude-buddy-memory.

Before storing a new memory, checks for semantically similar existing entries.
Uses LLM to decide: MERGE, REPLACE, UPDATE, KEEP_SEPARATE, or SKIP.
Auto-replaces without LLM call if similarity >= 0.95.
"""

import json
import urllib.request
from typing import Optional

from .vector_store import VectorStore
from .utils import cosine_similarity

SIMILARITY_THRESHOLD = 0.65
AUTO_REPLACE_THRESHOLD = 0.95
MAX_CANDIDATES = 5

CONSOLIDATION_PROMPT = """Given a NEW memory and an EXISTING memory with similarity score {score:.2f}:

NEW: {new_text}

EXISTING: {existing_text}

Choose ONE action:
- MERGE: Combine both into a single, richer memory. Provide merged_text.
- REPLACE: New memory supersedes old. Keep new text.
- UPDATE: Existing memory needs minor update. Provide merged_text.
- KEEP_SEPARATE: Both are distinct enough to keep independently.
- SKIP: New memory is redundant, don't store it.

Respond with ONLY valid JSON:
{{"action": "MERGE|REPLACE|UPDATE|KEEP_SEPARATE|SKIP", "merged_text": "combined text if MERGE or UPDATE, empty string otherwise"}}"""


def call_ollama_for_decision(
    new_text: str, existing_text: str, score: float
) -> dict:
    """Ask local Ollama to make a consolidation decision."""
    prompt = CONSOLIDATION_PROMPT.format(
        score=score, new_text=new_text, existing_text=existing_text
    )

    payload = json.dumps(
        {
            "model": "llama3.2:3b",
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 200},
        }
    ).encode()

    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            response_text = data.get("response", "")
            # Extract JSON from response
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response_text[start:end])
    except Exception:
        pass

    return {"action": "KEEP_SEPARATE", "merged_text": ""}


def consolidate(
    store: VectorStore,
    new_text: str,
    entry_type: str = "fragment",
    scope: str = "global",
    tags: Optional[list[str]] = None,
    importance: float = 0.5,
) -> str:
    """Store a memory with consolidation against existing entries.

    Returns the ID of the stored/updated entry, or empty string if skipped.
    """
    # Search for similar existing entries
    candidates = store.search(
        query=new_text,
        top_k=MAX_CANDIDATES,
        min_score=SIMILARITY_THRESHOLD,
        entry_type=entry_type,
    )

    if not candidates:
        # No similar entries, store directly
        return store.store(new_text, entry_type, scope, tags, importance)

    # Check the best match
    best_entry, best_score = candidates[0]
    best_id = best_entry["id"]
    existing_text = best_entry["text"]

    # Auto-replace if near-identical
    if best_score >= AUTO_REPLACE_THRESHOLD:
        store.update_text(best_id, new_text)
        return best_id

    # Ask LLM for consolidation decision
    decision = call_ollama_for_decision(new_text, existing_text, best_score)
    action = decision.get("action", "KEEP_SEPARATE").upper()
    merged_text = decision.get("merged_text", "")

    if action == "MERGE" and merged_text:
        store.update_text(best_id, merged_text)
        return best_id
    elif action == "REPLACE":
        store.update_text(best_id, new_text)
        return best_id
    elif action == "UPDATE" and merged_text:
        store.update_text(best_id, merged_text)
        return best_id
    elif action == "SKIP":
        return ""
    else:
        # KEEP_SEPARATE or fallback
        return store.store(new_text, entry_type, scope, tags, importance)
