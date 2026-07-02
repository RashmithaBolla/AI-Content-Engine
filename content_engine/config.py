"""Central configuration — API keys, model slugs, endpoints, tone mappings."""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Two separate OpenRouter API keys ─────────────────────────────────────────
# Key 1: used for text generation AND image generation
OR_TEXT_IMAGE_KEY: str = os.getenv("OPENROUTER_TEXT_IMAGE_API_KEY", "")
# Key 2: used exclusively for video generation
OR_VIDEO_KEY: str      = os.getenv("OPENROUTER_VIDEO_API_KEY", "")

# ── OpenRouter base URL ───────────────────────────────────────────────────────
OR_BASE: str = "https://openrouter.ai/api/v1"

# ── Model slugs ───────────────────────────────────────────────────────────────
TEXT_MODEL:  str = "openrouter/free"      # free model router — no credits needed
# IMAGE: handled by Pollinations.ai (free, no key needed) — see image_gen.py
VIDEO_MODEL: str = "alibaba/wan-2.7:free" # free WAN video generation

# ── Image generation settings (Pollinations) ──────────────────────────────────
IMAGE_WIDTH:  int = 1024   # pixels (16:9 with height=576)
IMAGE_HEIGHT: int = 576

# ── Video generation settings ─────────────────────────────────────────────────
VIDEO_RESOLUTION: str = "720p"
VIDEO_ASPECT:     str = "16:9"
VIDEO_DURATION:   int = 5         # seconds
POLL_INTERVAL:    int = 15        # seconds between status polls
POLL_TIMEOUT:     int = 600       # max wait seconds

# ── Retry ─────────────────────────────────────────────────────────────────────
MAX_RETRIES: int = 2

# ── Motion prompt (constant) ──────────────────────────────────────────────────
MOTION_PROMPT: str = (
    "Slow cinematic push-in. Gentle camera movement. Soft lighting changes. "
    "Premium commercial quality. Mostly static background. Duration between five and eight seconds."
)

# ── Tone → image style mapping ────────────────────────────────────────────────
TONE_STYLES: dict[str, dict] = {
    "Premium": {"style": "photorealistic studio product photography",   "lighting": "luxury studio lighting"},
    "Playful": {"style": "bright colorful illustration",                "lighting": "vibrant natural light"},
    "Eco":     {"style": "watercolor with natural earth tones",          "lighting": "soft diffused daylight"},
    "Modern":  {"style": "clean minimalist design photography",         "lighting": "cool neutral lighting"},
    "Luxury":  {"style": "editorial luxury photography",                "lighting": "dramatic chiaroscuro"},
    "Minimal": {"style": "flat vector illustration",                    "lighting": "even white soft light"},
}

# ── Few-shot tagline examples per tone ────────────────────────────────────────
FEW_SHOT: dict[str, list[tuple[str, str]]] = {
    "Premium": [("Rolex", "Time Perfected."), ("Apple", "Think Different.")],
    "Playful": [("LEGO", "Build Your World."), ("M&Ms", "Melts in Your Mouth, Not in Your Hands.")],
    "Eco":     [("Patagonia", "We're In Business To Save Our Planet."), ("The Body Shop", "Enrich Not Exploit.")],
    "Modern":  [("Tesla", "Accelerating the World's Transition to Sustainable Energy."), ("Samsung", "Do What You Can't.")],
    "Luxury":  [("Chanel", "To Be Irreplaceable One Must Always Be Different."), ("Bentley", "Be Extraordinary.")],
    "Minimal": [("Muji", "Lower Price, Better Living."), ("Everlane", "Radical Transparency.")],
}
