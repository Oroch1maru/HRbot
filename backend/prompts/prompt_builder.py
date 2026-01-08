from __future__ import annotations

from typing import Dict, List, Protocol, Sequence, Tuple, TypedDict


class Source(TypedDict):
    doc_id: int
    chunk_id: int
    score: float


# (Chunk, score). Chunk must have: id, doc_id, text
SimilarityResult = Tuple[object, float]


class PromptBuilder(Protocol):
    def format_context(
        self,
        results: Sequence[SimilarityResult],
        *,
        max_chars: int = 8000,
    ) -> tuple[str, List[Source]]:
        """Return context text and source metadata from retrieved chunks."""
        ...

    def build_messages(
        self,
        *,
        query: str,
        context: str,
    ) -> List[Dict[str, str]]:
        """Return chat messages (system + user) for the LLM."""
        ...