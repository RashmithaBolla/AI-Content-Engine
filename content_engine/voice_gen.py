"""ElevenLabs text-to-speech — returns MP3 bytes."""

import requests
from config import ELEVENLABS_API_KEY, ELEVENLABS_URL
from utils import retry

_HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json",
    "Accept": "audio/mpeg",
}

_VOICE_SETTINGS = {"stability": 0.5, "similarity_boost": 0.8}


@retry()
def generate_voice(script: str) -> bytes:
    """Convert script text to MP3 audio bytes via ElevenLabs."""
    resp = requests.post(
        ELEVENLABS_URL,
        headers=_HEADERS,
        json={
            "text": script,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": _VOICE_SETTINGS,
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.content
