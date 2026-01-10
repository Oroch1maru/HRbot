from __future__ import annotations

from sqlalchemy.orm import Session

from database.session import get_session
from database.repositories.user_repository import (
    get_user_by_email,
    create,
    count,
)


def is_user_registered(email: str) -> bool:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        return get_user_by_email(session=session, email=email) is not None
    finally:
        session_gen.close()


def register_user(name: str, email: str, role: str):
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        existing = get_user_by_email(session=session, email=email)
        if existing is not None:
            raise ValueError(f"user with email={email} already exists")

        user = create(session=session, name=name, email=email, role=role)
        session.commit()

        return user
    except Exception:
        session.rollback()
        raise
    finally:
        session_gen.close()


def get_user_count() -> int:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        return count(session=session)
    finally:
        session_gen.close()
