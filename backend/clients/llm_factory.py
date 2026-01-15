"""
LLM Factory - автоматично обирає правильний клієнт на основі env змінних
"""
from __future__ import annotations

import os
from typing import Literal

from clients.llm_client import LLMClient
from clients.ollama_llm_client import OllamaLLMClient
from clients.openai_llm_client import OpenAILLMClient


LLMProvider = Literal["ollama", "openai"]


def create_llm_client(provider: LLMProvider | None = None) -> LLMClient:
    """
    Створює LLM клієнт на основі LLM_PROVIDER змінної.
    
    Args:
        provider: Явно вказаний провайдер. Якщо None - читає з env
        
    Returns:
        LLMClient instance (OllamaLLMClient або OpenAILLMClient)
        
    Raises:
        ValueError: Якщо провайдер невідомий або не налаштований
    """
    if provider is None:
        provider = os.environ.get("LLM_PROVIDER", "ollama").lower()
    
    if provider == "ollama":
        return _create_ollama_client()
    elif provider == "openai":
        return _create_openai_client()
    else:
        raise ValueError(
            f"Unknown LLM_PROVIDER: {provider}. "
            f"Supported: 'ollama', 'openai'"
        )


def _create_ollama_client() -> OllamaLLMClient:
    """Створює Ollama клієнт з перевіркою конфігурації"""
    base_url = os.environ.get("OLLAMA_BASE_URL")
    model = os.environ.get("OLLAMA_MODEL")
    
    if not base_url:
        raise ValueError(
            "OLLAMA_BASE_URL not set. "
            "Please configure Ollama endpoint in .env"
        )
    
    if not model:
        raise ValueError(
            "OLLAMA_MODEL not set. "
            "Please specify model name in .env (e.g., llama3.2:3b)"
        )
    
    return OllamaLLMClient(
        host=base_url,
        model=model,
    )


def _create_openai_client() -> OpenAILLMClient:
    """Створює OpenAI клієнт з перевіркою конфігурації"""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY not set. "
            "Please configure OpenAI API key in .env for development"
        )
    
    return OpenAILLMClient(
        api_key=api_key,
        model=os.environ.get("OPENAI_MODEL"),
    )
