from sqlalchemy import select, delete, func
from sqlalchemy.orm import Session

from database.models.user import User

def get_user_by_email(session: Session, *, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return session.execute(stmt).scalar_one_or_none()


def create(session, name, email, role) -> User:
    user = User(
        name=name,
        email=email,
        role=role
    )

    session.add(user)
    session.flush()
    return user


def count(session: Session) -> int:
    stmt = select(func.count(User.id))
    return session.execute(stmt).scalar_one()


def delete(session, user_id) -> None:
    stmt = delete(User).where(User.id == user_id)
    session.execute(stmt)