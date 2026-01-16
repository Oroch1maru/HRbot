from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from database.repositories.user_repository import get_user_by_email

from database.repositories.user_session_repository import (
    set_user_session_activity,
    count_active_users,
    count_users_with_login_since,
    count_total_users,
)
from database.session import get_session


def add_user_session(user_email: str, session_id: str) -> None:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        user = get_user_by_email(session=session, email=user_email)
        res = set_user_session_activity(session=session, user_id=user.id, session_id=session_id, is_active=True, login_time=datetime.now(timezone.utc))
        session.commit()

        return res
    finally:
        session_gen.close()


def close_user_session(user_email: str, session_id: str) -> None:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        user = get_user_by_email(session=session, email=user_email)
        res = set_user_session_activity(session=session, user_id=user.id, session_id=session_id, is_active=False, logout_time=datetime.now(timezone.utc))
        session.commit()

        return res
    finally:
        session_gen.close()


def get_active_user_count() -> int:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        return count_active_users(session)
    finally:
        session_gen.close()


def get_monthly_active_user_count(*, now: datetime | None = None) -> int:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        if now is None:
            now = datetime.now(timezone.utc)
        since = now - timedelta(days=30)
        return count_users_with_login_since(session, since=since)
    finally:
        session_gen.close()


def get_total_user_count() -> int:
    session_gen = get_session()
    session: Session = next(session_gen)
    try:
        return count_total_users(session)
    finally:
        session_gen.close()
