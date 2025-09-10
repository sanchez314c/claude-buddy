"""Self-contained vector store for claude-buddy-memory.

Stores memory entries as individual JSON files on disk.
In-memory index for fast cosine similarity search.
No external database dependencies.
"""

import json
from pathlib import Path
from typing import Optional

from .utils import cosine_similarity, generate_id, now_iso
from .embeddings import embed

BUDDY_DIR = Path.home() / ".claude-buddy"
ENTRIES_DIR = BUDDY_DIR / "memory" / "entries"


class VectorStore:
    """Disk-backed vector store with in-memory search index."""

    def __init__(self):
        self._entries: dict[str, dict] = {}
        self._loaded = False

    def _ensure_dir(self):
        ENTRIES_DIR.mkdir(parents=True, exist_ok=True)

    def _load(self):
        """Lazy-load all entries into memory on first access."""
        if self._loaded:
            return
        self._ensure_dir()
        for f in ENTRIES_DIR.glob("*.json"):
            try:
                entry = json.loads(f.read_text())
                self._entries[entry["id"]] = entry
            except (json.JSONDecodeError, KeyError, PermissionError):
                continue
        self._loaded = True

    def store(
        self,
        text: str,
        entry_type: str = "fragment",
        scope: str = "global",
        tags: Optional[list[str]] = None,
        importance: float = 0.5,
    ) -> str:
        """Store a new memory entry with embedding."""
        self._load()
        self._ensure_dir()

        entry_id = generate_id()
        embedding = embed(text)

        entry = {
            "id": entry_id,
            "text": text,
            "embedding": embedding,
            "metadata": {
                "type": entry_type,
                "scope": scope,
                "tags": tags or [],
                "importance": importance,
                "createdAt": now_iso(),
                "updatedAt": now_iso(),
            },
        }

        # Write to disk
        entry_path = ENTRIES_DIR / f"{entry_id}.json"
        entry_path.write_text(json.dumps(entry, indent=2))

        # Update in-memory index
        self._entries[entry_id] = entry

        return entry_id

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.72,
        entry_type: Optional[str] = None,
        scope: Optional[str] = None,
        exclude_type: Optional[str] = None,
    ) -> list[tuple[dict, float]]:
        """Search for similar entries by cosine similarity."""
        self._load()

        query_embedding = embed(query)
        if not query_embedding:
            return []

        results = []
        for entry in self._entries.values():
            # Filter by type
            meta = entry.get("metadata", {})
            if entry_type and meta.get("type") != entry_type:
                continue
            if exclude_type and meta.get("type") == exclude_type:
                continue
            if scope and meta.get("scope") != scope:
                continue

            entry_embedding = entry.get("embedding", [])
            if not entry_embedding:
                continue

            score = cosine_similarity(query_embedding, entry_embedding)
            if score >= min_score:
                results.append((entry, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def get(self, entry_id: str) -> Optional[dict]:
        """Get a specific entry by ID."""
        self._load()
        return self._entries.get(entry_id)

    def delete(self, entry_id: str) -> bool:
        """Delete an entry."""
        self._load()
        entry_path = ENTRIES_DIR / f"{entry_id}.json"
        if entry_path.exists():
            entry_path.unlink()
        removed = self._entries.pop(entry_id, None)
        return removed is not None

    def update_text(self, entry_id: str, new_text: str) -> bool:
        """Update an entry's text and re-embed."""
        self._load()
        entry = self._entries.get(entry_id)
        if not entry:
            return False

        entry["text"] = new_text
        entry["embedding"] = embed(new_text)
        entry["metadata"]["updatedAt"] = now_iso()

        entry_path = ENTRIES_DIR / f"{entry_id}.json"
        entry_path.write_text(json.dumps(entry, indent=2))

        return True

    def count(self) -> int:
        """Total number of entries."""
        self._load()
        return len(self._entries)

    def list_all(self, entry_type: Optional[str] = None) -> list[dict]:
        """List all entries, optionally filtered by type."""
        self._load()
        entries = list(self._entries.values())
        if entry_type:
            entries = [
                e for e in entries if e.get("metadata", {}).get("type") == entry_type
            ]
        entries.sort(
            key=lambda e: e.get("metadata", {}).get("createdAt", ""), reverse=True
        )
        return entries
