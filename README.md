# AI Content Engine

Generate a full marketing campaign — tagline, blog, social posts, hero image, and promotional video — from a single product brief. **100% OpenRouter** — no other AI service accounts needed.

## What It Generates

| Asset | Model | API |
|-------|-------|-----|
| Tagline, Blog, Social Posts | `openai/gpt-4o` | OpenRouter `/chat/completions` |
| Hero Image | `openai/gpt-image-1` | OpenRouter `/api/v1/images` |
| Promotional Video | `google/veo-3.1-lite` | OpenRouter `/api/v1/videos` |

## Setup

```bash
cd content_engine
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your two OpenRouter API keys:

```env
OPENROUTER_TEXT_IMAGE_API_KEY=sk-or-...   # for text + image
OPENROUTER_VIDEO_API_KEY=sk-or-...        # for video only
```

Get keys at → https://openrouter.ai/keys

## Run

```bash
streamlit run app.py
```

## Pipeline

```
Product Brief
    ↓
[1] Tagline       (few-shot prompting)
    ↓
[2] Blog Intro    (role prompting, 200 words)
    ↓
[3] Social Posts  (structured JSON — Twitter / Instagram / LinkedIn)
    ↓
[4] Hero Image    (prompt built from tone mapping)
    ↓
[5] Promo Video   (image-to-video, async polling)
```

## Project Structure

```
content_engine/
├── app.py          Streamlit UI & pipeline orchestration
├── config.py       API keys, model slugs, tone mappings, constants
├── text_gen.py     Tagline · Blog · Social posts
├── image_gen.py    Hero image via OpenRouter Image API
├── video_gen.py    Promotional video via OpenRouter Video API (async)
├── utils.py        Retry decorator · HTTP helper · JSON parser
├── requirements.txt
├── .env.example
└── assets/
```

## Notes

- Video generation is asynchronous and can take 1–5 minutes. The app polls automatically.
- To swap models, edit `IMAGE_MODEL` or `VIDEO_MODEL` in `config.py`. Any OpenRouter-supported slug works.
