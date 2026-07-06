"""Claude wrapper. Returns None when no API key is configured or on any API
error, so every call site must have a template fallback."""
import os
from typing import Optional

MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5")


def enabled() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def generate(prompt: str, max_tokens: int = 800) -> Optional[str]:
    if not enabled():
        return None
    try:
        import anthropic
        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text.strip()
    except Exception:
        return None
