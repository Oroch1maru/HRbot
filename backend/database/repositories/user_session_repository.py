from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from database.models.user_session import UserSession


def get_by_user_id(session: Session, user_id: int) -> UserSession | None:
    stmt = select(UserSession).where(UserSession.user_id == user_id)
    return session.execute(stmt).scalar_one_or_none()

def get_all_by_user_id(session: Session, user_id: int) -> list[UserSession]:
    stmt = (
        select(UserSession)
        .where(
            UserSession.user_id == user_id,
        )
    )
    return list(session.execute(stmt).scalars().all())


def upsert_login(session: Session, *, session_id: str, user_id: int, login_time: datetime) -> None:
    if not session_id:
        raise ValueError("session_id is required")

    values = {
        "session_id": session_id,
        "user_id": user_id,
        "is_active": True,
        "login_time": login_time,
        "logout_time": None,
    }

    stmt = insert(UserSession).values(**values).on_conflict_do_update(
        index_elements=[UserSession.session_id],  # requires UNIQUE on session_id
        set_={
            "user_id": insert(UserSession).excluded.user_id,
            "is_active": True,
            "login_time": insert(UserSession).excluded.login_time,
            "logout_time": None,
        },
    )

    session.execute(stmt)


def set_logout(session: Session, *, session_id: str, logout_time: datetime,) -> int:
    if not session_id:
        raise ValueError("session_id is required")

    stmt = (
        update(UserSession)
        .where(UserSession.session_id == session_id)
        .values(is_active=False, logout_time=logout_time)
    )
    result = session.execute(stmt)
    return int(result.rowcount or 0)


def count_active_users(session: Session) -> int:
    stmt = (
        select(func.count(func.distinct(UserSession.user_id)))
        .where(UserSession.is_active.is_(True))
    )
    return session.execute(stmt).scalar_one()


def count_users_with_login_since(session: Session, *, since: datetime) -> int:
    stmt = (
        select(func.count(func.distinct(UserSession.user_id)))
        .where(UserSession.login_time >= since)
    )
    return session.execute(stmt).scalar_one()


def count_total_users(session: Session) -> int:
    stmt = select(func.count(func.distinct(UserSession.user_id)))
    return session.execute(stmt).scalar_one()

