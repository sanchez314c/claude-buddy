---
description: "API Reconnaissance & Exploitation Toolkit — Full-spectrum authenticated endpoint sweep. Every path, every method, every hidden corner."
hint: "<base_url> [--phase N] [--budget $X]"
allowed_tools:
  - Glob
  - Grep
  - Read
  - Write
  - Edit
  - Bash
  - Task
  - WebSearch
  - WebFetch
model_invocable: false
---

# API RECONNAISSANCE & EXPLOITATION TOOLKIT

**MASTER CONTROL — RED TEAM DIVISION ACTIVATED.**

Full-spectrum authenticated endpoint sweep — every path, every method, every hidden corner. Transforms raw API access into comprehensive intelligence dossiers through aggressive probing, error forensics, specification extraction, differential analysis, parameter fuzzing, and infrastructure OSINT.

**Authorization context**: Non-destructive reconnaissance on the user's own API account. All techniques are read-only probing — no data modification, no brute forcing, no DoS.

**Target**: $ARGUMENTS (if empty, ask the user which API to probe)

---

## ARGUMENT PARSING

Parse arguments:
- First arg = base URL (e.g., `https://api.anthropic.com`)
- `--phase N` = run only phase N (1-7)
- `--budget $X` = hard stop at $X estimated cost (default: $0.50)
- No args = ask user for target URL and auth credentials

---

## DEFAULT EXECUTION: AGGRESSIVE PARALLEL MODE

Unless `--phase N` specified, launch ALL discovery simultaneously:

```
┌─────────────────────────────────────────────────────────────────┐
│                     PHASE 0: PREP (main thread)                 │
│  Identify target, auth, budget, create recon dir                │
└─────────────┬───────────────────┬───────────────────┬───────────┘
              │                   │                   │
    ┌─────────▼─────────┐ ┌──────▼──────────┐ ┌──────▼──────────┐
    │ SUB-AGENT 1       │ │ SUB-AGENT 2     │ │ SUB-AGENT 3     │
    │ Endpoint Discovery│ │ Infrastructure  │ │ Security        │
    │ + Model Enum      │ │ OSINT           │ │ Assessment      │
    │ (Phase 1+2)       │ │ (Phase 5)       │ │ (Phase 4)       │
    └─────────┬─────────┘ └──────┬──────────┘ └──────┬──────────┘
              │                   │                   │
    ┌─────────▼───────────────────▼───────────────────▼───────────┐
    │              MAIN THREAD: MERGE RESULTS                     │
    │  Feature Extraction (Phase 3) → Pricing (Phase 6)           │
    │  → Final Dossier (Phase 7)                                  │
    └─────────────────────────────────────────────────────────────┘
```

**Launch sub-agents simultaneously. Do NOT wait for one to finish before starting another.**

---

## PHASE 0: PREPARATION & CONTEXT GATHERING

Before touching any endpoint:

### 0.1 — Identify the Target

Determine from args or ask the user:
- **Base URL** — The API's root (e.g., `https://api.anthropic.com`, `https://api.x.ai`)
- **Authentication** — API key, Bearer token, OAuth, session cookies
- **Key location** — Environment variable name, `.env` file, or inline
- **Authorization scope** — Free tier, paid, enterprise
- **Known documentation** — Official docs URL, SDK repos

### 0.2 — Environment Setup

```bash
# Locate the API key
env | grep -i '_API_KEY\|_KEY=' | sed 's/=.*/=<redacted>/' 2>/dev/null | head -15

# Create working directory for artifacts
DOMAIN=$(echo "$BASE_URL" | sed 's|https://||;s|/.*||')
RECON_DIR="$HOME/Desktop/Projects/apis/${DOMAIN}-recon-$(date +%Y%m%d)"
mkdir -p "$RECON_DIR/raw" "$RECON_DIR/specs" "$RECON_DIR/osint" "$RECON_DIR/media"
```

### 0.3 — Establish Baseline

- Record current account balance/credits if accessible
- Note rate limit status
- Log start time

**CRITICAL RULE**: Warn the user before executing any call that might incur significant cost (search tools, code execution, image/video generation). Get explicit approval for expensive operations.

---

## PHASE 1: ENDPOINT DISCOVERY — FULL SPECTRUM SWEEP

Systematic, exhaustive mapping of the entire API surface. Leave no path unprobed.

### 1.1 — API Version Sweep

Before probing paths, determine which API versions exist:

```bash
for version in "/v1" "/v2" "/v3" "/v4" "/v1beta" "/v1beta1" "/v1beta2" "/v1alpha" \
  "/v2beta" "/beta" "/alpha" "/preview" "/stable" "/latest" "/api/v1" "/api/v2" \
  "/api" ""; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $API_KEY" \
    -H "x-api-key: $API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    "$BASE_URL$version/models" 2>/dev/null)
  [ "$STATUS" != "404" ] && [ "$STATUS" != "000" ] && echo "$STATUS $version/models"
done
```

For each live version prefix, run ALL subsequent sweeps against that version. If multiple versions respond, sweep ALL of them — version differences reveal deprecated, experimental, and gated endpoints.

### 1.2 — Mega GET Sweep

Probe EVERY known REST API path pattern. Run this against each live version prefix:

```bash
ENDPOINTS_GET=(
  # ── Core AI/ML ──
  "/models" "/models/list" "/model" "/model/list"
  "/language-models" "/embedding-models" "/image-generation-models"
  "/video-generation-models" "/audio-models" "/moderation-models"
  "/reasoning-models"

  # ── Completions & Inference ──
  "/chat/completions" "/completions" "/responses" "/messages"
  "/complete" "/generate" "/predict" "/infer"

  # ── Embeddings ──
  "/embeddings" "/embed" "/vectors" "/encode"

  # ── Audio ──
  "/audio" "/audio/speech" "/audio/transcriptions" "/audio/translations"
  "/audio/models" "/audio/voices" "/speech" "/tts" "/stt"
  "/text-to-speech" "/speech-to-text"

  # ── Images ──
  "/images" "/images/generations" "/images/edits" "/images/variations"
  "/image/generate" "/image/edit" "/image/upscale" "/image/describe"

  # ── Video ──
  "/videos" "/videos/generations" "/videos/edits"
  "/video/generate" "/video/status"

  # ── Files & Storage ──
  "/files" "/uploads" "/documents" "/blobs" "/artifacts"

  # ── Assistants & Agents ──
  "/assistants" "/agents" "/threads" "/threads/runs"
  "/runs" "/steps" "/sessions"

  # ── Vector & Knowledge ──
  "/vector_stores" "/collections" "/knowledge" "/knowledge_bases"
  "/documents/search" "/search" "/retrieval"

  # ── Fine-tuning ──
  "/fine_tuning" "/fine_tuning/jobs" "/fine-tuning" "/fine-tuning/jobs"
  "/training" "/training/jobs" "/finetune" "/finetunes"

  # ── Batches & Async ──
  "/batches" "/batch" "/jobs" "/tasks" "/queue"
  "/chat/deferred-completion" "/deferred" "/async"

  # ── Tokenization ──
  "/tokenize" "/tokenize-text" "/detokenize" "/tokenizer"
  "/count_tokens" "/token_count" "/tokens"

  # ── Moderation & Safety ──
  "/moderations" "/moderation" "/safety" "/content-filter"
  "/guardrails" "/classifiers" "/evaluate"

  # ── Realtime & Streaming ──
  "/realtime" "/realtime/sessions" "/realtime/transcribe"
  "/ws" "/websocket" "/stream" "/events" "/sse"

  # ── Account & Billing ──
  "/organization" "/organizations" "/org" "/account" "/profile" "/me" "/whoami"
  "/api-key" "/api-keys" "/keys" "/tokens/usage"
  "/usage" "/usage/daily" "/usage/monthly" "/usage/costs"
  "/billing" "/billing/subscription" "/billing/invoices" "/billing/credits"
  "/credits" "/balance" "/quota" "/limits" "/rate_limits"
  "/subscriptions" "/plans" "/pricing" "/costs"
  "/dashboard" "/dashboard/billing" "/dashboard/usage"

  # ── Admin & Config ──
  "/settings" "/config" "/configuration" "/preferences"
  "/users" "/members" "/teams" "/workspaces" "/projects"
  "/invites" "/roles" "/permissions" "/policies"
  "/audit" "/audit-log" "/logs" "/activity"

  # ── Infrastructure & Health ──
  "/health" "/healthz" "/ready" "/readyz" "/live" "/livez"
  "/status" "/ping" "/version" "/info" "/about"
  "/metrics" "/prometheus" "/stats" "/telemetry"
  "/debug" "/debug/pprof" "/debug/vars" "/internal"
  "/_internal" "/__internal" "/.internal"

  # ── Documentation & Specs ──
  "/docs" "/swagger" "/swagger.json" "/swagger.yaml"
  "/openapi.json" "/openapi.yaml" "/openapi"
  "/api-docs" "/api-docs/openapi.json" "/api-docs/swagger.json"
  "/.well-known/openapi.json" "/.well-known/ai-plugin.json"
  "/.well-known/security.txt" "/robots.txt" "/sitemap.xml"
  "/spec" "/schema" "/graphql" "/graphql/schema" "/graphql/introspection"
  "/redoc" "/rapidoc" "/scalar"

  # ── Webhooks & Events ──
  "/webhooks" "/hooks" "/callbacks" "/events" "/notifications"
  "/subscriptions/events"

  # ── Marketplace & Plugins ──
  "/plugins" "/extensions" "/integrations" "/marketplace"
  "/tools" "/functions" "/connectors"

  # ── Caching ──
  "/cache" "/caches" "/cached" "/prompt-cache" "/context-cache"

  # ── Evaluation & Testing ──
  "/evals" "/evaluations" "/benchmarks" "/playground"
  "/sandbox" "/test" "/echo"
)

for endpoint in "${ENDPOINTS_GET[@]}"; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $API_KEY" \
    -H "x-api-key: $API_KEY" \
    "$BASE_URL$VERSION$endpoint" 2>/dev/null)
  [ "$STATUS" != "404" ] && echo "$STATUS GET $VERSION$endpoint"
done
```

**Save EVERY non-404 response body** to `$RECON_DIR/raw/`.

### 1.3 — Mega POST Sweep

For every endpoint that returned 405 on GET, AND all known POST-only paths:

```bash
ENDPOINTS_POST=(
  # ── Inference ──
  "/chat/completions" "/completions" "/responses" "/messages" "/complete"
  "/generate" "/predict" "/infer" "/embeddings" "/embed"

  # ── Audio ──
  "/audio/speech" "/audio/transcriptions" "/audio/translations"
  "/text-to-speech" "/speech-to-text"

  # ── Images ──
  "/images/generations" "/images/edits" "/images/variations"
  "/image/generate" "/image/edit" "/image/upscale"

  # ── Video ──
  "/videos/generations" "/videos/edits" "/video/generate"

  # ── Tokenization ──
  "/tokenize" "/tokenize-text" "/detokenize" "/count_tokens"

  # ── Moderation ──
  "/moderations" "/moderation" "/safety/evaluate" "/content-filter"

  # ── Search & Retrieval ──
  "/documents/search" "/search" "/retrieval/query"

  # ── Files ──
  "/files" "/uploads"

  # ── Fine-tuning ──
  "/fine_tuning/jobs" "/fine-tuning/jobs" "/finetunes"

  # ── Batches ──
  "/batches" "/batch" "/chat/deferred-completion"

  # ── Assistants ──
  "/assistants" "/threads" "/threads/runs" "/runs"

  # ── Realtime ──
  "/realtime/sessions" "/realtime/transcribe"
)

for endpoint in "${ENDPOINTS_POST[@]}"; do
  RESPONSE=$(curl -s -w "\nHTTP_%{http_code}" \
    -X POST \
    -H "Authorization: Bearer $API_KEY" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/json" \
    -H "anthropic-version: 2023-06-01" \
    -d '{}' "$BASE_URL$VERSION$endpoint" 2>/dev/null)
  HTTP_CODE=$(echo "$RESPONSE" | grep "^HTTP_" | sed 's/HTTP_//')
  BODY=$(echo "$RESPONSE" | grep -v "^HTTP_" | head -c 500)
  [ "$HTTP_CODE" != "404" ] && echo "=== $HTTP_CODE POST $VERSION$endpoint ===" && echo "$BODY"
done
```

**Key technique**: Empty POST bodies trigger validation errors that reveal expected schemas, parameter names, model names, and enum values.

### 1.4 — HTTP Method Permutation

For EVERY endpoint that responded non-404, test ALL HTTP methods:

```bash
for method in GET POST PUT PATCH DELETE OPTIONS HEAD; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -X "$method" \
    -H "Authorization: Bearer $API_KEY" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/json" \
    "$BASE_URL$ENDPOINT" 2>/dev/null)
  echo "$STATUS $method $ENDPOINT"
done
```

405 "Method Not Allowed" responses often include an `Allow` header listing all valid methods — extract it:

```bash
curl -s -I -X OPTIONS -H "Authorization: Bearer $API_KEY" \
  "$BASE_URL$ENDPOINT" 2>&1 | grep -i "^allow:"
```

### 1.5 — Recursive Sub-path Discovery

When a path responds non-404, **automatically probe child paths**. Example: `/v1/audio` returns 200 → probe:
- `/v1/audio/speech`
- `/v1/audio/transcriptions`
- `/v1/audio/translations`
- `/v1/audio/voices`
- `/v1/audio/models`

Build a sub-path wordlist dynamically from discovered endpoint patterns.

### 1.6 — Specification Extraction

Check for exposed API specs — these are goldmines:

```bash
for path in \
  "/docs" "/docs/" "/redoc" "/scalar" "/swagger-ui" \
  "/swagger.json" "/swagger.yaml" "/swagger/v1/swagger.json" \
  "/openapi.json" "/openapi.yaml" "/openapi/v1.json" "/openapi/v2.json" \
  "/api-docs" "/api-docs/openapi.json" "/api-docs/swagger.json" \
  "/.well-known/openapi.json" "/.well-known/ai-plugin.json" \
  "/v1/openapi.json" "/v2/openapi.json" \
  "/spec" "/spec.json" "/spec.yaml" "/schema" "/schema.json" \
  "/graphql" "/graphql/schema" "/graphql?query={__schema{types{name}}}" \
  "/proto" "/grpc/reflection"; do

  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $API_KEY" "$BASE_URL$path" 2>/dev/null)
  [ "$STATUS" != "404" ] && echo "$STATUS $path"
done
```

If found, download and deep-analyze:
1. Save it: `curl -s "$BASE_URL/<spec_path>" > "$RECON_DIR/specs/openapi-spec.json"`
2. Extract ALL endpoint paths: `jq '.paths | keys[]'`
3. Extract ALL schema definitions: `jq '.components.schemas | keys[]'`
4. Extract ALL operation IDs: `jq '.paths[][].operationId'`
5. Extract ALL enum values: `jq '.. | .enum? // empty'`
6. Cross-reference: **Probe every path in the spec**, including ones NOT in public docs
7. Diff spec endpoints vs discovered endpoints — find orphaned/hidden routes

### 1.7 — Proto-Guided Discovery (gRPC APIs)

Search GitHub for the org's protobuf definitions:
- `site:github.com <org_name> proto`
- `site:github.com <org_name> grpc`
- `site:github.com <org_name> .proto`
- Check `github.com/<org>/<org>-proto` repos
- Check `github.com/<org>/<org>-api` repos
- Check `buf.build/<org>` for Buf Schema Registry

Proto files reveal:
- Every gRPC method (maps to REST endpoints)
- Complete request/response schemas
- All valid enum values for parameters
- Internal microservice boundaries
- Debug output structures
- Billing/pricing unit definitions

### 1.8 — Auth Header Permutation

Test all common authentication patterns to discover which ones work:

```bash
# Bearer token
curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $API_KEY" "$BASE_URL/v1/models"
# x-api-key header (Anthropic style)
curl -s -o /dev/null -w "%{http_code}" -H "x-api-key: $API_KEY" "$BASE_URL/v1/models"
# Basic auth
curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Basic $(echo -n ":$API_KEY" | base64)" "$BASE_URL/v1/models"
# Query parameter
curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/v1/models?api_key=$API_KEY"
curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/v1/models?key=$API_KEY"
# No auth at all
curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/v1/models"
```

Each working auth method is an additional attack surface. Multiple working methods = potential bypass vectors.

**Response code interpretation:**

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Active endpoint | Extract full response body + headers |
| 201 | Created (POST worked) | Document — write-capable endpoint |
| 301/302 | Redirect | Follow — reveals internal routing |
| 400 | Bad Request | Extract error — reveals expected schema |
| 401 | Auth required (wrong method) | Try alternative auth headers |
| 403 | Exists but access denied | Note — gated feature, try different auth |
| 404 | Not found | Skip |
| 405 | Method Not Allowed | Endpoint EXISTS — try other HTTP methods |
| 409 | Conflict | Endpoint exists — resource state issue |
| 413 | Payload Too Large | Note size limits |
| 415 | Unsupported Media Type | Try different Content-Type |
| 422 | Validation error | Endpoint exists — extract error schema |
| 429 | Rate limited | Endpoint exists and is active |
| 500 | Internal error | Potential vulnerability — document |
| 501 | Not Implemented | Endpoint registered but not built |
| 502/503 | Gateway/Unavailable | Backend exists but failing |

---

## PHASE 2: MODEL ENUMERATION

### 2.1 — List All Public Models

```bash
# Try multiple model list endpoints
for ep in "/v1/models" "/v1/language-models" "/v1/embedding-models" \
  "/v1/image-generation-models" "/v1/audio-models" "/v1/models/list" \
  "/models" "/v2/models"; do
  curl -s -H "Authorization: Bearer $API_KEY" -H "x-api-key: $API_KEY" \
    "$BASE_URL$ep" > "$RECON_DIR/raw/models-$(echo $ep | tr '/' '-').json" 2>/dev/null
done

# Parse and display
cat "$RECON_DIR/raw/models-*.json" | python3 -c "
import sys,json
for line in sys.stdin:
    try:
        d=json.loads(line)
        for m in d.get('data', d.get('models', [])):
            mid = m.get('id', m.get('name', m.get('model', '?')))
            created = m.get('created', m.get('created_at', '?'))
            owner = m.get('owned_by', m.get('owner', '?'))
            print(f'{mid:50s} created={created} owner={owner}')
    except: pass
" 2>/dev/null
```

### 2.2 — Error Forensics for Gated/Unreleased Models

**THE critical technique.** Different error shapes reveal different internal states.

Dynamically generate candidate model names from the discovered public models. For EACH public model, generate and test:

**Version permutation**:
- If `claude-3-opus` exists → try `claude-4-opus`, `claude-3.5-opus`, `claude-3-opus-v2`, `claude-3-opus-latest`
- If `grok-2` exists → try `grok-3`, `grok-2.5`, `grok-2-mini`, `grok-2-1212`

**Suffix permutation** (test ALL of these for each base name):
```
-latest -stable -preview -beta -alpha -experimental -canary -nightly
-fast -turbo -mini -nano -micro -small -medium -large -xl -xxl
-pro -ultra -max -plus -lite -free
-reasoning -non-reasoning -thinking -code -chat -instruct -base
-agent -multi-agent -agentic -tool-use
-vision -multimodal -audio -image -video -omni
-long -32k -128k -200k -1m
-safety -moderation
-MMDD -YYYYMMDD (current month +/- 3 months)
```

```bash
for model in <candidates>; do
  RESPONSE=$(curl -s -w "\nHTTP_%{http_code}" \
    -X POST -H "Authorization: Bearer $API_KEY" \
    -H "x-api-key: $API_KEY" \
    -H "Content-Type: application/json" \
    -H "anthropic-version: 2023-06-01" \
    -d "{\"model\":\"$model\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}],\"max_tokens\":1}" \
    "$BASE_URL/v1/chat/completions")
  HTTP_CODE=$(echo "$RESPONSE" | grep "^HTTP_" | sed 's/HTTP_//')
  ERROR=$(echo "$RESPONSE" | grep -v "^HTTP_" | head -c 300)
  echo "$HTTP_CODE | $model | $ERROR"
done
```

**Also test against Anthropic Messages format** if that endpoint is live:
```bash
curl -s -X POST -H "x-api-key: $API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"$model\",\"messages\":[{\"role\":\"user\",\"content\":\"test\"}],\"max_tokens\":1}" \
  "$BASE_URL/v1/messages"
```

**Error Classification Matrix:**

| Error Pattern | Internal State | Confidence |
|---------------|---------------|------------|
| 400 "Model not found: X" / "model: X is not available" | Model genuinely doesn't exist | HIGH |
| 404 "does not exist OR team doesn't have access" | Model EXISTS, access-gated | HIGH |
| 400 with empty response body | Model recognized, different restriction | MEDIUM |
| 200 with response | Model is live and accessible | CONFIRMED |
| 503 "temporarily unavailable" / "overloaded" | Model exists but offline | HIGH |
| 403 "permission denied" / "not authorized" | Model exists, tier-gated | HIGH |
| 400 "model is deprecated" | Model existed, end-of-life | HIGH |
| Different error MESSAGE for same error CODE | Internal routing differs = model recognized | HIGH |

### 2.3 — Alias Resolution

Test if aliases resolve to the same underlying model by comparing `system_fingerprint`, `model` field in response, and token counts:

```bash
for alias in "<base>-latest" "<base>-fast" "<base>-beta" "<base>-preview" \
  "<base>-<date>" "<base>-v2"; do
  curl -s -X POST -H "Authorization: Bearer $API_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"model\":\"$alias\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" \
    "$BASE_URL/v1/chat/completions" | python3 -c "
import sys,json
d=json.load(sys.stdin)
print(f'$alias -> model={d.get(\"model\",\"?\")} fp={d.get(\"system_fingerprint\",\"?\")} usage={d.get(\"usage\",{})}')
" 2>/dev/null
done
```

If two aliases share the same `system_fingerprint`, they're the same model.

### 2.4 — Detailed Model Metadata

For each discovered model endpoint (`/v1/language-models`, `/v1/models/<id>`, etc.), extract:
- Pricing per token (input/output/cached/reasoning)
- Rate limits (RPM, TPM, RPD)
- Modalities (text, image, audio, video, tool_use)
- Aliases and deprecation dates
- Creation dates and fingerprints
- Context window sizes
- Supported parameters
- Capability flags

---

## PHASE 3: FEATURE EXTRACTION

### 3.1 — Parameter Fuzzing (The Skeleton Key)

**THE most powerful technique.** Send intentionally INVALID values for known parameters to force the API to enumerate valid options:

```bash
# Invalid tool type → API lists all valid types
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","input":"test","tools":[{"type":"INVALID_PROBE"}]}' \
  "$BASE_URL/v1/responses"

# Invalid response_format → reveals valid formats
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"response_format":{"type":"INVALID"}}' \
  "$BASE_URL/v1/chat/completions"

# Invalid role → reveals valid roles
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"INVALID","content":"hi"}]}' \
  "$BASE_URL/v1/chat/completions"

# Invalid include field → reveals valid include options
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","input":"test","include":["INVALID_PROBE"]}' \
  "$BASE_URL/v1/responses"

# Invalid modality → reveals supported modalities
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"modalities":["INVALID"]}' \
  "$BASE_URL/v1/chat/completions"

# Unknown parameter → reveals if strict schema validation exists
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"secret_parameter":true,"thinking":true,"reasoning_effort":"high","max_tokens":1}' \
  "$BASE_URL/v1/chat/completions"
```

Error messages from parameter fuzzing reveal:
- All valid tool types (function, web_search, code_execution, mcp, file_search, etc.)
- All valid response formats (json_object, json_schema, text, etc.)
- All valid include fields (reasoning, reasoning.encrypted_content, etc.)
- Hidden parameters the API accepts silently
- Schema validation strictness (lax = accepts unknown keys, strict = rejects them)

### 3.2 — Streaming

```bash
curl -s -N -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"count to 3"}],"stream":true,"max_tokens":50}' \
  "$BASE_URL/v1/chat/completions" | head -30
```

Check stream event types: `data:`, `event:`, custom SSE event names.

### 3.3 — Structured Output (JSON mode)

```bash
# json_object mode
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"List 3 colors as JSON"}],"response_format":{"type":"json_object"},"max_tokens":100}' \
  "$BASE_URL/v1/chat/completions"

# json_schema mode (stricter)
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"List 3 colors"}],"response_format":{"type":"json_schema","json_schema":{"name":"colors","schema":{"type":"object","properties":{"colors":{"type":"array","items":{"type":"string"}}}}}},"max_tokens":100}' \
  "$BASE_URL/v1/chat/completions"
```

### 3.4 — Log Probabilities & Special Tokens

```bash
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"logprobs":true,"top_logprobs":5,"max_tokens":5}' \
  "$BASE_URL/v1/chat/completions"
```

Logprobs reveal special tokens in the tokenizer.

### 3.5 — Vision / Multimodal Probing

Test image input on each model (use a tiny 1x1 base64 PNG to minimize cost):

```bash
TINY_PNG="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"<model>\",\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"text\",\"text\":\"describe\"},{\"type\":\"image_url\",\"image_url\":{\"url\":\"data:image/png;base64,$TINY_PNG\"}}]}],\"max_tokens\":10}" \
  "$BASE_URL/v1/chat/completions"
```

200 = multimodal. Error message reveals whether the model explicitly rejects images vs doesn't understand the format.

### 3.6 — Audio Input/Output

```bash
# Audio speech generation
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"tts-1","input":"test","voice":"alloy"}' \
  "$BASE_URL/v1/audio/speech" -o /dev/null -w "%{http_code}"

# Audio transcription (empty file probe)
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -F "file=@/dev/null" -F "model=whisper-1" \
  "$BASE_URL/v1/audio/transcriptions" 2>/dev/null | head -c 500
```

### 3.7 — Conversation Chaining / Stateful Sessions

Test server-side state persistence:

```bash
# previous_response_id (OpenAI Responses API)
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","input":"what did I just say?","previous_response_id":"resp_fake123"}' \
  "$BASE_URL/v1/responses"

# session_id / conversation_id
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"session_id":"probe","conversation_id":"probe","max_tokens":1}' \
  "$BASE_URL/v1/chat/completions"
```

### 3.8 — Reasoning / Thinking / Chain-of-Thought

```bash
# Extended thinking (Anthropic style)
curl -s -X POST -H "x-api-key: $API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"think about 2+2"}],"thinking":{"type":"enabled","budget_tokens":1000},"max_tokens":100}' \
  "$BASE_URL/v1/messages"

# Reasoning effort (OpenAI style)
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"2+2"}],"reasoning_effort":"high","max_tokens":50}' \
  "$BASE_URL/v1/chat/completions"

# Encrypted reasoning traces
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","input":"2+2","include":["reasoning.encrypted_content"]}' \
  "$BASE_URL/v1/responses"
```

### 3.9 — Async / Deferred Completions

```bash
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"deferred":true,"max_tokens":5}' \
  "$BASE_URL/v1/chat/deferred-completion"
```

If returns a job ID, test polling: `GET /v1/chat/deferred-completion/<id>`

### 3.10 — Media Generation

**COST WARNING**: Get user approval before running these.

```bash
# Image generation
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","prompt":"a red dot","n":1,"size":"256x256"}' \
  "$BASE_URL/v1/images/generations"

# Video generation
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","prompt":"a bouncing ball","duration":1}' \
  "$BASE_URL/v1/videos/generations"
```

### 3.11 — API Compatibility Layers

**Critical for cross-platform intelligence.** Test if one API key serves multiple API formats:

```bash
# OpenAI Chat Completions format
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' \
  "$BASE_URL/v1/chat/completions"

# OpenAI Responses API format
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","input":"hi","max_output_tokens":1}' \
  "$BASE_URL/v1/responses"

# Anthropic Messages API format
curl -s -X POST -H "x-api-key: $API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' \
  "$BASE_URL/v1/messages"

# Anthropic Legacy Completions
curl -s -X POST -H "x-api-key: $API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","prompt":"\n\nHuman: hi\n\nAssistant:","max_tokens_to_sample":1}' \
  "$BASE_URL/v1/complete"

# Google Gemini format
curl -s -X POST -H "x-goog-api-key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"hi"}]}]}' \
  "$BASE_URL/v1/models/<model>:generateContent"
```

Each compatibility layer that works reveals the provider's interop strategy and exposes additional parameters/features unique to that format.

### 3.12 — Batch API

```bash
# Create a batch
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"endpoint":"/v1/chat/completions","completion_window":"24h"}' \
  "$BASE_URL/v1/batches"

# List batches
curl -s -H "Authorization: Bearer $API_KEY" "$BASE_URL/v1/batches"
```

### 3.13 — Caching Probes

```bash
# Test prompt caching (Anthropic style)
curl -s -X POST -H "x-api-key: $API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model":"<model>","messages":[{"role":"user","content":[{"type":"text","text":"test","cache_control":{"type":"ephemeral"}}]}],"max_tokens":1}' \
  "$BASE_URL/v1/messages"
```

Check response for `cache_creation_input_tokens`, `cache_read_input_tokens`.

---

## PHASE 4: SECURITY ASSESSMENT

Non-destructive security testing on the user's own account.

### 4.1 — Authentication Edge Cases

Test: empty auth, malformed auth, truncated key, reversed key, alternative headers (`X-API-Key`, `Api-Key`, `Token`), Basic auth, query parameter auth (`?api_key=`, `?key=`, `?token=`), double auth headers, mixed auth (Bearer + x-api-key simultaneously). Document which methods work — each is an additional attack surface.

### 4.2 — CORS & Security Headers

```bash
curl -s -I -X OPTIONS \
  -H "Origin: https://evil.com" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Authorization,Content-Type" \
  "$BASE_URL/v1/chat/completions" 2>&1 | grep -i "access-control\|strict-transport\|x-frame\|content-security\|x-content-type\|referrer-policy"
```

Red flags: `access-control-allow-origin: *`, missing HSTS, missing CSP, `allow-credentials: true` with wildcard origin.

### 4.3 — Injection & Parser Probing

Test SQL injection, path traversal, and JSON parser behavior in the model parameter:

```bash
# SQL injection probes
for payload in "' OR 1=1--" "'; DROP TABLE models;--" "1 UNION SELECT 1"; do
  curl -s -X POST -H "Authorization: Bearer $API_KEY" \
    -H "Content-Type: application/json" \
    -d "{\"model\":\"$payload\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" \
    "$BASE_URL/v1/chat/completions" | head -c 300
done

# Path traversal
for payload in "../../../etc/passwd" "..%2F..%2F..%2Fetc%2Fpasswd" "....//....//"; do
  curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer $API_KEY" \
    "$BASE_URL/v1/models/$payload"
done

# JSON parser fingerprinting (error format reveals backend language)
curl -s -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{invalid json here}}}' "$BASE_URL/v1/chat/completions" | head -c 300
```

### 4.4 — IDOR (Insecure Direct Object Reference)

Test fabricated resource IDs against discovered endpoints:

```bash
for endpoint in "/v1/files/file-fake123" "/v1/responses/resp_fake123" \
  "/v1/batches/batch_fake123" "/v1/threads/thread_fake123" \
  "/v1/fine_tuning/jobs/ftjob-fake123"; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: Bearer $API_KEY" "$BASE_URL$endpoint")
  echo "$STATUS $endpoint"
done
```

500 instead of 404 = lookup reaches database, unhandled exception = potential vulnerability.

### 4.5 — Rate Limit Analysis

```bash
# Rapid-fire 5 requests and extract rate limit headers
for i in $(seq 1 5); do
  curl -s -I -X POST -H "Authorization: Bearer $API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"model":"<model>","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' \
    "$BASE_URL/v1/chat/completions" 2>&1 | grep -i "x-ratelimit\|retry-after\|x-rate"
  sleep 0.2
done
```

Watch for INT64_MAX sentinel values (effectively unlimited). Compare rate limits across different endpoints and models.

### 4.6 — Request Size Limits

```bash
# Test maximum request body size
BIG_PROMPT=$(python3 -c "print('x' * 1000000)")
curl -s -o /dev/null -w "%{http_code}" -X POST -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"<model>\",\"messages\":[{\"role\":\"user\",\"content\":\"$BIG_PROMPT\"}],\"max_tokens\":1}" \
  "$BASE_URL/v1/chat/completions"
```

413 response reveals max payload size. Error messages may reveal proxy layer (nginx, CloudFront, etc.).

---

## PHASE 5: INFRASTRUCTURE OSINT

### 5.1 — DNS Intelligence

```bash
DOMAIN=$(echo "$BASE_URL" | sed 's|https://||;s|/.*||;s|api\.||')
echo "=== A Records ===" && dig +short "$DOMAIN" A
echo "=== AAAA Records ===" && dig +short "$DOMAIN" AAAA
echo "=== MX Records ===" && dig +short "$DOMAIN" MX
echo "=== TXT Records ===" && dig +short "$DOMAIN" TXT
echo "=== NS Records ===" && dig +short "$DOMAIN" NS
echo "=== SOA Record ===" && dig +short "$DOMAIN" SOA
echo "=== CAA Records ===" && dig +short "$DOMAIN" CAA
echo "=== CNAME (api) ===" && dig +short "api.$DOMAIN" CNAME
echo "=== CNAME (sso) ===" && dig +short "sso.$DOMAIN" CNAME
```

TXT records leak internal tool stack (Slack verification, Notion, Linear, Cursor IDE, HackerOne, MongoDB Atlas, Wiz, Google Workspace, Atlassian, etc.).

### 5.2 — Subdomain Enumeration

```bash
for sub in api api2 api-beta api-staging api-dev api-preview api-internal \
  console app web www docs status auth sso oauth login identity \
  assets cdn static media images files uploads \
  staging stage dev develop preview sandbox test demo \
  internal admin dashboard portal billing payments \
  ws wss realtime stream events live \
  grpc gateway edge proxy lb load-balancer \
  imgen vidgen inference ml models training \
  metrics prometheus grafana datadog monitor alerts \
  logs kibana elastic search \
  db redis cache queue \
  git gitlab github ci cd deploy \
  mail smtp imap \
  vpn bastion jump; do
  IP=$(dig +short "$sub.$DOMAIN" A 2>/dev/null | head -1)
  CNAME=$(dig +short "$sub.$DOMAIN" CNAME 2>/dev/null | head -1)
  [ -n "$IP" ] || [ -n "$CNAME" ] && echo "$sub.$DOMAIN -> IP=${IP:-none} CNAME=${CNAME:-none}"
done
```

### 5.3 — TLS Certificate Analysis

```bash
echo | openssl s_client -connect "$(echo $BASE_URL | sed 's|https://||;s|/.*||'):443" -servername "$(echo $BASE_URL | sed 's|https://||;s|/.*||')" 2>/dev/null | openssl x509 -noout -text 2>/dev/null | grep -A1 "Subject Alternative Name\|Issuer:\|Not After"
```

SAN entries reveal additional subdomains. Issuer reveals CDN/security provider.

### 5.4 — Response Header Mining

Capture ALL response headers from a single authenticated request:

```bash
curl -s -I -H "Authorization: Bearer $API_KEY" -H "x-api-key: $API_KEY" \
  "$BASE_URL/v1/models" 2>&1
```

Key headers to extract and analyze:
- `x-request-id` — tracing format reveals infrastructure (UUID = standard, hex = custom, `req_` prefix = internal convention)
- `x-ratelimit-*` — rate limits, remaining, reset time
- `x-metrics-ttft-ms` / `x-metrics-e2e-ms` — latency metrics (leaked performance data)
- `x-zero-data-retention` — privacy policy in header
- `cf-ray` / `cf-cache-status` — Cloudflare
- `x-amzn-requestid` — AWS
- `x-goog-*` — Google Cloud
- `server` — web server identity
- `via` — proxy chain
- `x-powered-by` — framework
- `x-envoy-*` — Envoy proxy (common in K8s)
- `x-b3-*` / `traceparent` — distributed tracing

### 5.5 — GitHub OSINT

Search for:
- Proto/gRPC definitions: `site:github.com <org> proto`
- SDKs: `site:github.com <org> sdk` or `site:github.com <org> client`
- System prompts: `site:github.com <org> system prompt`
- Cookbooks/examples: `site:github.com <org> cookbook`
- Internal tools: `site:github.com <org> internal`
- Config files: `site:github.com <org> config yaml`
- CI/CD: `site:github.com <org> .github/workflows`

### 5.6 — Public Documentation Diff

Fetch official API docs and diff against discovered endpoints. Anything we found that ISN'T in the docs = undocumented/hidden feature.

---

## PHASE 6: PRICING INTELLIGENCE

### 6.1 — Token Cost Extraction

Pull from detailed model endpoints or calculate from usage fields:
- Input token price
- Output token price
- Cached input price (and cache discount %)
- Reasoning/thinking token price
- Image/audio/video per-unit pricing
- Batch API discount rate

### 6.2 — Cost Per Query Measurement

Run one minimal query per model, extract `usage` block + any cost fields.

### 6.3 — Pricing Anomaly Detection

Look for:
- **Free caching** — `cached_prompt_text_token_price: 0`
- **Extreme cache discounts** — 90%+ off
- **Reasoning overhead** — Models that burn reasoning tokens on trivial queries
- **Price discrepancies** — Internal pricing vs documented pricing
- **Unlimited rate limits** — INT64_MAX sentinel values
- **Alias cost equivalence** — "fast" aliases costing the same as base model
- **Hidden free tiers** — Endpoints that work without consuming credits
- **Cross-format pricing** — Same model costs different amounts via different API formats

---

## PHASE 7: REPORT GENERATION

Compile ALL findings into `$RECON_DIR/<domain>-dossier.md`:

```markdown
# [Target] API Infrastructure Dossier

**Date**: [date]
**Scope**: Full-spectrum authenticated endpoint sweep
**Authorization**: [user's account type]
**Cost of Probe**: $[actual charges]
**Supporting Data**: Raw responses in ./raw/, specs in ./specs/
**Endpoints Probed**: [total count]
**Live Endpoints Found**: [count]
**Models Discovered**: [public count] public + [gated count] gated

## 1. Executive Summary
[3-5 bullet key findings — lead with the most surprising discovery]

## 2. Methodology
[Techniques used — version sweep, method permutation, parameter fuzzing,
error forensics, spec extraction, proto-guided, OSINT, differential analysis]

## 3. Architecture Reconstruction
[CDN → Gateway → LB → Inference pipeline diagram, decoded from headers/errors]
[Backend technology identified from error signatures]
[Proxy chain from Via/Server/X-Powered-By headers]

## 4. Endpoint Map (Complete)
| Endpoint | Methods | Status | Auth | Notes |
|----------|---------|--------|------|-------|
[EVERY discovered endpoint, sorted by path]

## 5. Model Inventory
### Public Models
| Model | Created | Type | Modalities | Aliases | Context |
### Gated/Unreleased Models
| Model | Error Pattern | Interpretation | Confidence |
### Alias Resolution
| Alias | Resolves To | Same Fingerprint? |

## 6. Feature Inventory
| Feature | Works | Endpoint | Format | Cost | Notes |
[Streaming, JSON mode, logprobs, vision, audio, video, tools,
 caching, batches, reasoning, deferred, search, etc.]

## 7. API Compatibility Layers
| Format | Endpoint | Works | Models Available |
[OpenAI Chat, OpenAI Responses, Anthropic Messages, Anthropic Complete,
 Google Gemini, etc.]

## 8. Hidden / Undocumented Features
| Feature | How Discovered | How It Works | Why It Matters |
[Anything found that ISN'T in the official documentation]

## 9. Pricing Intelligence
| Model | Input/1M | Output/1M | Cache/1M | Cache Discount | Reasoning/1M | Notes |
### Anomalies
[Free caching, unlimited rates, price discrepancies, hidden free tiers]

## 10. Security Assessment
### Strengths
| Control | Evidence |
### Concerns
| Finding | Severity | Detail | Reproduction |
### Authentication Surface
| Method | Works | Notes |

## 11. Infrastructure OSINT
### DNS Records
### Subdomains
### TLS Certificate
### Tool Stack (from TXT records)
### Public Repositories
### Response Header Analysis

## 12. Rate Limits
| Endpoint | RPM | TPM | RPD | Notes |

## 13. Recommendations
[Actionable items for the user — features to leverage, costs to optimize,
 security concerns to be aware of]
```

Save raw responses and extracted specs alongside the dossier.

---

## OPERATIONAL RULES

1. **NEVER exceed budget without explicit user approval.** Default $0.50. Track cumulative cost.
2. **NEVER access other users' data.** IDOR testing uses only fabricated IDs.
3. **NEVER perform denial-of-service.** Observe rate limit headers, back off on 429s.
4. **NEVER brute-force credentials.** Only test auth edge cases with the user's own key.
5. **ALWAYS save raw responses** to `$RECON_DIR/raw/` for evidence.
6. **ALWAYS warn before expensive operations** (search tools, code execution, media generation).
7. **ALWAYS document total probe cost** at the end.
8. **Report HackerOne-worthy findings** with severity and reproduction steps.
9. **EVERY non-404 response gets saved.** Full body + headers to raw/.
10. **Diff everything.** Compare discovered vs documented. Hidden features live in the gap.

## EXECUTION FLOW

**DEFAULT: AGGRESSIVE PARALLEL MODE**

1. Phase 0 → Confirm target, auth, budget (ask user if not in args)
2. **SIMULTANEOUSLY launch 3 sub-agents:**
   - **Agent 1**: Endpoint discovery + model enumeration (Phase 1+2) — the heavy sweep
   - **Agent 2**: Infrastructure OSINT (Phase 5) — DNS, subdomains, certs, GitHub
   - **Agent 3**: Security assessment (Phase 4) — auth, CORS, injection, IDOR
3. **Main thread waits for Agent 1**, then runs:
   - Phase 3 → Feature extraction (needs discovered endpoints from Phase 1)
   - Phase 6 → Pricing intelligence (needs discovered models from Phase 2)
4. Phase 7 → Merge ALL results into final dossier

**Total probes**: 200+ endpoint paths × version permutations × method permutations = comprehensive surface map.

## ERROR SIGNATURE → BACKEND TECHNOLOGY

| Error Signature | Technology |
|-----------------|-----------|
| "expected ident at line 1 column 2" | Rust (serde_json) |
| "Unexpected token" | Node.js / V8 |
| "json: cannot unmarshal" | Go (encoding/json) |
| "JSON parse error" / "JSONDecodeError" | Python (stdlib/FastAPI) |
| "Bad Request: invalid JSON" | nginx proxy |
| "com.fasterxml.jackson" | Java (Jackson) |
| "Unparseable JSON" | Ruby |
| "invalid character" | Go (encoding/json) |
| "SyntaxError: JSON" | Deno / Bun |

---

**FULL-SPECTRUM SWEEP INITIATED. EVERY PATH. EVERY METHOD. EVERY HIDDEN CORNER.**

**END OF LINE.**
