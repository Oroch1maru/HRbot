from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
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


def set_user_session_activity(
    session: Session,
    user_id: int,
    session_id: str,
    is_active: bool,
    login_time: Optional[datetime] = None,
    logout_time: Optional[datetime] = None,
) -> None:
    
    values: dict = {
        "user_id": user_id,
        "session_id": session_id,
        "is_active": is_active,
    }

    if login_time is not None:
        values["login_time"] = login_time
    if logout_time is not None:
        values["logout_time"] = logout_time

    stmt = insert(UserSession).values(**values)

    update_values = {"is_active": stmt.excluded.is_active}
    if login_time is not None:
        update_values["login_time"] = stmt.excluded.login_time
    if logout_time is not None:
        update_values["logout_time"] = stmt.excluded.logout_time

    stmt = stmt.on_conflict_do_update(
        index_elements=[UserSession.session_id],
        set_=update_values,
    )

    session.execute(stmt)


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

