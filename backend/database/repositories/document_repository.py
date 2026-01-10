from __future__ import annotations

from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models.document import Document

def create(session: Session, name: str, file_size: int) -> Document:
        doc = Document(name=name, file_size=file_size)
        session.add(doc)
        session.flush()
        return doc

def get_by_id(session: Session, doc_id: int) -> Optional[Document]:
    stmt = select(Document).where(Document.id == doc_id)
    return session.execute(stmt).scalar_one_or_none()

def get_by_name(session: Session, name: str) -> Optional[Document]:
    documents = select(Document).where(Document.name == name)
    return session.execute(documents).scalar_one_or_none()

def list_docs(session: Session, limit: int = 50, offset: int = 0) -> list[Document]:
    documents = select(Document).order_by(Document.created_at.desc()).limit(limit).offset(offset)
    return list(session.execute(documents).scalars().all())

def delete(session: Session, doc: Document) -> None:
    session.delete(doc)