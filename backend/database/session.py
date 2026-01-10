# db/session.py
from __future__ import annotations

from typing import Generator
from sqlalchemy.orm import Session, sessionmaker

from .engine import get_engine

_SessionFactory: sessionmaker[Session] = sessionmaker(
    bind=get_engine(),
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

def get_session() -> Generator[Session, None, None]:
    """
    Provides one SQLAlchemy Session per use case / HTTP request.

    Transaction boundaries are controlled in the service layer.
    This provider is responsible only for:
    - creating the session,
    - rolling back on unhandled exceptions,
    - and closing the session.
    """

    session = _create_session()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _create_session() -> Session:
    return _SessionFactory()