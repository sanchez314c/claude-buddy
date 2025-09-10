"""Embedding providers for claude-buddy-memory.

Default: Ollama nomic-embed-text (local, free, 768 dimensions)
Fallback: OpenAI text-embedding-3-small (paid, 1536 dimensions)
"""

import json
import subprocess
from pathlib import Path

BUDDY_DIR = Path.home() / ".claude-buddy"
CONFIG_PATH = BUDDY_DIR / "memory" / "config.json"

DEFAULT_CONFIG = {
    "provider": "ollama",
    "ollama_model": "nomic-embed-text",
    "ollama_url": "http://localhost:11434",
    "openai_model": "text-embedding-3-small",
}


def load_config() -> dict:
    """Load embedding config, creating default if missing."""
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text())
        except (json.JSONDecodeError, PermissionError):
            pass

    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2))
    return DEFAULT_CONFIG.copy()


def embed_ollama(text: str, config: dict) -> list[float]:
    """Generate embedding via Ollama API."""
    import urllib.request

    url = f"{config.get('ollama_url', 'http://localhost:11434')}/api/embed"
    model = config.get("ollama_model", "nomic-embed-text")

    payload = json.dumps({"model": model, "input": text}).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            embeddings = data.get("embeddings", [])
            if embeddings and len(embeddings) > 0:
                return embeddings[0]
    except Exception:
        pass

    return []


def embed_openai(text: str, config: dict) -> list[float]:
    """Generate embedding via OpenAI API."""
    import urllib.request
    import os

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        return []

    url = "https://api.openai.com/v1/embeddings"
    model = config.get("openai_model", "text-embedding-3-small")

    payload = json.dumps({"model": model, "input": text}).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            return data["data"][0]["embedding"]
    except Exception:
        pass

    return []


def embed(text: str) -> list[float]:
    """Generate embedding using configured provider with fallback."""
    config = load_config()
    provider = config.get("provider", "ollama")

    if provider == "ollama":
        result = embed_ollama(text, config)
        if result:
            return result
        # Fallback to openai
        return embed_openai(text, config)

    if provider == "openai":
        result = embed_openai(text, config)
        if result:
            return result
        # Fallback to ollama
        return embed_ollama(text, config)

    return []
