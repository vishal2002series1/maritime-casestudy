"""Azure OpenAI client — centralized, safe, with retry."""
from __future__ import annotations

import logging
from typing import Optional

from openai import AzureOpenAI

from backend.config import (
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_KEY,
    AZURE_OPENAI_DEPLOYMENT,
    AZURE_OPENAI_API_VERSION,
)

logger = logging.getLogger(__name__)

_client: Optional[AzureOpenAI] = None


def get_client() -> Optional[AzureOpenAI]:
    """Get or create Azure OpenAI client. Returns None if not configured."""
    global _client
    if _client is not None:
        return _client
    if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_KEY:
        logger.warning("Azure OpenAI not configured — set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY")
        return None
    _client = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        api_version=AZURE_OPENAI_API_VERSION,
    )
    return _client


def chat_completion(
    messages: list[dict],
    temperature: float = 0.3,
    max_tokens: int = 1500,
    deployment: str = AZURE_OPENAI_DEPLOYMENT,
) -> Optional[str]:
    """Send a chat completion request. Returns assistant message content or None on failure."""
    client = get_client()
    if client is None:
        return None
    try:
        response = client.chat.completions.create(
            model=deployment,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error("Azure OpenAI call failed: %s", e)
        return None


def is_configured() -> bool:
    """Check if Azure OpenAI credentials are set."""
    return bool(AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY)
