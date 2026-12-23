"""Llama/Ollama integration."""

import httpx
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_ollama import ChatOllama


class LLMUnavailableError(RuntimeError):
    """Raised when Ollama or the configured model is unavailable."""


def create_llm(
    base_url: str,
    model: str,
    temperature: float,
    timeout: int,
) -> BaseChatModel:
    return ChatOllama(
        base_url=base_url,
        model=model,
        temperature=temperature,
        timeout=timeout,
    )


def check_ollama_health(base_url: str, timeout: float = 3.0) -> tuple[bool, str]:
    try:
        response = httpx.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout)
        if response.status_code == 200:
            return True, "reachable"
        return False, f"Ollama returned HTTP {response.status_code}"
    except httpx.RequestError:
        return False, "Ollama server is unreachable"
