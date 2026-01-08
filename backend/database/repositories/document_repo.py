from __future__ import annotations

from typing import Optional

from sqlalchemy import delete, select, Select
from sqlalchemy.orm import Session
from sqlalchemy.engine import Result

from database.models import Document


class DocumentRepo:
    def create(
        self,
        session: Session,
        *,
        name: str,
    ) -> Document:
        doc: Document = Document(name=name)
        session.add(doc)
        session.flush()  # get doc.id without commit
        return doc

    def get(
        self,
        session: Session,
        doc_id: int,
    ) -> Optional[Document]:
        stmt: Select[tuple[Document]] = select(Document).where(Document.id == doc_id)
        res: Result[tuple[Document]] = session.execute(stmt)
        return res.scalar_one_or_none()

    def delete(
        self,
        session: Session,
        doc_id: int,
    ) -> None:
        stmt = delete(Document).where(Document.id == doc_id)
        session.execute(stmt)
