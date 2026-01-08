from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, TypedDict

from sqlalchemy import insert, select, text
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement, Label

from backend.database.models import Chunk


class ChunkInsert(TypedDict):
    text: str
    embedding: Optional[List[float]]


class ChunkRow(TypedDict):
    doc_id: int
    text: str
    embedding: Optional[List[float]]


SimilarityResult = Tuple[Chunk, float]


class ChunkRepo:
    def bulk_create(
        self,
        session: Session,
        *,
        doc_id: int,
        chunks: List[ChunkInsert],
    ) -> None:
        rows: List[ChunkRow] = []
        for c in chunks:
            rows.append(
                {
                    "doc_id": doc_id,
                    "text": c["text"],
                    "embedding": c.get("embedding"),
                }
            )
        if not rows:
            return

        session.execute(insert(Chunk).values(rows))

    def similarity_search(
        self,
        session: Session,
        *,
        query_embedding: List[float],
        top_k: int,
        doc_id: Optional[int] = None,
    ) -> List[SimilarityResult]:
        """
        Returns [(Chunk, score), ...], where score = 1 - cosine_distance (pgvector <=>).
        Uses SQLAlchemy text() with bound parameters to prevent SQL injection.
        """
        if top_k < 1:
            return []

        # Convert numpy array to list
        if hasattr(query_embedding, "tolist"):
            query_embedding = query_embedding.tolist()
        
        # Increase IVFFlat index probes for better recall
        session.execute(text("SET LOCAL ivfflat.probes = 50"))
        
        # Build query with bound parameters (safe from SQL injection)
        if doc_id is not None:
            query = text("""
                SELECT id, doc_id, text, embedding,
                       1.0 - (embedding <=> CAST(:embedding AS vector)) AS score
                FROM chunks
                WHERE embedding IS NOT NULL AND doc_id = :doc_id
                ORDER BY (embedding <=> CAST(:embedding2 AS vector)) ASC
                LIMIT :limit
            """)
            result = session.execute(
                query,
                {
                    "embedding": query_embedding,
                    "embedding2": query_embedding,
                    "doc_id": doc_id,
                    "limit": top_k
                }
            )
        else:
            query = text("""
                SELECT id, doc_id, text, embedding,
                       1.0 - (embedding <=> CAST(:embedding AS vector)) AS score
                FROM chunks
                WHERE embedding IS NOT NULL
                ORDER BY (embedding <=> CAST(:embedding2 AS vector)) ASC
                LIMIT :limit
            """)
            result = session.execute(
                query,
                {
                    "embedding": query_embedding,
                    "embedding2": query_embedding,
                    "limit": top_k
                }
            )
        
        rows = result.fetchall()
        
        # Convert to (Chunk, score) tuples
        results = []
        for row in rows:
            chunk = Chunk(id=row[0], doc_id=row[1], text=row[2], embedding=None)
            score = float(row[4])
            results.append((chunk, score))
        
        return results

