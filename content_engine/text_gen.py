"""Text generation: tagline, blog intro, social posts via OpenRouter LLM."""

from config import OR_TEXT_IMAGE_KEY, TEXT_MODEL, FEW_SHOT
from utils import retry, or_chat, parse_json


def _examples(tone: str) -> str:
    rows = FEW_SHOT.get(tone, FEW_SHOT["Premium"])
    return "\n".join(f'  {brand}: "{tag}"' for brand, tag in rows)


# ── Tagline (few-shot prompting) ──────────────────────────────────────────────
@retry()
def generate_tagline(product: str, audience: str, tone: str) -> str:
    system = (
        "You are an award-winning creative director.\n"
        "Generate exactly ONE marketing tagline.\n"
        "Rules: max 10 words · no quotes · no hashtags · match the tone exactly.\n"
        "Output ONLY the tagline, nothing else."
    )
    user = (
        f"Tone examples ({tone}):\n{_examples(tone)}\n\n"
        f"Product: {product}\nAudience: {audience}\nTone: {tone}"
    )
    return or_chat(OR_TEXT_IMAGE_KEY, TEXT_MODEL, system, user)


# ── Blog intro (role prompting) ───────────────────────────────────────────────
@retry()
def generate_blog(product: str, audience: str, tone: str, tagline: str) -> str:
    system = (
        "You are a Senior Content Strategist.\n"
        f"Audience: {audience} | Product: {product} | Tone: {tone} | Tagline: {tagline}\n"
        "Write exactly 200 words. Start with a hook. Explain the problem solved. "
        "Introduce the product naturally. Use the tagline once. End with curiosity."
    )
    return or_chat(OR_TEXT_IMAGE_KEY, TEXT_MODEL, system,
                   f"Write the 200-word blog introduction for {product}.")


# ── Social posts (structured JSON output) ─────────────────────────────────────
@retry()
def generate_social_posts(product: str, audience: str, tone: str, tagline: str) -> dict:
    system = (
        "You are a social media expert.\n"
        'Return ONLY valid JSON: {"twitter":"","instagram":"","linkedin":""}\n'
        "Character limits: twitter ≤ 280, instagram ≤ 2200, linkedin ≤ 700.\n"
        "No markdown, no extra text."
    )
    user = (
        f"Product: {product} | Audience: {audience} | Tone: {tone} | Tagline: {tagline}"
    )
    return parse_json(or_chat(OR_TEXT_IMAGE_KEY, TEXT_MODEL, system, user))
