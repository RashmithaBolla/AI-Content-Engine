"""Voiceover generation using edge-tts (free, no API key needed)."""

import asyncio
import tempfile
import os
import edge_tts
from utils import retry

# Tone → voice mapping (edge-tts voice names)
TONE_VOICES: dict[str, str] = {
    "Premium": "en-US-GuyNeural",        # deep, authoritative male
    "Playful": "en-US-AnaNeural",        # cheerful, young female
    "Eco":     "en-GB-SoniaNeural",      # warm, natural British female
    "Modern":  "en-US-JennyNeural",      # clear, professional female
    "Luxury":  "en-GB-RyanNeural",       # smooth, rich British male
    "Minimal": "en-US-AriaNeural",       # calm, neutral female
}


def _build_script(product: str, tagline: str) -> str:
    """Build a short voiceover script from the tagline."""
    return f"Introducing {product}. {tagline}"


async def _synthesize(text: str, voice: str, output_path: str) -> None:
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)


@retry()
def generate_voice(product: str, tagline: str, tone: str) -> bytes:
    """
    Generate an MP3 voiceover using edge-tts.
    Returns raw MP3 bytes.
    """
    voice  = TONE_VOICES.get(tone, TONE_VOICES["Modern"])
    script = _build_script(product, tagline)

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmp_path = f.name

    try:
        asyncio.run(_synthesize(script, voice, tmp_path))
        with open(tmp_path, "rb") as f:
            return f.read()
    finally:
        os.unlink(tmp_path)
