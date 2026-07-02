"""Shared utilities: retry decorator, HTTP helper, JSON parser, key checker."""

import json
import time
import functools
import requests
from typing import Any, Callable
from config import MAX_RETRIES, OR_BASE


def retry(max_attempts: int = MAX_RETRIES) -> Callable:
    """Decorator: retry on any exception with exponential back-off."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last: Exception | None = None
            for attempt in range(max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last = exc
                    if attempt < max_attempts:
                        time.sleep(2 ** attempt)
            raise last  # type: ignore[misc]
        return wrapper
    return decorator


def or_chat(api_key: str, model: str, system: str, user: str) -> str:
    """POST to OpenRouter /chat/completions, return content string."""
    resp = requests.post(
        f"{OR_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": model, "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ]},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def parse_json(raw: str) -> dict:
    """Strip optional markdown fences and parse JSON."""
    raw = raw.strip()
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = (parts[1].lstrip("json")).strip() if len(parts) > 1 else raw
    return json.loads(raw)


def missing_keys(*pairs: tuple[str, str]) -> list[str]:
    """Return names of env vars whose value is empty."""
    return [name for name, val in pairs if not val]
