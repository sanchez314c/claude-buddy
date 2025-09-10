#!/usr/bin/env python3
"""Memory Keeper: GenAI-scored mesh event ranking.

Calls Z.AI GLM-5.1 directly to score candidate events for relevance to the
current task. Fails open on any error (network, parse, missing key) so the
caller can fall back to temporal ordering.
"""

import hashlib
import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Optional

ZAI_URL = "https://api.z.ai/api/coding/paas/v4/chat/completions"
ZAI_MODEL = "glm-5.1"
CACHE_DIR = Path.home() / ".claude-buddy" / "keeper-cache"
CACHE_TTL_SECONDS = 600
DEFAULT_TIMEOUT = 8.0
MAX_INJECTED = 10


def score_events(
    candidates: list[dict],
    current_task: str,
    user_prompt: str,
    timeout: float = DEFAULT_TIMEOUT,
) -> Optional[list[dict]]:
    """Score events for relevance to current work. Returns ranked list or None.

    None = caller should fall back to temporal sort.
    [] = no candidates supplied (legitimate empty).
    """
    if not candidates:
        return []

    api_key = os.environ.get("ZAI_API_KEY")
    if not api_key:
        return None

    cache_key = _cache_key(candidates, user_prompt, current_task)
    cached = _load_cache(cache_key)
    if cached is not None:
        return cached

    prompt = _build_scoring_prompt(candidates, current_task, user_prompt)

    try:
        response_text = _call_glm(prompt, api_key, timeout)
    except Exception:
        return None

    scores = _parse_scores(response_text)
    if not scores:
        return None

    ranked = _apply_scores(candidates, scores)
    _save_cache(cache_key, ranked)
    return ranked


def _cache_key(
    candidates: list[dict], user_prompt: str, current_task: str
) -> str:
    ids = sorted(
        str(c.get("id", c.get("timestamp", ""))) for c in candidates
    )
    payload = f"{user_prompt}||{current_task}||{'|'.join(ids)}"
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def _load_cache(key: str) -> Optional[list[dict]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{key}.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        if time.time() - data.get("cached_at", 0) > CACHE_TTL_SECONDS:
            return None
        return data.get("ranked", [])
    except (json.JSONDecodeError, PermissionError, OSError):
        return None


def _save_cache(key: str, ranked: list[dict]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{key}.json"
    try:
        path.write_text(
            json.dumps({"cached_at": time.time(), "ranked": ranked})
        )
    except (PermissionError, OSError):
        pass


def _build_scoring_prompt(
    candidates: list[dict],
    current_task: str,
    user_prompt: str,
) -> str:
    compact = []
    for i, c in enumerate(candidates):
        compact.append({
            "id": i,
            "type": c.get("type", "event"),
            "summary": (c.get("summary") or "")[:200],
            "project": Path(c.get("project", "")).name,
            "timestamp": c.get("timestamp", ""),
        })

    return (
        "You are the memory keeper for a session mesh. Score each event 0-100 "
        "for relevance to the current work. Higher = more relevant.\n\n"
        "Scoring rubric:\n"
        "- 90-100: Unresolved blockers or warnings directly affecting current task\n"
        "- 70-89: Discoveries or completions directly related to current work\n"
        "- 50-69: Same-project activity, tangentially related\n"
        "- 30-49: Cross-project context that might matter\n"
        "- 10-29: Recent but unrelated\n"
        "- 0-9: Stale or pure noise\n\n"
        "Return ONLY a JSON array of {\"id\": N, \"score\": N} objects. "
        "No prose, no markdown fences, no explanation.\n\n"
        f"Current user prompt: {user_prompt[:500]}\n"
        f"Current task: {current_task[:300] or '(idle)'}\n\n"
        f"Events:\n{json.dumps(compact, indent=2)}"
    )


def _call_glm(prompt: str, api_key: str, timeout: float) -> str:
    body = json.dumps({
        "model": ZAI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "thinking": {"type": "disabled"},
    }).encode()

    req = urllib.request.Request(
        ZAI_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode())
    return payload["choices"][0]["message"]["content"]


def _parse_scores(text: str) -> list[dict]:
    text = text.strip()
    if text.startswith("```"):
        lines = [l for l in text.split("\n") if not l.startswith("```")]
        text = "\n".join(lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []

    if not isinstance(data, list):
        return []

    out = []
    for item in data:
        if not isinstance(item, dict):
            continue
        if "id" not in item or "score" not in item:
            continue
        try:
            out.append({
                "id": int(item["id"]),
                "score": float(item["score"]),
            })
        except (TypeError, ValueError):
            continue
    return out


def _apply_scores(
    candidates: list[dict], scores: list[dict]
) -> list[dict]:
    score_by_id = {s["id"]: s["score"] for s in scores}
    scored = []
    for i, c in enumerate(candidates):
        enriched = dict(c)
        enriched["_score"] = score_by_id.get(i, 0.0)
        scored.append(enriched)
    scored.sort(key=lambda x: x["_score"], reverse=True)
    return scored[:MAX_INJECTED]
