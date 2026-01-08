from __future__ import annotations

from typing import Optional

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base

try:
    from pgvector.sqlalchemy import Vector  # pip install pgvector
except Exception as e:
    raise RuntimeError("Missing dependency 'pgvector'. Install: pip install pgvector") from e


class Chunk(Base):
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # SERIAL

    doc_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=True,
    )

    text: Mapped[str] = mapped_column(Text, nullable=False)

    embedding: Mapped[Optional[list[float]]] = mapped_column(
        Vector(768),
        nullable=True,
    )

    document: Mapped[Optional["Document"]] = relationship(back_populates="chunks") # type: ignore
