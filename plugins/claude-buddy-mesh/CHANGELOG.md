# claude-buddy-mesh Changelog

## 0.2.0 — 2026-04-10

### Added
- **Memory Keeper** (`hooks/memory_keeper.py`): GenAI scoring layer for mesh event ranking. Calls Z.AI GLM-5.1 (`https://api.z.ai/api/coding/paas/v4/chat/completions`) with thinking disabled to score candidate events 0-100 for relevance to the current work context.
- Disk-backed score cache at `~/.claude-buddy/keeper-cache/` with 10-minute TTL, keyed on SHA256 of candidates + prompt + task. Cold call ~5s, cached call ~70ms.
- `hooks/test_memory_keeper.py`: 19 unit tests covering empty inputs, missing API key, successful ranking, timeout/HTTP/parse errors, cache hit, score parsing (plain + fenced), order-independent cache key.
- UserPromptSubmit hook now widens candidate event window from 1h to 24h and routes through Memory Keeper. Injected context shows `[score:N]` tags and "Keeper-ranked" section header when active.
- `read_current_task()` helper: pulls current task description from own heartbeat for scoring context.

### Changed
- `hooks.json`: UserPromptSubmit timeout bumped from 5s to 10s to accommodate cold GLM calls.
- `memory_keeper.DEFAULT_TIMEOUT` = 8s (under hook budget with room for file I/O).

### Fails-open behavior
Memory Keeper returns `None` on any failure (missing `ZAI_API_KEY`, network error, timeout, malformed response) and UserPromptSubmit falls back to temporal top-10 over a 1-hour window. Existing sessions depending on the mesh see zero regression if the keeper is disabled or broken.
