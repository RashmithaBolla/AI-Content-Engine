"""AI Content Engine — Streamlit application."""

import streamlit as st
from config     import OR_TEXT_IMAGE_KEY, OR_VIDEO_KEY
from text_gen   import generate_tagline, generate_blog, generate_social_posts
from image_gen  import generate_image
from voice_gen  import generate_voice
from video_gen  import generate_video, merge_audio_video
from utils      import missing_keys

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="AI Content Engine", page_icon="🚀", layout="wide")
st.title("🚀 AI Content Engine")
st.caption("Generate a complete marketing campaign from a single product brief.")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📝 Product Brief")
    product  = st.text_input("Product Name",    placeholder="e.g. BambooSip Water Bottle")
    audience = st.text_input("Target Audience", placeholder="e.g. Health-conscious millennials")
    tone     = st.selectbox("Brand Tone", ["Premium", "Playful", "Eco", "Modern", "Luxury", "Minimal"])
    generate = st.button("✨ Generate Campaign", type="primary", use_container_width=True)
    st.divider()
    st.caption("Powered by OpenRouter + Pollinations + Edge TTS")

# ── Missing-key warning ───────────────────────────────────────────────────────
absent = missing_keys(
    ("OPENROUTER_TEXT_IMAGE_API_KEY", OR_TEXT_IMAGE_KEY),
    ("OPENROUTER_VIDEO_API_KEY",      OR_VIDEO_KEY),
)
if absent:
    st.warning(f"⚠️ Missing keys in `.env`: {', '.join(absent)}")

# ── Idle state ────────────────────────────────────────────────────────────────
if not generate:
    st.info("👈 Fill in your product brief and click **Generate Campaign**.")
    st.stop()

# ── Validation ────────────────────────────────────────────────────────────────
if not product or not audience:
    st.error("Please enter both Product Name and Target Audience.")
    st.stop()
if absent:
    st.error(f"Cannot generate — configure these keys first: {', '.join(absent)}")
    st.stop()

# ═════════════════════════════════════════════════════════════════════════════
# Pipeline
# ═════════════════════════════════════════════════════════════════════════════
left, right = st.columns(2, gap="large")

# ── Step 1 — Campaign Tagline ─────────────────────────────────────────────────
with st.spinner("Step 1/6 — Generating tagline…"):
    try:
        tagline: str = generate_tagline(product, audience, tone)
    except Exception as exc:
        st.error(f"❌ Tagline failed: {exc}")
        st.stop()

# ── Step 2 — Blog Introduction ────────────────────────────────────────────────
with st.spinner("Step 2/6 — Writing blog introduction…"):
    try:
        blog: str = generate_blog(product, audience, tone, tagline)
    except Exception as exc:
        st.error(f"❌ Blog failed: {exc}")
        blog = ""

# ── Step 3 — Social Media Posts ───────────────────────────────────────────────
with st.spinner("Step 3/6 — Creating social media posts…"):
    try:
        posts: dict = generate_social_posts(product, audience, tone, tagline)
    except Exception as exc:
        st.error(f"❌ Social posts failed: {exc}")
        posts = {}

# ── Step 4 — Hero Image ───────────────────────────────────────────────────────
with st.spinner("Step 4/6 — Generating hero image… (~30 s)"):
    try:
        image_bytes: bytes = generate_image(product, tagline, tone)
    except Exception as exc:
        st.error(f"❌ Image generation failed: {exc}")
        image_bytes = b""

# ── Step 5 — Voiceover ────────────────────────────────────────────────────────
with st.spinner("Step 5/6 — Generating voiceover…"):
    try:
        audio_bytes: bytes = generate_voice(product, tagline, tone)
    except Exception as exc:
        st.error(f"❌ Voiceover failed: {exc}")
        audio_bytes = b""

# ── Step 6 — Promotional Video ────────────────────────────────────────────────
video_bytes: bytes = b""
if image_bytes:
    with st.spinner("Step 6/6 — Generating promotional video… (1–5 min)"):
        try:
            silent_video = generate_video(image_bytes)
            if audio_bytes:
                video_bytes = merge_audio_video(silent_video, audio_bytes)
            else:
                video_bytes = silent_video
        except Exception as exc:
            st.error(f"❌ Video generation failed: {exc}")

# ═════════════════════════════════════════════════════════════════════════════
# Display
# ═════════════════════════════════════════════════════════════════════════════
with left:
    # Tagline
    st.subheader("🏷️ Campaign Tagline")
    st.markdown(f"### _{tagline}_")

    # Blog
    if blog:
        with st.expander("📝 Blog Introduction", expanded=True):
            st.write(blog)

    # Social posts
    if posts:
        st.subheader("📱 Social Media Posts")
        tw, ig, li = st.tabs(["🐦 Twitter", "📸 Instagram", "💼 LinkedIn"])
        with tw: st.text_area("Twitter",   posts.get("twitter",   ""), height=100, label_visibility="collapsed")
        with ig: st.text_area("Instagram", posts.get("instagram", ""), height=180, label_visibility="collapsed")
        with li: st.text_area("LinkedIn",  posts.get("linkedin",  ""), height=140, label_visibility="collapsed")

    # Voiceover preview
    if audio_bytes:
        st.subheader("🎙️ Voiceover")
        st.audio(audio_bytes, format="audio/mp3")

with right:
    # Hero image
    if image_bytes:
        st.subheader("🖼️ Hero Image")
        st.image(image_bytes, use_container_width=True)

    # Promotional video (with audio)
    if video_bytes:
        st.subheader("🎬 Promotional Video")
        st.video(video_bytes)

st.success("✅ Campaign generated successfully!")
