# /api-stack - Universal API Provider Stack

Audit and update the target application's API provider stack to match the Universal Provider Stack specification.

## Instructions

You are implementing or updating the Universal API Provider Stack for this application. Follow the specification at `/home/user/RAID/Development/Projects/apis/universal-provider-stack.md` exactly.

### Step 1: Detect Tech Stack

Scan the project root for:
- `package.json` (Node.js/React/Next.js/Electron)
- `requirements.txt` / `pyproject.toml` / `setup.py` (Python)
- `go.mod` (Go)
- `Cargo.toml` (Rust)
- `index.html` without framework (Plain HTML/JS)

Identify the UI framework (React, Vue, Svelte, plain HTML, terminal, etc.) and the backend framework (Express, FastAPI, Flask, Django, Next.js API routes, etc.).

### Step 2: Audit Existing Provider Support

Search the codebase for:
- Existing provider configurations, API client files, model fetching logic
- Settings/config pages with API key inputs
- Hardcoded model lists (these must be replaced with dynamic fetching)
- Any provider-related env vars already referenced

Create a gap analysis: which of the 17 required providers are missing, which are present but incomplete, which are fully compliant.

### Step 3: Generate or Update Provider Files

Based on the tech stack detected, create or update the provider infrastructure files. Reference the specification for exact file paths and templates per stack type.

**All 17 providers must be present (alphabetical order):**
1. Anthropic (API)
2. Claude Max
3. DeepSeek
4. Groq
5. HuggingFace
6. META
7. Mistral
8. Moonshot
9. NVIDIA NIM
10. Ollama (Local)
11. OpenAI
12. OpenRouter
13. Perplexity
14. Pi.ai
15. Together.AI
16. xAI
17. Z.ai

**Z.ai (GLM) must be set as the default provider.**

### Step 4: Implement Key Resolution

Every provider must follow this resolution order:
1. App Settings override (user pasted key in UI)
2. Environment variable (auto-sourced from `~/.bashrc`)
3. Empty (provider shows as disabled/no key)

### Step 5: Settings UI

Create or update the Settings page to include:
- Default provider dropdown (Z.ai selected by default)
- Default model dropdown (dynamically populated)
- Provider cards for each of the 17 providers (alphabetical), each showing:
  - Enable/disable toggle
  - API key text input (masked, with Show/Clear buttons)
  - Base URL text input (pre-filled with default, editable)
  - Connection status indicator
  - Model count after successful connection

### Step 6: Dynamic Model Fetching

- Fetch models from each enabled provider's models endpoint
- Parse responses using provider-specific parsers (see spec for endpoints)
- Normalize to common model interface
- Sort alphabetically
- Cache for session, refresh on settings change
- Handle Ollama's NDJSON format separately from SSE providers
- NVIDIA NIM returns 188+ models via standard OpenAI `/v1/models` endpoint

### Step 7: Streaming Support

Implement both streaming parsers:
- **SSE parser** for all providers except Ollama
- **NDJSON parser** for Ollama
- **Anthropic message format** handler (different from OpenAI-compatible format)

### Step 8: Claude Max Support (BetterClaw Method)

The "Claude Max" provider entry must support the auth method we devised in BetterClaw:
- Provider type: `subscription` (distinct from API key providers)
- OAuth token from `claude setup-token` CLI command
- **Credential resolution order**: `CLAUDE_CODE_OAUTH_TOKEN` env var > in-memory cache > `~/.claude/.credentials.json` (`claudeAiOauth.accessToken`)
- Sent as `Authorization: Bearer` header (NOT `x-api-key`)
- Required headers: `anthropic-version: 2023-06-01` AND `anthropic-beta: oauth-2025-04-20`
- Endpoint must include `?beta=true` query parameter
- Token caching with expiry awareness
- Settings UI should show "OAuth Token" label (not "API Key") and display credential source
- Reference implementation: `/home/user/RAID/Development/Projects/portfolio/00-ACTIVE/betterclaw/packages/model-router/src/llm-client.ts`

### Step 9: Validate

After implementation:
- Verify all 17 providers appear in Settings (alphabetical)
- Verify Z.ai is default
- Verify env vars auto-populate when available
- Verify paste-to-override works
- Verify dynamic model fetching works for at least one provider
- Verify streaming works for at least one provider
- Update the project's `changelog.md` with what was added/changed

### Reference

Full specification: `/home/user/RAID/Development/Projects/apis/universal-provider-stack.md`
Provider recon dossiers: `/home/user/RAID/Development/Projects/apis/*/`
Env var inventory: `~/.bashrc` (search for `_API_KEY`, `_BASE_URL`, `_ENDPOINT`)
