"""Spoken coaching for the guided session, with an ElevenLabs voice (Brig,
2026-12-08: "use the Elevenlabs voice, pick a nice soft woman's voice for both
English and Spanish").

One multilingual voice reads both languages, so English and Spanish sound like
the same coach:

    VOICE_ID  Sarah (EXAVITQu4vr4xnSDxMaL), ElevenLabs premade: soft, warm, calm
    MODEL_ID  eleven_multilingual_v2

Both can be changed with ELEVENLABS_VOICE_ID / ELEVENLABS_MODEL_ID, no app update.

The server only speaks text it owns (an exercise's name, reps and description,
or a fixed phrase), so the endpoint can't be used as a free TTS service. Audio is
cached on disk by a hash of voice, model and text: each line costs one
ElevenLabs request, ever (until the container is replaced).

Without ELEVENLABS_API_KEY the endpoints answer 503 and the app falls back to
the phone's own voice.
"""

from __future__ import annotations

import hashlib
import os
import pathlib
from typing import Optional

import httpx

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
MODEL_ID = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
CACHE_DIR = pathlib.Path(os.getenv("VOICE_CACHE_DIR", "/tmp/mwp-voice"))

# Calm and steady, a little slower than default: guidance, not narration.
VOICE_SETTINGS = {"stability": 0.6, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True, "speed": 0.92}

PHRASES = {
    "session_complete": {
        "en": "Session complete. Great work.",
        "es": "Sesión completa. Muy buen trabajo.",
    },
}


def configured() -> bool:
    return bool(ELEVENLABS_API_KEY)


def exercise_script(ex, lang: str) -> str:
    def pick(field: str) -> str:
        return (getattr(ex, f"{field}_{lang}", None) or getattr(ex, f"{field}_en", None) or "").strip()

    parts = [pick("name"), pick("reps_or_time"), pick("description")]
    return ". ".join(p.rstrip(".") for p in parts if p) + "."


async def speak(text: str, lang: str) -> Optional[bytes]:
    """MP3 bytes for `text`, from the cache or ElevenLabs. None on failure."""
    if not configured() or not text.strip():
        return None
    key = hashlib.sha256(f"{VOICE_ID}|{MODEL_ID}|{lang}|{text}".encode()).hexdigest()
    path = CACHE_DIR / f"{key}.mp3"
    if path.exists():
        return path.read_bytes()
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
                params={"output_format": "mp3_44100_128"},
                headers={"xi-api-key": ELEVENLABS_API_KEY, "accept": "audio/mpeg"},
                json={
                    "text": text,
                    "model_id": MODEL_ID,
                    "voice_settings": VOICE_SETTINGS,
                },
            )
        if r.status_code != 200:
            return None
        audio = r.content
    except httpx.HTTPError:
        return None
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_bytes(audio)
    except OSError:
        pass
    return audio
