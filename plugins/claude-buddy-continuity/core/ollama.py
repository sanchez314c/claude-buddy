"""Ollama client wrapper for claude-buddy-continuity."""

import json
import sys
import urllib.request
from typing import Optional

from .config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


def generate(prompt: str, model: str = OLLAMA_MODEL, max_tokens: int = 500,
             temperature: float = 0.1, timeout: int = OLLAMA_TIMEOUT) -> Optional[str]:
    """Call Ollama generate endpoint. Returns response text or None on failure."""
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
        },
    }).encode()

    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read())
            return data.get("response", "")
    except Exception as e:
        sys.stderr.write(f"[continuity] Ollama error: {e}\n")
        return None


def extract_json(prompt: str, model: str = OLLAMA_MODEL,
                 timeout: int = OLLAMA_TIMEOUT) -> Optional[dict]:
    """Call Ollama and parse the response as JSON. Returns dict or None."""
    text = generate(prompt, model=model, timeout=timeout)
    if not text:
        return None

    # Find JSON object in response
    start = text.find("{")
    end = text.rfind("}") + 1
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            sys.stderr.write(f"[continuity] JSON parse failed: {text[start:end][:200]}\n")
    return None
