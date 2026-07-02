"""Hero image generation via Pollinations.ai (free, no API key required)."""

import requests
from urllib.parse import quote
from config import TONE_STYLES
from utils import retry


def build_image_prompt(product: str, tagline: str, tone: str) -> str:
    """Construct a structured image prompt from subject + style + composition + lighting."""
    s = TONE_STYLES.get(tone, TONE_STYLES["Premium"])
    return (
        f"A {s['style']} hero image of {product}. "
        f"Concept: '{tagline}'. "
        f"{s['lighting']}. Centered composition. "
        f"16:9 aspect ratio. No text. No logos. No watermarks."
    )


@retry()
def generate_image(product: str, tagline: str, tone: str) -> bytes:
    """
    Call Pollinations.ai image API — completely free, no API key needed.
    Returns raw PNG bytes.
    """
    prompt = build_image_prompt(product, tagline, tone)
    encoded = quote(prompt)

    # width=1024, height=576 gives 16:9, model=flux is the default high-quality model
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=576&model=flux&nologo=true"

    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    return resp.content
