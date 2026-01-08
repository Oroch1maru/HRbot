from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, TypedDict


class LLMUsage(TypedDict):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class LLMResponse(TypedDict):
    text: str
    usage: LLMUsage


class LLMClient(ABC):
    @abstractmethod
    def generate(
        self,
        *,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        """
        messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
        """
        raise NotImplementedError
