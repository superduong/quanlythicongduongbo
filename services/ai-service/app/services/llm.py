"""LLM provider abstraction — OpenAI, DeepSeek, or offline fallback."""

import os

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from rcpm_common.config import get_settings


def is_llm_available() -> bool:
    """True if a real API key is configured for the active provider."""
    settings = get_settings()
    provider = os.getenv("LLM_PROVIDER", settings.llm_provider).lower()

    if provider == "deepseek":
        key = os.getenv("DEEPSEEK_API_KEY", "") or settings.__dict__.get("deepseek_api_key", "")
        return bool(key and key.startswith("sk"))
    if provider == "qwen":
        key = os.getenv("QWEN_API_KEY", "")
        return bool(key)

    key = settings.openai_api_key or ""
    return bool(key and (key.startswith("sk-") or key.startswith("sk_proj")))


def get_llm(temperature: float = 0.1) -> BaseChatModel:
    settings = get_settings()
    provider = os.getenv("LLM_PROVIDER", settings.llm_provider).lower()

    if provider == "deepseek":
        return ChatOpenAI(
            model=os.getenv("LLM_MODEL", "deepseek-chat"),
            api_key=os.getenv("DEEPSEEK_API_KEY", ""),
            base_url="https://api.deepseek.com",
            temperature=temperature,
        )

    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.openai_api_key,
        temperature=temperature,
    )
