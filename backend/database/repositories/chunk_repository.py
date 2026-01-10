from __future__ import annotations

from typing import Iterable, Sequence

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from database.models.chunk import Chunk


def create_chunk( session: Session, doc_id: int, text: str, embedding: Sequence[float] | None) -> Chunk:
    chunk = Chunk(
        doc_id=doc_id,
        text=text,
        embedding=embedding,
    )
    session.add(chunk)
    session.flush()
    return chunk


def bulk_create_chunks( session: Session, doc_id: int, chunks: Iterable[tuple[str, Sequence[float] | None]]) -> list[Chunk]:
    created: list[Chunk] = []

    for text, embedding in chunks:
        chunk = create_chunk(
            session,
            doc_id=doc_id,
            text=text,
            embedding=embedding,
        )
        created.append(chunk)

    return created


def delete_chunks_by_doc_id(session: Session, *, doc_id: int) -> int:
    stmt = delete(Chunk).where(Chunk.doc_id == doc_id)
    result = session.execute(stmt)
    return result.rowcount


def list_chunks_by_doc_id(session: Session, *, doc_id: int) -> list[Chunk]:
    stmt = (
        select(Chunk)
        .where(Chunk.doc_id == doc_id)
        .order_by(Chunk.id)
    )
    return session.execute(stmt).scalars().all()



def similarity_search( session: Session, query_embedding: Sequence[float], top_k: int, doc_id: int | None = None) -> list[tuple[Chunk, float]]:
    if top_k <= 0:
        raise ValueError("top_k must be > 0")

    distance = Chunk.embedding.cosine_distance(query_embedding).label("distance")

    stmt = (
        select(Chunk, distance)
        .where(Chunk.embedding.is_not(None))
        .order_by(distance.asc())
        .limit(top_k)
    )

    if doc_id is not None:
        stmt = stmt.where(Chunk.doc_id == doc_id)

    rows = session.execute(stmt).all()
    return [(chunk, float(dist)) for chunk, dist in rows]