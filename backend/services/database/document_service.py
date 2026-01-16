from __future__ import annotations
from datetime import datetime
from typing import Iterable, Sequence

from sqlalchemy.orm import Session

from database.models.document import Document
from database.repositories.document_repository import (
    get_by_id,
    get_by_name,
    create,
    list_docs,
    delete,
)

from database.repositories.chunk_repository import (
    bulk_create_chunks,
    delete_chunks_by_doc_id
)

from database.session import get_session


def create_document( name: str, file_size: int, chunks: Iterable[tuple[str, Sequence[float] | None]]) -> Document:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        existing = get_by_name(session, name=name)
        if existing is not None:
            raise ValueError(f"Document '{name}' already exists")

        doc = create(session, name=name, file_size=file_size)
        bulk_create_chunks(session, doc_id=doc.id, chunks=chunks)

        session.commit()
        return doc
    except Exception:
        session.rollback()
        raise
    finally:
        session_gen.close()


def create_or_update( name: str, file_size: int, chunks: Iterable[tuple[str, Sequence[float] | None]]) -> bool:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        doc = get_by_name(session, name=name)

        if doc is None:
            doc = create(session, name=name, file_size=file_size)
            created = True
        else:
            doc.file_size = file_size
            doc.created_at = datetime.now()  # treat as last updated/indexed
            session.flush()
            created = False

        delete_chunks_by_doc_id(session, doc_id=doc.id)
        bulk_create_chunks(session, doc_id=doc.id, chunks=chunks)

        session.commit()
        return created
    except Exception:
        session.rollback()
        raise
    finally:
        session_gen.close()

def get_document(*, doc_id: int) -> Document:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        doc = get_by_id(session, doc_id=doc_id)
        if doc is None:
            raise ValueError(f"Document id={doc_id} not found")
        return doc
    finally:
        session_gen.close()


def list_documents(*, limit: int = 50, offset: int = 0) -> list[Document]:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        return list_docs(session, limit=limit, offset=offset)
    finally:
        session_gen.close()


def delete_document(*, doc_id: int) -> None:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        doc = get_by_id(session, doc_id=doc_id)
        if doc is None:
            raise ValueError(f"Document id={doc_id} not found")

        delete(session, doc=doc)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session_gen.close()
