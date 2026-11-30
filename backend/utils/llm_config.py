import os
import time

from openai import RateLimitError

# Groq OpenAI-compatible endpoint
GROQ_BASE_URL = "https://api.groq.com/openai/v1"


def get_model():
    """Resolve model at call time so .env is loaded first."""
    return os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def chat_create_with_retry(client, *, max_retries: int = 4, **kwargs):
    """Call chat.completions.create with backoff on Groq rate limits."""
    delay = 1.5
    last_exc = None
    for attempt in range(max_retries + 1):
        try:
            return client.chat.completions.create(**kwargs)
        except RateLimitError as exc:
            last_exc = exc
            if attempt >= max_retries:
                break
            # Honor Retry-After when present; otherwise exponential backoff.
            retry_after = None
            headers = getattr(exc, "response", None)
            if headers is not None:
                retry_after = headers.headers.get("retry-after") or headers.headers.get("Retry-After")
            try:
                wait = float(retry_after) if retry_after else delay
            except (TypeError, ValueError):
                wait = delay
            time.sleep(min(max(wait, 0.5), 20))
            delay = min(delay * 2, 12)
    raise last_exc
