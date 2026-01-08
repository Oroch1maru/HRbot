# backend/services/vector_search.py
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from backend.database.models import Chunk
from backend.database.repositories.chunk_repo import ChunkRepo

SimilarityResult = Tuple[Chunk, float]


class VectorSearchService:
    def __init__(self, chunk_repo: ChunkRepo) -> None:
        self.chunk_repo: ChunkRepo = chunk_repo

    def search(
        self,
        session: Session,
        *,
        query_embedding: List[float],
        top_k: int = 5,
        doc_id: Optional[int] = None,
    ) -> List[SimilarityResult]:

        return self.chunk_repo.similarity_search(
            session,
            query_embedding=query_embedding,
            top_k=top_k,
            doc_id=doc_id,
        )
