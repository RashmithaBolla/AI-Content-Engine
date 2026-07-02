"""
Promotional video generation via OpenRouter async Video API.

Workflow:
  1. POST /api/v1/videos  → job_id + polling_url
  2. Poll polling_url until status == "completed" | "failed"
  3. Download video bytes from unsigned_urls[0]
"""

import time
import base64
import requests
from config import (
    OR_VIDEO_KEY, OR_BASE,
    VIDEO_MODEL, VIDEO_RESOLUTION, VIDEO_ASPECT, VIDEO_DURATION,
    MOTION_PROMPT, POLL_INTERVAL, POLL_TIMEOUT,
)
from utils import retry

_HEADERS = lambda key: {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


@retry()
def generate_video(image_bytes: bytes) -> bytes:
    """
    Submit an image-to-video job, poll until done, return MP4 bytes.

    image_bytes: raw PNG bytes of the hero image (used as first frame).
    """
    # Encode image as a base64 data URI for frame_images
    b64_img   = base64.b64encode(image_bytes).decode()
    data_uri  = f"data:image/png;base64,{b64_img}"

    # Step 1 — submit job
    payload = {
        "model":      VIDEO_MODEL,
        "prompt":     MOTION_PROMPT,
        "duration":   VIDEO_DURATION,
        "resolution": VIDEO_RESOLUTION,
        "aspect_ratio": VIDEO_ASPECT,
        "frame_images": [
            {
                "type":       "image_url",
                "image_url":  {"url": data_uri},
                "frame_type": "first_frame",
            }
        ],
    }

    submit = requests.post(
        f"{OR_BASE}/videos",
        headers=_HEADERS(OR_VIDEO_KEY),
        json=payload,
        timeout=60,
    )
    submit.raise_for_status()
    job      = submit.json()
    job_id   = job["id"]
    poll_url = job.get("polling_url", f"{OR_BASE}/videos/{job_id}")

    # Step 2 — poll for completion
    deadline = time.time() + POLL_TIMEOUT
    while time.time() < deadline:
        time.sleep(POLL_INTERVAL)
        status_resp = requests.get(poll_url, headers=_HEADERS(OR_VIDEO_KEY), timeout=30)
        status_resp.raise_for_status()
        data   = status_resp.json()
        status = data.get("status", "")

        if status == "completed":
            video_url = data["unsigned_urls"][0]
            video_resp = requests.get(
                video_url,
                headers={"Authorization": f"Bearer {OR_VIDEO_KEY}"},
                timeout=120,
            )
            video_resp.raise_for_status()
            return video_resp.content

        if status in ("failed", "cancelled", "expired"):
            raise RuntimeError(f"Video job {status}: {data.get('error', 'unknown')}")

    raise TimeoutError(f"Video job {job_id} did not complete within {POLL_TIMEOUT}s")
