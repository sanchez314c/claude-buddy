"""Configuration constants for claude-buddy-continuity."""

from pathlib import Path

# Base directories
BUDDY_DIR = Path.home() / ".claude-buddy"
CONTINUITY_DIR = BUDDY_DIR / "continuity"
BUFFER_DIR = CONTINUITY_DIR / "buffers"
DIGEST_DIR = CONTINUITY_DIR / "digest"
TONE_DIR = CONTINUITY_DIR / "tone"
HEARTBEAT_DIR = BUDDY_DIR / "heartbeats"

# Ensure dirs exist
for d in (BUFFER_DIR, DIGEST_DIR, TONE_DIR):
    d.mkdir(parents=True, exist_ok=True)

# Tail buffer
TIER2_THRESHOLD = 4000  # chars of transcript before using LLM
TRANSCRIPT_TAIL_SIZE = 8000  # last N chars sent to LLM
BUFFER_TTL_HOURS = 72  # max age before considered stale
BUFFER_MAX_COUNT = 50  # max buffers kept on disk
BUFFER_HOT_HOURS = 1  # full detail injection
BUFFER_WARM_HOURS = 24  # partial detail injection

# Rolling digest
DIGEST_FILE = DIGEST_DIR / "rolling-digest.json"
DIGEST_WINDOW_SECONDS = 6 * 3600  # 6 hours
DIGEST_MAX_ENTRIES = 20
DIGEST_TOKEN_BUDGET = 400  # tokens allocated to digest in injection
CHARS_PER_TOKEN = 4  # conservative estimate

# Tonal memory
TONAL_STATE_FILE = TONE_DIR / "tonal-state.json"
TONAL_TOKEN_BUDGET = 150  # tokens allocated to tone in injection

# Total injection budget
TOTAL_TOKEN_BUDGET = 800  # hard ceiling for all continuity context

# Ollama
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_TIMEOUT = 50  # seconds per request
