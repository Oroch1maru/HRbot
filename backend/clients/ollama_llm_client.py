from __future__ import annotations

import os
from typing import Dict, List

from  ollama import AsyncClient

from clients.llm_client import LLMClient, LLMResponse


class OllamaLLMClient(LLMClient):
    def __init__(
        self,
        *,
        host: str | None = None,
        model: str | None = None,
        timeout_seconds: int | None = None,
    ) -> None:
        self._host = (
            host
            or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        self._model = model or os.environ.get(
            "OLLAMA_MODEL", "llama3.2:3b-instruct-q4_K_M"
        )
        self._timeout = timeout_seconds or int(
            os.environ.get("OLLAMA_TIMEOUT_SECONDS", "120")
        )

        self._client = AsyncClient(
            host=self._host,
            timeout=self._timeout,
        )

    async def generate(
        self,
        *,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        response = await self._client.chat(
            model=self._model,
            messages=messages,
            options={
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        )

        return {
            "text": response["message"]["content"],
            "usage": {
                "prompt_tokens": response.get("prompt_eval_count", 0),
                "completion_tokens": response.get("eval_count", 0),
                "total_tokens": response.get("prompt_eval_count", 0)
                + response.get("eval_count", 0),
            },
        }
