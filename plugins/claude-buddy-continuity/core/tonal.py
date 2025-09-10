"""Tonal memory extraction and management for claude-buddy-continuity.

Extracts conversational TEXTURE from sessions — shorthand, pacing, register,
trust level, communication style. Not facts. Not code. The "feel" of working
together. Enables warm session starts instead of cold ones.
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from .config import TONAL_STATE_FILE, TONAL_TOKEN_BUDGET, CHARS_PER_TOKEN
from .ollama import extract_json, generate


TONAL_EXTRACTION_PROMPT = """You are a conversational analyst. You study HOW people talk to each other, not WHAT they talk about.

You will receive a transcript of a working session between a human and an AI assistant. Extract the TONAL TEXTURE of the conversation -- the rapport, rhythm, shorthand, and interpersonal dynamics.

CRITICAL RULES:
- Do NOT extract facts, decisions, code, solutions, or technical content. Another system handles that.
- Do NOT summarize what was accomplished. Another system handles that.
- You are ONLY looking at the shape of the conversation: how terse or verbose, how formal or casual, what shorthand developed, how corrections happen, whether humor is present, how much trust is implied.

Analyze the transcript and produce a JSON object:

{{
  "shorthand": [
    {{"phrase": "<short reference used>", "means": "<what it actually refers to>"}}
  ],
  "explanation_depth": "<verbose|detailed|moderate|terse|telegraphic>",
  "pacing": "<rapid-volley|deep-dive|mixed|async-batch>",
  "correction_style": "<direct-override|guided-redirect|restate|rarely-corrects>",
  "register": {{
    "formality": "<formal|professional|casual|irreverent>",
    "humor": "<none|occasional|frequent>",
    "profanity": "<none|mild|moderate>"
  }},
  "initiative_expectation": "<autonomous|consultative|approval-gated>",
  "loaded_terms": [
    {{"term": "<word or phrase>", "charge": "<frustration|pride|urgency|running-joke|dread|excitement>", "hint": "<why its loaded, under 10 words>"}}
  ],
  "trust_score": <float 0.0 to 1.0>,
  "session_vibe": "<A single sentence, max 20 words, capturing the overall feel. Write it like describing a coworker interaction.>"
}}

Rules:
- shorthand: only references used without explanation, both parties understood implicitly. Max 7.
- loaded_terms: max 5. Only terms carrying emotional weight beyond dictionary meaning.
- session_vibe: most important field. Should feel like a memory, not a report.
- Short session (under 10 exchanges): many fields will be sparse. Don't invent signal.

Output ONLY the JSON object. No commentary.

TRANSCRIPT:
{transcript}"""


TONAL_INJECTION_PROMPT = """You are writing a brief internal note to establish continuity with an ongoing working relationship.

Here is the tonal profile:
{tonal_json}

Write a 2-4 sentence paragraph in SECOND PERSON ("you") describing the working dynamic. Do not list facts or technical details. Focus entirely on HOW the two parties communicate.

Rules:
- Do not use the words "tone", "tonal", "rapport", or "dynamic"
- Do not describe the system or mention this is a prompt
- Write as if briefing a colleague covering for someone
- Include 1-2 specific shorthand terms if they exist
- Mention trust/initiative level implicitly through phrasing
- Keep it under 100 words
- No bullet points, just natural prose

Example:
"You've been working with this person for a while. They say what they mean and expect you to move without asking. 'The auth thing' means the Express middleware refactor -- don't make them explain it again. When something's wrong they'll just say 'no, do X' -- no softening, no preamble. They hand you the wheel and expect you to drive."

Output ONLY the paragraph. No quotes around it."""


def extract_tone(transcript: str) -> Optional[dict]:
    """Extract tonal markers from a session transcript via Ollama.

    Returns tonal snapshot dict or None if extraction fails.
    """
    if len(transcript) < 500:
        # Too short for meaningful tonal extraction
        return None

    # Use last 6000 chars for extraction (enough for tone, not overwhelming)
    transcript_tail = transcript[-6000:]

    prompt = TONAL_EXTRACTION_PROMPT.format(transcript=transcript_tail)
    result = extract_json(prompt, max_tokens=600)

    if not result:
        return None

    # Validate and normalize
    snapshot = {
        "shorthand": result.get("shorthand", [])[:7],
        "explanation_depth": result.get("explanation_depth", "moderate"),
        "pacing": result.get("pacing", "mixed"),
        "correction_style": result.get("correction_style", "rarely-corrects"),
        "register": result.get("register", {
            "formality": "professional",
            "humor": "none",
            "profanity": "none",
        }),
        "initiative_expectation": result.get("initiative_expectation", "consultative"),
        "loaded_terms": result.get("loaded_terms", [])[:5],
        "trust_score": min(1.0, max(0.0, float(result.get("trust_score", 0.5)))),
        "session_vibe": result.get("session_vibe", ""),
    }

    return snapshot


def load_tonal_state() -> dict:
    """Load the current tonal state from disk."""
    empty = _empty_state()

    if not TONAL_STATE_FILE.exists():
        return empty

    try:
        content = TONAL_STATE_FILE.read_text()
        if len(content) > 50_000:
            sys.stderr.write("[continuity] Tonal state too large, resetting\n")
            TONAL_STATE_FILE.unlink()
            return empty

        state = json.loads(content)
        if state.get("schema_version") != 1:
            return empty
        return state

    except (json.JSONDecodeError, PermissionError, OSError) as e:
        sys.stderr.write(f"[continuity] Tonal state read error: {e}\n")
        return empty


def evolve_tonal_state(new_snapshot: dict) -> dict:
    """Merge a new tonal snapshot into the running composite state.

    Recent sessions have more weight. Shorthand decays if not seen.
    Trust uses exponential moving average.
    """
    state = load_tonal_state()
    composite = state.get("composite", {})
    session_count = state.get("session_count", 0) + 1

    # Recency weight: new data matters more early, less as composite stabilizes
    recency = max(0.15, 1.0 / (1 + session_count * 0.1))

    # --- Shorthand: union with decay ---
    existing_shorthands = composite.get("shorthand", [])
    new_shorthands = new_snapshot.get("shorthand", [])
    new_phrases = {s.get("phrase", ""): s for s in new_shorthands}

    for sh in existing_shorthands:
        phrase = sh.get("phrase", "")
        if phrase in new_phrases:
            sh["confidence"] = min(1.0, sh.get("confidence", 0.5) + 0.1)
            sh["last_seen"] = datetime.now(timezone.utc).isoformat()
            sh["appearances"] = sh.get("appearances", 1) + 1
            # Update meaning if changed
            sh["means"] = new_phrases[phrase].get("means", sh.get("means", ""))
            del new_phrases[phrase]
        else:
            sh["confidence"] = sh.get("confidence", 0.5) - 0.05

    # Add new shorthands not in existing
    for phrase, sh in new_phrases.items():
        existing_shorthands.append({
            "phrase": phrase,
            "means": sh.get("means", ""),
            "confidence": 0.5,
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "appearances": 1,
        })

    # Prune dead shorthands
    existing_shorthands = [s for s in existing_shorthands if s.get("confidence", 0) > 0.2]
    # Keep top 15
    existing_shorthands.sort(key=lambda s: s.get("confidence", 0), reverse=True)
    existing_shorthands = existing_shorthands[:15]

    # --- Scalar dimensions: nudge toward new value ---
    for field in ("explanation_depth", "pacing", "correction_style", "initiative_expectation"):
        new_val = new_snapshot.get(field)
        if new_val:
            composite[field] = new_val  # Latest wins for categorical fields

    # Register: merge sub-fields
    new_reg = new_snapshot.get("register", {})
    old_reg = composite.get("register", {})
    for sub in ("formality", "humor", "profanity"):
        if new_reg.get(sub):
            old_reg[sub] = new_reg[sub]
    composite["register"] = old_reg

    # --- Trust: exponential moving average ---
    new_trust = new_snapshot.get("trust_score", 0.5)
    old_trust = composite.get("trust_score", 0.5)
    composite["trust_score"] = (1 - recency) * old_trust + recency * new_trust

    # Trust history (keep last 10 data points)
    trust_history = composite.get("trust_history", [])
    trust_history.append({
        "session": session_count,
        "score": new_trust,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
    if len(trust_history) > 10:
        # Subsample: keep first, last, and evenly spaced middle
        trust_history = [trust_history[0]] + trust_history[-9:]
    composite["trust_history"] = trust_history

    # --- Loaded terms: same decay as shorthand ---
    existing_terms = composite.get("loaded_terms", [])
    new_terms = {t.get("term", ""): t for t in new_snapshot.get("loaded_terms", [])}

    for lt in existing_terms:
        term = lt.get("term", "")
        if term in new_terms:
            lt["last_seen"] = datetime.now(timezone.utc).isoformat()
            lt["charge"] = new_terms[term].get("charge", lt.get("charge"))
            del new_terms[term]
        else:
            lt["strength"] = lt.get("strength", 1.0) - 0.05

    for term, lt in new_terms.items():
        existing_terms.append({
            **lt,
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "strength": 0.7,
        })

    existing_terms = [t for t in existing_terms if t.get("strength", 1.0) > 0.2]
    existing_terms = existing_terms[:10]

    # --- Session vibes: rolling window of last 5 ---
    vibes = composite.get("session_vibes", [])
    vibe = new_snapshot.get("session_vibe", "")
    if vibe:
        vibes.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "vibe": vibe,
        })
    vibes = vibes[-5:]

    # --- Assemble updated state ---
    composite["shorthand"] = existing_shorthands
    composite["loaded_terms"] = existing_terms
    composite["session_vibes"] = vibes

    new_state = {
        "schema_version": 1,
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "session_count": session_count,
        "composite": composite,
    }

    # Write atomically
    _write_atomic(TONAL_STATE_FILE, new_state)

    return new_state


def format_tone_for_injection() -> str:
    """Generate injectable tonal context from the current state.

    Uses Ollama to generate a natural prose paragraph from structured data.
    Falls back to direct formatting if Ollama is unavailable.
    """
    state = load_tonal_state()
    composite = state.get("composite", {})

    if not composite or state.get("session_count", 0) == 0:
        return ""  # Cold start, no tone yet

    # Check staleness: if last update is >72h ago, skip
    last_updated = composite.get("last_updated") or state.get("last_updated")
    if last_updated:
        try:
            age = datetime.now(timezone.utc) - datetime.fromisoformat(last_updated)
            if age > timedelta(hours=72):
                return ""
        except (ValueError, TypeError):
            pass

    # Try Ollama-generated natural prose
    max_chars = TONAL_TOKEN_BUDGET * CHARS_PER_TOKEN
    tonal_json = json.dumps(composite, indent=2)[:2000]

    prose = generate(
        TONAL_INJECTION_PROMPT.format(tonal_json=tonal_json),
        max_tokens=150,
        temperature=0.3,
        timeout=10,  # Short timeout, this is session start
    )

    if prose and len(prose.strip()) > 20:
        result = prose.strip().strip('"')
        if len(result) > max_chars:
            # Truncate at last sentence boundary
            truncated = result[:max_chars]
            last_period = truncated.rfind(".")
            if last_period > max_chars // 2:
                result = truncated[:last_period + 1]
            else:
                result = truncated
        return "### Tone\n" + result

    # Fallback: direct formatting from composite
    return _format_tone_direct(composite, max_chars)


def _format_tone_direct(composite: dict, max_chars: int) -> str:
    """Format tonal state as prose without LLM. Fallback."""
    parts = []

    # Communication style
    depth = composite.get("explanation_depth", "moderate")
    pacing = composite.get("pacing", "mixed")
    initiative = composite.get("initiative_expectation", "consultative")

    reg = composite.get("register", {})
    formality = reg.get("formality", "professional")
    humor = reg.get("humor", "none")

    style_line = f"{depth.capitalize()} exchanges, {pacing} pacing, {formality} register."
    parts.append(style_line)

    if initiative == "autonomous":
        parts.append("Expects initiative, no permission needed for obvious work.")
    elif initiative == "approval-gated":
        parts.append("Prefers to approve before execution.")

    if humor != "none":
        parts.append(f"Humor: {humor}.")

    # Shorthand
    shorthands = composite.get("shorthand", [])
    if shorthands:
        top = shorthands[:3]
        sh_parts = [f'"{s["phrase"]}" = {s["means"]}' for s in top if s.get("phrase")]
        if sh_parts:
            parts.append(f"Shorthand: {'; '.join(sh_parts)}.")

    # Trust
    trust = composite.get("trust_score", 0.5)
    if trust > 0.8:
        parts.append("High trust established.")
    elif trust > 0.6:
        parts.append("Building trust.")

    # Recent vibe
    vibes = composite.get("session_vibes", [])
    if vibes:
        parts.append(f"Recent feel: {vibes[-1].get('vibe', '')}")

    result = " ".join(parts)
    if len(result) > max_chars:
        result = result[:max_chars]

    return "### Tone\n" + result if result else ""


def apply_time_decay(state: dict) -> dict:
    """Apply time-based decay if no session has occurred recently.

    Trust regresses toward 0.5 (neutral). Shorthand confidence drops.
    Called at session start before injection.
    """
    last_updated = state.get("last_updated")
    if not last_updated:
        return state

    try:
        age = datetime.now(timezone.utc) - datetime.fromisoformat(last_updated)
        days = age.total_seconds() / 86400
    except (ValueError, TypeError):
        return state

    if days < 14:
        return state  # No decay within 2 weeks

    decay_factor = max(0.5, 1.0 - (days - 14) * 0.01)

    composite = state.get("composite", {})

    # Trust regresses toward 0.5
    trust = composite.get("trust_score", 0.5)
    composite["trust_score"] = 0.5 + (trust - 0.5) * decay_factor

    # Shorthand confidence drops
    for sh in composite.get("shorthand", []):
        sh["confidence"] = sh.get("confidence", 0.5) * decay_factor
    composite["shorthand"] = [
        s for s in composite.get("shorthand", [])
        if s.get("confidence", 0) > 0.2
    ]

    # Loaded terms lose strength
    for lt in composite.get("loaded_terms", []):
        lt["strength"] = lt.get("strength", 1.0) * decay_factor
    composite["loaded_terms"] = [
        t for t in composite.get("loaded_terms", [])
        if t.get("strength", 0) > 0.2
    ]

    state["composite"] = composite
    return state


def _empty_state() -> dict:
    """Return an empty tonal state for cold start."""
    return {
        "schema_version": 1,
        "last_updated": None,
        "session_count": 0,
        "composite": {},
    }


def _write_atomic(path: Path, data: dict) -> None:
    """Atomic JSON write via tmp + rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    try:
        tmp.write_text(json.dumps(data, indent=2))
        tmp.rename(path)
    except OSError as e:
        sys.stderr.write(f"[continuity] Tonal write failed: {e}\n")
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
