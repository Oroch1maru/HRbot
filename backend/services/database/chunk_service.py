from __future__ import annotations

from typing import Optional, Sequence

from database.session import get_session
from database.repositories.chunk_repository import similarity_search
from database.models.chunk import Chunk

def vector_search(query_embedding: Sequence[float], top_k: int = 5, doc_id: Optional[int] = None) -> list[tuple[Chunk, float]]:
    session_gen = get_session()
    session = next(session_gen)

    try:
        return similarity_search(
            session,
            query_embedding=query_embedding,
            top_k=top_k,
            doc_id=doc_id,
        )
    finally:
        session_gen.close()