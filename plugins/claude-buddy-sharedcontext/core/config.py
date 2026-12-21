"""Configuration constants for claude-buddy-sharedcontext."""

from pathlib import Path

# Base directories
BUDDY_DIR = Path.home() / ".claude-buddy"
SHARED_DIR = BUDDY_DIR / "sharedcontext"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"
SHARED_DIR.mkdir(parents=True, exist_ok=True)

# Thread file
THREAD_FILE = SHARED_DIR / "thread.json"

# Token budget (separate from continuity's 800)
MAX_TOKENS = 400
CHARS_PER_TOKEN = 4
MAX_CHARS = MAX_TOKENS * CHARS_PER_TOKEN

# Pruning
ENTRY_TTL_SECONDS = 1800  # 30 minutes
MAX_ENTRIES = 50
PRUNE_ON_WRITE = True

# File locking
LOCK_FILE = SHARED_DIR / "thread.json.lock"
LOCK_RETRIES = 3
LOCK_RETRY_DELAY = 0.05  # 50ms

# Entry type priorities (higher = kept longer during pruning)
TYPE_PRIORITY = {
    "blocker": 5,
    "decision": 4,
    "discovery": 3,
    "warning": 2,
    "progress": 1,
}

# Extraction keywords for heuristic detection
DECISION_KEYWORDS = [
    "because", "reason", "decided", "chose", "using",
    "instead of", "rather than", "switched to", "migrated to",
    "refactored to", "replaced with", "fixed by",
]
BLOCKER_KEYWORDS = [
    "error:", "failed", "cannot", "unable to", "does not exist",
    "permission denied", "timeout", "crashed",
]
DISCOVERY_KEYWORDS = [
    "found", "noticed", "discovered", "turns out", "actually",
    "unexpected", "surprising",
]
